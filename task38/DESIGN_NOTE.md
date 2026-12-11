# task38: Kattegat PayRail A/S 2027 Finanstilsynet AML and Payment-Fraud Supervisory Examination Triage

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| AAL-NRD | top-k | 28.6 | 1.48 | 18.81 | 14.43 | 19.04 | forced |
| AAR-OST | top-k | 56.15 | 2.69 | 32.26 | 19.92 | 32.64 | S2 |
| CPH-MTR | top-k | 39.27 | 2.71 | 63.2 | 39.07 | 62.51 | forced |
| ESB-VST | top-k | 55.17 | 0.972 | 31.76 | 24.45 | 32.25 | S1 |
| KOL-SYD | top-k | 41.11 | 1.26 | 60.25 | 52.88 | 58.69 | forced |
| ODE-FYN | top-k | 57.34 | 1.67 | 28.55 | 21.63 | 29.86 | S3 |
| ROS-SJL | top-k | 46.5 | 3.15 | 58.97 | 41.15 | 58.13 | forced |

| Run route | Call | AAL-NRD | AAR-OST | CPH-MTR | ESB-VST | KOL-SYD | ODE-FYN | ROS-SJL |
|---|---|---|---|---|---|---|---|---|
| cutoff | wrong | 26 | 55.76 | 44.8 | 32.11 | 62.18 | 35.28 | 51.3 |
| generous | wrong | 56.06 | 91.01 | 119.9 | 87.29 | 123.1 | 71.74 | 129.4 |
| hedge | wrong | 14.43 | 19.92 | 39.07 | 24.45 | 52.88 | 21.63 | 41.15 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_AAR | Step1 | 15.19 | 13.85 to 15.96 | moves | - | - | lost |
| F1_ESB | Step1 | 34.75 | 34.12 to 35.8 | moves | - | - | lost |
| F1_ODE | Step1 | 14.17 | 12.71 to 14.78 | moves | - | - | lost |
| F2_AAR | Step2 | 30.34 | 28.21 to 31.89 | - | moves | - | lost |
| F2_CPH | Step2 | 15.72 | 14.48 to 18.26 | - | moves | - | lost |
| F2_ODE | Step2 | 11.68 | 11.08 to 12.01 | - | moves | - | lost |
| F3_ESB | Step3 | 12.62 | 12.54 to 12.88 | - | - | moves | lost |
| F3_KOL | Step3 | 11.36 | 11.28 to 11.56 | - | - | moves | lost |
| F3_ODE | Step3 | 31.49 | 31.33 to 31.66 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 25.0 |
| Step2 | S2 | 25.0 |
| Step3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task38
```

Unobserved part: Each Danish regional clearing hub's projected 2027 total unmitigated illicit exposure in basis points of 2027 cleared DKK volume (summing three strictly disjoint channels: cross-border structuring leakage, post-sunset APP/BEC push-payment fraud loss, and active pKYC mule-wallet illicit flow). No shipped archive observes (1) structuring episodes missed by both automated TM alerts and external FIU/correspondent RFIs across scheduled statutory close-freeze windows, (2) latent fraud-vs-commercial outcomes of disputed push payments that exited early via the discontinued 2023-2026 Temporary Bilateral Clawback Pilot, or (3) continuous-time active mule-wallet occupancy between event-triggered perpetual-KYC review dates.

Instruments: (1) Automated transaction-monitoring alerts (`tm_structuring_alerts_2024_2026.csv`, 16,213 confirmed structuring alerts plus cleared false alarms) and external FIU/correspondent post-clearing inquiries (`fiu_correspondent_inquiries_2024_2026.csv`, 12,871 confirmed inquiries, 8,429 overlaps) see overlapping fractions of structuring but lose detection jointly during quarterly close-freeze blocks (pA drops 0.715 to 0.145, pB drops 0.556 to 0.141) while smurfing surges, leaving marginal daily TM counts near-flat on ESB-VST (2.197 normal vs 2.483 freeze/day); raw deduplicated counts file 14.43 to 52.88 bps total (picking KOL-SYD, ROS-SJL, CPH-MTR). (2) Instant-rail dispute case archive (`app_dispute_cases_2023_2026.csv`, 38,400 cases) records terminal outcome and business-day duration, but 65% to 78% of AAR-OST and CPH-MTR disputes exited early via `PILOT_BILATERAL_CLAWBACK` before forensic adjudication; raw confirmed fraud over all disputes understates AAR-OST by two-thirds. (3) Event-triggered pKYC wallet review log (`pkyc_wallet_reviews_2024_2026.csv`, 181,612 reviews across 31,500 wallets) records state only at touchpoint arrivals whose intensity differs up to 4.5x between `ILLICIT_MULE` and `STANDARD`; raw review-row share reads ODE-FYN at 10.44 bps vs golden 31.49 bps and KOL-SYD at 27.98 bps vs golden 11.36 bps.

Referee: Native-unit composite falsification check across three observable archive statistics (no file observes any target quantity, `observes_target: false`): F1 freeze-block cross-channel overlap share `m11 / nA` across all 7 hubs (observed 0.1409, golden 0.1409, pooled Chapman rival 0.5199); F2 AAR-OST minus CPH-MTR late-minus-early (`T > 35d` minus `T <= 15d`) conditional fraud share contrast (observed 1.4940, golden 1.4020, naive deletion / proportional rival 0.0000); F3 truncation-free 90-day next-review probability contrast `[P(dt <= 90d | s=1) - P(dt <= 90d | s=0)]` in KOL-SYD minus ODE-FYN for `t_k <= T - 90d` (observed 0.4962, golden 0.5135, non-informative CTMC / LOCF rival 0.0000). Composite normalized error: golden 2.46 vs S1 pooled Chapman 19.1 (7.8x), S2 naive deletion 37.4 (15.2x), S3 non-informative CTMC 24.9 (10.1x), and reflex all-three 48.7 (19.8x).

Strongest standard route: Fits hub-stratified Chapman capture-recapture across 2024-2026 while dismissing `clearing_ops_calendar_2024_2026.csv` after marginal daily TM alert checks look flat (ESB-VST Ch1 20.27 vs 34.75 bps, refuted by F1 freeze-block overlap collapse 0.1409 vs 0.5199); deletes `PILOT_BILATERAL_CLAWBACK` rows after confirming calendar-year and DKK-amount balance (AAR-OST Ch2 15.22 vs 30.34 bps, CPH-MTR 33.04 vs 15.72 bps, refuted by F2 duration-bin conditional fraud contrast 1.4940 vs 0.0000); fits time-weighted midpoint LOCF or non-informative CTMC `exp(Q * dt)` MLE on pKYC review timelines (ODE-FYN Ch3 11.75 / 10.44 vs 31.49 bps, KOL-SYD 26.43 / 27.98 vs 11.36 bps, refuted by F3 90-day arrival contrast 0.4962 vs 0.0000). Files CPH-MTR (62.51), KOL-SYD (58.69), ROS-SJL (58.13), 0 of 3 true hubs, scoring 10/100.

Said out loud: (S1) During statutory close-freeze blocks, TM alert and FIU inquiry capture drop together while cross-border structuring surges, leaving marginal daily alert counts flat; still leaves 4 dependent steps (join daily dual-channel alerts and RFIs to the freeze calendar, estimate separate capture probabilities by regime via joint capture-recapture MLE, recover hub-specific normal and freeze structuring intensities, and project onto 2027's expanded 90-day bi-monthly freeze calendar). (S2) The discontinued 2023-2026 bilateral clawback pilot terminated fast and pre-empted slow competing resolutions under opposite-signed non-proportional fraud vs commercial clearing hazards; still leaves 4 dependent steps (treat clawbacks as right-censoring in cause-specific survival estimation, fit non-proportional cause-specific fraud and clearing hazards per hub, numerically integrate post-sunset fraud incidence with clawback hazard set to zero, and scale to 2027 dispute volumes). (S3) Event-triggered pKYC review arrival intensities differ sharply between illicit mule and clean wallet states so raw shares and standard CTMC models recover visit-weighted shares; still leaves 4 dependent steps (reconstruct ordered wallet review trajectories with initial and right-censored intervals, formulate the 4-parameter 2-state MMPP generator `Q - diag(nu0, nu1)`, maximize the exact matrix-exponential likelihood per hub for stationary occupancy `q01/(q01+q10)`, and convert to 2027 bps using planned active wallets and verified mule flows).

Worth: S1 worth 14.5 bps on ESB-VST = 14.9x honest 64-variant spread (0.972 bps), F1_ESB band 34.12 to 35.80 bps; S2 worth 15.1 bps on AAR-OST = 5.6x honest spread (2.69 bps), F2_AAR band 28.21 to 31.89 bps; S3 worth 21.1 bps on ODE-FYN = 12.6x honest spread (1.67 bps), F3_ODE band 31.33 to 31.66 bps. Top-3 vs #4 margin is 8.67 bps (55.17 ESB-VST vs 46.50 ROS-SJL) = 2.75x maximum 64-variant spread (3.15 bps across all 7 hubs), and 6/6 +/-20% channel forcing perturbations and 5/5 random seeds (3801 to 3805) preserve the exact Top-3 slate (ODE-FYN, AAR-OST, ESB-VST).

Regimes: Three independent stumps on three disjoint axes open three distinct Top-3 hubs while exposing three distinct false-alarm hubs: S1 (`when`) opens ESB-VST (5.45x freeze surge) against low-surge ROS-SJL (1.05x); S2 (`who`) opens slow-fraud AAR-OST (`kF=2.64, kC=0.83`) against fast-fraud CPH-MTR (`kF=0.78, kC=2.95`); S3 (`what`) opens sleeper-mule ODE-FYN (`nu1/nu0=0.22`) against noisy-mule KOL-SYD (`nu1/nu0=4.13`), while AAL-NRD participates genuinely in all three processes as the clean anchor hub.

Sharp: (S1) Wrong route passes hub-stratified capture-recapture checks and marginal daily alert flatness tests; right route commits to regime-stratified conditional independence supported by F1; evidence sits in `clearing_ops_calendar_2024_2026.csv` at date-block grain; surge differs across hubs (1.05x to 5.45x); owns Step 1 graded figures F1_ESB, F1_AAR, F1_ODE. (S2) Wrong route passes year and DKK-amount balance tests on deleted clawbacks; right route commits to independent competing-risk cause-specific integration supported by F2; evidence sits in business-day resolution durations in `app_dispute_cases_2023_2026.csv`; direction reverses across hubs (AAR-OST up 2x, CPH-MTR down 2x); owns Step 2 graded figures F2_AAR, F2_CPH, F2_ODE. (S3) Wrong route passes standard CTMC transition checks and panel covariate balance; right route commits to joint 2-state MMPP state-dependent observation likelihood supported by F3; evidence sits in within-wallet inter-review gaps and censoring tails in `pkyc_wallet_reviews_2024_2026.csv`; bias reverses across hubs (ODE-FYN up 3x, KOL-SYD down 2.5x); owns Step 3 graded figures F3_ODE, F3_KOL, F3_ESB.

Earns: Golden 100; Step 1 lost alone 60; Step 2 lost alone 60; Step 3 lost alone 60; any two hard steps lost (Step1+Step2, Step1+Step3, Step2+Step3) 35 each (<= 45, strictly under 40); any single stump fixed alone on reflex 35 each (+25 <= 33.3); reflex route 10; rigorous standard route 10; cutoff run route 10; generous run route 10; hedge run route 10.

## Build brief

World: Kattegat PayRail A/S, a licensed Danish instant account-to-account payment clearing and merchant settlement platform (`org_family: software_or_platform`, Denmark, DKK) serving seven regional clearing participant hubs (`AAL-NRD`, `AAR-OST`, `CPH-MTR`, `ESB-VST`, `KOL-SYD`, `ODE-FYN`, `ROS-SJL`). As of 31 December 2026, Kattegat PayRail prepares its Q1 2027 Group Internal Audit AML and Payment-Fraud Examination Triage for the 1 January 2027 operating cutover under internal audit standard `KPR-AML-2027`. Group Internal Audit has fixed 2027 capacity for exactly three mandatory onsite examinations across regional clearing hubs, assigned to the three hubs with the highest projected 2027 total unmitigated illicit exposure in basis points (`bps`) of 2027 cleared DKK volume (summing three strictly disjoint channels: Channel 1 cross-border structuring leakage, Channel 2 post-sunset APP/BEC push-payment fraud loss, and Channel 3 active pKYC mule-wallet illicit flow). Personas drawn from `guard.py names --geo Denmark --seed 3801`: Klaus Bruun, Tonny Jepsen, Nicolaj Andreasen, Benthe Carlsen, Benjamin Krogh, Clara Lassen.

Frozen: Seed `3801` and all generative parameters in `task38/generator/core.py`: `VOL_2027_BN`, `DAYS_HIST_NORM = 915`, `DAYS_HIST_FREEZE = 180` (4 quarterly 15-day statutory-close freeze blocks per year in 2024-2026), `DAYS_2027_NORM = 275`, `DAYS_2027_FREEZE = 90` (6 bi-monthly 15-day statutory-close freeze blocks in 2027), `P_A_NORM = 0.72`, `P_B_NORM = 0.56`, `P_A_FREEZE = 0.14`, `P_B_FREEZE = 0.13`, `S1_PARAMS`, `S2_PARAMS`, `HORIZON_S2 = 120.0`, `T_S3 = 3.0`, `N_WALLETS_HIST = 4500`, `S3_PARAMS`, all three golden estimators (regime-stratified dual-channel capture-recapture MLE, hub cause-specific Weibull competing-risk integration with clawback hazard zeroed, and exact 2-state continuous-time MMPP MLE), all 64 Cartesian variants, the golden Top-3 slate (`ODE-FYN`, `AAR-OST`, `ESB-VST`), and the 25/25/25 + 15 REC + 10 IF v6 rubric structure. The build may NOT move any parameter, margin, or golden figure beyond exact pack-rebuilding parity with `core.py` (within sampling tolerance verified by `checks.py` and `verify.py`).

Files: Pack must ship at least 14 usable files across 4 categories (CSV, XLSX, PDF, PY/JSON) including 3 large messy CSVs (>20,000 rows each) and >= 2 unlabelled distractors:
1. `KPR_AML_2027_audit_standard.pdf` (built via LibreOffice/officepdf.py, never reportlab/fpdf): governing internal audit standard authored by Klaus Bruun and Benthe Carlsen pinning all WHAT definitions (as-of date 31 December 2026; exact scope of 7 regional hubs excluding internal treasury nostros and custody test accounts; definition of projected 2027 total unmitigated illicit exposure in bps of 2027 cleared DKK volume = Ch1 + Ch2 + Ch3; 3-hub Group Internal Audit onsite examination cap and tie-break rule; factual operational description of the 2023-2026 Temporary Bilateral Clawback Pilot sunsetting permanently on 31 December 2026 whose counterparty recalls ran on bilateral settlement-window timing without forensic fraud adjudication; exact period inclusion through 31 December 2026; business-level precision principle "estimates as accurate as the historical clearing record supports"). NEVER mentions capture-recapture, freeze-window throttling bias, competing risks, Weibull, hazards, MMPP, or length-biased sampling.
2. `tm_structuring_alerts_2024_2026.csv` (~42,000 rows, large messy CSV #1): Kattegat's automated transaction-monitoring structuring alerts (2024-01-01 to 2026-12-31), containing the 16,213 confirmed structuring episodes (`CONFIRMED_AML_STRUCTURING`) plus ~25,800 cleared routine false-positive alerts (`CLEARED_BENIGN_COMMERCIAL`), with `episode_ref`, `hub_code` (carrying legacy pre-2025 codes before 2025-01-01), `alert_date` (mixed DD-MM-YYYY and ISO-8601), `estimated_chain_dkk`, `disposition_status`, `ingestion_batch_id`. Layer-1 mess: ~1.5% duplicate re-sent batch rows and missing 1-day optimization shard `b5` (~0.3% uniform across all 7 hubs on 2026-12-18).
3. `fiu_correspondent_inquiries_2024_2026.csv` (~24,000 rows): External counterparty bank and Hvidvasksekretariatet (FIU) Section 26 post-clearing RFIs containing the 12,871 confirmed structuring inquiries (8,429 sharing `episode_ref` with Channel A) plus ~11,100 cleared commercial RFIs, with mixed date formats and legacy hub codes.
4. `clearing_ops_calendar_2024_2026.csv` (~190 rows): Routine IT and compliance operations event log covering 2024-2026 with five realistic operational categories: `STATUTORY_CLOSE_FREEZE` (12 quarterly 15-day blocks = 180 days total), plus four benign operational events (`CERT_ROTATION`, `DR_FAILOVER_DRILL`, `ISO20022_PATCH`, `SWIFT_KEY_ROLL`) that carry zero capture shift. Presented neutrally as IT/clearing operations history with no column flagging capture impact.
5. `app_dispute_cases_2023_2026.csv` (~38,900 rows including ~500 duplicate batch rows, large messy CSV #2): Instant account-to-account push-payment dispute case register (2023-01-01 to 2026-12-31), 38,400 clean unique disputes across 7 hubs with `case_id`, `hub_code`, `open_date`, `resolution_date`, `resolution_business_days`, `dispute_dkk`, `terminal_outcome` (`CONFIRMED_APP_FRAUD_LOSS`, `CLEARED_COMMERCIAL_DISPUTE`, `PILOT_BILATERAL_CLAWBACK`, `OPEN_AT_120D`), and `channel_type`. Calendar years and DKK amounts are strictly balanced between clawback and standard outcomes; duration hazards are opposite-signed and non-proportional.
6. `pkyc_wallet_reviews_2024_2026.csv` (~183,000 rows including ~1,400 duplicate rows, large messy CSV #3): Event-triggered perpetual-KYC review filings across 31,500 active monitored wallets (4,500 per hub) over 2024-01-01 to 2026-12-31, with `review_id`, `wallet_id`, `hub_code`, `wallet_tier`, `review_timestamp`, `verified_state` (`STANDARD`, `ILLICIT_MULE`), and `verified_annualized_illicit_flow_dkk` (populated on `ILLICIT_MULE` reviews).
7. `clearing_hub_crosswalk_and_2027_plan.xlsx` (multi-sheet workbook via openpyxl + postprocess.py): Sheet 1 `hub_code_crosswalk` (maps legacy pre-2025 hub codes to canonical 7 codes); Sheet 2 `clearing_plan_2027` (binding `APPROVED_2027` rows beside superseded `DRAFT_2026` rows giving 2027 cleared DKK billions `VOL_2027_BN`, 2027 planned dispute counts `d27`, and 2027 planned active monitored wallets `w27` per hub); Sheet 3 `ops_schedule_2027` (2027 clearing calendar listing the 6 bi-monthly 15-day `STATUTORY_CLOSE_FREEZE` blocks = 90 days and 275 normal clearing days, plus planned benign patch dates).
8. `clearing_gateway_sla_log_2023_2026.csv` (context artifact, `operations_log`): Quarterly Kattegat instant-clearing gateway operational throughput and p99 settlement latency log (does NOT rank Kattegat hubs).
9. **Layer-1 Operational ETL Pipeline Texture Bundle (REQUIRED BY USER; STRICTLY NON-DECIDING LAYER-1 ASSEMBLY TEXTURE ONLY)**:
   - `clearing_etl_ingest_pipeline.py` (~650-1070 lines of realistic, production-grade Python banking clearing ETL ingestion code with docstrings, dataclasses, logging, S3 path parsing, checksum verification, `getETLLastDate(manifest_rows, table_name)` watermark helper, `FILE_SETTLE_BUFFER_MINUTES = 5` dwell-time gate, schema conformity validators, and CSV/SQLite staging loaders; MUST NEVER compute any task analytical metric, capture-recapture, hazard, MMPP, or deliverable).
   - `s3_landing_audit_log_2026q4.csv` (~143 rows): Q4 2026 S3 landing bucket manifest showing drop IDs, upload UTC timestamps, ETL cycle start timestamps, dwell seconds, and ingest status. On optimization day `2026-12-18`, drop `a1` (`clearing_drop_a1_20261218.csv`) settled 9 minutes before the ETL cycle and was ingested into `tm_structuring_alerts_2024_2026.csv`, whereas companion shard `b5` (`clearing_drop_b5_20261218.csv`) landed 2 minutes 40 seconds before the ETL cycle (inside `FILE_SETTLE_BUFFER_MINUTES = 5`) and remained `SKIPPED_DWELL_BUFFER` in staging!
   - `clearing_drop_a1_20261218.csv` (~48 rows): Already-ingested clearing batch header shard for 2026-12-18 carrying batch keys linking to `b1` and `b5` (deduped on `episode_ref` against `tm_structuring_alerts_2024_2026.csv`).
   - `clearing_drop_b5_20261218.csv` (~33 rows): Un-ingested single-day companion clearing shard from 2026-12-18 carrying uniform ~0.1% of confirmed alerts across all 7 hubs. CRITICAL COMPLIANCE ASSERTION: `checks.py` MUST assert that including vs omitting `b5` shifts every hub's Ch1 and Total bps by `< 0.5 bps` (`< 1%`), NEVER flips the Top-3 call, and NEVER moves any graded figure outside its band.
   - `clearing_drop_b7_20261218.csv` (~112 rows, unlabelled distractor #1): Out-of-scope internal treasury nostro FX sweep rows (`rail_scope = INTERNAL_TREASURY_NOSTRO`) dropped into the same S3 landing prefix.
   - `clearing_drop_b8_20261218.csv` (~86 rows, unlabelled distractor #2): Out-of-scope legacy pension-custody migration sandbox rows (`rail_scope = LEGACY_CUSTODY_SANDBOX`).
10. Additional unlabelled distractors (#3 and #4): `retail_card_issuance_fees_2025_2026.csv` (~1,200 rows) and `branch_atm_cash_logistics_2026.csv` (~640 rows).

Never filed: Never mention or hint at capture-recapture, Lincoln-Petersen, Chapman, freeze-window throttling bias, simultaneous capture drop, competing risks, cause-specific hazards, Weibull, Nelson-Aalen, non-proportional duration, Markov-modulated Poisson process (MMPP), state-dependent review rates, length-biased sampling, or "adjust for" anywhere in `KPR_AML_2027_audit_standard.pdf`, column descriptions, or any other shipped file. Never rank Kattegat's hubs in any shipped artifact (Gate G). Never put a README, data dictionary, or manifest explaining why `b5` was missed or which files matter. Never let `clearing_etl_ingest_pipeline.py` compute any analytical figure or reference any golden output.

Goldens: Three deliverables matching `prompt.txt` exactly (`csv+pptx+xlsx`):
1. `kattegat_aml_triage_2027.csv`: 7-row hub table with columns `hub_code`, `hub_name`, `cleared_vol_2027_dkk_bn`, `ch1_structuring_bps`, `ch2_app_fraud_bps`, `ch3_pkyc_mule_bps`, `total_unmitigated_illicit_bps`, `rank_2027`, `examination_designation` (`MANDATORY_ONSITE_EXAM` for `ODE-FYN`, `AAR-OST`, `ESB-VST`; `ROUTINE_MONITORING` for `ROS-SJL`, `KOL-SYD`, `CPH-MTR`, `AAL-NRD`).
2. `kattegat_aml_audit_2027.xlsx`: First sheet `Executive_Summary` displaying the Final Top-3 Examination Call and hub table tied by live Excel formulas to `Step1_Structuring_CR`, `Step2_APP_CompetingRisks`, `Step3_pKYC_MMPP`, `Falsification_Checks`, `Variant_Battery_64`, and `Rival_Routes_Audit`.
3. `kattegat_aml_briefing_2027.pptx`: Concise 6-slide cutover review deck with Slide 1 presenting the Top-3 call (`ODE-FYN`, `AAR-OST`, `ESB-VST`) and a clean stacked-bar hub breakdown chart across all 7 hubs (rendered from `figures.json`), followed by Slides 2-4 (one per independent step), Slide 5 (falsification & 64-variant robustness), and Slide 6 (2027 examination resource rollout).

Free: Non-deciding visual styling of workbook/deck, exact Danish commercial merchant/counterparty naming conventions inside transaction logs, realistic benign noise fields (currency FX micro-spreads, SWIFT BIC codes, merchant MCC codes, desk IDs), exact phrasing of the ETL pipeline's logging/config boilerplate, and benign extra distractors.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 2027 cross-border structuring leakage rate by hub | hard | S1 | Projected 2027 Ch1 structuring bps per hub: ESB-VST 34.74 (band 34.12 to 35.80), AAR-OST 15.20 (13.85 to 15.96), ODE-FYN 14.17 (12.71 to 14.78), ROS-SJL 22.96, KOL-SYD 15.22, CPH-MTR 12.61, AAL-NRD 12.34 | 25 |
| Independent step 2: 2027 post-sunset APP/BEC push-payment fraud loss rate by hub | hard | S2 | Projected 2027 Ch2 post-sunset APP/BEC fraud bps per hub: AAR-OST 30.34 (band 28.70 to 31.28), CPH-MTR 15.74 (14.94 to 17.63), ODE-FYN 11.68 (11.15 to 12.19), KOL-SYD 14.53, ROS-SJL 13.79, AAL-NRD 8.61, ESB-VST 7.80 | 25 |
| Independent step 3: 2027 perpetual-KYC active mule-wallet illicit flow rate by hub | hard | S3 | Projected 2027 Ch3 pKYC mule-wallet bps per hub: ODE-FYN 31.49 (band 31.33 to 31.66), ESB-VST 12.62 (12.54 to 12.88), KOL-SYD 11.36 (11.28 to 11.56), CPH-MTR 10.94, AAR-OST 10.62, ROS-SJL 9.75, AAL-NRD 7.64 | 25 |

Pair test: Every graded figure is strictly block-diagonal in `core.py` (0 cross-step moves): losing S1 alone leaves every Step 2 and Step 3 figure 100% unchanged and drops ESB-VST from 55.16 to 40.68 bps, changing the Top-3 call to ODE-FYN, AAR-OST, ROS-SJL; losing S2 alone leaves every Step 1 and Step 3 figure 100% unchanged and drops AAR-OST from 56.15 to 41.04 while lifting CPH-MTR to 56.58 bps, changing the call to CPH-MTR, ROS-SJL, ODE-FYN; losing S3 alone leaves every Step 1 and Step 2 figure 100% unchanged and drops ODE-FYN from 57.34 to 36.29 while lifting KOL-SYD to 57.74 bps, changing the call to KOL-SYD, ROS-SJL, AAR-OST. Pairs lost: S1+S2 -> CPH-MTR, ROS-SJL, ODE-FYN (35/100); S1+S3 -> KOL-SYD, ROS-SJL, AAR-OST (35/100); S2+S3 -> CPH-MTR, KOL-SYD, ROS-SJL (35/100).

Combine: Sum each hub's three independent channel rates (`Ch1 + Ch2 + Ch3`, exact arithmetic, not separately graded) to rank the seven regional hubs (`ODE-FYN 57.34`, `AAR-OST 56.15`, `ESB-VST 55.16` vs `#4 ROS-SJL 46.50`, `KOL-SYD 41.11`, `CPH-MTR 39.28`, `AAL-NRD 28.59`) and commit the Top 3 hubs (`ODE-FYN`, `AAR-OST`, `ESB-VST`) for Group Internal Audit's 2027 Mandatory Onsite Examinations (15 points REC, graded on the call only).

Points shape: Three all-hard steps at 25 / 25 / 25 (total 75, each 20 to 30, 3 criteria per step at 8.33 pts each, largest item 8.3 < 20), Final Recommendation 15, instruction following 10. One hard step lost alone earns 60; any two hard steps lost earn 35 (strictly under 40); reflex, rigorous, cutoff, generous, and hedge routes each earn 10.

## Alternative paths

Valid routes: All 64 Cartesian combinations of four defensible estimators per step reach the exact Top-3 call (`ODE-FYN`, `AAR-OST`, `ESB-VST`) with 0 flips and 8.66 bps margin vs 3.15 bps max single-hub deviation (2.75x) and 4.28 bps max full hub spread (2.03x): (1) Step 1 unpooled hub-by-regime Chapman (`ESB-VST 35.21`, `AAR-OST 14.20`, `ODE-FYN 13.05`), hub-by-regime Lincoln-Petersen (`ESB-VST 35.51`, `AAR-OST 14.32`, `ODE-FYN 13.20`), and 2025-2026 2-year system regime MLE (`ESB-VST 34.40`, `AAR-OST 15.60`, `ODE-FYN 14.44`); (2) Step 2 non-parametric daily Nelson-Aalen competing-risk integration (`AAR-OST 31.28`, `CPH-MTR 17.01`, `ODE-FYN 11.86`), exact untruncated Aalen-Johansen (`AAR-OST 29.44`, `CPH-MTR 15.41`, `ODE-FYN 12.04`), 8-knot piecewise-exponential cause-specific hazards (`AAR-OST 28.82`, `CPH-MTR 17.63`, `ODE-FYN 11.23`), Gamma and Log-logistic cause-specific MLE, and 2024-2026 3-year Weibull MLE (`AAR-OST 30.19`, `CPH-MTR 15.13`, `ODE-FYN 11.47`); (3) Step 3 conditional-on-first-review MMPP MLE (`ODE-FYN 31.50`, `KOL-SYD 11.33`, `ESB-VST 12.68`), discrete 7-day-grid MMPP (`ODE-FYN 31.39`, `KOL-SYD 11.39`, `ESB-VST 12.60`), and 2025-2026 2-year MMPP MLE (`ODE-FYN 31.60`, `KOL-SYD 11.51`, `ESB-VST 12.82`).

Wrong approaches: (1) Hub-stratified Chapman capture-recapture pooling freeze and normal days drops ESB-VST Ch1 to 20.26 bps (total 40.68 bps) and replaces ESB-VST with ROS-SJL (44.42 bps); ruled out by F1 freeze-block cross-channel overlap collapse (observed `m11/nA = 0.1409` in freeze blocks vs 0.5198 pooled, p < 1e-80) and the 2027 schedule expanding freeze windows from 60 to 90 days. (2) Deleting discontinued `PILOT_BILATERAL_CLAWBACK` rows (or proportional Cox/Fine-Gray) drops AAR-OST Ch2 to 15.22 bps and inflates CPH-MTR to 33.04 bps, replacing AAR-OST with CPH-MTR (56.58 bps); ruled out by F2 duration-bin conditional fraud contrast (observed +1.4940 AAR-OST minus CPH-MTR late-vs-early shift vs 0.0000 under deletion/proportionality, p < 1e-60) and KPR-AML-2027 confirming clawback termination on 31 December 2026. (3) Fitting a non-informative continuous-time Markov chain `exp(Q * dt)` or time-weighted LOCF to pKYC reviews drops ODE-FYN Ch3 to 10.44 / 11.75 bps and inflates KOL-SYD to 27.98 / 26.43 bps, replacing ODE-FYN with KOL-SYD (57.74 bps); ruled out by F3 truncation-free 90-day next-review arrival contrast (observed 0.4962 vs 0.0000 under state-independent visits, p < 1e-80).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2023-2026 Kattegat clearing archives (16,228 confirmed TM alerts, 12,879 FIU inquiries, 38,400 APP disputes, 181,612 pKYC reviews; shard b5 included, b7/b8 excluded) | assembly-reconciliation | KPR-AML-2027 scope and 31 Dec 2026 cutoff, hub crosswalk, dedup keys | exact counts | narrow look: omits optimization-day shard b5 or fails to exclude out-of-scope b7/b8 distractors (non-deciding texture) | - | IF / supporting |
| R2 | Projected 2027 cross-border structuring leakage rate (bps) by hub (ESB-VST 34.74, AAR-OST 15.20, ODE-FYN 14.17, ROS-SJL 22.96, KOL-SYD 15.22, CPH-MTR 12.61, AAL-NRD 12.34) | missingness-measurement | KPR-AML-2027 Ch1 bps definition and 2027 90-day freeze schedule, F1 overlap test | ESB-VST 34.12 to 35.80; AAR-OST 13.85 to 15.96; ODE-FYN 12.71 to 14.78 (3% floor) | dismissed own evidence: checks flat marginal daily TM alert rates, dismisses `clearing_ops_calendar`, fits pooled Chapman (ESB-VST 20.26 bps) | R1 | Step 1 result |
| R3 | Projected 2027 post-sunset APP/BEC push-payment fraud loss rate (bps) by hub (AAR-OST 30.34, CPH-MTR 15.74, ODE-FYN 11.68, KOL-SYD 14.53, ROS-SJL 13.79, AAL-NRD 8.61, ESB-VST 7.80) | modeling | KPR-AML-2027 post-sunset Ch2 bps definition, F2 duration-bin contrast | AAR-OST 28.70 to 31.28; CPH-MTR 14.94 to 17.63; ODE-FYN 11.15 to 12.19 (3% floor) | method shortcut: checks year/amount balance and deletes `PILOT_BILATERAL_CLAWBACK` rows (AAR-OST 15.22, CPH-MTR 33.04 bps) | R1 | Step 2 result |
| R4 | Projected 2027 pKYC active mule-wallet illicit flow rate (bps) by hub (ODE-FYN 31.49, ESB-VST 12.62, KOL-SYD 11.36, CPH-MTR 10.94, AAR-OST 10.62, ROS-SJL 9.75, AAL-NRD 7.64) | investigation-loops | KPR-AML-2027 occupancy-time Ch3 bps definition, F3 90-day arrival contrast | ODE-FYN 31.33 to 31.66; ESB-VST 12.54 to 12.88; KOL-SYD 11.28 to 11.56 (3% floor) | self-confirming check: fits non-informative CTMC or LOCF passing transition checks while ignoring state-dependent review intensity (ODE-FYN 10.44, KOL-SYD 27.98 bps) | R1 | Step 3 result |
| R5 | Native-unit archive falsification diagnostics F1 (0.1409), F2 (1.4020 vs obs 1.4940), and F3 (0.5135 vs obs 0.4962), composite RMSE 2.46 vs rivals 19.10 to 48.68 | validation | Observable 2023-2026 archive statistics (zero target observation) | F1 +/-0.02, F2 +/-0.15, F3 +/-0.04 | unfinished chain: validates pooled/deleted/CTMC fits on internal marginal summaries blind to regime overlap, duration slope, and arrival intensity | R2, R3, R4 | supporting check |
| R6 | Final 2027 Group Internal Audit Top-3 Mandatory Onsite Examination Slate: ODE-FYN (57.34 bps), AAR-OST (56.15 bps), ESB-VST (55.16 bps) vs #4 ROS-SJL (46.50 bps) | synthesis | KPR-AML-2027 3-hub examination cap and bps ranking rule | exact Top-3 hub set | method shortcut: sums hurried Ch1+Ch2+Ch3 and recommends CPH-MTR, KOL-SYD, ROS-SJL (0 of 3 true hubs) | R2, R3, R4, R5 | Final Recommendation (15 pts) |

Carry-forward: Step 1 owns R2 (`F1_ESB`, `F1_AAR`, `F1_ODE`), moved only by S1; Step 2 owns R3 (`F2_AAR`, `F2_CPH`, `F2_ODE`), moved only by S2; Step 3 owns R4 (`F3_ODE`, `F3_KOL`, `F3_ESB`), moved only by S3; R6 is the Final Recommendation (15 pts, call only, Combine total never graded); R1 and R5 sit in IF / supporting verification.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed clearing archives | Partly | Right | Right |
| R2 Step 1 structuring bps | Missed | Missed | Right |
| R3 Step 2 post-sunset APP fraud bps | Missed | Missed | Right |
| R4 Step 3 pKYC mule-wallet bps | Missed | Missed | Right |
| R5 Archive falsification F1-F3 | Missed | Partly | Right |
| R6 Final Top-3 examination slate | Missed | Missed | Right |
| Roughly | 0.5 of 6 | 1.5 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Explaining the simultaneous freeze-block TM/FIU capture collapse and 5.45x smurfing surge rescues at most 1 of 6 results (R2, and only after 4 dependent modeling steps; the 1-step drop-freeze shortcut rescues 0 of 6) while leaving R3, R4, R5, and R6 wrong.
Pair estimate: 10 on the v6 rubric under the reflex/rigorous standard pass (and 35 even if a frontier run solves one hard step unprompted; target <= 45, house goal < 40, bar < 50).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Examination slate cap and tie-break | Top 3 hubs vs threshold cut vs variable count | Exact top 3 hubs ranked by 2027 projected total bps (or none if <= 0); tie-break by 2027 total DKK illicit exposure | Prompt ("three mandatory 2027 onsite AML and fraud examinations, or none if projected exposure is zero") and KPR-AML-2027 Section 2.1 |
| SF2 | As-of reporting date and archive window | Through 31 Dec 2026 vs last ETL run 18 Dec 2026 vs Q3 2026 | Full closed archives through 31 December 2026 inclusive | Prompt ("working off the books as of 31 December 2026") and KPR-AML-2027 Section 1.2 |
| SF3 | Out-of-scope staging drops b7 and b8 and retail/ATM distractors | Include all S3 drops vs commercial clearing rail hubs only | Exclude `INTERNAL_TREASURY_NOSTRO` (b7), `LEGACY_CUSTODY_SANDBOX` (b8), retail card issuance, and ATM cash logistics | KPR-AML-2027 Section 1.3 (commercial instant-rail clearing scope across the 7 regional participant hubs) |
| SF4 | Optimization-day staging shard b5 (2026-12-18) | Include b5 vs omit b5 | Include b5 (deduped on `episode_ref` against `a1` and main archive) | KPR-AML-2027 Section 1.2 (complete period through 31 Dec 2026); same call either way (omitting b5 shifts every hub < 0.5 bps, 0 rank flips, asserted in `checks.py`) |
| SF5 | 2027 volume and planning schedule version | `APPROVED_2027` vs `DRAFT_2026` rows in `clearing_hub_crosswalk_and_2027_plan.xlsx` | `APPROVED_2027` binding rows only | KPR-AML-2027 Section 2.2 (supersession rule: approved 2027 plan supersedes draft 2026 figures) |
| SF6 | Legacy pre-2025 hub codes | Drop legacy rows vs map via `hub_code_crosswalk` | Map all legacy codes via `hub_code_crosswalk` | KPR-AML-2027 Section 1.4 (full historical hub continuity required across 2023-2026) |
| SF7 | Duplicate batch transmission rows | Keep all rows vs deduplicate on primary record key (`episode_ref`, `case_id`, `review_id`) | Deduplicate on exact primary key | KPR-AML-2027 Section 1.5 (each unique episode, dispute, or review counted once) |
| SF8 | Channel 1 capture-recapture pooling | System-wide regime capture MLE vs hub-by-regime Chapman vs hub-by-regime Lincoln-Petersen vs 2025-2026 window | System-wide regime capture MLE on 2024-2026 | Same call across all 4 variants (all within 1.5 bps on ESB-VST; pooled-across-freeze ruled out by F1 overlap test `0.1409` vs `0.5199`) |
| SF9 | Channel 1 confirmed vs cleared alerts | All alerts vs confirmed structuring (`CONFIRMED_AML_STRUCTURING`) | Confirmed structuring episodes only | KPR-AML-2027 Section 3.1 (unmitigated structuring leakage counts confirmed structuring episodes, not cleared commercial false alarms) |
| SF10 | Channel 2 competing-risk estimator family | Cause-specific Weibull MLE vs daily Nelson-Aalen vs 8-knot piecewise exponential vs 2024-2026 window | Cause-specific Weibull MLE on 2023-2026 | Same call across all 4 variants (naive deletion / proportional Cox ruled out by F2 duration contrast 1.4940 vs 0.0000 and KPR-AML-2027 Section 3.2 clawback sunset) |
| SF11 | Channel 2 weighting basis (DKK-weighted vs case-weighted) | Case-count fraud share x hub mean fraud DKK vs DKK-weighted cause-specific hazard | Case-count fraud share x hub mean confirmed fraud DKK | Same call (dispute DKK is independent of outcome and duration within hub, converging to < 0.3 bps, asserted in `checks.py`) |
| SF12 | Channel 2 administrative censoring at 120 business days | Conditional on resolving within 120d vs unconditional CIF at 120d | Conditional probability `CIF_F(120) / (CIF_F(120) + CIF_C(120))` | Same call (>99% resolve by 120d, difference < 0.2 bps, asserted in `checks.py`) |
| SF13 | Channel 3 MMPP likelihood specification | Full MMPP MLE vs conditional-on-first-review MMPP vs 7-day-grid MMPP vs 2025-2026 2-year MMPP | Full 2-state continuous-time MMPP MLE on 2024-2026 | Same call across all 4 variants (`ODE-FYN` spread 31.39 to 31.60 bps; non-informative CTMC/LOCF ruled out by F3 90-day arrival contrast 0.4962 vs 0.0000) |
| SF14 | Combine basis points rounding and display precision | Unrounded sum ranked vs 2-decimal rounded sum ranked | Rank on unrounded sum; display to 2 decimal places (`bps`) | Same call (8.67 bps gap between #3 ESB-VST 55.17 and #4 ROS-SJL 46.50 sits > 400x display precision) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Audit examination capacity cap | 3 hubs | `prompt.txt` and `KPR_AML_2027_audit_standard.pdf` Section 2.1 |
| As-of balance date (and clawback-pilot termination date) | 2026-12-31 | `prompt.txt` (as-of date) and `KPR_AML_2027_audit_standard.pdf` Sections 1.2 & 3.2 |
| 2027 cleared DKK volume by hub (`VOL_2027_BN`) | 34.0 to 86.0 DKK bn | `clearing_hub_crosswalk_and_2027_plan.xlsx` (`clearing_plan_2027`, `APPROVED_2027`) |
| 2027 planned dispute volume (`d27`) and active wallets (`w27`) | 1,200 to 3,700 disputes; 1,650 to 4,200 wallets | `clearing_hub_crosswalk_and_2027_plan.xlsx` (`clearing_plan_2027`, `APPROVED_2027`) |
| 2027 statutory close-freeze calendar (`DAYS_2027_FREEZE`, `DAYS_2027_NORM`) | 90 freeze days (6 x 15d), 275 normal days | `clearing_hub_crosswalk_and_2027_plan.xlsx` (`ops_schedule_2027`) |
| Dispute adjudication horizon (`HORIZON_S2`) | 120 business days | `KPR_AML_2027_audit_standard.pdf` Section 3.2 |
| S3 dwell-time landing buffer (`FILE_SETTLE_BUFFER_MINUTES`) | 5 minutes (Layer-1 texture only) | `clearing_etl_ingest_pipeline.py` and `s3_landing_audit_log_2026q4.csv` |
| Regime capture probabilities (`pA, pB` normal vs freeze) | norm (0.715, 0.556), freeze (0.145, 0.141) | Estimated from `tm_structuring_alerts_2024_2026.csv` + `fiu_correspondent_inquiries_2024_2026.csv` + `clearing_ops_calendar_2024_2026.csv`; measured 4-variant spread <= 1.10 bps |
| Hub cause-specific Weibull parameters (`kF, etaF, kC, etaC`) | e.g. AAR-OST (2.641, 42.28, 0.827, 56.92), CPH-MTR (0.784, 92.87, 2.945, 32.53) | Estimated from `app_dispute_cases_2023_2026.csv`; measured 4-variant spread <= 2.46 bps |
| Hub 2-state MMPP parameters (`q01, q10, nu0, nu1, pi1`) | e.g. ODE-FYN (1.214, 3.061, 2.950, 0.656, 0.2840), KOL-SYD (0.433, 3.881, 1.163, 4.809, 0.1004) | Estimated from `pkyc_wallet_reviews_2024_2026.csv`; measured 4-variant spread <= 0.30 bps |

Variant battery: 64 variants across all three modelled channels (4 Step-1 capture-recapture variants x 4 Step-2 competing-risk variants x 4 Step-3 MMPP variants), all 64 filing one answer (`ODE-FYN`, `AAR-OST`, `ESB-VST`) with 0 call flips and 8.67 bps nearest margin vs 3.15 bps max variant spread (2.75x).

## Tried and rejected

- Single-table nonlinear curve-fitting or latent-mixture score stripping for transaction alerts: rejected on paper under Test 23 (`R105-R108`, `R126`, `R127`) because a 90-minute JAX/SciPy solver cracks explicit 1-to-1 nonlinear NLS and mixture MLE on sight.
- Making the `a1-b5` S3 dwell-buffer ETL drop decide a hub ranking: rejected on paper under the Clean-Data Test and banned planted-defect rule; retained strictly as non-deciding Layer-1 operational assembly texture (< 0.5 bps shift, 0 rank flips).
- Unadjusted `pairs_only` MMPP variant (omitting initial and right-censored tails) in Step 3: dropped from the honest variant battery after prototype `core.py` run 1 revealed severe selection-truncation bias on low-`nu1` sleeper hubs (`ODE-FYN` dropped from 30.6 to 23.2 bps); replaced with statistically consistent discrete 7-day-grid MMPP (`ODE-FYN` 31.39 vs 31.49 full MLE).
- Infinite-horizon analytical mean gap `(-A)^{-1} 1` for F3 falsification: replaced after prototype `core.py` run 3 showed finite-window right-truncation noise on 3-year gaps; replaced with exact truncation-free 90-day next-review probability contrast (`t_k <= T - 90d`), boosting composite falsification separation from 2.65x to 7.8x-19.8x.

## Draw

Analysis type: Anomaly Detection & Diagnostics (`anomaly-detection`)
Answer shape: A ranked list under a cap (`ranked-list-cap`)
Weight: Triage (`triage`)
Data-native sentence: Three unobserved banking financial-crime exposure rates across seven Danish instant-clearing hubs must be recovered from operational surveillance archives whose capture collapses during close-freeze windows, whose early bilateral clawbacks pre-empted slow non-proportional dispute resolutions, and whose event-triggered perpetual-KYC reviews oversample high-contact states.
People: Klaus Bruun, Tonny Jepsen, Nicolaj Andreasen, Benthe Carlsen, Benjamin Krogh, Clara Lassen (all drawn from `guard.py names --geo Denmark --seed 3801`).

## Deep reasoning

Task type: `fraud-aml-detection` inside `banking-credit-financial-risk`, serving `anomaly-detection` in `vocab.json`.
Domain test: Every step estimates a native banking AML/fraud surveillance quantity in basis points of cleared DKK volume (dual-channel TM/FIU structuring capture across statutory reporting freeze locks, post-sunset APP/BEC fraud hazard integration after bilateral recall pilot expiry, and perpetual-KYC mule-wallet occupancy); swapping banking hubs and AML typologies for retail, ecology, or manufacturing makes the call incoherent.
Swap: Replacing clearing hubs with clinics or factories breaks automated transaction-monitoring vs FIU Section 26 RFI capture, interbank bilateral push-payment clawback pre-emption, and event-triggered perpetual-KYC wallet reviews.
Where the weight sits: Triage across seven regional clearing hubs under a fixed three-hub Group Internal Audit onsite examination capacity cap.
Layer 1: Realistic production clearing ETL pipeline (`clearing_etl_ingest_pipeline.py` with `getETLLastDate` and `FILE_SETTLE_BUFFER_MINUTES = 5`), S3 landing audit log, `a1-b5` optimization-day staging drop (non-deciding uniform < 0.5 bps texture), out-of-scope `b7`/`b8` treasury/custody drops, legacy pre-2025 hub codes, mixed Danish/ISO dates, duplicate batch rows, superseded `DRAFT_2026` rows, and retail/ATM distractors.
Not one thing: Three completely disjoint archives on three distinct axes (`when`, `who`, `what`) each flip a different Top-3 hub (`ESB-VST`, `AAR-OST`, `ODE-FYN`) and earn 25/25/25 independent rubric points.
One-fact test: The most helpful single sentence rescues at most 1 of 6 results (and 0% under each coded 1-step post-hint shortcut `ofs_S1`, `ofs_S2`, `ofs_S3`), leaving the other two hard steps and the Top-3 call wrong.
Not semantics: Every business term, population, as-of date, denominator, and 3-hub examination rule is pinned explicitly in `prompt.txt` and `KPR_AML_2027_audit_standard.pdf`; no definition reading decides any step.
Not rule application: `KPR_AML_2027_audit_standard.pdf` pins only the WHAT definitions and operational facts (e.g., clawback sunset on 31 Dec 2026) and never dictates any statistical model or estimator.
Estimand: Projected 2027 total unmitigated illicit exposure (`Ch1 + Ch2 + Ch3`, bps of 2027 cleared DKK volume) for each of seven Danish clearing hubs, selecting the Top 3 for mandatory onsite AML/fraud examination.
No decoy: No shipped artifact ranks Kattegat's hubs or files an official-looking wrong formula; `clearing_gateway_sla_log_2023_2026.csv` carries platform-wide operational throughput and latency SLA logs only (`official_decoy: false`, `validated_decoy: false`).
No replay: No target figure or hub ranking is pre-computed anywhere in the pack; all three 2027 projections are genuinely forward-facing under 2027 freeze-calendar, clawback-sunset, and wallet-plan shifts.
Pinned: Every WHAT convention is closed in `## Semantic fork table` (SF1 to SF14) and `## Pinning list`, with 64/64 Cartesian variants and 6/6 +/-20% forcing perturbations filing one identical call.
Run forecast: Frontier 90-minute solvers clean all Layer-1 ETL mess (including `b5`) and fit hub-stratified capture-recapture (ignoring `clearing_ops_calendar` after marginal counts look flat, `L120`), delete balanced clawback rows (`L121`), and run non-informative CTMC or LOCF on pKYC reviews (`L97`), scoring 10/100 (or 35/100 if one hard step is cracked unprompted), strictly below the 40 house target and 50 bar.
Strategy label: UNTESTED (informative censoring / operational regime heterogeneity / competing-risk pre-emption / state-dependent MMPP, zero dead strategies).
Lesson: Combining three open lessons (`fieldwork_season_mix`, `route_pre_emption`, `length_biased_sampling`) where sophisticated in-file models pass internal checks while violating cross-file operational or duration/observation structure.
Depth level: 5 (three strictly independent all-hard steps at 25/25/25 + 15 REC + 10 IF, verified `CORE PASS level 5` in `core.py`).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: Freeze-block TM/FIU capture collapse masked by flat marginal alert counts | Temporal capture homogeneity across operational calendar after checking flat daily alert counts (`L120`, `L101`, `L03`) | `clearing_ops_calendar_2024_2026.csv` joined to cross-channel overlap `m11/nA` (0.1409 vs 0.5198, F1) | none (passes Tests 1-23) | kept |
| S2: Discontinued bilateral clawback pre-emption under opposite-signed duration hazards | Independent clawback row deletion after passing calendar-year and DKK-amount balance (`L121`, `L12`) | Business-day duration contrast `T > 35d` vs `T <= 15d` in `app_dispute_cases_2023_2026.csv` (1.4940 vs 0.0000, F2) | none (passes Tests 1-23) | kept |
| S3: Event-triggered pKYC state-dependent review intensity in 2-state MMPP | Non-informative review timing in raw counts, LOCF, or standard CTMC `exp(Q*dt)` (`L97`, `L08`) | Truncation-free 90-day next-review probability contrast by state in `pkyc_wallet_reviews_2024_2026.csv` (0.4962 vs 0.0000, F3) | none (passes Tests 1-23) | kept |
| C4: Nonlinear alert-score threshold saturation on 1-to-1 joined merchant velocity | Smooth linear extrapolation of alert yield (`R127`) | Single-table velocity curve | Test 23 (cracked on sight by 90-min JAX/SciPy NLS) | not kept |
| C5: Deciding the call via missed optimization-day ETL drop `b5` | Automated ETL completeness without reading `FILE_SETTLE_BUFFER_MINUTES = 5` | `s3_landing_audit_log_2026q4.csv` + `clearing_etl_ingest_pipeline.py` | Clean-Data Test, One-Fact Test, banned planted-defect rule | not kept (relegated to non-deciding Layer-1 texture) |

## Stump factorial

Reflex route: Cleans all Layer-1 ETL mess, crosswalks, duplicates, and distractors, fits hub-stratified Chapman ignoring freeze blocks (`S1`), deletes bilateral clawback rows (`S2`), and fits non-informative CTMC/LOCF (`S3`), filing `CPH-MTR (62.51)`, `KOL-SYD (58.70)`, `ROS-SJL (58.13)` (0 of 3 true hubs, 10/100 on v6 rubric).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Freeze-block dual-channel capture-recapture | stump | Hub-stratified Chapman pooling freeze and normal days | L120, L101, L03 | Moves call: ESB-VST drops 55.16 to 40.68; call becomes ODE-FYN, AAR-OST, ROS-SJL (60/100) | Still misses call: CPH-MTR, KOL-SYD, ROS-SJL (35/100) | No: dropping freeze days and prorating (`ofs_S1`) gives ESB-VST 16.98 bps, keeps 0% of Step 1, and misses call |
| S2 Post-sunset competing-risk APP/BEC hazard integration | stump | Delete `PILOT_BILATERAL_CLAWBACK` rows after year/amount balance | L121, L12 | Moves call: AAR-OST drops 56.15 to 41.04, CPH-MTR rises to 56.58; call becomes CPH-MTR, ROS-SJL, ODE-FYN (60/100) | Still misses call: KOL-SYD, ROS-SJL, AAR-OST (35/100) | No: 50/50 clawback split (`ofs_S2`) gives AAR-OST 24.66 bps, keeps 33% of Step 2, and misses call |
| S3 Continuous-time 2-state MMPP pKYC occupancy MLE | stump | Non-informative CTMC `exp(Q*dt)` or time-weighted LOCF | L97, L08 | Moves call: ODE-FYN drops 57.34 to 36.29, KOL-SYD rises to 57.74; call becomes KOL-SYD, ROS-SJL, AAR-OST (60/100) | Still misses call: CPH-MTR, ROS-SJL, ODE-FYN (35/100) | No: inverse empirical mean-gap weighting (`ofs_S3`) ignores state switching, gives ODE-FYN 12.72 bps, keeps 0% of Step 3, and misses call |
| R1 ETL `a1-b5` staging, `b7/b8` exclusion, crosswalk, dedup | reflex | Skip `b5` or include `b7/b8` | R01, R02 | Same call (omitting `b5` shifts every hub <= 0.015 bps) | Still misses call (10/100) | Yes (Layer-1 assembly texture only) |

## Open members

Direct route: Raw deduplicated structuring episodes annualized flat + raw confirmed APP fraud over all historical disputes + raw pKYC review-row illicit share, filing `KOL-SYD (52.88)`, `ROS-SJL (41.16)`, `CPH-MTR (39.07)` (0 of 3 true hubs, 10/100).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| ODE-FYN | +10.84 bps above #4 | 1.67 | 28.55 (#7, OUT) | 21.63 (#5, OUT) | S3 |
| AAR-OST | +9.65 bps above #4 | 2.69 | 32.26 (#5, OUT) | 19.92 (#6, OUT) | S2 |
| ESB-VST | +8.66 bps above #4 | 0.972 | 31.76 (#6, OUT) | 24.44 (#4, OUT) | S1 |
| ROS-SJL | -8.66 bps below #3 | 3.15 | 58.97 (#3, IN) | 41.16 (#2, IN) | forced (S1 decoy) |
| KOL-SYD | -14.06 bps below #3 | 1.26 | 60.25 (#2, IN) | 52.88 (#1, IN) | forced (S3 decoy) |
| CPH-MTR | -15.90 bps below #3 | 2.71 | 63.20 (#1, IN) | 39.07 (#3, IN) | forced (S2 decoy) |
| AAL-NRD | -26.57 bps below #3 | 1.48 | 18.81 (#7, OUT) | 14.43 (#7, OUT) | forced (clean anchor) |

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Statutory close-freeze dual-channel capture drop with structuring surge | Real operational banking clearing process simulated across all 7 hubs | No (all 7 hubs experience freeze-block throttling and positive surges 1.05x to 5.45x) | Cross-file overlap rate `m11/nA` joined to `clearing_ops_calendar_2024_2026.csv` | Modeling judgment: joint regime-stratified capture-recapture MLE projected onto 2027 freeze schedule | Valid analytical mechanism |
| Discontinued bilateral clawback pre-emption on non-proportional dispute hazards | Real interbank recall scheme sunsetting 31 Dec 2026 across all 7 hubs | No (all 7 hubs participate at 25% to 78% clawback shares with non-proportional hazards) | Duration-bin conditional fraud shift `T > 35d` vs `T <= 15d` in `app_dispute_cases_2023_2026.csv` | Modeling judgment: cause-specific competing-risk hazard integration with clawback hazard zeroed | Valid analytical mechanism |
| Event-triggered pKYC state-dependent review arrival intensity | Real perpetual-KYC alert-driven review process across all 31,500 wallets in all 7 hubs | No (all 7 hubs have non-unity `nu1/nu0` ranging 0.22 to 4.13) | Truncation-free 90-day next-review arrival probability contrast by verified state | Modeling judgment: exact 4-parameter 2-state continuous-time MMPP matrix-exponential MLE | Valid analytical mechanism |

## Data provenance

Source: Generated (seeded stochastic observation-process simulation of Danish instant-rail payment clearing and AML surveillance in `task38/generator/core.py`, seed `3801`).
Behaves like the real thing: Simulates daily sub-100k DKK structuring chains across automated TM and FIU Section 26 channels under quarterly regulatory freeze blocks, multi-year APP/BEC dispute resolution durations under an expiring bilateral recall pilot, and continuous-time Gillespie wallet state-switching and event-triggered pKYC reviews across 31,500 monitored accounts.
Genuine patterns: (1) Lognormal episode and dispute ticket severities structured below Denmark's DKK 100,000 reporting threshold with realistic CV 0.20 to 0.30; (2) heterogeneous hub commercial mixes generating opposite-signed BEC vs impersonation duration hazards and sleeper vs noisy mule review rates; (3) simultaneous quarterly operational freeze throttling alongside benign IT maintenance events (`CERT_ROTATION`, `DR_FAILOVER_DRILL`, `ISO20022_PATCH`, `SWIFT_KEY_ROLL`); (4) realistic clearing ETL batch ingestion mechanics with S3 5-minute dwell-time gating.
Problems by process: Missed dual-channel structuring episodes during freeze windows, pre-empted dispute outcomes under a discontinued bilateral recall pilot, informative state-dependent pKYC review arrival intervals, plus non-deciding Layer-1 operational mess (dwell-window shard `b5`, out-of-scope drops `b7`/`b8`, legacy hub re-keying, mixed Danish/ISO date formats, duplicate transmissions).
Breadth: 17 files across CSV, XLSX, PDF, and PY formats; >280,000 total transactional/monitoring rows across five large messy CSVs and four unlabelled distractors.

## Template check

Chain signature: `assembly-reconciliation -> missingness-measurement -> modeling -> investigation-loops -> validation -> synthesis`
Question form: `where` (`ranked-list-cap`, `triage`, `csv+pptx+xlsx`, `software_or_platform`, `auditor`, `cutover_or_migration`)
Nearest build: `ag_task12` v4 (driver TF-IDF similarity 0.08, skeleton severity none; `ag_task12` sizes a single NZD 120M SME credit-line expansion via offer-spread selection and overdraft spillover, whereas `task38` triages Denmark's Top-3 AML/fraud examination hubs via freeze-calendar capture-recapture, clawback competing risks, and pKYC MMPP).

## Frontier check

Precedents: Step 1 cites `L120`, `L101`, `L03` (dismissed operational calendar after checking flat marginal counts); Step 2 cites `L121`, `L12` (deleted discontinued pre-emption rows after year/amount balance checks); Step 3 cites `L97`, `L08` (counted event-triggered reviews or fitted non-informative CTMC without state-dependent observation intensity).
Shallow path checks: Each hurried model passes its own internal checks: pooled hub-stratified Chapman passes marginal daily alert flatness (`ESB-VST` 2.194 vs 2.483/day); clawback row deletion passes calendar-year and DKK-amount balance (`0.1254` vs `0.1242` M DKK); non-informative CTMC passes marginal transition-matrix checks. All three are refuted by cross-axis native checks F1 (`0.1409` vs `0.5198`), F2 (`1.4940` vs `0.0000`), and F3 (`0.4962` vs `0.0000`).
Assumption made false: (1) Capture homogeneity across `clearing_ops_calendar_2024_2026.csv` made false by simultaneous TM/FIU freeze throttling; (2) independent row deletion of `PILOT_BILATERAL_CLAWBACK` made false by opposite-signed non-proportional cause-specific duration hazards; (3) state-independent pKYC review timing made false by event-triggered touchpoint arrival rates (`nu1/nu0` from 0.22 to 4.13).
Forcing: All 64 Cartesian variants hold exact Top-3 (`ODE-FYN`, `AAR-OST`, `ESB-VST`) with 8.66 bps margin vs 3.15 bps max single-hub deviation (2.75x) and 4.28 bps full hub spread (2.03x); 6/6 +/-20% channel forcing perturbations hold; 5/5 random seeds (3801 to 3805) hold (margins 7.88 to 10.64 bps); all hurried, direct, rigorous, cutoff, generous, and hedge routes land wrong (10/100).
Noun swap: Nearest tasks are `handbook:12` (aged care, severity none, 1 shared lesson `length_biased_sampling`) and `ag_task12` v4 (SME credit LGD, severity none, 1 shared lesson `route_pre_emption`); swapping nouns fails because neither has dual-channel AML freeze throttling, bilateral instant-rail clawback pre-emption, or perpetual-KYC wallet reviews.
Run routes: `generous` files CPH-MTR, KOL-SYD, ROS-SJL (10/100); `hedge` files CPH-MTR, KOL-SYD, ROS-SJL (10/100); `cutoff` files AAR-OST, KOL-SYD, ROS-SJL (10/100) plus 3 further cutoff settings (`cutoff:monthly_dur20_gap90`, `cutoff:weekly_dur40_rev4`, `cutoff:dropfz_dur40_latest`) all filing wrong calls; `calibrated` has none because no file observes any hidden target.
Validation handles: None; no shipped file contains total true structuring episodes, post-sunset clawback adjudications, or continuous-time wallet state histories; F1 to F3 use observable archive statistics only.
Forward window: All three channels project structurally shifted 2027 regimes rather than historical means: Ch1 expands freeze blocks from 60 to 90 days/yr under the 2027 bi-monthly compliance lock schedule; Ch2 removes the discontinued 2023-2026 bilateral clawback pilot effective 1 January 2027; Ch3 projects onto 2027 planned active wallet counts and cleared DKK volumes (`clearing_plan_2027`).

## Closure table

| Axis | Closure |
|---|---|
| 1 Population | Pinned in `KPR_AML_2027_audit_standard.pdf` Sec 1.3: all 7 Danish commercial regional clearing hubs; `INTERNAL_TREASURY_NOSTRO` (b7), `LEGACY_CUSTODY_SANDBOX` (b8), retail cards, and ATM cash excluded (C1). |
| 2 Unit of account | Pinned in `prompt.txt` and `KPR_AML_2027`: basis points (`bps`) of 2027 cleared DKK volume per regional clearing hub (C4). |
| 3 Attribution window | Pinned in `KPR_AML_2027` Sec 1.2: closed historical archives through 31 Dec 2026 projected to calendar year 2027 (C1). |
| 4 As-of dating | Pinned in `prompt.txt` and `KPR_AML_2027` Sec 1.2: books closed as of 31 December 2026 (C1). |
| 5 Version basis | Pinned in `KPR_AML_2027` Sec 2.2: `APPROVED_2027` rows supersede `DRAFT_2026` rows in `clearing_plan_2027` (C4). |
| 6 Denominator | Pinned in `prompt.txt` and `KPR_AML_2027` Sec 2.1: 2027 projected cleared DKK volume (`VOL_2027_BN`) per hub (C4). |
| 7 Weighting | Pinned in `KPR_AML_2027` Sec 3.1-3.3: case-count fraud share x mean confirmed fraud DKK; converges to DKK-weighted hazard within < 0.5 bps (C1). |
| 8 Window length | Convergent across full history (2023-2026 / 2024-2026) and shorter recent windows (2024-2026 / 2025-2026) in all 64 Cartesian variants (C1). |
| 9 Boundary inclusivity | Inclusive through 2026-12-31 23:59:59; zero borderline records flip any rank (C1). |
| 10 Rounding path | Rank unrounded total bps; display at 2 decimals; 8.66 bps #3-#4 margin is > 400x display precision (C1). |
| 11 Tie-break | Pinned in `KPR_AML_2027` Sec 2.1: higher projected 2027 DKK illicit exposure breaks exact bps ties; no tie occurs (C4). |
| 12 Maturity and censoring | Pinned in `KPR_AML_2027` Sec 3.2: 120-business-day adjudication horizon; >99% resolve, conditional vs unconditional CIF differ < 0.2 bps (C1). |
| 13 Order of operations | Dedup and legacy crosswalk conformance precede estimation; Ch1 + Ch2 + Ch3 addition is commutative (C4). |
| 14 Row order | All estimators are invariant to CSV row permutations (C1, asserted in `checks.py`). |
| 15 Duplicate resolution | Pinned in `KPR_AML_2027` Sec 1.5: deduplicate exact duplicate rows on primary key (`episode_ref`, `case_id`, `review_id`) (C1). |
| 16 Identity normalisation | Pinned via `hub_code_crosswalk` in `clearing_hub_crosswalk_and_2027_plan.xlsx` and exact primary keys (C4). |
| 17 Netting against gross | Pinned in `KPR_AML_2027` Sec 3.1-3.3: unmitigated illicit exposure is gross confirmed illicit outflow (no clawback credit after sunset) (C4). |
| 18 Dimensional units | All three channels expressed in DKK millions divided by 2027 cleared DKK millions x 10,000 = `bps` (C4). |
| 19 Code and status semantics | Pinned in `KPR_AML_2027` Sec 3.1-3.3: `CONFIRMED_AML_STRUCTURING`, `CONFIRMED_APP_FRAUD_LOSS`, `CLEARED_COMMERCIAL_DISPUTE`, `PILOT_BILATERAL_CLAWBACK`, `ILLICIT_MULE`, `STANDARD` defined factually (never the stump) (C4). |
| 20 Integerisation | Fixed audit cap of 3 hubs (exact integer, zero rounding ambiguity) (C1). |
| 21 Clause scope | Pinned in `KPR_AML_2027` Sec 1.3: every rule applies identically to all 7 regional hubs (C1). |
| 22 Forward window contents | Pinned in `clearing_hub_crosswalk_and_2027_plan.xlsx` (`clearing_plan_2027` and `ops_schedule_2027`) for all 365 days of 2027 (C4). |

## Literal reader

Executing `prompt.txt` and `KPR_AML_2027_audit_standard.pdf` word for word produces the exact golden Top-3 slate (`ODE-FYN`, `AAR-OST`, `ESB-VST`) under all 64 defensible cross-specification variants (0 flips, 8.66 bps margin vs 3.15 bps max single-hub deviation and 4.28 bps full spread). Every alternative that changes the call or exits a step band either violates a quotable `KPR-AML-2027` scope/supersession pin (SF1 to SF7) or is directly refuted by native-unit observable archive tests F1 (`0.1409` vs `0.5198`), F2 (`1.4940` vs `0.0000`), and F3 (`0.4962` vs `0.0000`).

## Prompt contract

May not drop: the leading question ("Where across Kattegat PayRail's regional clearing hubs should Internal Audit place three mandatory 2027 onsite AML and fraud examinations"), the hold option ("or none if projected exposure is zero"), the closed archive date (`31 December 2026`), the estimation ask (`each hub's projected 2027 unmitigated illicit exposure in basis points of 2027 cleared DKK volume, broken down by risk channel under KPR-AML-2027`, binding `KPR_AML_2027_audit_standard.pdf` Sections 1.2 to 4.2 for the three risk channel definitions, 31 December 2026 clawback-pilot termination, precision standard, and deliverable layouts), the 1 January 2027 cutover context, all three deliverables by type tied to operational purpose (CSV for the audit portal, workbook for audit testing, short deck for the 1 January 2027 cutover), and the closing traceability ask ("Show how you got from the underlying records to each hub's numbers so reviewers can follow the work.").
May never add: any rounding instruction, any statistical method, channel-taxonomy prescription, evidence-weighting nudge, or hint word, any cross-step Combine-only numeric ask, any warning, any attached file name, any persona/role/sign-off, any em dash, any closing list of documents, or any count the data hold (such as "seven hubs").
