## Final Recommendation

For the 2027 Victorian timetable roster review under Victorian Rail Safety Notice VRSN-14 and Operations Planning Circular OC-2027-04 (as of 2027-01-18), Tasman Rail Operations Control projects a **Full-Network Hours-Weighted Human Overrun Rate of 16.01 overruns per 1,000 active dispatch hours** (honest estimation band 15.30 to 16.40) and **938.1 Total Annual Human Overruns** (honest band 896.7 to 961.0) across the 7 Victorian train-control desks (58.60 thousand approved active dispatch hours). Across the three Console Split desks, the unweighted mean overrun rate is **23.20 per 1,000 active hours** (band 21.75 to 23.72) accounting for **515.4 annual overruns** (band 483.4 to 526.9).

Assigned 2027 control-desk intervention classifications under VRSN-14 (`> 15.0 s` human acknowledgement threshold):

- **Console Split & Roster Redesign (>= 18.0 per 1,000 active hrs, 3 desks):** BEND-LIN (24.84 / 1,000 hrs, band 23.25 to 25.60, 188.8 overruns), BALL-COR (23.51 / 1,000 hrs, band 20.28 to 24.23, 169.3 overruns), GIPP-REG (21.27 / 1,000 hrs, band 19.98 to 22.99, 157.4 overruns).
- **Targeted Roster Stagger (11.0 to < 18.0 per 1,000 active hrs, 3 desks):** MEL-EAST (15.06 / 1,000 hrs, band 14.07 to 16.07, 156.6 overruns), GEEL-COR (13.56 / 1,000 hrs, band 12.78 to 14.38, 111.2 overruns), MEL-WEST (12.06 / 1,000 hrs, band 11.37 to 14.80, 118.2 overruns).
- **Routine Monitoring (< 11.0 per 1,000 active hrs, 1 desk):** ALBU-FRT (4.59 / 1,000 hrs, band 4.33 to 5.02, 36.7 overruns).

This filing explicitly rejects three shortcut attributions that misclassify six of seven desks and fail native-unit 2026 falsification checks (F1 to F3) by 46.87 times to 76.68 times:

1. **Direct face-value SCADA and roster appraisal (network rate 38.86 / 1,000 hrs; 2277.2 overruns):** Reading raw gateway-timestamped acknowledgements above 15.0 s, crediting night pools only to the first-listed desk, and carrying 2026 static handover means forward inflates metropolitan desks MEL-EAST (87.29), MEL-WEST (80.75), and GEEL-COR (39.56) into Console Split while dropping all three genuinely overloaded regional desks (BEND-LIN 4.74, BALL-COR 11.82, GIPP-REG 11.66) below 18.0.
2. **Rigorous standard / pooled-average appraisal (network rate 21.81 / 1,000 hrs; 1278.1 overruns):** Subtracting flat mean gateway ping latency, splitting amalgamated night pools equally (`1 / k`), and regressing handover overruns on shift length alone still falsely places MEL-EAST (41.83), MEL-WEST (37.91), and GEEL-COR (21.66) above 18.0 while dropping BEND-LIN (6.50), BALL-COR (13.79), and GIPP-REG (12.31) below 18.0.
3. **Uniform worst-case over-correction route (network rate 91.99 / 1,000 hrs; generous route 91.99 / 1,000 hrs):** Treating all elevated SCADA timestamps as breaches, double-counting joint night pools onto every constituent desk, and applying peak backward-swap hazards to all shift transitions pushes every single desk above 18.0 (including Routine ALBU-FRT at 31.97).

## Supplementary Questions

1. **Desk-Level 2027 Human Overrun Rates, Three-Window Attribution, Uncertainty Bands, Annual Volumes, and Intervention Tiers:** What is each Victorian control desk's steady single-desk rate (`C1`), amalgamated night-console burden (`C2`), post-handover rotation rate (`C3`), total 2027 human overrun rate, uncertainty range, annual overrun count, and intervention tier?

| Desk ID | Corridor Control Desk | Active Hrs (k) | Steady Single-Desk (C1) | Night Amalgamation (C2) | Handover Rotation (C3) | 2027 Overrun Rate (/1k hrs) | Honest Band | Annual Overruns | Intervention Tier |
|---|---|---:|---:|---:|---:|---:|---|---:|---|
| BEND-LIN | Bendigo Regional & Echuca Line Control | 7.60 | 17.09 | 1.61 | 6.14 | 24.84 | 23.25 to 25.60 | 188.8 | Console Split & Roster Redesign |
| BALL-COR | Ballarat Corridor & Ararat Freight Control | 7.20 | 3.04 | 15.01 | 5.46 | 23.51 | 20.28 to 24.23 | 169.3 | Console Split & Roster Redesign |
| GIPP-REG | Gippsland Regional & Bairnsdale Line Control | 7.40 | 3.64 | 1.08 | 16.55 | 21.27 | 19.98 to 22.99 | 157.4 | Console Split & Roster Redesign |
| MEL-EAST | Melbourne Eastern Suburban & Box Hill Control | 10.40 | 10.76 | 1.05 | 3.25 | 15.06 | 14.07 to 16.07 | 156.6 | Targeted Roster Stagger |
| GEEL-COR | Geelong Interurban & Warrnambool Control | 8.20 | 7.92 | 1.65 | 3.99 | 13.56 | 12.78 to 14.38 | 111.2 | Targeted Roster Stagger |
| MEL-WEST | Melbourne Western Suburban & Sunshine Control | 9.80 | 9.26 | 0.14 | 2.66 | 12.06 | 11.37 to 14.80 | 118.2 | Targeted Roster Stagger |
| ALBU-FRT | Albury-Wodonga Interstate Freight Control | 8.00 | 1.44 | 1.43 | 1.71 | 4.59 | 4.33 to 5.02 | 36.7 | Routine Monitoring |

2. **Console Split Group & Full-Network 2027 Totals:** What are the combined 2027 human alarm overrun rate and volume metrics for the Console Split group and full Tasman Rail control network?
   - **Console Split Group Unweighted Mean Rate (BEND-LIN, BALL-COR, GIPP-REG):** 23.20 overruns per 1,000 active hours (honest band 21.75 to 23.72).
   - **Console Split Group Annual Overruns:** 515.4 overruns (honest band 483.4 to 526.9).
   - **Total Network 2027 Annual Human Overruns:** 938.1 overruns (honest band 896.7 to 961.0).
   - **Full-Network Hours-Weighted Overrun Rate:** 16.01 overruns per 1,000 active hours (honest band 15.30 to 16.40).

3. **Native-Unit 2026 Falsification Diagnostics and Cross-Specification Stability:** How do the three reconstructed control-room models perform against onboard locomotive ATP human latency (F1), three-desk and Ballarat night-amalgamation templates (F2), and four-cell rotation-by-swap handover rates (F3), and does the seven-desk tier call hold across estimation variants and +/-10% stream perturbations?
   - **F1 (Independent Onboard Locomotive ATP Human Response RMSE across 770 triggers):** Validated convex burst-queue deconvolution and right-censored 12.0 s tail model achieves **0.983 s** vs flat mean-ping rigorous (2.761 s, 2.8 times worse), raw SCADA direct (4.249 s), and uniform over-correction (10.243 s).
   - **F2 (Amalgamated 3-Desk & Ballarat Night-Console Template RMSE across 960 night blocks):** Validated joint cognitive-load Poisson inversion achieves **0.075 overruns/block** vs equal-split rigorous (1.261, 16.8 times worse), home-desk direct (1.918), and double-counted over-correction (1.916).
   - **F3 (4-Cell Forward/Backward x Regular/Swap Handover Overrun RMSE across 16,800 handovers):** Validated desk-specific asymmetric interaction logit achieves **0.055 pp** vs shift-length OLS rigorous (6.697 pp, 121.8 times worse), static 2026 direct (6.701 pp), and worst-case over-correction (10.743 pp).
   - **Composite Falsification Index & Forcing:** Validated composite = **1.00 times** vs rigorous (46.87 times), direct (50.32 times), cutoff (50.32 times), and over-correction (76.68 times). All 26 blind cross-specification variants and all 6 independent +/-10% stream perturbations preserve the exact seven-desk intervention classification.

## Step-by-Step

### Independent step 1: Steady Single-Desk SCADA Burst-Queue Deconvolution and Right-Censored 12.0 s Tail Reconstruction
1. Conform `scada_alarm_acknowledgements_2026.csv` (28,000 rows, mapping 7,055 Q1 legacy `VL-` codes via `desk_code_crosswalk.csv` and normalizing `DD/MM/YYYY` and `YYYY-MM-DD` dates), parse all 1,560 pings in `scada_gateway_diagnostics_2026.json` (converting 130 Q1 `GW-REG-EAST` `ms` readings by `/ 1,000`), apply the Week 28 Geelong cutover from `GW-REG-EAST` to `GW-METRO-1` in `console_topology_amalgamations_2026.xlsx`, retain `plan_status = APPROVED` rows in `timetable_2027_roster_plan.xlsx` (excluding 3 `DRAFT_REV1` rows), and exclude non-signalling distractors (`station_retail_leases_2026.csv`, `regional_diesel_depot_stock_2026.xlsx`, `passenger_kiosk_feedback_2026.pdf`).
2. Fit each gateway's convex M/M/1 queueing latency curve `tau(g, rho)` on `scada_gateway_diagnostics_2026.json` (`GW-METRO-1`: `a = 0.464 s`, `b = 2.879 s`, `c = 0.830`; `GW-REG-WEST`: `a = 0.284 s`, `b = 0.555 s`, `c = 0.591`), then subtract `tau_hat` from recorded timestamps rather than using raw times (`F1 = 4.249 s`) or flat mean-ping subtraction (`F1 = 2.761 s`, which inflates MEL-EAST to 41.83 and MEL-WEST to 37.91).
3. Evaluate unclipped desks directly on `rec_ack - tau_hat > 15.0 s` and fit right-censored log-normal MLE on `GW-REG-WEST` where `AUTO_SUPPRESS` clips at `12.0 - tau_hat` (rejecting both unadjusted 0.00 overruns and naively counting every `AUTO_SUPPRESS` record as > 15.0 s), recovering BEND-LIN `mu = 2.137`, `sigma = 0.444`, `P(> 15 s) = 9.94%`, validated against 770 onboard triggers in `locomotive_atp_triggers_2026.csv` (`F1 = 0.983 s`).
4. Result: Steady single-desk 2027 human overrun rates (`C1`) are **BEND-LIN 17.09** (band 16.27 to 17.61), MEL-EAST 10.76, MEL-WEST 9.26, GEEL-COR 7.92, GIPP-REG 3.64, BALL-COR 3.04, and ALBU-FRT 1.44 overruns per 1,000 active dispatch hours (reported in `tasman_control_fatigue_summary_2027.csv` and `tasman_control_fatigue_reconciliation_2027.xlsx`).

### Independent step 2: Varying-Pairing Amalgamated Night-Console Joint Cognitive-Load Inversion
1. Join all 960 combined wing-console overnight shift blocks in `night_console_amalgamation_log_2026.csv` to the varying 2-desk and 3-desk pairing templates and train counts in `console_topology_amalgamations_2026.xlsx`, and load the 52 approved 2027 paired night blocks from `timetable_2027_roster_plan.xlsx` (`plan_status = APPROVED`).
2. Fit the joint cognitive-load Poisson MLE `mu_pool = (sum lambda_d * m_d) * (1 + kappa * sum m_d) / 10` across all 960 varying-pairing blocks, recovering super-additive overload `kappa = 0.0619` and desk marginal intensities led by BALL-COR (`lambda = 0.540`), verified on 3-desk and Ballarat templates (`F2 = 0.075 overruns/block` vs equal `1 / k` split `F2 = 1.261` and home-desk direct `F2 = 1.918`).
3. Project each desk's marginal night-console burden over its 52 approved 2027 paired blocks, rejecting equal `1 / k` splitting (which lowers BALL-COR `C2` to 8.25) and proportional train-count allocation.
4. Result: Amalgamated night-console 2027 human overrun rates (`C2`) are **BALL-COR 15.01** (band 13.02 to 15.40), GEEL-COR 1.65, BEND-LIN 1.61, ALBU-FRT 1.43, GIPP-REG 1.08, MEL-EAST 1.05, and MEL-WEST 0.14 overruns per 1,000 active dispatch hours (reported in `tasman_control_fatigue_summary_2027.csv` and `tasman_control_fatigue_reconciliation_2027.xlsx`).

### Independent step 3: Asymmetric Backward Circadian Rotation and Cross-Desk Swap Handover Hazard
1. Conform `roster_shift_chains_2026.csv` (16,800 operator transitions, resolving 4,144 Q1 legacy `VL-` codes via `desk_code_crosswalk.csv` and normalizing date strings), and extract each desk's 2027 forward/backward rotation and regular/swap cover shares from `timetable_2027_roster_plan.xlsx` (`plan_status = APPROVED`).
2. Fit desk-specific logistic models over `is_backward`, `is_swap`, `is_backward * is_swap`, and `shift_length_hr - 8.0` (GIPP-REG coefficients: intercept `-4.397`, backward `1.633`, swap `1.677`, interaction `-0.557`), verified on the four-cell rotation-by-swap matrix (`F3 = 0.055 pp` vs static shift-length OLS `F3 = 6.697 pp` and 2026 static direct `F3 = 6.701 pp`).
3. Weight each desk's fitted four-cell handover hazard probabilities by its approved 2027 timetable rotation and cross-desk swap shares, rejecting static 2026 shift-length regression (which drops GIPP-REG `C3` to 6.23) and additive backward-only main effects.
4. Result: Post-handover circadian-rotation 2027 human overrun rates (`C3`) are **GIPP-REG 16.55** (band 16.08 to 18.02), BEND-LIN 6.14, BALL-COR 5.46, GEEL-COR 3.99, MEL-EAST 3.25, MEL-WEST 2.66, and ALBU-FRT 1.71 overruns per 1,000 active dispatch hours (reported in `tasman_control_fatigue_summary_2027.csv` and `tasman_control_fatigue_reconciliation_2027.xlsx`).

### Combine
1. Sum the three mutually exclusive physical operating windows (`C1 + C2 + C3`) from Independent step 1, Independent step 2, and Independent step 3 for each desk and multiply by approved 2027 active dispatch hours (58.60 thousand total hours) to obtain **Full-Network Hours-Weighted Rate 16.01 / 1,000 hrs**, **938.1 total annual overruns**, and Console Split group mean **23.20 / 1,000 hrs** (**515.4 overruns**).
2. Applying the VRSN-14 thresholds (11.0 and 18.0) places BEND-LIN (24.84), BALL-COR (23.51), and GIPP-REG (21.27) in Console Split & Roster Redesign, MEL-EAST (15.06), GEEL-COR (13.56), and MEL-WEST (12.06) in Targeted Roster Stagger, and ALBU-FRT (4.59) in Routine Monitoring, with a minimum boundary clearance of 1.06 overruns per 1,000 active hours.
3. Dropping Independent step 1 alone drops BEND-LIN to 7.75 (Routine) while inflating metropolitan desks above 18.0; dropping Independent step 2 alone drops BALL-COR to 16.75 (Targeted Roster Stagger); dropping Independent step 3 alone drops GIPP-REG to 10.95 (Routine). Every desk keeps its exact tier across all 26 blind cross-specification variants and all 6 +/-10% perturbations.

## Alternative Answers / Paths

Valid routes that reach the same answer:
1. **Log-logistic right-censored tail on `GW-REG-WEST` (`V06_s1_loglog_tail`):** Keeps the exact seven-desk classification with BEND-LIN `C1 = 17.39` / 1,000 hrs and full-network rate 16.05 / 1,000 hrs (940.3 overruns).
2. **ATP-anchored empirical Bayes tail blend (`V08_s1_atp_blend`):** Keeps the exact seven-desk classification with BEND-LIN `C1 = 16.49` / 1,000 hrs and full-network rate 15.93 / 1,000 hrs (933.5 overruns).
3. **Negative-binomial overdispersed night-console MLE (`V09_s2_negbin`):** Keeps the exact seven-desk classification with BALL-COR `C2 = 15.00` / 1,000 hrs and full-network rate 16.01 / 1,000 hrs (938.1 overruns).
4. **Cooperative Shapley night-console overload attribution (`V14_s2_shapley`):** Keeps the exact seven-desk classification with BALL-COR `C2 = 13.42` / 1,000 hrs and full-network rate 15.82 / 1,000 hrs (927.3 overruns).
5. **Complementary log-log four-cell handover GLM (`V17_s3_cloglog`):** Keeps the exact seven-desk classification with GIPP-REG `C3 = 16.55` / 1,000 hrs and full-network rate 16.00 / 1,000 hrs (937.8 overruns).
6. **Joint robust cross-specification (`V24_joint_b`, power-law queue + Shapley night + additive logit):** Keeps the exact seven-desk classification with full-network rate 15.90 / 1,000 hrs (931.9 overruns) and Console Split mean 22.75 / 1,000 hrs.

Tempting wrong approaches:
1. **Standard flat-ping subtraction, equal `1 / k` night splitting, and shift-length OLS (`rigorous` route):** Produces a full-network rate of 21.81 / 1,000 hrs (1278.1 overruns) and misclassifies six of seven desks by pushing MEL-EAST (41.83), MEL-WEST (37.91), and GEEL-COR (21.66) into Console Split while dropping BEND-LIN (6.50), BALL-COR (13.79), and GIPP-REG (12.31) below 18.0; ruled out by the 2026 native-unit data checks (`F1 = 2.761 s` vs `0.983 s`, `F2 = 1.261` vs `0.075`, `F3 = 6.697 pp` vs `0.055 pp`, composite `46.87 times` worse).
2. **Direct face-value SCADA timestamps, home-desk night attribution, and static 2026 handover rates (`direct` route):** Produces a full-network rate of 38.86 / 1,000 hrs (2277.2 overruns) and misclassifies six of seven desks by placing MEL-EAST (87.29), MEL-WEST (80.75), and GEEL-COR (39.56) in Console Split while dropping BEND-LIN (4.74), BALL-COR (11.82), and GIPP-REG (11.66) below 18.0; ruled out by the onboard ATP and 2026 operational data checks (`F1 = 4.249 s`, `F2 = 1.918`, `F3 = 6.701 pp`, composite `50.32 times` worse).
