## Tags

Domain: Energy Systems & Utilities
Subdomain: Grid Reliability & Outage Analysis
Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)

## Final Recommendation

Activate 2028 ARERA TIQE standby restoration readiness in Bergamo and Verona, Hold in Brescia and Modena, and Defer in Novara, rejecting the direct ETL route that defers Bergamo and Brescia while holding Modena and Verona and rejecting the rigorous textbook route that holds Modena while deferring Bergamo, Brescia, Novara, and Verona. Projected 2028 overhead-feeder outage exposure (E1) is 26.62 min/cust/yr in Bergamo, 17.49 in Verona, 15.94 in Modena, 10.13 in Brescia, and 9.03 in Novara. Projected 2028 automation-degraded FLISR manual-restoration excess (E2) is 19.08 min/cust/yr in Verona, 14.00 in Bergamo, 13.35 in Brescia, 9.66 in Modena, and 8.45 in Novara. Projected 2028 underground-cable and switchgear outage exposure (E3) is 20.03 min/cust/yr in Brescia, 16.55 in Verona, 15.73 in Modena, 13.46 in Bergamo, and 11.64 in Novara.

## Supplementary Questions

### rete_padana_2028_readiness_tiers.csv
Five-row provincial dispatch table carrying each operating area's 2028 readiness tier, total projected SAIDI, component exposures E1, E2, and E3 with admissible bands, threshold margin, and 2028 served PODs.

### rete_padana_2028_reliability_workbook.xlsx
Six-tab controlling workbook opening on 00_Readiness_Schedule with live links to 01_Overhead_Linkage, 02_RTU_Cache_Telemetry, 03_Cable_Reconciliations, 04_Archive_Controls, and 05_Historical_Checks.

1. Projected 2028 overhead-feeder unplanned outage SAIDI (E1, min/cust/yr) by provincial operating area:
a. Bergamo: 26.62 min/cust/yr (band 25.81 to 27.42 min/cust/yr)
b. Brescia: 10.13 min/cust/yr (band 9.82 to 10.44 min/cust/yr)
c. Modena: 15.94 min/cust/yr (band 15.46 to 16.43 min/cust/yr)
d. Novara: 9.03 min/cust/yr (band 8.76 to 9.31 min/cust/yr)
e. Verona: 17.49 min/cust/yr (band 16.96 to 18.02 min/cust/yr)

2. Projected 2028 FLISR stale-RTU manual-restoration excess SAIDI (E2, min/cust/yr) by provincial operating area:
a. Bergamo: 14.00 min/cust/yr (band 13.33 to 14.43 min/cust/yr)
b. Brescia: 13.35 min/cust/yr (band 12.65 to 13.76 min/cust/yr)
c. Modena: 9.66 min/cust/yr (band 9.37 to 10.06 min/cust/yr)
d. Novara: 8.45 min/cust/yr (band 8.19 to 8.75 min/cust/yr)
e. Verona: 19.08 min/cust/yr (band 18.50 to 19.73 min/cust/yr)

3. Projected 2028 underground-cable and switchgear outage SAIDI (E3, min/cust/yr) by provincial operating area:
a. Bergamo: 13.46 min/cust/yr (band 13.05 to 14.15 min/cust/yr)
b. Brescia: 20.03 min/cust/yr (band 19.42 to 20.63 min/cust/yr)
c. Modena: 15.73 min/cust/yr (band 15.25 to 16.20 min/cust/yr)
d. Novara: 11.64 min/cust/yr (band 11.29 to 12.00 min/cust/yr)
e. Verona: 16.55 min/cust/yr (band 16.01 to 17.05 min/cust/yr)

## Step-by-Step

### Independent step 1: 2028 overhead-feeder outage SAIDI by operating area
1. Conform call_center_tickets_2023_2026.csv (25,836 valid rows after removing 365 exact duplicates and 207 cancelled/test rows), crew_dispatch_tickets_2023_2026.csv (25,911 valid rows), legacy_overhead_linkage_2023_2026.csv (18,270 linked pairs), and substation_fpi_phase_log_2023_2026.csv (6,723 valid FPI readings), normalizing Modena and Novara DD/MM/YYYY dates and area labels per Circular REP-TIQE-2028-04 Section 5.
2. Join legacy_overhead_linkage_2023_2026.csv to crew_dispatch_tickets_2023_2026.csv and left-join substation_fpi_phase_log_2023_2026.csv on ticket_id to compare substation tripped phase against crew repaired phase. Measure baseline relay phase-coding noise e0 = 0.0153 (1.53%) on isolated calm-day pairs (daily area ticket volume at most 4 and 4-key cell size equal to 2) and distinct-pair phase collision probability q_eff from empirical crew phase shares (Bergamo 0.6654, Brescia 0.6660, Modena 0.6663, Novara 0.6660, Verona 0.6652). FPI coverage sits heavily on low-clustering urban and industrial feeders (75.4% in Bergamo) versus storm-prone alpine and rural feeders (17.0% in Bergamo), diluting raw pooled FPI conflict rates (48.40% in Bergamo).
3. Fit a conflict-marker logistic MLE for pair false-merge probability f(area, feeder_class, log cell_size, log day_tot) under P(conflict) = e0 + (q_eff - e0) * f with light L2 regularization (0.05), add recovered falsely-dropped crew CMI sum(f_i * crew_cmi_i) to base CMI (all Feed A tickets plus unlinked Feed B work orders), divide by 4 archive years, scale by overhead_exposure_scale_2028, and divide by served_customers_2028 in operating_plan_2028.csv. Direct 4-key deduplication (f = 0) understates Bergamo at 18.53 min/cust/yr (independent-field Fellegi-Sunter yields 19.45, unstratified pooled FPI yields 25.25, and dropping all 4-key deduplication over-inflates Modena to 23.21); on held-out 2026 alpine/rural storm vs calm FPI phase conflicts (F1, observed jump 0.3964), the fitted conflict-marker model trained on 2023 to 2025 predicts 0.4308 against 0.0000 (direct), 0.0520 (independent Fellegi-Sunter), and 0.1884 (pooled FPI).
4. Result: Projected 2028 overhead-feeder outage SAIDI (E1) is Bergamo 26.62 min/cust/yr (band 25.81 to 27.42), Brescia 10.13 (9.82 to 10.44), Modena 15.94 (15.46 to 16.43), Novara 9.03 (8.76 to 9.31), and Verona 17.49 (16.96 to 18.02).

### Independent step 2: 2028 FLISR stale-RTU manual-restoration excess SAIDI by operating area
1. Conform feeder_automation_register.csv (120 automated feeders across five areas), rtu_heartbeat_log_2025_2026.csv (129,600 valid 1.5-hour polls after removing 1,302 duplicates and 643 diagnostic test polls, forming 1,080 contiguous 1.5-hour polls per feeder across 2025 and 2026), and flisr_fault_history_2025_2026.csv (4,325 faults with 169 legacy 6.0-hour lockouts).
2. Count sequential two-state transition counts (N00, N01, N10, N11) per feeder at historical polling interval Delta_hist = 1.5 hours, apply light empirical-Bayes shrinkage (weight 1.0 toward provincial transition rates), and invert the continuous-time two-state Markov (CTMC) generator eigenvalue rho_1 = 1 - p01 - p10 = exp(-(alpha + beta) * Delta_hist) to obtain feeder-specific stationary failure share pi_D and transition rate sum alpha + beta.
3. Rescale every feeder's persistence to the 2028 IEC-104 schedule (Delta_2028 = 1.0 hour, cache validity TTL 3.0 hours on URBAN_RING and SUBURBAN_TIE feeders and 4.0 hours on ALPINE_RADIAL feeders) under Circular Section 3 discrete polling-tick freshness P_stale = pi_D * P(1->1 | 1h)^(K - 1), multiply by expected_faults_2028 * customers_2028 * manual_excess_min, and divide by served_customers_2028. Carrying historical 6.0-hour lockout rates flat understates Verona at 10.40 min/cust/yr and Bergamo at 6.64 (independent Bernoulli pi_D^K collapses Verona to 0.98, area-pooled CTMC drops Verona to 13.76, and raw RTU failure rate inflates Novara to 41.12); on held-out 2026 high-vs-low exposure feeder lockout polarity (F2, observed 0.0623), the per-feeder CTMC trained on 2025 polls predicts 0.0580 versus -0.0728 (raw fail rate), -0.0023 (independent Bernoulli), and 0.0000 (area-pooled CTMC).
4. Result: Projected 2028 FLISR stale-RTU manual-restoration excess SAIDI (E2) is Bergamo 14.00 min/cust/yr (band 13.33 to 14.43), Brescia 13.35 (12.65 to 13.76), Modena 9.66 (9.37 to 10.06), Novara 8.45 (8.19 to 8.75), and Verona 19.08 (18.50 to 19.73).

### Independent step 3: 2028 underground-cable and switchgear outage SAIDI by operating area
1. Conform underground_oms_provisional_2023_2026.csv (21,000 valid outages spanning 84% LEGACY_NON_AMI and 16% PILOT_2G_AMI substations), desk_audit_reconciliations_2023_2026.csv (10,563 workstation reviews), and ami_blind_verification_2023_2026.csv (1,681 blind 2G smart-meter verifications) and join on outage_id.
2. Check incident-level log-discrepancy on the 2G AMI pilot overlap. Although mean log(desk/ami) sits near zero across all five areas (Bergamo -0.0115, Brescia -0.0088, Modena 0.0211, Novara 0.0089, Verona 0.0087) because modern tele-signaled pilot substations carry near-zero mean OMS bias, regressing y = log(desk/oms) on x = log(ami/oms) per area reveals strong provincial workstation anchoring slopes k_a = 1 - alpha_a: Bergamo 0.2023, Brescia 0.3459, Modena 0.2354, Novara 0.7160, and Verona 0.6809, alongside residual desk variance sig2_desk.
3. Stratify each area into LEGACY_NON_AMI and PILOT_2G_AMI substations. On PILOT_2G_AMI outages apply the empirical 2G AMI lognormal duration multiplier; on LEGACY_NON_AMI outages decompress both mean log-discrepancy mu_true = mu_desk / k_a and residual variance var_true = max((var_desk - sig2_desk) / k_a^2, 0) into exp(mu_true + 0.5 * var_true), sum total 4-year underground CMI, divide by 4, scale by cable_exposure_scale_2028, and divide by served_customers_2028. Raw desk-audit ratios understate Brescia at 10.76 min/cust/yr and overstate Modena at 19.62 (direct 2G AMI pilot ratio yields Brescia 9.10, pooled national k_pool = 0.4558 without variance decompression yields Brescia 14.75, and applying global k_min over-inflates Brescia to 43.81); on held-out 2026 weak-vs-strong anchoring slope contrast (F3, observed 0.4549), the per-area anchoring model trained on 2023 to 2025 predicts 0.5002 versus 0.0461 (unanchored desk) and 0.0211 (pooled slope).
4. Result: Projected 2028 underground-cable and switchgear outage SAIDI (E3) is Bergamo 13.46 min/cust/yr (band 13.05 to 14.15), Brescia 20.03 (19.42 to 20.63), Modena 15.73 (15.25 to 16.20), Novara 11.64 (11.29 to 12.00), and Verona 16.55 (16.01 to 17.05).

### Combine
1. Sum each provincial operating area's three disjoint exposure streams in full floating-point precision per Circular REP-TIQE-2028-04 Section 1 (SAIDI_2028 = E1 + E2 + E3, excluding the two non-outage asset logs substation_sf6_gas_inventory_2026.csv and fleet_aerial_bucket_inspections_2026.csv) and classify against 36.0 (Defer ceiling) and 48.0 (Activate floor) min/cust/yr: Bergamo 54.08 (Activate, margin 6.08), Brescia 43.51 (Hold, margin 4.49), Modena 41.33 (Hold, margin 5.33), Novara 29.12 (Defer, margin 6.88), and Verona 53.12 (Activate, margin 5.12).
2. Independence across steps: omitting Step 1 alone (exact 4-key dedup) drops Bergamo from 54.08 to 46.00 (Hold) while leaving all Step 2 and Step 3 figures unchanged; omitting Step 2 alone (historical 6.0-hour lockout rate flat) drops Verona from 53.12 to 44.44 (Hold) and Bergamo to 46.72 (Hold); omitting Step 3 alone (raw desk audits) drops Brescia from 43.51 to 34.24 (Defer). Omitting all three steps (reflex route) files Bergamo 33.89 (Defer), Brescia 25.12 (Defer), Modena 39.21 (Hold), Novara 26.42 (Defer), and Verona 39.24 (Hold).
3. Margins and robustness: the thinnest golden distance to any threshold is 4.49 min/cust/yr on Brescia (43.51 vs 48.0). Across all 3,375 Cartesian combinations (15 x 15 x 15 across Steps 1, 2, and 3), 0 flip the readiness call (minimum Cartesian margin 3.99 min/cust/yr), all six +/-20% single-stream perturbations hold the exact call, and composite held-out 2026 contrast error is 0.105 vs 1.702 (direct, 16.2x worse), 1.162 (rigorous textbook, 11.0x worse), and 0.982 (pooled shortcuts, 9.3x worse).

## Alternative Answers / Paths

Valid routes:
1. Alternative Step 1 conflict-marker link families (probit, complementary log-log, interaction or quadratic density GLMs, per-area MLE, CMI-weighted MLE, area-specific e0, or uniform q_eff = 2/3): probit yields Bergamo 26.60 and Verona 17.48 min/cust/yr; per-area MLE yields Bergamo 26.38 and Modena 15.95; all 15 Step 1 variants sit within 0.43 min/cust/yr inside bands and preserve the exact 5-area call.
2. Nonparametric stratified moment inversion on Step 1 across (area, feeder-class group, daily ticket volume tier) with empirical-Bayes shrinkage (0, 15, or 40): unshrunk stratified inversion yields Bergamo 26.37 and Verona 17.40 min/cust/yr (EB-15 yields Bergamo 26.33); every variant lands inside its Step 1 band and holds the identical call.
3. Alternative Step 2 per-feeder continuous-time Markov estimators (unshrunk MLE, EB weights 0.25 to 4.0, empirical stationary pi_D, composite lag-1/lag-2 autocorrelation, numerical L-BFGS-B generator MLE, or empirical DOWN-run alternating renewal): unshrunk CTMC MLE yields Verona 19.26 and Bergamo 14.13 min/cust/yr; numerical MLE yields Verona 19.26; DOWN-run alternating renewal yields Verona 19.25; all 15 Step 2 variants sit within 1.14 min/cust/yr and hold the call.
4. Exposure-quantile stratified CTMC on Step 2 (3-bin or 4-bin feeder exposure strata within each operating area): 3-bin exposure CTMC yields Verona 18.98 and Bergamo 13.43 min/cust/yr (4-bin yields Verona 19.73), landing inside bands and preserving the exact call.
5. Alternative Step 3 anchoring slope and variance-decompression estimators (no-intercept OLS, Huber robust, Deming TLS, unconstrained log-log, L1 quantile, EB-shrunk desk variance, de-noised Duan smearing, AMI variance transfer, cable-class stratification, customer WLS, or 2024 to 2026 three-year window): Deming TLS yields Brescia 19.99 and Bergamo 13.45 min/cust/yr; de-noised Duan smearing yields Brescia 20.04; 2024 to 2026 window yields Brescia 20.02; all 15 Step 3 variants sit within 1.06 min/cust/yr and all 3,375 Cartesian combinations preserve the call.

Tempting wrong approaches:
1. Direct ETL / Reflex route (4-key exact overhead deduplication + historical 6.0-hour FLISR lockout rate carried flat + raw desk-audit underground cable ratio) files Bergamo 33.89 (Defer), Brescia 25.12 (Defer), Modena 39.21 (Hold), Novara 26.42 (Defer), and Verona 39.24 (Hold), while the rigorous textbook route (independent-field Fellegi-Sunter + independent Bernoulli TTL formula pi_D^K + raw desk audits) files Bergamo 28.93 (Defer), Brescia 20.59 (Defer), Modena 37.06 (Hold), Novara 23.98 (Defer), and Verona 30.37 (Defer). Both are ruled out by Circular REP-TIQE-2028-04 Section 5 (out-of-time 2026 predictive accuracy across feeder classes, exposure tiers, and substation groups) and the closed 2026 data checks F1, F2, and F3 (composite normalized error 1.702 direct and 1.162 rigorous vs 0.105 golden).
2. Unstratified pooled one-step shortcuts (area-pooled FPI conflict rate ignoring 5x urban FPI skew yielding Bergamo E1 25.25, area-pooled CTMC ignoring feeder persistence-exposure covariance dropping Verona E2 to 13.76 and total Verona SAIDI to 47.80 Hold, and pooled national anchoring slope k_pool = 0.4558 without variance decompression yielding Brescia E3 14.75) miss every area band on their own steps and flip Verona to Hold; ruled out by Circular REP-TIQE-2028-04 Section 5 and the held-out 2026 data checks F1 (0.1884 vs 0.3964), F2 (0.0000 vs 0.0623), and F3 (0.0211 vs 0.4549), composite error 0.982 vs 0.105.
