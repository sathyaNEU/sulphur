# ag_task7: Pacific Cascade Health Authority 2027 Acute Inpatient Benchmarking

## Final Recommendation

Under the 2027 Pacific Cascade Health Authority acute inpatient cost benchmarking review (Circular PCHA-2027-04, thresholds CAD 9,800 and CAD 11,500 per risk-adjusted acute episode across 26,000 approved acute episodes), place **three hospitals in Remediation Required (>= CAD 11,500)**, **three hospitals on the Peer Watchlist (CAD 9,800 to < CAD 11,500)**, and **one hospital in Benchmark Efficient (< CAD 9,800)**:

- **Remediation Required (>= CAD 11,500):** `PG-NORTH` (CAD 12,240, band CAD 12,050 to CAD 12,272), `KAML-RIV` (CAD 12,084, band CAD 12,054 to CAD 12,091), and `VERN-VAL` (CAD 12,035, band CAD 11,995 to CAD 12,037). Unweighted Remediation group mean: **CAD 12,120** (band CAD 12,033 to CAD 12,133).
- **Peer Watchlist (CAD 9,800 to < CAD 11,500):** `NANA-REG` (CAD 10,278, band CAD 10,255 to CAD 10,280), `KELO-MED` (CAD 10,243, band CAD 10,216 to CAD 10,244), and `VICT-GEN` (CAD 10,156, band CAD 10,136 to CAD 10,159). Unweighted Peer Watchlist group mean: **CAD 10,226** (band CAD 10,203 to CAD 10,227).
- **Benchmark Efficient (< CAD 9,800):** `COUR-BAY` (CAD 8,043, band CAD 8,007 to CAD 8,044).
- **Full-System Totals:** Episode-weighted acute cost of **CAD 10,671** (band CAD 10,627 to CAD 10,676) and total 2027 risk-adjusted acute inpatient spend of **CAD 277.4M** (band CAD 276.3M to CAD 277.6M).

This call explicitly rejects both the raw face-value route (which uses flat nominal diagnostic chargebacks, omits inter-hospital transfers and ALC congestion, and ignores coding audits, falsely placing `VICT-GEN` at CAD 11,742 and `KELO-MED` at CAD 11,618 into Remediation while dropping `KAML-RIV` to CAD 10,065, `PG-NORTH` to CAD 9,467, and `VERN-VAL` to CAD 10,027) and the standard flat-allocation route (flat per-order hub GL allocation, 2026 empirical hospital mean ALC wait days, and raw unadjusted hospital audit gaps, which places `VICT-GEN` at CAD 12,142 and `KELO-MED` at CAD 11,560 into Remediation while misclassifying `KAML-RIV` at CAD 9,494, `PG-NORTH` at CAD 9,585, and `VERN-VAL` at CAD 10,111; composite 2026 falsification error 44.06x vs 1.00x). All 24 cross-specification variants and all 6 independent +/-10% stream perturbations preserve the exact 7-hospital classification with zero straddling bands (minimum threshold margin CAD 356 on `VICT-GEN`).

Deliverable produced: `pcha_hospital_benchmarking_model_2027.xlsx`.

## Supplementary Questions

### 1. Seven-Hospital True 2027 Risk-Adjusted Acute Cost Bridge, Uncertainty Ranges, and Tier Assignments

| Hospital ID | Hospital Name | 2027 Episodes | Base Direct (CAD) | C1 Hub Diag (CAD) | C2 Transfer/ALC (CAD) | C3 Coding Bias (CAD) | True 2027 Cost (CAD) | Sensitivity Band (CAD) | 2027 Tier Call |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| PG-NORTH | Prince George Northern Hospital | 2,900 | 8,150 | 974 | 2,830 | 285 | **12,240** | 12,050 to 12,272 | Remediation Required |
| KAML-RIV | Kamloops Riverside Hospital | 3,400 | 8,680 | 2,996 | 163 | 245 | **12,084** | 12,054 to 12,091 | Remediation Required |
| VERN-VAL | Vernon Valley Hospital | 3,100 | 8,790 | 849 | 163 | 2,233 | **12,035** | 11,995 to 12,037 | Remediation Required |
| NANA-REG | Nanaimo Regional Hospital | 3,800 | 8,560 | 1,172 | 217 | 329 | **10,278** | 10,255 to 10,280 | Peer Watchlist |
| KELO-MED | Kelowna Medical Centre | 4,800 | 9,160 | 736 | 129 | 218 | **10,243** | 10,216 to 10,244 | Peer Watchlist |
| VICT-GEN | Victoria General Hospital | 5,200 | 9,180 | 672 | 122 | 182 | **10,156** | 10,136 to 10,159 | Peer Watchlist |
| COUR-BAY | Courtenay Bay Hospital | 2,800 | 7,280 | 483 | 136 | 144 | **8,043** | 8,007 to 8,044 | Benchmark Efficient |

### 2. Group Averages and Full-System 2027 Acute Spend Totals

- **Remediation Required Group (`PG-NORTH`, `KAML-RIV`, `VERN-VAL`):** Unweighted mean acute episode cost of **CAD 12,120** (band CAD 12,033 to CAD 12,133).
- **Peer Watchlist Group (`NANA-REG`, `KELO-MED`, `VICT-GEN`):** Unweighted mean acute episode cost of **CAD 10,226** (band CAD 10,203 to CAD 10,227).
- **Full-System Episode-Weighted Mean Cost (26,000 episodes):** **CAD 10,671** (band CAD 10,627 to CAD 10,676).
- **Full-System Total 2027 Risk-Adjusted Acute Spend:** **CAD 277.4M** (band CAD 276.3M to CAD 277.6M).

### 3. Three Decisive Cost-Component Breakouts and Native-Unit 2026 Validation

- **Kamloops Riverside (`KAML-RIV`) Shared Diagnostic Hub Cost (`C1`):** **CAD 2,996/episode** (band CAD 2,995 to CAD 3,002), closing 156 weekly hub GL statements 1:1 against 150,719 diagnostic order units (`MRI_3T` CAD 688.71, `PET_CT` CAD 1,538.96, `MOLECULAR_PATH` CAD 519.92, `ROUTINE_LAB` CAD 26.21; F1 top-30% PET_CT hub-week GL RMSE CAD 3.22 thousand vs CAD 106.71 thousand flat per-order and CAD 77.71 thousand nominal chargeback).
- **Prince George Northern (`PG-NORTH`) Transfer & Step-Down ALC Congestion Cost (`C2`):** **CAD 2,830/episode** (band CAD 2,652 to CAD 2,860), reflecting a 44.0% transfer rate and 8.77 projected ALC wait days at 2027 budgeted `SD-NORTH-REG` occupancy of 97.2% (vs 2.33 days in 2026 at 89.0% mean occupancy; F2 high-occupancy `>= 0.95` ALC wait RMSE 0.824 days vs 7.285 days empirical 2026 mean and 4.833 days linear occupancy OLS).
- **Vernon Valley (`VERN-VAL`) Bipartite Auditor-Adjusted Coding-Bias Cost Impact (`C3`):** **CAD 2,233/episode** (band CAD 2,201 to CAD 2,233), reflecting true upcoding `alpha = +0.2390` CMI points (masked by lenient travelling auditors `AUD-08` through `AUD-11` at `+0.18` to `+0.22` to a raw audit gap of only `+0.0414`; F3 hospital-by-auditor cell RMSE 0.11 CMI pts x 100 vs 10.33 raw hospital mean).

## Critical Components

1. **Kamloops Riverside (`KAML-RIV`) Shared Regional Diagnostic Hub Cost per Episode (`C1`):** **CAD 2,996** (sensitivity band CAD 2,995 to CAD 3,002, reported in `pcha_hospital_benchmarking_model_2027.xlsx` tabs `1_Executive_Summary`, `2_Hospital_Bridge`, and `3_Hub_GL_Conservation`). Dropping S1 alone lowers `KAML-RIV` to CAD 9,946 (falsely dropping it out of Remediation) and pushes `VICT-GEN` to CAD 11,071 and `KELO-MED` to CAD 11,029.
2. **Prince George Northern (`PG-NORTH`) Transfer & Step-Down ALC Congestion Cost per Episode (`C2`):** **CAD 2,830** (sensitivity band CAD 2,652 to CAD 2,860, reported in `pcha_hospital_benchmarking_model_2027.xlsx` tabs `1_Executive_Summary`, `2_Hospital_Bridge`, and `4_Transfer_ALC_Model`). Dropping S2 alone lowers `PG-NORTH` to CAD 10,426 (falsely dropping it out of Remediation).
3. **Vernon Valley (`VERN-VAL`) Auditor-Adjusted EHR Coding-Bias Cost Impact per Episode (`C3`):** **CAD 2,233** (sensitivity band CAD 2,201 to CAD 2,233, reported in `pcha_hospital_benchmarking_model_2027.xlsx` tabs `1_Executive_Summary`, `2_Hospital_Bridge`, and `5_Auditor_FE_Coding`). Dropping S3 alone lowers `VERN-VAL` to CAD 10,122 (falsely dropping it out of Remediation) and pushes `VICT-GEN` to CAD 11,223 and `KELO-MED` to CAD 10,750.

## Step-by-Step Solution

### Step 1: Six-Table Conformance and Layer 1 Harmonization

Load and harmonize all six production feeds using `hospital_code_crosswalk.csv`, excluding the three unrelated ancillary files (`hospital_parking_passes_2026.csv`, `cafeteria_food_service_2026.xlsx`, `volunteer_auxiliary_report_2026.pdf`):
- `inpatient_episode_abstracts_2026.csv` (`D1`): 26,000 acute inpatient episodes (6,520 Q1 legacy `BC-` facility codes resolved; mixed `DD/MM/YYYY` and `YYYY-MM-DD` dates normalized), matching approved 2027 episode volumes 1:1.
- `shared_diagnostic_orders_2026.csv` (`D2`): 46,711 episode-modality requisitions totaling 150,719 test units (11,668 Q1 legacy codes resolved), reconciling 1:1 with `D4` weekly hub test counts and nominal flat chargebacks.
- `interhospital_transfer_chains_2026.csv` (`D3`): 3,868 inter-hospital acute-to-step-down transfers (966 Q1 legacy codes resolved), linked 1:1 by `(receiving_stepdown_id, transfer_request_date)` to `D6` `Stepdown_Daily_Occupancy_2026` (2,555 rows).
- `regional_diagnostic_hub_gl_2026.csv` (`D4`): 156 weekly hub GL statements across 3 hubs x 52 weeks (39 Q1 `CAD_K` rows scaled by 1,000 to `CAD`).
- `travelling_auditor_chart_reviews_2026.tsv` (`D5`): 1,910 chart reviews (384 Q1 legacy codes resolved), verified 1:1 against `D1` `coded_cmi` via `episode_id`.
- `pcha_2027_hospital_gl_and_capacity.xlsx` (`D6`): retain strictly the 7 `APPROVED` hospital rows (excluding 4 superseded `DRAFT_REV1` rows), supplying CAD 640/day ALC rate, CAD 820/transfer transport rate, approved 2027 episode counts, and budgeted 2027 step-down occupancy.

### Step 2: Regional Diagnostic Hub 1:1 Weekly GL Modality Conservation (S1 / C1)

Aggregate harmonized `D2` requisitions by `(diagnostic_hub_id, week, modality_code)` to build the exact `156 x 4` modality volume matrix `Q` matching `D4` `total_test_units` 1:1, and invert `actual_hub_gl_cost = Q * c` across all 156 hub-weeks. Blind least-squares conservation recovers unobserved unit modality costs of **CAD 688.71** (`MRI_3T`), **CAD 1,538.96** (`PET_CT`), **CAD 519.92** (`MOLECULAR_PATH`), and **CAD 26.21** (`ROUTINE_LAB`), compared with the legacy flat chargeback of CAD 305.00 and the system-wide flat per-order hub GL average of CAD 188.95. Multiplying each hospital's modality mix per episode by recovered unit costs yields `KAML-RIV` **`C1` = CAD 2,996** (band CAD 2,995 to CAD 3,002) while lowering routine-lab-heavy `VICT-GEN` to CAD 672 and `KELO-MED` to CAD 736. On F1 (top-30% PET_CT hub-weeks), modality conservation achieves RMSE **CAD 3.22 thousand** vs CAD 106.71 thousand (flat per-order), CAD 71.38 thousand (hub-specific flat per-order, which still leaves `KAML-RIV` at CAD 10,202), and CAD 77.71 thousand (nominal CAD 305 chargebacks).

### Step 3: Referral-Graph Transfer Chains & Nonlinear Step-Down ALC Bed-Block (S2 / C2)

Join all 3,868 inter-hospital transfers in `D3` to `D6` `Stepdown_Daily_Occupancy_2026` on `(receiving_stepdown_id, transfer_request_date)` and estimate the nonlinear congestion curve `ALC_days = a0 + a1 * max(0, recv_occ - thresh)^gamma`. Nonlinear least squares blindly recovers `a0 = 0.843` days, `a1 = 6,562.6`, occupancy cliff threshold `thresh = 0.9120` (91.20%), and `gamma = 2.388`. Evaluating each hospital at its approved 2027 budgeted receiving step-down occupancy (`PG-NORTH` rising from 2026 mean 89.0% to 97.2% under Northern Health's 2027 ward consolidation -> 8.77 ALC days/transfer vs 2.33 empirical days in 2026) and multiplying by hospital transfer rate and `CAD 820 + ALC_days * CAD 640` yields `PG-NORTH` **`C2` = CAD 2,830** (band CAD 2,652 to CAD 2,860). On F2 (congested transfers `recv_occ >= 0.95`), the nonlinear cliff curve achieves RMSE **0.824 days** vs 7.285 days (2026 empirical hospital mean), 4.833 days (linear occupancy OLS, which underpredicts `PG-NORTH` at CAD 11,174), and 8.405 days (plugging own acute occupancy, leaving `PG-NORTH` at CAD 10,008).

### Step 4: Connected Bipartite Travelling-Auditor Fixed Effects (S3 / C3)

Using all 1,910 chart reviews in `D5`, form the connected bipartite hospital-by-auditor regression `coded_cmi - auditor_reviewed_cmi = alpha_h - delta_a` anchored to `delta(PROV-REF-PANEL) = 0.000` (which audits `VICT-GEN` and `KELO-MED`). Joint estimation recovers strict auditor biases on `AUD-01`..`AUD-03` (`-0.190` to `-0.158`) vs lenient auditor biases on `AUD-08`..`AUD-11` (`+0.174` to `+0.218`), unmasking true EHR upcoding of `alpha = +0.2390` at `VERN-VAL` (vs modest `+0.0256` at `VICT-GEN` and `+0.0297` at `KELO-MED`). Computing `C3 = BaseDirectCost * (raw_cmi / (raw_cmi - alpha_h) - 1)` yields `VERN-VAL` **`C3` = CAD 2,233** (band CAD 2,201 to CAD 2,233) while keeping `VICT-GEN` (CAD 182) and `KELO-MED` (CAD 218) well inside Peer Watchlist. On F3 (hospital x auditor cell mean RMSE, CMI pts x 100), bipartite FE achieves **0.11** vs 10.33 (raw hospital audit means), 4.00 (naive global auditor demeaning, which drops `VERN-VAL` to CAD 11,023), and 12.72 (zero adjustment).

### Step 5: Cost Bridge Assembly, Variant Sensitivity, and Perturbation Stability

Summing `TrueCost_h = BaseDirectCost_h + C1_h + C2_h + C3_h` across all seven hospitals yields composite 2026 falsification index **1.00 times** (vs 44.06 times standard shortcuts, 48.79 times direct face value, and 101.80 times uniform over-correction). Across all 24 cross-specification variants (GL OLS/WLS/Huber/soft_l1/trim/intercept, ALC power/quad/cubic/exp/Huber/soft_l1/trim, bipartite OLS/Huber/soft_l1/trim/Ridge) and all 6 independent +/-10% stream perturbations (`C1, C2, C3` x `0.9, 1.1`), **zero hospitals flip tiers** and **zero honest bands straddle CAD 9,800 or CAD 11,500** (minimum margin CAD 356 on `VICT-GEN`), confirming that no other benchmarking classification survives the six-table evidence.
