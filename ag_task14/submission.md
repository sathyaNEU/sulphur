## Final Recommendation

Fund **P1_NILM_Bayes_Filter** and **P2_Urban_DOE_Unlock** for Aotearoa Distributed Flex Ltd's FY2028 flexibility remediation program, and defer P4_CI_Field_Calibration, P3_Res_OTA_Cadence, and P5_Rural_Static_Waiver. The selected pair requires NZD 1,360.0 thousand in combined upfront capital and delivers NZD 4,176.7 thousand in combined three-year net economic value, leading the next-best budget-feasible pair (P1_NILM_Bayes_Filter and P4_CI_Field_Calibration at NZD 3,921.3 thousand) by NZD 255.4 thousand.

Supporting deliverables are packaged in `aotearoa_fy2028_remediation_slate.csv`, `aotearoa_fy2028_der_allocation.xlsx`, and `aotearoa_fy2028_remediation_pipeline.py`.

## How is each model stumped?

*(To be populated after platform runs via /triage-runs ag_task14.)*

## Supplementary Questions

- **Staged operational record counts (via `aotearoa_der_conformation_etl.py`)**: `staged_nilm_events.csv` = 36,000 rows; `staged_adms_headroom.csv` = 26,280 rows; `staged_switching_bookings.csv` = 8,345 rows; `staged_substation_bay.csv` = 26,280 rows; `staged_calibration_checks.csv` = 14,400 rows.
- **Step 1 (Edge-AI NILM Dispatch Recovery, P1)**: Estimated GridPulse-v3 misclassification rate = 0.064 (acceptance band 0.049 to 0.079); P1 annual net recovery = 5,190.7 MWh/yr (band 5,009.0 to 5,372.4); P1 three-year net value = NZD 2,220.8 thousand (propagated band 2,120.0 to 2,321.7).
- **Step 2 (Substation Switching-Hold Occupancy & DOE Capacity, P2 & P5)**: Physically energized switching-hold occupancy fraction `alpha_phys` = 0.280 (band 0.260 to 0.300); P2 urban DOE annual recovery = 4,785.4 MWh/yr (band 4,617.9 to 4,952.9); P2 three-year net value = NZD 1,955.9 thousand (propagated band 1,862.9 to 2,048.9); P5 unmonitored rural static waiver = 276.8 MWh/yr (propagated band -136.8 to 691.6) and NZD -506.4 thousand (propagated band -735.9 to -276.2).
- **Step 3 (Accelerated Calibration Cadence Savings, P3 & P4)**: Residential inverter savings (P3) = 3,321.6 MWh/yr (band 3,188.7 to 3,454.5) and NZD 1,163.5 thousand (propagated band 1,089.7 to 1,237.2); C&I revenue gateway savings (P4) = 4,271.1 MWh/yr (band 4,100.3 to 4,441.9) and NZD 1,700.5 thousand (propagated band 1,605.6 to 1,795.3).

## Step-by-Step

### Stage 0: Operational Telemetry Staging (`aotearoa_der_conformation_etl.py`)

1. Run the shipped pure-stdlib staging pipeline `aotearoa_der_conformation_etl.py` unmodified against the raw historical telemetry exports (keeping `EdgeFrameSynchronizer.reconcile_edge_frames` enabled).
2. Bench-diagnostic packets (`run_mode=BENCH_DIAG`) are quarantined across all five operational streams (240 NILM, 150 ADMS, 90 switching bookings, 150 substation bay, 120 calibration checks).
3. Pacific/Auckland NZDT/NZST local-wall timestamps (`+13:00` / `+12:00`) are aligned into canonical UTC, MQTT poll-jitter offsets (`+15` to `+85` seconds) snap onto exact half-hour and hourly grid slots for monotonic sequence deduplication, 16-bit gateway sequence rollovers in `substation_bay_load_2025_2027.csv` unwrap cleanly across mid-2026 without dropping post-wrap hours, and mixed `kWh`/`kW`/`Wh_mo` packets scale to canonical `MWh`/`MW`/`kWh_mo`.
4. **Result:** Clean staged operational counts of 36,000 NILM events, 26,280 ADMS hours, 8,345 switching bookings, 26,280 substation bay hours, and 14,400 calibration checks.

### Independent step 1: Unlabelled Edge-AI NILM Classifier Deconvolution (`P1_NILM_Bayes_Filter`)

1. Aggregate the 36,000 staged events in `staged_nilm_events.csv` across the 16 binary vote patterns `(v_gridpulse, v_kiwiedge, v_solarsense, v_edgewatch)` with their cell counts and curtailable MWh sums.
2. Check pairwise classifier agreement rates: GridPulse-v3 agrees with peers far more tightly (mean peer agreement 0.657) than KiwiEdge-Lite (0.630), SolarSense-RF (0.582), or EdgeWatch-4G (0.565). An equal-accuracy model misses the 16-cell multinomial distribution sharply (total variation distance 0.1405 vs 0.0057 for heterogeneous latent-class EM).
3. Fit the two-class symmetric Dawid-Skene EM model (verified against both 9-parameter asymmetric EM and closed-form symmetric triplet spectral moments) to recover latent true curtailment prevalence `pi = 0.4705` and per-classifier error rates `e = [0.0636, 0.2173, 0.3537, 0.3885]`.
4. Under Schedule ADF-FLEX-2028 Section 2.1 (`+1.00 MWh` verified credit, `-1.75 MWh` false-dispatch clawback), dispatching a pattern increases expected net energy if and only if its posterior probability exceeds `1.75 / 2.75 = 0.6364`. Exactly seven patterns satisfy `P(Z=1 | v) > 0.6364` (every pattern with `v_gridpulse = 1` and at least one confirming vote among the other three models; minimum dispatched posterior is 0.758, maximum rejected posterior is 0.558).
5. Annualize expected net settled MWh across the dispatched patterns (`12,000 / 36,000` annualization factor) and apply the three-year valuation formula (`3 * 0.185 * MWh - Capex`).
6. **Result:** GridPulse-v3 error rate = 0.064; P1 annual net recovery = 5,190.7 MWh/yr; P1 three-year net value = NZD 2,220.8 thousand.

### Independent step 2: Substation Switching-Hold Physical Occupancy Deconvolution (`P2_Urban_DOE_Unlock` & `P5_Rural_Static_Waiver`)

1. Join `staged_adms_headroom.csv`, `staged_switching_bookings.csv`, and `staged_substation_bay.csv` on exact `(substation_id, slot_utc)` across all 26,280 staged substation-hours (8,345 active switching-hold hours).
2. Verify the physical bay-meter identity on non-hold hours (`booked_hold_mw = 0`): `mean |bay_load_mw - adms_allocated_mw| = 0.1217 MW`, proving that ADMS `adms_allocated_mw` equals true physical feeder load plus 100% of booked administrative switching holds.
3. Compute implied physical load attributable to booked switching holds on active hold hours as `y_hold = bay_load_mw - (adms_allocated_mw - booked_hold_mw)` and fit through-origin OLS `y_hold = alpha_phys * booked_hold_mw` (cross-checked against ratio-of-totals, free-intercept all-hours OLS, substation fixed effects, and Huber IRLS).
4. The estimated physically energized occupancy fraction is `alpha_phys = 0.2797` (`SE = 0.0013`, `df = 8,344`), showing that 72.0% of booked N-1 switching holds sit physically un-energized as administrative standby while 28.0% carry live backfeed transfer load.
5. Evaluate Schedule ADF-FLEX-2028 Section 2.2: urban SCADA-monitored DOE (`P2_Urban_DOE_Unlock`) unlocks `1,040 + (1 - 0.2797) * 5,200 = 4,785.4 MWh/yr` (three-year net value NZD 1,955.9 thousand), while unmonitored rural static waivers (`P5_Rural_Static_Waiver`) suffer `3.80x` thermal-overload clawbacks on the energized share, leaving `620 + (1 - 3.80 * 0.2797) * 5,450 = 276.8 MWh/yr` (three-year net value NZD -506.4 thousand).
6. **Result:** `alpha_phys` = 0.280; P2 urban DOE recovery = 4,785.4 MWh/yr; P2 three-year net value = NZD 1,955.9 thousand (P5 = 276.8 MWh/yr, NZD -506.4 thousand).

### Independent step 3: Within-Cycle Nonlinear Inverter & C&I Calibration Drift Savings (`P3_Res_OTA_Cadence` & `P4_CI_Field_Calibration`)

1. Split the 14,400 staged calibration records in `staged_calibration_checks.csv` by fleet segment (9,600 `RESIDENTIAL` checks and 4,800 `CI_GATEWAY` checks spanning elapsed cycle ages from 0.1 to 14.5 months since last calibration reset).
2. Test within-cycle drift curvature separately by segment using quadratic `q^2` terms: Residential inverters exhibit strongly concave early-onset drift (`b2 = -0.49286`, `t = -116.7`), whereas C&I revenue gateways exhibit strongly convex late-cycle drift (`b2 = 6.39621`, `t = +91.8`), decisively rejecting linear-in-age proportionality in both segments.
3. Fit zero-reset nonlinear power-law drift curves `drift(q) = c * q^p` by nonlinear least squares separately per segment (cross-checked against log-log Duan smearing, fractional-power `[sqrt(q), q, q^2]` regression, 5-knot piecewise-linear splines, and 1-month and 2-month nonparametric Riemann age bins): Residential `c = 24.3332`, `p = 0.404` (6-month cadence cuts cycle-average drift by only 24.4%, well below 50%); C&I `c = 15.4557`, `p = 1.738` (6-month cadence cuts cycle-average drift by 70.0%, well above 50%).
4. Integrate cycle-average monthly drift `(1 / T) * integral_0^T c * q^p dq = c * T^p / (p + 1)` from `T = 12` to `T = 6` months across the 24,000 residential inverters and 1,200 C&I gateways and convert to three-year net economic value.
5. **Result:** Residential savings (P3) = 3,321.6 MWh/yr (three-year net value NZD 1,163.5 thousand); C&I savings (P4) = 4,271.1 MWh/yr (three-year net value NZD 1,700.5 thousand).

### Combine

1. Rank all five programs on three-year net economic value (`NZD 0.555 thousand * MWh/yr - Capex`):
   - #1 **P1_NILM_Bayes_Filter**: Capex NZD 660.0 thousand, recovery 5,190.7 MWh/yr, net value **NZD 2,220.8 thousand** (FUND)
   - #2 **P2_Urban_DOE_Unlock**: Capex NZD 700.0 thousand, recovery 4,785.4 MWh/yr, net value **NZD 1,955.9 thousand** (FUND)
   - #3 P4_CI_Field_Calibration: Capex NZD 670.0 thousand, recovery 4,271.1 MWh/yr, net value NZD 1,700.5 thousand (DEFER)
   - #4 P3_Res_OTA_Cadence: Capex NZD 680.0 thousand, recovery 3,321.6 MWh/yr, net value NZD 1,163.5 thousand (DEFER)
   - #5 P5_Rural_Static_Waiver: Capex NZD 660.0 thousand, recovery 276.8 MWh/yr, net value NZD -506.4 thousand (DEFER)
2. Every two-program slate satisfies the NZD 1,400 thousand capital ceiling while every three-program slate exceeds NZD 1,990 thousand. The budget-feasible optimum is **P1_NILM_Bayes_Filter + P2_Urban_DOE_Unlock** at NZD 1,360.0 thousand Capex and NZD 4,176.7 thousand combined three-year net value.

## Alternative Answers / Paths

### Defensible analytical variants (all select P1_NILM_Bayes_Filter + P2_Urban_DOE_Unlock)

- **Step 1**: Full 9-parameter asymmetric sensitivity/specificity Dawid-Skene EM (5,133.4 MWh/yr), closed-form symmetric triplet spectral method of moments (5,120.4 MWh/yr), mean-event MWh plug-in (5,193.3 MWh/yr), Laplace-smoothed EM (5,189.7 MWh/yr), and 1%-Winsorized `[1%, 99%]` event volume (5,183.7 MWh/yr) all identify the exact same seven optimal dispatch patterns and remain within +/-1.5% of 5,190.7 MWh/yr.
- **Step 2**: Ratio of total energized-to-booked hold MW (4,785.0 MWh/yr), free-intercept OLS across all 26,280 hours (4,785.7 MWh/yr), hold-hours-only free-intercept OLS (4,789.5 MWh/yr), substation fixed-effects OLS (4,785.7 MWh/yr), Huber-robust IRLS (4,814.8 MWh/yr), and multivariate bay-load regression (4,785.7 MWh/yr) all yield `alpha_phys` within `0.274` to `0.280` and P2 within +/-0.6%.
- **Step 3**: Log-log power-law OLS with Duan smearing (3,321.3 / 4,277.0 MWh/yr), fractional-power `[sqrt(q), q, q^2]` regression (3,291.0 / 4,271.1), 5-knot `[1, 3, 6, 9, 12]` month piecewise-linear spline (3,370.4 / 4,281.8), Huber-weighted NLS (3,300.8 / 4,233.7), 1-month nonparametric Riemann age bins (3,298.3 / 4,258.3), and 2-month Riemann age bins (3,292.8 / 4,253.2) all confirm Residential savings well below C&I and keep `P1_NILM_Bayes_Filter, P2_Urban_DOE_Unlock` as the unambiguous funding slate.

### Tempting wrong approaches

- **Hurried operational default (3-of-4 NILM consensus, ADMS-only hold treatment, and proportional linear calibration drift)**: Under equal-accuracy consensus beliefs, 3-of-4 voting projects P1 at 3,727.9 MWh/yr (NZD 1,409.0 thousand; or 4,085.0 MWh/yr / NZD 1,607.2 thousand realized under heterogeneous posteriors), treats booked switching holds as 100% physically occupied (`alpha = 1.0`, crushing P2 to NZD -122.8 thousand), and applies a flat 50% linear drift reduction across both segments (inflating P3 to 5,330.6 MWh/yr / NZD 2,278.5 thousand and understating P4 at 3,832.0 MWh/yr / NZD 1,456.8 thousand), funding P3 + P4 with zero overlap against the optimal slate. Ruled out by the 16-cell NILM contingency TVD (0.1405 vs 0.0057), the parent substation bay hold-hour regression (`alpha_phys = 0.2797`, `SE = 0.0013`, `t = 563.1` vs one), and opposite-signed within-cycle quadratic curvature (`t = -116.7` Residential vs `t = +91.8` C&I).
- **Rigorous standard engineering route (pairwise-agreement NILM weighting, N-1 switching-hold safety exclusion, and segment-stratified linear drift OLS)**: Weights noisy NILM gateways linearly by peer agreement instead of Fisher log-odds (equal-accuracy valuation NZD 1,409.0 thousand on P1; while an aggressive union rule `>= 1/4` drops P1 to -2,568.1 MWh/yr), excludes active N-1 switching holds as occupied (`alpha = 0.94`, leaving P2 at NZD 50.4 thousand; whereas assuming `alpha = 0.0` paper holds ignores live thermal breaches and inflates P5 to NZD 2,708.9 thousand), and fits separate linear slopes per segment (still yielding P3 = NZD 2,278.5 thousand and P4 = NZD 1,456.8 thousand), again funding P3 + P4. Ruled out by the same three within-data diagnostics (16-cell multinomial TVD, substation bay metering rejecting both `alpha = 0.0` at `t = 218.6` and `alpha = 1.0` at `t = 563.1`, and opposite-signed segment `q^2` curvature tests).
