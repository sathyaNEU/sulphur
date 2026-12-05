## Final Recommendation

For the 2027 Official Active Enterprise Register under Standard STMK-REG-2027 (cut-off 2027-01-18), Landesamt Steiermark-Nord certifies **Total Official Active Enterprises of 64,847** across its seven statistical districts (honest cross-specification band 64,328 to 66,320), constructed from **73,834** surviving registered enterprises minus **16,369** true cross-register duplicates removed (Net Deduplicated Survivors **57,465**) plus **7,382** expected 2027 dormant payroll reactivations.

Assigned 2027 Municipal Economic Grant Tiers under Standard STMK-REG-2027 Section 4.1:

- **Expansion Grant Tier (>= 10,000 active enterprises):** GRAZ-ST (11,674 active, band 11,457 to 12,360), LIEZ-EN (11,496 active, band 11,250 to 11,778), LEOB-MT (10,881 active, band 10,488 to 11,387) (Expansion-tier subtotal: **34,051**, band 33,676 to 35,129).
- **Maintenance Grant Tier (7,000 to < 10,000 active enterprises):** WEIZ-OS (8,664 active, band 8,426 to 9,079), BRUC-MZ (8,470 active, band 8,262 to 8,720), MURT-OB (8,229 active, band 7,983 to 8,668).
- **Consolidation Grant Tier (< 7,000 active enterprises):** HART-FU (5,433 active, band 5,117 to 5,721).

This conformation explicitly rejects three alternative register routes that fail 2026 native-unit quality falsification diagnostics by 14.17 times to 44.08 times:

1. **Direct canvass-scaled / deterministic dedup route (24,932 total active):** Scaling Commercial Court filings by raw area-frame canvass hit rates, deducting all deterministic candidate pairs, and assigning zero dormant reactivations misclassifies six of seven districts, dropping all three Expansion districts (GRAZ-ST 3,631, LIEZ-EN 3,909, LEOB-MT 2,220) and all three Maintenance districts below 7,000.
2. **Rigorous standard route (47,579 total active):** Fitting one pooled regional visibility intercept, independent linkage scores, and one pooled historical return rate still drops every Expansion district below 10,000 (GRAZ-ST 6,389, LEOB-MT 5,914, LIEZ-EN 7,260).
3. **Unadjusted raw-register over-correction route (125,961 total active):** Treating all active year-end Commercial Court filings as surviving without silent exits, removing only verified FB_NR duplicates (zero unkeyed deduplication), and counting all dormant payroll spells up to 8 quarters as active erroneously pushes Maintenance districts WEIZ-OS (19,305), BRUC-MZ (18,517), and MURT-OB (18,745) above 10,000 and pushes HART-FU (14,037) above 10,000.

## Supplementary Questions

1. **District-Level 2027 Official Active Enterprise Counts, Honest Uncertainty Ranges, and Municipal Grant Tiers:** What is each Styrian district's conformed 2027 register breakdown (`N_surv`, `Delta_dup`, `R_react`, `E_d`), cross-specification honest band, and grant tier assignment under Standard STMK-REG-2027?

| District ID | Surviving Registered 2027 | True Duplicates Removed | Reactivated 2027 | Official Active 2027 | Honest Band | Municipal Grant Tier |
|---|---:|---:|---:|---:|---:|---|
| GRAZ-ST | 13,076 | 1,994 | 592 | 11,674 | 11,457 to 12,360 | Expansion Grant Tier |
| LIEZ-EN | 8,861 | 1,677 | 4,312 | 11,496 | 11,250 to 11,778 | Expansion Grant Tier |
| LEOB-MT | 12,233 | 2,127 | 775 | 10,881 | 10,488 to 11,387 | Expansion Grant Tier |
| WEIZ-OS | 10,910 | 2,685 | 439 | 8,664 | 8,426 to 9,079 | Maintenance Grant Tier |
| BRUC-MZ | 10,701 | 2,776 | 545 | 8,470 | 8,262 to 8,720 | Maintenance Grant Tier |
| MURT-OB | 10,676 | 2,860 | 413 | 8,229 | 7,983 to 8,668 | Maintenance Grant Tier |
| HART-FU | 7,377 | 2,250 | 306 | 5,433 | 5,117 to 5,721 | Consolidation Grant Tier |
| **TOTAL** | **73,834** | **16,369** | **7,382** | **64,847** | **64,328 to 66,320** | **3 Expansion / 3 Maintenance / 1 Consolidation** |

2. **Regional Control Totals and Expansion-Tier Enterprise Base:** What are the combined 2027 provincial register totals across all seven districts and the Expansion Grant Tier?
   - **Total Official Active Enterprises (All 7 Districts):** 64,847 (honest band 64,328 to 66,320).
   - **Expansion Grant Tier Subtotal (GRAZ-ST, LIEZ-EN, LEOB-MT):** 34,051 (honest band 33,676 to 35,129).
   - **Net Deduplicated Survivors (`C1 - C2`):** 57,465 (honest band 56,970 to 58,824).

3. **2026 Native-Unit Falsification Diagnostics and Variant Sensitivity:** How do the three conformed statistical models perform on 2026 native-unit checks relative to shortcut routes, and does the seven-district grant tier assignment hold across estimation variants and parameter perturbations?
   - **F1 (Young/Old Age-Cohort Canvass Match RMSE):** Conformed district visibility + Weibull survival achieves **3.60 pp** vs pooled regional visibility (7.95 pp), raw canvass-hit direct/cutoff (22.02 pp), and raw register without exits (61.45 pp).
   - **F2 (District x Industrial-Park Conflict-Marker RMSE):** Stratified conflict-marker inversion reproduces observed stratum conflict rates exactly (0.00 pp plug-in residual, evaluated against the empirical **1.10 pp** 14-stratum binomial sampling-error floor) vs pooled regional conflict rate (19.24 pp), independent linkage scores (37.34 pp), deterministic dedup (41.34 pp), and zero unkeyed dedup (50.21 pp).
   - **F3 (2022-2025 Repeat-Spell Reactivation Calibration RMSE):** Multivariate logistic reactivation hazard achieves **0.77 pp** vs short-spell cutoff (14.64 pp), pooled historical rate (20.35 pp), zero reactivation (37.48 pp), and broad dormancy inclusion (53.81 pp).
   - **Composite Diagnostic & Robustness:** Validated composite = **1.00 times** vs cutoff (14.17 times), rigorous (20.81 times), direct (30.70 times), and over-correction (44.08 times). All 22 blind cross-specification estimation variants and all 6 independent +/-20% parameter perturbations (Weibull attrition hazard scale, unkeyed duplicate share, and dormant reactivation propensity) file the exact same seven-district grant tier assignment.

## Critical Components

1. **2027 Regional Surviving Registered Enterprises (C1):** **73,834 enterprises** (honest band 73,360 to 75,093), reported in `steiermark_register_conformation_2027.xlsx` (`Executive_Summary`, `District_Register_2027`, and `S1_Visibility_Survival`) and summed from `steiermark_active_enterprise_register_2027.csv`. Dropping district-specific field visibility separation alone drops C1 to 71,354 and flips GRAZ-ST from Expansion (11,674) to Maintenance (7,313).
2. **2027 Regional True Cross-Register Duplicates Removed (C2):** **16,369 enterprises** (honest band 16,249 to 16,492), reported in `steiermark_register_conformation_2027.xlsx` (`Executive_Summary`, `District_Register_2027`, and `S2_Linkage_Inversion`) and summed from `steiermark_active_enterprise_register_2027.csv`. Dropping district-by-industrial-park conflict-marker inversion alone raises C2 to 30,604 and flips LEOB-MT from Expansion (10,881) to Consolidation (6,024).
3. **2027 Regional Expected Reactivated Dormant Payroll Enterprises (C3):** **7,382 enterprises** (honest band 7,350 to 7,498), reported in `steiermark_register_conformation_2027.xlsx` (`Executive_Summary`, `District_Register_2027`, and `S3_Dormant_Reactivation`) and summed from `steiermark_active_enterprise_register_2027.csv`. Dropping multivariate longitudinal reactivation modeling alone drops C3 to 6,828 and flips LIEZ-EN from Expansion (11,496) to Maintenance (8,629).

## Step-by-Step

### Step 1: Multi-Register Administrative Extraction & Conformance (R1)
1. **Crosswalk & Snapshot Cleaning:** Map legacy district codes (`ST-01` through `ST-07`) to canonical seven-district codes via `district_code_crosswalk.csv` across both `commercial_court_register_2026.csv` (28,895 legacy-coded rows) and `payroll_spell_transitions_2022_2025.csv` (12,600 legacy-coded 2023-2024 archive rows). Filter `commercial_court_register_2026.csv` (107,831 raw rows) to `record_status = ACTIVE`, discarding 4,281 superseded Q2 draft rows to retain exactly **103,550 active year-end Commercial Court records** across incorporation ages 0 through 24 years (`2026 - incorporation_year`).
2. **Frame Assembly & Scope Discipline:** Pair the active court register with the 51,478 physical block inspections in `area_frame_canvass_2026.csv`, the 29,472 unkeyed candidate pairs in `linkage_candidate_pairs_2026.csv`, the 2,664 verified national-ID duplicates in `verified_fbnr_pairs_2026.csv`, the 19,600 unlinked distinct pairs in `unlinked_distinct_pairs_2026.csv`, the 25,200 longitudinal transitions in `payroll_spell_transitions_2022_2025.csv`, the 25,662 year-end dormant firms in `dormant_payroll_pool_2026.csv`, and the 2027 new incorporations and macro demand indices in `district_macro_outlook_2027.xlsx`. Exclude unlabelled non-register files (`styria_tourism_bednights_2026.csv`, `municipal_property_tax_receipts_2026.xlsx`, `commercial_vehicle_fleet_report_2026.pdf`).

### Step 2: District Field Visibility & Weibull Age-Cohort Survival (R2 / S1 -> C1)
1. **Why Raw Canvass Scaling & Pooled Visibility Fail:** Scaling Commercial Court records by raw canvass hit rates (`F1 = 22.02 pp`) or fitting one regional visibility intercept across Styria (`F1 = 7.95 pp`) treats urban home-office and digital non-visibility in GRAZ-ST as silent attrition, understating GRAZ-ST by 4,361 enterprises.
2. **Blind Joint Visibility-Weibull Fit:** Anchoring newly incorporated enterprises at full survival at age 0 per Standard Section 2.1, fit `p_obs(d, a) = v_d * exp(-(lambda_d * a)^gamma_d)` by sample-weighted nonlinear least squares per district across ages 0 through 24 (and verify against Piecewise-3 hazard MLE, Gompertz MLE, Log-Logistic MLE, IVW-NLS, Age-0 anchored Weibull, and PAVA isotonic survival). GRAZ-ST recovers field visibility `v = 46.2%` (with hazard `lambda = 0.0336`, `gamma = 0.8693`) versus rural districts at `v = 69.1%` to `83.2%`, cutting age-cohort F1 RMSE to **3.60 pp**.
3. **2027 Cohort Aging & Entries:** Evaluate `S_d(a + 1)` across all 25 incorporation cohorts and add each district's projected 2027 new incorporations from `district_macro_outlook_2027.xlsx`. Regional Surviving Registered Enterprises **C1 = 73,834** (GRAZ-ST 13,076, LEOB-MT 12,233, WEIZ-OS 10,910, BRUC-MZ 10,701, MURT-OB 10,676, LIEZ-EN 8,861, HART-FU 7,377).

### Step 3: Stratified Conflict-Marker Linkage Inversion (R3 / S2 -> C2)
1. **Why Deterministic, Linkage-Score & Pooled Conflict Rates Fail:** Independent probabilistic linkage scores (`linkage_score`) ignore joint surname, trade-sector, and shared industrial-park clustering (`F2 = 37.34 pp`), over-deducting LEOB-MT by 4,857 enterprises. Even applying a single regional conflict-marker rate fails district x park stratification (`F2 = 19.24 pp`).
2. **Blind Clerical Calibration & Stratum Inversion:** Measure the empirical clerical bank-BIC/birth-hash conflict baseline from `verified_fbnr_pairs_2026.csv` (`eps_hat = 3.64%`, 97 conflicts across 2,664 verified pairs) and each district x park random conflict baseline `c_rand` from `unlinked_distinct_pairs_2026.csv`. Invert `pi_hat = (c_rand - c_obs) / (c_rand - eps_hat)` per district x `PARK`/`NON_PARK` stratum. In LEOB-MT `PARK`, observed conflict rate `67.7%` against random baseline `77.8%` reveals true duplicate share **13.5%** (matching observed stratum conflict rates to 0.00 pp plug-in error, benchmarked against the **1.10 pp** binomial sampling-error floor).
3. **Keyed + Unkeyed Deduplication:** Add verified `FB_NR` duplicates to inverted unkeyed expected duplicates per district. Regional True Cross-Register Duplicates Removed **C2 = 16,369**.

### Step 4: Longitudinal Dormant Payroll Reactivation Forecast (R4 / S3 -> C3)
1. **Why Zero & Pooled Return Rates Fail:** Treating 2026 dormant payroll firms as permanently closed (`F3 = 37.48 pp`), keeping only short-spell pauses (`F3 = 14.64 pp`), or applying one pooled regional return rate (`F3 = 20.35 pp`) misses strong seasonal reactivation persistence in Alpine tourism and construction, dropping LIEZ-EN below 10,000.
2. **Blind Logistic Hazard MLE:** Fit logistic regression on the 25,200 historical 2022-2025 transitions (`payroll_spell_transitions_2022_2025.csv`), recovering intercept `0.1466` (base `ALPINE_TOURISM`), sector contrasts `CONSTRUCTION -0.6009`, `MANUFACTURING -1.7944`, `RETAIL_SERVICES -1.3836`, repeat spells `+0.8772`, `log(1 + dormancy_quarters)` slope `-0.8390`, and district macro demand `+0.6475`, cutting repeat-spell calibration F3 RMSE to **0.77 pp**.
3. **2027 Scoring:** Score all 25,662 firms in `dormant_payroll_pool_2026.csv` using 2027 district macro demand growth from `district_macro_outlook_2027.xlsx`. Regional Expected Reactivations **C3 = 7,382** (led by LIEZ-EN at 4,312).

### Step 5: Register Synthesis, Falsification, and Why No Rival Conclusion Survives (R5-R8)
Applying Standard Section 2.0 `E_d = N_{d,surv,2027} - Delta_{d,true_dup} + R_{d,react,2027}` certifies **Total Official Active Enterprises = 64,847** and **Expansion Grant Tier Subtotal = 34,051** across GRAZ-ST (11,674), LIEZ-EN (11,496), and LEOB-MT (10,881). Every district clears its nearest grant boundary (7,000 or 10,000) by at least **881 enterprises**, all 22 blind cross-specification variants and all 6 independent +/-20% parameter perturbations file the identical seven-district grant tier classification, and every rival shortcut or over-correction fails 2026 native-unit falsification diagnostics by 14.17 times to 44.08 times.
