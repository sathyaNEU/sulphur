## Tags

Domain: Physical and Environmental Sciences
Subdomain: Process Control and Measurement Systems
Analysis type: Data Quality, Monitoring and Alerting

## Final Recommendation

Issue conditional FY2027 automated telemetry accreditation certifying the passing regional gates (Vest-Kyst nitrogen dioxide exceedances, Midt-Dal nitrogen dioxide valid capture, Sogn-Indre ozone depot readiness, Vest-Kyst particulate matter, and Nord-Trondelag particulate matter) and mandating corrective remediation on the failing gates (Nord-Trondelag nitrogen dioxide exceedances, Bergen-Vest and Trondheim-Midt ozone depots, and Fjord-Indre and Midt-Dal particulate matter), rejecting unconditional network-wide accreditation.
Under reconciled physical cylinder custody and dual-firmware accounting, Vest-Kyst clears at 7.83 hours/yr and Midt-Dal valid calendar capture clears at 96.27%, while Nord-Trondelag fails at 22.17 hours/yr.
Under the proposed 2027 ozone watchdog replay with finite two-van depot queueing, Bergen-Vest fails at NOK 11.46 M/yr and Trondheim-Midt fails at NOK 11.97 M/yr, while Sogn-Indre clears at NOK 0.36 M/yr.
Deconvolving the multi-day gravimetric particulate cassettes into daily 24-hour exceedances shows Fjord-Indre failing at 19.63 days/yr and Midt-Dal failing at 16.45 days/yr, while Vest-Kyst clears at 8.63 days/yr and Nord-Trondelag clears at 6.20 days/yr.

## Supplementary Questions

### vmamc_auto_qa_determination_2027.docx
Formal FY2027 Inspectorate accreditation determination report filing the ten-gate regional verdict, three pillar engineering audits with supporting charts, and prioritized 2027 remediation actions.

### vmamc_conformed_network_qa_2026.csv
Conformed database ingestion register holding 82 rows covering all ten regional statutory gates and station-level audited metrics across the 24 continuously active 2026 monitoring sites.

### vmamc_qa_conformance_audit_2026.xlsx
Formula-linked five-tab engineering audit workbook tying the regional accreditation summary directly to station-level nitrogen dioxide reconciliation, ozone depot queue replay, gravimetric particulate deconvolution, and the master station register.

1. Audited 2026 regional nitrogen dioxide statutory conformance (hourly > 200.0 ug/m^3 limit <= 18.0 hours/yr; valid calendar capture >= 90.0%):
a. Vest-Kyst annual valid NO2 exceedance hours: 7.83 hours/yr (band 6.37 to 8.13 hours/yr; PASS).
b. Midt-Dal annual valid NO2 calendar data capture: 96.27% (band 93.38% to 99.17%; PASS).
c. Nord-Trondelag annual valid NO2 exceedance hours: 22.17 hours/yr (band 21.50 to 22.84 hours/yr; FAIL).

2. Projected 2027 automated ozone watchdog regional service depot operating costs (proposed threshold 1.98; ceiling <= NOK 1.50 M/yr):
a. Bergen-Vest regional depot annual QA cost: NOK 11.46 M/yr (band NOK 11.11 to 11.81 M/yr; FAIL).
b. Trondheim-Midt regional depot annual QA cost: NOK 11.97 M/yr (band NOK 11.60 to 12.33 M/yr; FAIL).
c. Sogn-Indre regional depot annual QA cost: NOK 0.36 M/yr (band NOK 0.35 to 0.38 M/yr; PASS).

3. Certified annual daily 24-hour particulate matter exceedance days (> 25.0 ug/m^3 limit <= 12.0 days/yr):
a. Fjord-Indre annual daily PM2.5 exceedance rate: 19.63 days/yr (band 16.59 to 21.24 days/yr; FAIL).
b. Midt-Dal annual daily PM2.5 exceedance rate: 16.45 days/yr (band 13.15 to 19.71 days/yr; FAIL).
c. Vest-Kyst annual daily PM2.5 exceedance rate: 8.63 days/yr (band 7.69 to 11.06 days/yr; PASS).
d. Nord-Trondelag annual daily PM2.5 exceedance rate: 6.20 days/yr (band 5.90 to 7.72 days/yr; PASS).

## Step-by-Step

### Independent step 1: Reconciled 2026 nitrogen dioxide statutory exceedances and valid calendar capture
1. Filtered `station_master_registry_2026.json` per `inspectorate_2027_filing_notice.eml` to the 24 continuously active 2026 stations, excluding retired legacy sites STN-BRY and STN-KVA, and excluded ancillary precipitation and shelter HVAC logs falling outside the three regulated pollutant programs in `VMAMC_QA_Accreditation_Manual_Rev4.docx`.
2. Estimated exponential wall-adsorption decay rates by master gas batch from the 26 bench FTIR stability re-assays in `gas_cylinder_metrology_ledger_2024_2026.tsv` (nominal 400.0 ug/m^3): unpassivated batches GB-2025-07 (k = 0.3376/yr) and GB-2025-11 (k = 0.4192/yr) decay sharply with bottle age, whereas the four passivated lots remain flat; reconstructed true physical bottle custody epochs from `field_service_work_orders_2024_2026.ndjson`, superseding 1,258 stale 2026 logger cylinder strings in `automated_zero_span_checks_2024_2026.csv`.
3. Classified all 24 active analyzers empirically by comparing quarterly portable-reference `as_found_span_pct` audits in `field_service_work_orders_2024_2026.ndjson` against concurrent 72-hour automated span errors: the 16 active stations exposed to decaying cylinder batches separate into 6 AUTO_SPAN units and 10 CHECK_ONLY units, while the 8 passivated-only stations split 5 AUTO_SPAN and 3 CHECK_ONLY with near-zero drift; across all 143 non-fault-audit 2026 portable-reference visits (95 valid quarterly audits plus 48 swap verifications), portable-reference closure RMS falls to 2.79% versus 22.81% raw and 27.61% under uniform deflation.
4. Restored unbiased ambient NO2 on AUTO_SPAN sites in `continuous_telemetry_hourly_2024_2026.csv` by multiplying each 72-hour bracket by true cylinder concentration over 400.0 ug/m^3 while keeping genuine hardware fault invalidations, and re-evaluated CHECK_ONLY 72-hour span tolerances (+/- 10.0%) against actual decayed cylinder concentration without altering unbiased ambient readings, computing valid capture against 8,760 calendar hours per `VMAMC_QA_Accreditation_Manual_Rev4.docx`. The hurried raw span pass files Vest-Kyst 84.50 hours/yr (false FAIL), Midt-Dal 25.38% (false FAIL), and Nord-Trondelag 14.17 hours/yr (false PASS), ruled out by the portable-reference audit divergence.
5. Result: Vest-Kyst NO2 exceedances 7.83 hours/yr (band 6.37 to 8.13 hours/yr), Midt-Dal valid NO2 capture 96.27% (band 93.38% to 99.17%), and Nord-Trondelag NO2 exceedances 22.17 hours/yr (band 21.50 to 22.84 hours/yr).

### Independent step 2: Replayed 2027 ozone watchdog regional depot operating costs
1. Extracted the 2024-2026 daily MDA8 ozone historian (`daily_o3_watchdog_historian_2024_2026.csv`) for all 24 active stations starting at each station's commissioning date in `station_master_registry_2026.json` and regressed 2024-2025 unflagged daily baseline transitions to recover the SCADA smoothing weights lam_m = 0.0551 and lam_v = 0.0449 with a 3.50 ug/m^3 standard-deviation floor.
2. Verified the baseline update rule on all 151 historically flagged days across 2024-2026 under the legacy 3.10 threshold: next-day baseline mean shift is identically zero (RMS 0.00000 ug/m^3 versus 1.400 ug/m^3 under non-frozen EWMA), confirming the controller freezes the rolling baseline on flagged days.
3. Replayed the proposed 2027 threshold (1.98) forward from each station's commissioning date through 2026-12-31 with flagged-day baseline freeze and the two-day ticket deduplication cooldown per `VMAMC_QA_Accreditation_Manual_Rev4.docx`, generating 2026 regional ticket queues released at 08:00 UTC (508 tickets in Bergen-Vest, 567 in Trondheim-Midt, and 135 in Sogn-Indre).
4. Merged the automated verification tickets with all 2026 real UV-lamp hardware faults in `field_service_work_orders_2024_2026.ndjson` and simulated each depot's two calibration vans in strict FIFO arrival order (breaking exact timestamp ties alphabetically by station code ascending; service time round-trip transit plus 6.5 hours, NOK 2,400 per dispatch, NOK 1,450/hour past the 24.0-hour restoration SLA per `VMAMC_QA_Accreditation_Manual_Rev4.docx`). Static baseline evaluation reports Bergen-Vest NOK 0.23 M/yr, Trondheim-Midt NOK 0.21 M/yr, and Sogn-Indre NOK 0.22 M/yr, while recursive replay without two-van queueing still understates Bergen-Vest at NOK 1.28 M/yr and Trondheim-Midt at NOK 1.42 M/yr; both are ruled out by the empirical historian freeze check and two-van depot staffing rules.
5. Result: Bergen-Vest depot cost NOK 11.46 M/yr (band NOK 11.11 to 11.81 M/yr), Trondheim-Midt depot cost NOK 11.97 M/yr (band NOK 11.60 to 12.33 M/yr), and Sogn-Indre depot cost NOK 0.36 M/yr (band NOK 0.35 to 0.38 M/yr).

### Independent step 3: Deconvolved daily 24-hour particulate matter exceedance days
1. Filtered `colocated_reference_samplers_2024_2026.tsv` to the 7067 valid primary multi-day quartz cassettes across the 24 active stations (excluding 124 lab-voided QC cassettes and retired legacy sites) covering irregular 2-to-7-day exposure windows.
2. Estimated daily PM2.5 mean, daily variance, and lag-1 daily autocorrelation per district via exact irregular-block AR(1) Kalman state-space likelihood over contiguous station cassette sequences: inland valleys show moderate persistence (Fjord-Indre phi = 0.100, Midt-Dal phi = 0.307) whereas coastal maritime districts show high persistence (Vest-Kyst phi = 0.705, Nord-Trondelag phi = 0.768).
3. Inverted daily third cumulants via weighted least squares over the exact AR(1) multi-day block third-cumulant scaling ratio across cassette lengths 2, 3, 4, 5, and 7 days, revealing strong positive daily skewness in wood-smoke valleys (Fjord-Indre 3.64, Midt-Dal 2.56) and low skewness on the coast (Vest-Kyst 1.26, Nord-Trondelag 0.78); across all 20 district-by-length cells, multi-length block-skewness closure RMS is 0.283 and relative block-variance closure RMS is 0.105.
4. Integrated daily exceedance probabilities above 25.0 ug/m^3 under the moment-matched Pearson Type III distribution (verified deterministic; stochastic simulation sensitivity route uses seed 77) and scaled by 365 days per EU Directive 2024/2881 in `VMAMC_QA_Accreditation_Manual_Rev4.docx`. Hurried raw cassette thresholding files Fjord-Indre 3.77 days/yr and Midt-Dal 4.05 days/yr, symmetric AR(1)-Gaussian rescaling still understates them at 11.44 and 6.05 days/yr (block-skewness closure RMS 1.238 vs 0.283), and i.i.d. Gamma deconvolution ignoring persistence falsely fails Vest-Kyst at 27.20 and Nord-Trondelag at 28.55 days/yr (relative block-variance closure RMS 0.242 vs 0.105); all three shortcuts are ruled out by observed block variance and skewness scaling across exposure lengths.
5. Result: daily 24-hour PM2.5 exceedance rates of Fjord-Indre 19.63 days/yr (band 16.59 to 21.24 days/yr), Midt-Dal 16.45 days/yr (band 13.15 to 19.71 days/yr), Vest-Kyst 8.63 days/yr (band 7.69 to 11.06 days/yr), and Nord-Trondelag 6.20 days/yr (band 5.90 to 7.72 days/yr).

### Combine
Per `VMAMC_QA_Accreditation_Manual_Rev4.docx` and `inspectorate_2027_filing_notice.eml`, the ten regional statutory conformance gates are certified independently in their native units and are never summed across pillars. Comparing each audited regional metric against its statutory ceiling (NO2 <= 18.0 hours/yr and >= 90.0% valid calendar capture; O3 depot cost <= NOK 1.50 M/yr; PM2.5 <= 12.0 days/yr) yields exactly 5 passing regional gates (Vest-Kyst NO2, Midt-Dal NO2 capture, Sogn-Indre O3 depot, Vest-Kyst PM2.5, Nord-Trondelag PM2.5) and 5 failing gates requiring FY2027 remediation (Nord-Trondelag NO2, Bergen-Vest and Trondheim-Midt O3 depots, Fjord-Indre and Midt-Dal PM2.5). Every audited metric sits clear of its statutory line by wide operational margins (at least 4.17 hours/yr and 6.27 pct pts on NO2, NOK 1.14 M/yr to NOK 10.47 M/yr on O3 depots, and 3.37 to 7.63 days/yr on PM2.5), so the ten-gate accreditation determination holds unchanged across alternative functional forms, estimation variants, and empirical parameter uncertainty, whereas omitting reconciliation on any pillar flips two to three regional determinations.

## Alternative Answers / Paths

Valid routes:
1. Linear-in-age NO2 cylinder batch decay fit in place of exponential log-linear decay gives Vest-Kyst 6.67 hours/yr, Midt-Dal capture 96.14%, and Nord-Trondelag 22.17 hours/yr, keeping every Pillar 1 gate identical.
2. Robust median batch decay rate gives Vest-Kyst 7.83 hours/yr, Midt-Dal capture 96.27%, and Nord-Trondelag 22.33 hours/yr; mid-bracket cylinder-age evaluation gives 7.83 hours/yr, 96.27%, and 22.17 hours/yr, preserving the exact accreditation call.
3. Median-ratio O3 historian smoothing recovery with a 30-day warmup gives Bergen-Vest NOK 11.46 M/yr, Trondheim-Midt NOK 11.97 M/yr, and Sogn-Indre NOK 0.36 M/yr, unchanged on all three depot gates.
4. 2025-only OLS or trimmed Huber O3 historian smoothing recovery gives Bergen-Vest NOK 11.46 M/yr, Trondheim-Midt NOK 11.92 to 11.97 M/yr, and Sogn-Indre NOK 0.37 M/yr, keeping every depot call.
5. Shifted LogNormal or Shifted Inverse-Gaussian daily PM2.5 tail integration on the Kalman cumulants gives Fjord-Indre 17.37 to 18.38 days/yr, Midt-Dal 14.25 to 15.42 days/yr, Vest-Kyst 8.26 to 8.51 days/yr, and Nord-Trondelag 6.21 to 6.23 days/yr, keeping all four district gates identical.
6. Weighted-least-squares block-moment estimation paired with Gamma-AR(1) stochastic simulation (seed 77) gives Fjord-Indre 19.57 days/yr, Midt-Dal 16.48 days/yr, Vest-Kyst 8.88 days/yr, and Nord-Trondelag 6.23 days/yr, preserving the exact ten-gate call.

Tempting wrong approaches:
1. Unreconciled QA pass using raw 72-hour NO2 span flags, static historical O3 baselines, and raw composite PM2.5 cassette thresholding files Vest-Kyst NO2 84.50 hours/yr (false FAIL), Midt-Dal capture 25.38% (false FAIL), Nord-Trondelag NO2 14.17 hours/yr (false PASS), Bergen-Vest O3 NOK 0.23 M/yr (false PASS), Trondheim-Midt O3 NOK 0.21 M/yr (false PASS), Fjord-Indre PM2.5 3.77 days/yr (false PASS), and Midt-Dal PM2.5 4.05 days/yr (false PASS), flipping seven of ten gates; ruled out by the portable-reference audit closure data check (22.81% vs 2.79% RMS), exact zero-delta flagged-day historian freeze (0.00000 vs 1.400 ug/m^3), and the EU 2024/2881 24-hour daily definition pinned in `VMAMC_QA_Accreditation_Manual_Rev4.docx`.
2. Partial single-layer fixes (uniformly deflating all NO2 stations including CHECK_ONLY sites with reconciled brackets to drop Nord-Trondelag to 14.33 hours/yr false PASS; replaying O3 baseline freeze without two-van FIFO queueing to report Bergen-Vest NOK 1.28 M/yr and Trondheim-Midt NOK 1.42 M/yr false PASS; or applying AR(1)-Gaussian PM2.5 rescaling at Fjord-Indre 11.44 and Midt-Dal 6.05 days/yr or i.i.d. Gamma deconvolution at Vest-Kyst 27.20 and Nord-Trondelag 28.55 days/yr) each flip two or more regional verdicts; ruled out by the portable-reference firmware closure check (27.61% vs 2.79% RMS), the explicit two-van FIFO depot dispatch pin in `VMAMC_QA_Accreditation_Manual_Rev4.docx`, and multi-length cassette block-skewness closure (0.283 vs 1.238 RMS under AR(1)-Gaussian) plus relative block-variance closure (0.105 vs 0.242 RMS under i.i.d. Gamma).
