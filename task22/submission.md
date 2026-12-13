## Tags

Domain: Energy Systems & Utilities -> Grid Reliability & Outage Analysis
Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)

## Final Recommendation

First mobilize mutual-aid emergency restoration crews in July 2028, activating standby for July, November, and December 2028 while holding internal Styrian crews alone across all nine remaining calendar months, rejecting both zero-breach baseline scheduling and premature October activation. Across the planned 2028 network, Steiermark Netzbetrieb faces 3,062.1 annual Alpine Overhead faults (446.0 in November) and 1,812.8 annual Urban Cable faults (322.5 in July). Under mandatory 100% 2028 RFI-Kit deployment, sustained faults require 13.51 crew-hours per Alpine Overhead fault (saving 3.28 hours) and 8.86 crew-hours per Valley Overhead fault (saving 2.77 hours), with Urban Cable unchanged at 8.45 crew-hours. Autumn generational retirements and onboarding drag reduce net available emergency capacity to 10,357.5 crew-hours in October, 8,067.7 in November, and 10,631.9 in December (10,338.0 crew-hours of Q4 turnover drag).

## Supplementary Questions

### stnb_2028_monthly_utilization_timeline.csv
Twelve chronological 2028 monthly rows (2028-01 through 2028-12) reporting each month's mobilization disposition, capacity load share, margin against 85.0%, required and available crew-hours, and projected class fault arrivals.

### stnb_2028_mobilization_schedule_model.xlsx
Formula-linked six-tab workbook opening on Mobilization Timeline with the 2028 call, 12-month schedule, fault conservation table, RFI-Kit wave analysis, lineworker capacity plan, operating plan inputs, and archive notes.

1. Projected 2028 sustained physical fault arrivals by feeder class (faults):
a. Annual Alpine Overhead: 3,062.1 faults (band 2,970.2 to 3,154.0).
b. Annual Urban Cable: 1,812.8 faults (band 1,758.4 to 1,867.3).
c. November 2028 Alpine Overhead: 446.0 faults (band 432.5 to 459.4).
d. July 2028 Urban Cable: 322.5 faults (band 293.4 to 339.1).

2. Mandatory 2028 100%-deployment RFI-Kit restoration durations and causal savings (crew-hours per sustained fault):
a. Alpine Overhead 2028 duration: 13.51 crew-hours/fault (band 13.10 to 13.92).
b. Valley Overhead 2028 duration: 8.86 crew-hours/fault (band 8.58 to 9.13).
c. Alpine Overhead causal RFI-Kit saving: 3.28 crew-hours/fault (band 2.99 to 3.46).
d. Valley Overhead causal RFI-Kit saving: 2.77 crew-hours/fault (band 2.40 to 2.96).

3. Projected 2028 Q4 net available emergency restoration crew-hours and Q4 turnover capacity drag (crew-hours):
a. October 2028 net available emergency capacity: 10,357.5 crew-hours (band 10,046.7 to 10,668.3).
b. November 2028 net available emergency capacity: 8,067.7 crew-hours (band 7,825.6 to 8,309.8).
c. December 2028 net available emergency capacity: 10,631.9 crew-hours (band 10,312.9 to 10,950.9).
d. Q4 2028 cumulative turnover capacity drag: 10,338.0 crew-hours (band 10,027.8 to 10,648.2).

## Step-by-Step

### Independent step 1: Projected 2028 monthly fault arrivals by feeder class
1. Loaded the 1,920 closed 2022-2026 substation-months from `stnb_grid_operations.sqlite` (`scada_monthly_trips` recording 33,767 sustained physical faults after excluding 22,069 momentary auto-reclose operations, paired with `substation_circuit_inventory`) and reconciled the 15,764 class-tagged tickets in `oms_adms_fault_tickets` across the July 2024 OMS-to-ADMS cutover (converting 7,225 legacy minute rows and 8,539 ADMS UTC second rows per `it_systems_changeover_bulletin_2025.txt`).
2. Tested ticket completeness against SCADA totals: raw ADMS tickets capture under half of physical faults, with severe class and seasonal imbalance. Scaling each substation-month's ADMS class mix pro-rata to its SCADA total reconciles totals on paper yet yields only 1,420.9 annual Alpine faults (219.7 in November) and 3,061.7 annual Urban faults (561.4 in July), while inducing an unphysical +1.768 faults/100km/month Urban fault-rate jump (unweighted mean across the top half of 16 substations minus the bottom half of 16 substations ranked by Alpine overhead circuit-km share) and inflating Nov-Dec SCADA prediction RMSE to 10.363 (versus the 5.053 Poisson noise floor).
3. Estimated monthly class fault rates per 100 circuit-km directly by cross-substation Poisson-variance weighted least squares of complete SCADA sustained fault totals onto substation circuit-km mixes across all 32 mixed-class substations, achieving Nov-Dec SCADA RMSE of 5.052, and projected onto the 2028 circuit-km totals in `stnb_2028_network_and_roster_plan.xlsx` (10,800 Alpine, 10,400 Valley, 9,600 Urban circuit-km).
4. Result: Annual Alpine Overhead 3,062.1 faults (band 2,970.2 to 3,154.0), Annual Urban Cable 1,812.8 faults (band 1,758.4 to 1,867.3), November Alpine Overhead 446.0 faults (band 432.5 to 459.4), July Urban Cable 322.5 faults (band 293.4 to 339.1); Annual Valley Overhead 2,225.6 faults.

### Independent step 2: Mandatory 2028 100%-deployment RFI-Kit restoration duration per fault
1. Conformed the 11,338 pre-rollout work orders in `work_order_dispatch_archive_2022_2023.csv` with the 16,662 settled 2024-2026 closures extracted from `work_order_dispatch_revisions_2024_2026.jsonl` (collapsing 4,179 preliminary revision rows to maximum `revision_seq` per `work_order_id` for 28,000 unique work orders) and joined each depot's framework tender procurement lot (`LOT_2024_1` through `LOT_2028_4`, `lot_delivery_date`) from `stnb_2028_network_and_roster_plan.xlsx`.
2. Checked RFI-Kit field adoption and selection: active-lot depots show partial two-sided compliance (59.4% use vs 16.6% in 2024-2026 inactive lots on Alpine Overhead; first-stage compliance jump 0.4290, F = 1,280.6). A covariate- (`wind_gust_kmh`, `snow_load_mm`, `log(customers_out)`) and depot/month-FE As-Treated OLS regression estimates 7.88 hours saved on Alpine (9.95 hr duration) and 5.66 on Valley (6.64 hr), but fails Wu-Hausman endogeneity (t = -21.14) and implies an Alpine reduced-form Lot ITT of 3.379 hours against the observed 1.405 hours because field crews deploy RFI-Kits disproportionately on less severe storm damage. Stopping at unscaled Lot DiD ITT subtracted from 2022-2023 pre-rollout baselines (16.81 hr Alpine, 11.55 hr Valley; 1.41 hours saved, 15.41 hr duration on Alpine) understates mandatory 100% 2028 deployment.
3. Estimated causal 100%-deployment overhead savings by two-way depot and year-month fixed-effects two-stage least squares instrumenting `rfi_kit_used` with staggered depot procurement-lot delivery eligibility, recovering 3.28 crew-hours saved on Alpine Overhead (Valley first-stage jump 0.4490, F = 1,416.6, Wu-Hausman t = -18.83, saving 2.77 hours) and adding each causal shift to its 0%-deployment baseline (16.78 Alpine, 11.62 Valley). Confirmed zero RFI-Kit deployment on `URBAN_CABLE` (8.45 crew-hours/fault per `STNB-OPS-2028-MA` Section 3).
4. Result: Mandatory 2028 restoration durations of 13.51 crew-hours/fault for Alpine Overhead (band 13.10 to 13.92), 8.86 crew-hours/fault for Valley Overhead (band 8.58 to 9.13), and 8.45 crew-hours/fault for Urban Cable; causal savings of 3.28 crew-hours/fault for Alpine Overhead (band 2.99 to 3.46) and 2.77 crew-hours/fault for Valley Overhead (band 2.40 to 2.96).

### Independent step 3: Projected 2028 monthly net available emergency restoration crew-hours
1. Collapsed 35,797 rows in `field_crew_timesheets_2022_2026.csv` to 34,560 settled payroll entries (maximum `entry_revision` per `timesheet_id`, dropping 1,237 superseded restatements) and aggregated monthly `emergency_restoration_available_hrs` across all 16 depots for 2022-01 through 2026-12. Joined monthly closing FTE, external hires (including December 2021 baseline intake of 4), and external departures from `depot_roster_transfers_2022_2026.tsv`, noting that internal depot-to-depot transfers balance exactly (212 in / 212 out = 0 net system-wide and statistically insignificant at the depot level).
2. Tested stock-only forecasting against historical turnover spikes: regressing available emergency crew-hours on headline FTE, calendar-month indicators, and a linear trend achieves R^2 = 0.6275 overall yet misses high-turnover historical months (hires >= 16, prior-month hires >= 16, or departures >= 12; 13 historical months) with RMSE 673.2 crew-hours and over-projects November 2028 capacity at 11,856.2 crew-hours despite the scheduled 40 external hires and 36 external departures (which raise closing headcount by +4 FTE from 342 to 346 FTE while creating 76 gross workforce movements).
3. Fitted monthly net available emergency crew-hours on closing system FTE (38.167 hrs/FTE), contemporaneous external hires (-62.171 hrs/hire), lag-1 external hires (-44.676 hrs/prior hire), external departures (-38.004 hrs/exit), and calendar-month indicators (R^2 = 0.9963, spiky-churn RMSE 38.9 crew-hours; corroborated by the N=960 depot-month panel FE specification), and projected onto the stock-flow-reconciled 2028 Monthly Roster Plan in `stnb_2028_network_and_roster_plan.xlsx` (using the filed December 2027 intake of 6 hires for January lag-1, with Q4 cumulative turnover capacity drag defined as `-(b_h*hires + b_l1h*lag1_hires + b_e*exits)` summed across Oct-Dec 2028 on the closing-FTE basis).
4. Result: Net available emergency restoration capacity of 10,357.5 crew-hours in October (band 10,046.7 to 10,668.3), 8,067.7 crew-hours in November (band 7,825.6 to 8,309.8), and 10,631.9 crew-hours in December (band 10,312.9 to 10,950.9), with Q4 2028 cumulative turnover capacity drag of 10,338.0 crew-hours (band 10,027.8 to 10,648.2).

### Combine
Combining projected monthly class fault arrivals (`Lambda_c(m)`), mandatory 2028 post-rollout restoration durations (`D_c`), and monthly net available emergency crew-hours (`Cap_avail(m)`) via the `STNB-OPS-2028-MA` ratio `U(m) = [sum_c Lambda_c(m) * D_c] / Cap_avail(m) * 100` yields twelve monthly capacity load shares: Jan 47.51%, Feb 42.35%, Mar 35.65%, Apr 33.54%, May 35.14%, Jun 47.57%, Jul 94.04%, Aug 58.22%, Sep 41.23%, Oct 77.12%, Nov 107.07%, and Dec 107.55%. Exactly three months reach or exceed the 85.0% statutory ceiling: July 2028 (+9.04 pp, first breach), November 2028 (+22.07 pp), and December 2028 (+22.55 pp). October 2028 remains 7.88 pp below the ceiling. Commercial PV feed-in tariff settlements (`pv_feedin_tariff_settlements_2026.xlsx`) and preventive transformer dissolved-gas oil assays (`transformer_dissolved_gas_lab_assays_2026.json`) are excluded per `STNB-OPS-2028-MA` Section 1.

## Alternative Answers / Paths

Valid routes:
1. Alternative SCADA conservation and latent-capture estimators (Joint ADMS+SCADA latent capture-probability Poisson MLE: Alpine 3,078.8, Urban 1,811.9, Jul Urban 339.0; Poisson MLE: Alpine 3,062.1, Urban 1,812.8; unweighted OLS: Alpine 3,058.5, Urban 1,808.8; Huber IRLS: Alpine 3,034.8; trimmed WLS: Alpine 3,020.7; 2023-2026 window: Alpine 3,075.8) all stay inside the fault-arrival bands and preserve the exact 2028 mobilization schedule (July, November, December).
2. Alternative staggered-lot IV estimators (covariate-augmented 2SLS with `wind_gust_kmh`, `snow_load_mm`, `log(customers_out)`: Alpine 13.54 hrs, Valley 8.91 hrs; post-2024 Wald ratio: Alpine 13.57, Valley 9.11; Callaway-Sant'Anna/Sun-Abraham cohort-vs-never-treated TWFE-IV: Alpine 13.62 / saving 3.13, Valley 8.71 / saving 2.95; log-duration 2SLS: Alpine 13.28, Valley 8.69; LIML: Alpine 13.51; 2023-2026 window: Alpine 13.36) all land within the duration and saving bands and preserve the exact 2028 call.
3. Alternative turnover-flow capacity estimators (N=960 depot-month levels panel FE: Nov 8,000.8 hrs, Q4 drag 10,453.6; N=960 depot-month per-FTE rate panel FE: Nov 8,047.6 hrs, Q4 drag 10,485.8; Huber IRLS: Nov 8,064.0 hrs; Tukey biweight: Nov 8,069.9; seasonal-Ridge: Nov 8,055.1; 3-harmonic season: Nov 8,165.0; 2023-2026 window: Nov 8,117.8) all stay inside the capacity bands and preserve the exact 2028 call (minimum July margin +6.68 pp, October buffer -5.65 pp).

Tempting wrong approaches:
1. Substation pro-rata ADMS gross-up (Alpine 1,420.9) combined with covariate+FE As-Treated OLS (Alpine 9.95 hrs) and stock FTE + month-FE + trend regression (Nov 11,856.2 hrs): predicts zero 2028 breaches (July 73.15%, November 50.15%, December 65.36%). Ruled out by three empirical archive checks: pro-rata creates an impossible +1.768 Urban fault-rate gap between the top and bottom halves of substations ranked by Alpine share and 10.363 Nov-Dec SCADA RMSE; As-Treated OLS fails Wu-Hausman endogeneity (t = -21.14) and overshoots observed Alpine Lot ITT (3.379 vs 1.405 hrs); stock-only capacity fails historical high-turnover months (RMSE 673.2 vs 38.9 crew-hours).
2. Applying unscaled staggered-lot DiD ITT (15.41 hrs Alpine, 10.31 hrs Valley) without scaling by first-stage compliance (0.4290 / 0.4490): pushes October 2028 to 87.20% (>= 85.0%), falsely mobilizing mutual aid in October alongside July, November, and December. Ruled out by `STNB-OPS-2028-MA` Section 3, which requires expected duration under mandatory 100% 2028 deployment rather than partial pilot adoption.
