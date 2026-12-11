# task6 Architecture 12 Platform Response 1 (2026-12-11)

Reviewed 146 resources
32m

1. Recommendation.
LAU-02 Lausanne, BRN-03 Bern and ZUR-05 Zurich cross into Mandatory Backbone Reinforcement; GEN-01 Geneve, BAS-04 Basel, LUG-06 Lugano and STG-07 St. Gallen remain Routine Maintenance.

This is the unrounded-cost call against the Charter's CHF 240.0k threshold per 100 route-km per year: LAU-02 266.603759 (+26.603759), BRN-03 262.837989 (+22.837989), ZUR-05 262.921902 (+22.921902) are at or above it; GEN-01 216.535763 (-23.464237), BAS-04 205.588106 (-34.411894), LUG-06 215.429830 (-24.570170) and STG-07 219.307817 (-20.692183) are strictly below it. All figures are CHF thousands per 100 route-km per year; designation uses >= 240.000000 Mandatory, otherwise Routine. This sentence and the seven designations are identical in the JSON, in workbook sheets 00 Recommendation cell A6 and 11 Reconciliation Checks check C17, and here.

2. Final answers.
Do any rings cross into Mandatory Backbone Reinforcement? Yes: LAU-02 Lausanne, BRN-03 Bern and ZUR-05 Zurich. GEN-01 Geneve, BAS-04 Basel, LUG-06 Lugano and STG-07 St. Gallen remain Routine Maintenance. Carried by JSON primary_recommendation and summary, and workbook 00 Recommendation (Recommendation banner and linked table), 02 Ring Forecast Detail columns Q/T/X, and 08 Solidity Review columns C/D/E.

Each ring's expected 2027 SLA outage, optical-link error, and per-node splice repair cost - JSON rings[] fields expected_2027_weekly_sla_outage_min_per_100_route_km, expected_2027_steady_state_weekly_optical_link_error_events_per_100_route_km, and expected_2027_annual_emergency_splice_repair_cost_chf_k_per_distribution_node; mirrored in workbook 02 Ring Forecast Detail columns H, J and L:

Ring	Weekly SLA outage min / 100 km	Steady-state weekly FEC events / 100 km	Annual splice repair CHF k / node
GEN-01 Geneve	111.797483	265.862379	7.474318
LAU-02 Lausanne	98.967982	561.169604	5.637047
BRN-03 Bern	101.154495	239.744995	13.475387
BAS-04 Basel	103.541437	240.854804	7.566392
ZUR-05 Zurich	172.368242	304.416615	7.173422
LUG-06 Lugano	98.324360	225.342734	9.292988
STG-07 St. Gallen	101.967288	315.051997	7.111556

Each ring's statutory component costs, composite annual reliability cost, and designation (CHF k / 100 route-km / year):
GEN-01: 72.668364 / 69.124219 / 74.743180 -> 216.535763 Routine Maintenance
LAU-02: 64.329188 / 145.904097 / 56.370473 -> 266.603759 Mandatory Backbone Reinforcement
BRN-03: 65.750422 / 62.333699 / 134.753868 -> 262.837989 Mandatory Backbone Reinforcement
BAS-04: 67.301934 / 62.622249 / 75.663923 -> 205.588106 Routine Maintenance
ZUR-05: 112.039357 / 79.148320 / 71.734225 -> 262.921902 Mandatory Backbone Reinforcement
LUG-06: 63.910834 / 58.589111 / 92.929885 -> 215.429830 Routine Maintenance
STG-07: 66.278737 / 81.913519 / 71.115561 -> 219.307817 Routine Maintenance

3. Step-by-step summary (methods used):
- Step 1 (SLA): Per-ring 2SLS IV using depot_optics_capacity_tbps and scheduled_rack_readiness_pct as excluded supply-side dispatch instruments after naive OLS gave positive capacity slopes on 5/7 rings and Wu-Hausman rejected exogeneity everywhere (p ~ 0); G-computation at constant APPROVED_2027 capacity x 21 shifts/wk. Cracked 7/7 rings inside band.
- Step 2 (Optical): Per-ring profiled EMA latent sustained-power state x_t = (1-a)x_{t-1} + a P_t, y_t = c + b x_t + g T_t + d S_t + e_t after static OLS and AR(1) LDV left residual autocorrelation and underpredicted year-mean shifts (~60/dBm vs ~25/dBm) and lost 2026 state-continued RMSE on all 7 rings. Cracked 7/7 rings inside band.
- Step 3 (Splice Repair): Per-ring odd/even split-half + leave-node-out district combined IV (after noting 10-14 vs 60-95 checks/node and reliability 0.21 BRN, 0.40 LUG, 0.63 STG, plus 2026 district-level RMSE beating naive on all 7 rings). Cracked 7/7 rings inside band.
- Triage outcome: NOT STUMPED (0/3 hard steps fired, 21/21 figures in band, exact call, ~100/100). REDESIGN to Architecture 13.
