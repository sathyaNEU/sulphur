## Tags

Domain: Banking, Credit & Financial Risk (`banking-credit-financial-risk`)
Subdomain / Task type: Fraud & AML Detection (`fraud-aml-detection`)
Analysis type: Anomaly Detection & Diagnostics (`anomaly-detection`)

## Final Recommendation

Schedule ODE-FYN, AAR-OST, and ESB-VST for Group Internal Audit's three mandatory 2027 onsite AML and payment-fraud examinations for the 1 January 2027 cutover under KPR-AML-2027, and leave ROS-SJL, KOL-SYD, CPH-MTR, and AAL-NRD on routine monitoring. Projected 2027 cross-border structuring leakage places ESB-VST highest at 34.74 bps (with AAR-OST at 15.20 bps and ODE-FYN at 14.17 bps). Projected 2027 post-sunset APP/BEC push-payment fraud loss places AAR-OST highest at 30.34 bps (with CPH-MTR at 15.74 bps and ODE-FYN at 11.68 bps). Projected 2027 perpetual-KYC active mule-wallet illicit flow places ODE-FYN highest at 31.49 bps (with ESB-VST at 12.62 bps and KOL-SYD at 11.36 bps).

## Supplementary Questions

### kattegat_aml_triage_2027.csv
Seven-row hub triage table carrying each hub's 2027 cleared volume, three independent channel rates (bps), total projected exposure (bps), rank, and examination designation.

1. Projected 2027 cross-border structuring leakage rate (bps of 2027 cleared DKK volume) by hub:
a. ESB-VST: 34.74 bps (admissible band 33.70 to 35.79 bps)
b. ROS-SJL: 22.96 bps (admissible band 22.27 to 24.87 bps)
c. KOL-SYD: 15.22 bps (admissible band 14.76 to 15.68 bps)
d. AAR-OST: 15.20 bps (admissible band 14.20 to 15.65 bps)
e. ODE-FYN: 14.17 bps (admissible band 13.05 to 14.60 bps)
f. CPH-MTR: 12.61 bps (admissible band 12.23 to 13.38 bps)
g. AAL-NRD: 12.34 bps (admissible band 11.44 to 12.71 bps)

2. Projected 2027 post-sunset APP/BEC push-payment fraud loss rate (bps of 2027 cleared DKK volume) after the bilateral clawback pilot ends on 31 December 2026:
a. AAR-OST: 30.34 bps (admissible band 28.70 to 31.28 bps)
b. CPH-MTR: 15.74 bps (admissible band 14.94 to 17.63 bps)
c. KOL-SYD: 14.53 bps (admissible band 13.81 to 15.59 bps)
d. ROS-SJL: 13.79 bps (admissible band 11.98 to 14.78 bps)
e. ODE-FYN: 11.68 bps (admissible band 11.15 to 12.19 bps)
f. AAL-NRD: 8.61 bps (admissible band 8.03 to 9.70 bps)
g. ESB-VST: 7.80 bps (admissible band 7.34 to 8.15 bps)

3. Projected 2027 perpetual-KYC active mule-wallet illicit flow rate (bps of 2027 cleared DKK volume) by hub:
a. ODE-FYN: 31.49 bps (admissible band 30.55 to 32.44 bps)
b. ESB-VST: 12.62 bps (admissible band 12.24 to 13.00 bps)
c. KOL-SYD: 11.36 bps (admissible band 11.02 to 11.70 bps)
d. CPH-MTR: 10.94 bps (admissible band 10.61 to 11.26 bps)
e. AAR-OST: 10.62 bps (admissible band 10.30 to 10.94 bps)
f. ROS-SJL: 9.75 bps (admissible band 9.46 to 10.05 bps)
g. AAL-NRD: 7.64 bps (admissible band 7.42 to 7.87 bps)

### kattegat_aml_audit_2027.xlsx
Multi-sheet audit calculation workbook placing the three-hub examination slate on Executive_Summary with live links to channel schedules, falsification checks, 64-variant sensitivity, and rival route audits.

### kattegat_aml_briefing_2027.pptx
Six-slide cutover review briefing deck presenting the Top-3 examination call and stacked seven-hub channel breakdown on Slide 1, channel diagnostics on Slides 2 to 4, robustness on Slide 5, and examination schedule controls on Slide 6.

## Step-by-Step

### Independent step 1: 2027 cross-border structuring leakage rate by hub
1. Map pre-2025 legacy regional hub codes using hub_code_crosswalk in clearing_hub_crosswalk_and_2027_plan.xlsx, parse mixed Danish and ISO dates, deduplicate tm_structuring_alerts_2024_2026.csv and fiu_correspondent_inquiries_2024_2026.csv on episode_ref, filter to CONFIRMED_AML_STRUCTURING per KPR-AML-2027 Section 3.1, reconcile the 2026-12-18 companion shard clearing_drop_b5_20261218.csv (+17 confirmed alerts skipped by the 5-minute dwell guard in clearing_etl_ingest_pipeline.py), and exclude out-of-scope drops b7 and b8 per Section 1.3. Conformed totals are 16,228 TM confirmed alerts, 12,879 FIU confirmed inquiries, and 8,436 overlapping episodes.
2. Join daily structuring counts across all 1,096 days (2024-01-01 to 2026-12-31) to clearing_ops_calendar_2024_2026.csv, tagging the 12 quarterly 15-day STATUTORY_CLOSE_FREEZE blocks (180 freeze days and 916 normal days). On ESB-VST, raw daily TM alert volume stays nearly flat between normal and freeze blocks (2.194 vs 2.483 alerts/day), whereas cross-channel overlap m11/nA collapses from 0.5198 pooled to 0.1409 inside freeze blocks (falsification check F1).
3. Fit system-wide dual-channel capture probabilities by operational regime via conditional-independence MLE (normal days pA = 0.7153, pB = 0.5556; freeze blocks pA = 0.1447, pB = 0.1409), recover each hub's normal and freeze daily episode rates, and project onto the APPROVED_2027 schedule in ops_schedule_2027 (275 normal days and 90 bi-monthly freeze days), multiplied by each hub's mean confirmed chain DKK value and divided by APPROVED_2027 cleared DKK volume. A hurried hub-stratified Chapman fit pooling freeze and normal days drops ESB-VST to 20.26 bps (and raw observed counts annualized give 16.27 bps), both ruled out by F1 freeze-block overlap collapse (0.1409 observed vs 0.5198 pooled) and the 2027 90-day freeze schedule.
4. Result: Projected 2027 cross-border structuring leakage rates are ESB-VST 34.74 bps (band 33.70 to 35.79), ROS-SJL 22.96 bps (22.27 to 24.87), KOL-SYD 15.22 bps (14.76 to 15.68), AAR-OST 15.20 bps (14.20 to 15.65), ODE-FYN 14.17 bps (13.05 to 14.60), CPH-MTR 12.61 bps (12.23 to 13.38), and AAL-NRD 12.34 bps (11.44 to 12.71).

### Independent step 2: 2027 post-sunset APP/BEC push-payment fraud loss rate by hub
1. Map legacy pre-2025 hub codes in app_dispute_cases_2023_2026.csv via hub_code_crosswalk and deduplicate on case_id to recover all 38,400 unique matured instant-rail disputes across 2023 to 2026. Under the expiring Temporary Bilateral Clawback Pilot (ending 31 December 2026 per KPR-AML-2027 Section 3.2), 65.2% of AAR-OST disputes and 78.0% of CPH-MTR disputes exited early via PILOT_BILATERAL_CLAWBACK.
2. Audit duration heterogeneity across non-clawback resolutions: although clawback and standard rows are balanced in calendar year and DKK ticket size (AAR-OST mean 0.1254 vs 0.1242 DKK M), conditional fraud share rises sharply at long durations in AAR-OST while falling sharply at long durations in CPH-MTR, yielding an observed late (>35 business days) minus early (<=15 business days) contrast of +1.4940 between AAR-OST and CPH-MTR (falsification check F2).
3. Treat PILOT_BILATERAL_CLAWBACK exits as right-censoring for the two remaining adjudications, fit hub-specific cause-specific Weibull hazards by maximum likelihood (e.g., AAR-OST kF = 2.641, etaF = 42.28, kC = 0.827, etaC = 56.93; CPH-MTR kF = 0.784, etaF = 92.86, kC = 2.945, etaC = 32.53), and numerically integrate the post-sunset fraud incidence over the 120-business-day horizon with the clawback hazard set to zero. Multiply each hub's post-sunset fraud probability by APPROVED_2027 planned disputes and hub mean confirmed fraud ticket DKK, divided by APPROVED_2027 cleared DKK volume. A hurried analyst who deletes clawback rows obtains AAR-OST 15.22 bps and CPH-MTR 33.04 bps (and raw fraud share over all disputes gives AAR-OST 5.30 bps), ruled out by F2 (+1.4940 observed vs 0.0000 under deletion).
4. Result: Projected 2027 post-sunset APP/BEC push-payment fraud loss rates are AAR-OST 30.34 bps (band 28.70 to 31.28), CPH-MTR 15.74 bps (14.94 to 17.63), KOL-SYD 14.53 bps (13.81 to 15.59), ROS-SJL 13.79 bps (11.98 to 14.78), ODE-FYN 11.68 bps (11.15 to 12.19), AAL-NRD 8.61 bps (8.03 to 9.70), and ESB-VST 7.80 bps (7.34 to 8.15).

### Independent step 3: 2027 perpetual-KYC active mule-wallet illicit flow rate by hub
1. Reconcile pkyc_monitored_wallet_roster_2024_2026.csv (retaining ACTIVE_2024_2026 accounts per KPR-AML-2027 Section 3.3 for 31,500 continuously monitored commercial wallets) with deduplicated event-triggered reviews in pkyc_wallet_reviews_2024_2026.csv (181,612 unique reviews, legacy pre-2025 hub codes mapped via hub_code_crosswalk) and order each wallet's review timestamps across 2024-01-01 to 2026-12-31.
2. Test review-arrival state dependence using the truncation-free 90-day next-review probability contrast (for reviews at least 90 days before 31 December 2026): KOL-SYD minus ODE-FYN yields +0.4962 (falsification check F3), showing that ILLICIT_MULE wallets trigger far fewer touchpoints in ODE-FYN (sleeper mules) and far more touchpoints in KOL-SYD (noisy mules).
3. Fit a 4-parameter 2-state continuous-time Markov-Modulated Poisson Process (MMPP) by exact matrix-exponential maximum likelihood per hub (including initial-interval, consecutive-review, right-censored tail, and zero-review wallet likelihood terms; deterministic optimization invariant to starting values across repeated random initializations). Fitted ODE-FYN parameters are q01 = 1.214, q10 = 3.061, nu0 = 2.950, nu1 = 0.656 (occupancy pi1 = 0.2840); KOL-SYD gives nu0 = 1.163, nu1 = 4.809 (pi1 = 0.1004). Multiply APPROVED_2027 planned active wallets by pi1 and hub mean verified annualized illicit flow DKK, divided by APPROVED_2027 cleared DKK volume. A hurried non-informative CTMC or midpoint LOCF model yields ODE-FYN 10.44 / 11.75 bps and KOL-SYD 27.98 / 26.43 bps (raw review share gives ODE-FYN 8.97 bps and KOL-SYD 35.78 bps), ruled out by F3 (+0.4962 observed vs 0.0000 under state-independent reviews).
4. Result: Projected 2027 perpetual-KYC active mule-wallet illicit flow rates are ODE-FYN 31.49 bps (band 30.55 to 32.44), ESB-VST 12.62 bps (12.24 to 13.00), KOL-SYD 11.36 bps (11.02 to 11.70), CPH-MTR 10.94 bps (10.61 to 11.26), AAR-OST 10.62 bps (10.30 to 10.94), ROS-SJL 9.75 bps (9.46 to 10.05), and AAL-NRD 7.64 bps (7.42 to 7.87).

### Combine
1. Sum each hub's three disjoint channel rates (Ch1 + Ch2 + Ch3) under KPR-AML-2027 Section 2.1: ODE-FYN 57.34 bps (#1), AAR-OST 56.15 bps (#2), ESB-VST 55.16 bps (#3), ROS-SJL 46.50 bps (#4), KOL-SYD 41.11 bps (#5), CPH-MTR 39.28 bps (#6), and AAL-NRD 28.59 bps (#7). Under the three-hub statutory capacity cap, schedule ODE-FYN, AAR-OST, and ESB-VST for mandatory onsite examinations.
2. Independence across steps: dropping Step 1 alone (pooled Chapman) drops ESB-VST to 40.68 bps and flips the call to ODE-FYN, AAR-OST, ROS-SJL; dropping Step 2 alone (clawback deletion) drops AAR-OST to 41.04 bps and lifts CPH-MTR to 56.58 bps, flipping the call to CPH-MTR, ROS-SJL, ODE-FYN; dropping Step 3 alone (non-informative CTMC) drops ODE-FYN to 36.29 bps and lifts KOL-SYD to 57.74 bps, flipping the call to KOL-SYD, ROS-SJL, AAR-OST. Dropping any two steps or all three (reflex route: CPH-MTR, KOL-SYD, ROS-SJL) flips the call completely.
3. Margin and forcing: the thinnest boundary (#3 ESB-VST 55.16 bps vs #4 ROS-SJL 46.50 bps) is 8.66 bps, which is 2.75x the maximum single-hub deviation from golden across all 64 variants (3.15 bps on ROS-SJL) and 2.03x the maximum full min-to-max hub spread (4.28 bps on AAR-OST). Defining normalized composite native falsification RMSE as sqrt((e1/0.02)^2 + (e2/0.04)^2 + (e3/0.02)^2) over prediction errors e1, e2, e3 on F1 (0.1409 observed vs 0.1409 golden), F2 (+1.4940 vs +1.4020), and F3 (+0.4962 vs +0.5135) gives 2.46 for the golden model against 19.10 (pooled Chapman), 37.36 (clawback deletion), 24.92 (non-informative CTMC), and 48.68 (all three shortcuts). Omitting optimization-day ETL shard b5 changes every hub by at most 0.015 bps unrounded (0.01 bps rounded to two decimals) and keeps the exact Top-3 call.

## Alternative Answers / Paths

Valid routes:
1. Unpooled hub-by-regime Chapman capture-recapture on Step 1 (retaining Steps 2 and 3): ESB-VST Ch1 35.21 bps, AAR-OST 14.20 bps, ODE-FYN 13.05 bps; keeps exact Top-3 call ODE-FYN, AAR-OST, ESB-VST.
2. Recent 2025-2026 two-year system-regime capture-recapture MLE on Step 1: ESB-VST Ch1 34.40 bps, AAR-OST 15.60 bps, ODE-FYN 14.44 bps; keeps exact Top-3 call ODE-FYN, AAR-OST, ESB-VST.
3. Non-parametric cause-specific competing-risk integration on Step 2: daily Nelson-Aalen with risk-set truncation at Y >= 5 and normalized CIF F_F / (F_F + F_C) gives AAR-OST Ch2 31.28 bps, CPH-MTR 17.01 bps, ODE-FYN 11.86 bps; exact continuous-time untruncated Aalen-Johansen gives AAR-OST 29.44 bps, CPH-MTR 15.41 bps, ODE-FYN 12.04 bps; both keep exact Top-3 call ODE-FYN, AAR-OST, ESB-VST.
4. Alternative parametric or piecewise-exponential cause-specific hazards on Step 2 (8-knot quantile piecewise-exponential, Gamma or Log-logistic cause-specific MLE, 2024-2026 3-year Weibull, DKK-weighted hazards, or unconditional 120d CIF): conditional piecewise-exponential gives AAR-OST 28.82 bps, CPH-MTR 17.63 bps, ODE-FYN 11.23 bps (Gamma MLE gives AAR-OST 28.70 bps and ODE-FYN 11.15 bps; Log-logistic MLE gives AAL-NRD 9.25 bps and ESB-VST 8.15 bps; DKK-weighted Weibull gives AAR-OST 30.82 bps); all keep exact Top-3 call ODE-FYN, AAR-OST, ESB-VST.
5. Conditional-on-first-review MMPP MLE (or discrete 7-day-grid MMPP rounding timestamps to nearest 7-day multiple with a 0.25-week floor on same-week gaps) on Step 3: conditional MMPP gives ODE-FYN Ch3 31.50 bps, KOL-SYD 11.33 bps, ESB-VST 12.68 bps (7-day grid gives ODE-FYN 31.39 bps); keeps exact Top-3 call ODE-FYN, AAR-OST, ESB-VST.
6. Recent 2025-2026 two-year MMPP MLE on Step 3 (and all 64 Cartesian combinations of four variants per step): 2025-2026 MMPP gives ODE-FYN Ch3 31.60 bps, KOL-SYD 11.51 bps, ESB-VST 12.82 bps; all 64 combinations hold exact Top-3 call ODE-FYN, AAR-OST, ESB-VST with minimum #3-#4 margin 3.92 bps.

Tempting wrong approaches:
1. Rigorous standard archive shortcuts (hub-stratified Chapman pooling freeze and normal days on Step 1, deleting PILOT_BILATERAL_CLAWBACK rows after checking year and DKK balance on Step 2, and midpoint LOCF or non-informative CTMC exp(Q*dt) on Step 3): files CPH-MTR (62.51 bps), KOL-SYD (58.70 bps), and ROS-SJL (58.13 bps), missing all three true examination hubs (ODE-FYN 29.86, AAR-OST 32.64, ESB-VST 32.24 bps). Ruled out by three native observable data checks: F1 freeze-block overlap collapse (observed 0.1409 vs pooled 0.5198) alongside 2027's expanded 90-day freeze schedule in ops_schedule_2027, F2 late-minus-early conditional fraud contrast (+1.4940 vs 0.0000 under deletion) alongside KPR-AML-2027 Section 3.2 ending bilateral clawbacks on 31 December 2026, and F3 truncation-free 90-day next-review arrival contrast (+0.4962 vs 0.0000 under state-independent reviews).
2. Direct raw archive rates (annualized deduplicated structuring episodes, raw confirmed APP fraud over all disputes, and raw pKYC review-row ILLICIT_MULE share): files KOL-SYD (52.88 bps), ROS-SJL (41.16 bps), and CPH-MTR (39.07 bps), leaving ESB-VST (24.44), ODE-FYN (21.63), and AAR-OST (19.92 bps) outside the Top 3. Ruled out by the prompt and KPR-AML-2027 Section 4.1 ('estimates as accurate as the historical clearing record supports'), Section 3.1 (unobserved dual-channel leakage), Section 3.2 (bilateral clawback pilot sunset on 31 December 2026), and Section 3.3 (continuous active time share rather than event-triggered review counts), confirmed by F1, F2, and F3.
