## Tags

Domain: Product Analytics (Retention, cohort, and lifetime value modeling)
Analysis type: Forecasting and predictive modeling

## Final Recommendation

Alderbrook Systems Ltd will first reach the GBP 42.00M Series C Tranche B Recognized Contracted Net ARR covenant milestone in 2027-Q3, projecting GBP 43.22M at quarter-end (honest range GBP 42.95M to GBP 43.34M, clearing the milestone by GBP 1.22M), rather than 2027-Q1 (GBP 37.17M), 2027-Q2 (GBP 38.71M, GBP 3.29M below milestone), 2027-Q4 (GBP 46.96M), or No FY2027 Trigger. Reconciled 31 December 2026 Opening Base ARR is GBP 36.92M (Enterprise GBP 14.71M, after stripping GBP 3.05M of double-counted consolidated parent-subsidiary shadow-shell billing), cumulative FY2027 contractually recognized additions reach GBP 1.74M in Q1, GBP 4.92M in Q2, GBP 10.23M in Q3, and GBP 14.80M in Q4, and cumulative installed-base net dollar retention follows 0.9597 in Q1, 0.9154 in Q2, 0.8939 in Q3, and 0.8712 in Q4.

## Supplementary Questions

### alderbrook_fy2027_arr_forecast_memo.docx

An executive Series C lender covenant forecast brief opening on the 2027-Q3 milestone crossing call (GBP 43.22M, honest range GBP 42.95M to GBP 43.34M), presenting the quarterly Recognized Contracted Net ARR trajectory through FY2027, and documenting the year-end opening base reconciliation, contractual FY2027 additions, installed-base retention path, and covenant headroom.

1. Reconciled 31 December 2026 Installed-Base Opening Recurring ARR (B0):
   a. Total Reconciled Opening Base ARR (B0): GBP 36.92M (band GBP 35.81M to GBP 38.02M).
   b. Reconciled Enterprise Segment Opening ARR: GBP 14.71M (band GBP 14.27M to GBP 15.15M).
   c. Double-counted consolidated parent-child shadow-shell ARR stripped: GBP 3.05M (band GBP 2.95M to GBP 3.14M).

2. Cumulative FY2027 Contractually Recognized New-Logo, Ramp, and API Ratchet Additions (N_contracted):
   a. 2027-Q1: GBP 1.74M (band GBP 1.69M to GBP 1.79M).
   b. 2027-Q2: GBP 4.92M (band GBP 4.77M to GBP 5.07M).
   c. 2027-Q3: GBP 10.23M (band GBP 9.92M to GBP 10.53M).
   d. 2027-Q4: GBP 14.80M (band GBP 14.35M to GBP 15.24M).

3. Cumulative FY2027 Installed-Base Net Dollar Retention Ratio (R_net):
   a. 2027-Q1: 0.9597 (band 0.9309 to 0.9885).
   b. 2027-Q2: 0.9154 (band 0.8879 to 0.9429).
   c. 2027-Q3: 0.8939 (band 0.8671 to 0.9207).
   d. 2027-Q4: 0.8712 (band 0.8451 to 0.8973).

### alderbrook_fy2027_arr_model.xlsx

A five-sheet lender covenant workbook (`Executive Covenant Summary`, `Opening ARR Reconciliation`, `Contracted Additions & Ratchets`, `Installed-Base Retention`, and `Quarterly ARR Trajectory`) opening on the 2027-Q3 milestone call, linking live formulas across all three independent schedules into the quarterly Recognized Contracted Net ARR forecast and covenant headroom table.

## Step-by-Step

### Independent step 1: Reconciled 31 December 2026 Installed-Base Opening Base ARR (B0)

1. Loaded all 3,847 existing organisations in `crm_account_hierarchy_2026.csv` alongside 2026-Q4 invoice lines in `billing_ledger_2024_2026.csv`, bank wire remittances in `bank_ar_settlements_2026.csv`, automated migration mappings in `billing_migration_map.csv`, workspace directory hashes in `workspace_usage_snapshots_2024_2026.tsv`, and P1 incident records in `cluster_outage_incident_log_2026.json`, setting aside the unrelated marketing webinar (`relayops_webinar_pipeline_2026.csv`) and engineering sprint (`engineering_sprint_velocity_2026.csv`) files.
2. Tested raw active billing run-rate summation (4x Q4 gross active recurring and stub billings = GBP 39.74M) and applying only the partial automated crosswalk in `billing_migration_map.csv` (24 mapped legacy v1 shells = 32% coverage, leaving GBP 39.06M). Cross-checking Q4 bank wire collections (`bank_ar_settlements_2026.csv`) refutes both shortcuts: total Q4 recurring bank cash settles at GBP 8.9452M, exposing 74 active consolidated subsidiary shells whose parent carries a consolidated MSA seat-pool cap (`parent_msa_seat_pool_cap`) and whose separate Q4 bank cash settlement is GBP 0.00.
3. Stripped all 74 consolidated parent-child shadow shells totaling GBP 3.0450M (GBP 3.05M) of duplicated annual recurring run-rate while retaining all 73 independently settled standalone subsidiaries (`n = 3,106` active non-shadow organisations).
4. Excluded GBP 0.2274M of one-time P1 SLA outage credits issued to 371 active `uk-man-02` organisations following incident `INC-2026-1114` (14-15 November 2026) from reducing Contracted Recurring ARR per `series_c_covenant_and_arr_memo.pdf` Section 2.2, verifying exact Q4 cash tie-out (reconciled Q4 gross recurring + proration stubs less P1 SLA credits = GBP 8.9452M settled bank cash).
5. Annualized all 92 mid-December expansion proration stubs on the exact 365-day year basis `(billed_stub_gbp / days_covered) * 365` per Section 2.3.
6. Result: Reconciled 31 December 2026 Opening Base ARR B0 = GBP 36.92M (band GBP 35.81M to GBP 38.02M), Enterprise Opening ARR = GBP 14.71M (band GBP 14.27M to GBP 15.15M), and consolidated shadow-shell ARR stripped = GBP 3.05M (band GBP 2.95M to GBP 3.14M).

### Independent step 2: FY2027 Contractually Recognized New-Logo, Ramp, and API Ratchet Additions (N_contracted)

1. Loaded all 518 FY2027 signed new-logo order forms (prospective organisations), 248 multi-year scheduled ramp step-ups, and 248 API-tiered contract schedules from `crm_order_forms_2024_2027.csv`, joined to side-letter overrides in `signed_enterprise_amendments.jsonl`, 1,142 completed 2024-2026 deployments in `implementation_provisioning_log_2024_2026.csv`, and Oct-Dec 2026 daily API traffic in `api_daily_burst_log_2026.csv`.
2. Evaluated headline CRM TCV/term booking on nominal scheduled start dates with all ramps and gross mean API ratchets (GBP 4.00M Q1, GBP 7.32M Q2, GBP 16.49M Q3, GBP 19.76M Q4) and a shortcut combining PS carve-outs with all 248 scheduled ramps (ignoring unwaived 90-day break clauses), a flat overall average onboarding lag, and immediate Q1 uncapped-production mean COMMIT_RATCHET ratchets (GBP 3.91M Q1, GBP 6.86M Q2, GBP 13.53M Q3, GBP 17.26M Q4). Both contradict the covenant memo and order-form terms extract (bundled PS carve-outs, unwaived 90-day break-clause exclusions, architecture-specific provisioning lead times, and burst-capped sustained 3-month minimum anniversary ratchets).
3. Carved out standalone-selling-price non-recurring implementation fees (`ps_fee_ssp_gbp`) from new-logo TCV before dividing by `contract_term_years`, fitted architecture-specific empirical provisioning lag regressions on `qtr_queue_depth` across the 1,142 historical deployments (`standard_cloud`: `7.343 + 0.0486 * q`; `sso_onprem_bridge`: `32.790 + 0.2625 * q`; `dedicated_uk_vpc`: `57.898 + 0.4294 * q` days), and shifted each FY2027 deal's recognition quarter (using 91-day quarter bins from 1 January 2027) using the planned FY2027 queue depths (`46 / 44 / 34 / 28` concurrent projects in Q1-Q4 per `revops_q4_2026_closeout_notes.eml`), yielding quarterly new-logo recognized additions of GBP 0.9036M, GBP 2.5032M, GBP 3.1068M, and GBP 3.7627M.
4. Excluded every multi-year ramp carrying an active 90-day unilateral convenience break clause whose `notice_deadline_date` falls after 31 December 2026 per `enterprise_order_form_terms_extract.pdf` Section 2, yielding binding quarterly ramp additions of GBP 0.7932M, GBP 0.5652M, GBP 1.8900M, and GBP 0.7050M.
5. Filtered `api_daily_burst_log_2026.csv` strictly to `environment == production` for the 158 `COMMIT_RATCHET` schedules (excluding all 90 `FLEX_CAP` contracts and all `staging` keys), capped each daily production total at `daily_burst_waiver_cap_k`, took the minimum across October, November, and December 2026, applied the `>= 15%` trigger and `80%` floor reset (`max(prior_floor, 0.80 * sustained_min)`), and recognized incremental ARR in each contract's FY2027 anniversary quarter (GBP 0.0445M, GBP 0.1099M, GBP 0.3086M, and GBP 0.1028M).
6. Result: Cumulative FY2027 Recognized Contracted Additions N_contracted = GBP 1.74M in 2027-Q1 (band GBP 1.69M to GBP 1.79M), GBP 4.92M in 2027-Q2 (band GBP 4.77M to GBP 5.07M), GBP 10.23M in 2027-Q3 (band GBP 9.92M to GBP 10.53M), and GBP 14.80M in 2027-Q4 (band GBP 14.35M to GBP 15.24M).

### Independent step 3: FY2027 Cumulative Installed-Base Net Dollar Retention Path (R_net)

1. Loaded all 3,298 completed 2024-2026 renewal gates from `subscription_renewals_2024_2026.csv` alongside the 2026-Q4 workspace telemetry snapshot in `workspace_usage_snapshots_2024_2026.tsv` for all 3,106 active non-shadow organisations.
2. Tested extrapolating trailing seasoned 12-month NDR (`0.9864 / 0.9730 / 0.9634 / 0.9537` across Q1-Q4), fitting discrete-time tenure survival logistic regression plus renewal-only OLS (`0.9829 / 0.9606 / 0.9449 / 0.9310`), and fitting a no-cure Weibull proportional-hazards model (`0.9509 / 0.8948 / 0.8669 / 0.8384`). Testing observable 2024-2026 12-month contracts with >5 pp 6-month seat-utilization contraction (`seat_util_6m_delta < -0.05`, `n_g1 = 1,064`, `n_g3 = 197`) refutes all three shortcuts: observed Gate-3 minus Gate-1 conditional renewal survival jumps by `+27.84 pp`, whereas trailing NDR predicts `0.00 pp`, tenure logistic regression predicts `+17.31 pp`, and no-cure Weibull PH predicts `+20.05 pp`.
3. Estimated the unpartitioned six-feature Joint Mixture-Cure Renewal-Gate and Posterior-Embeddedness Expansion maximum likelihood model across all 3,298 historical gates (applying `log1p` transforms to skewed count features `webhook_integrations_cnt` and `escalated_tickets_qtr` standardized alongside `sso_enforced`, `multi_region`, `seat_util_6m_delta`, and `sponsor_turnover` in both platform-embedded cure incidence and accelerating Weibull susceptible latency, with `sqrt(contract_term_years)` expansion SD scaling across multi-year gates), recovering Weibull latency shape `k = 1.927`, embedded annual log-expansion drift `mu_e = +0.078` (`sd_e = 0.072`), and susceptible contraction drift `mu_s = -0.170` (`sd_s = 0.098`), while matching the observable Gate-3 minus Gate-1 screening jump at `+29.60 pp` (within 1.76 pp of observed `+27.84 pp`).
4. Propagated expected renewal survival and posterior-embeddedness-weighted post-renewal expansion multipliers across all 3,106 active non-shadow subscriptions through their scheduled FY2027 12-month, 24-month, and first-time 36-month renewal walls, weighting by reconciled 31 December 2026 ARR.
5. Result: Cumulative FY2027 Installed-Base Net Dollar Retention R_net = 0.9597 in 2027-Q1 (band 0.9309 to 0.9885), 0.9154 in 2027-Q2 (band 0.8879 to 0.9429), 0.8939 in 2027-Q3 (band 0.8671 to 0.9207), and 0.8712 in 2027-Q4 (band 0.8451 to 0.8973).

### Combine

Applying the pinned Series C covenant identity `ARR(q) = B0 * R_net(q) + N_contracted(q)` from `series_c_covenant_and_arr_memo.pdf` Section 1 yields quarter-end Recognized Contracted Net ARR of GBP 37.17M in 2027-Q1 (`36.92 * 0.9597 + 1.74`), GBP 38.71M in 2027-Q2 (`36.92 * 0.9154 + 4.92`, GBP 3.29M short of milestone), GBP 43.22M in 2027-Q3 (`36.92 * 0.8939 + 10.23`, GBP 1.22M above milestone), and GBP 46.96M in 2027-Q4 (`36.92 * 0.8712 + 14.80`). Alderbrook Systems Ltd first reaches the GBP 42.00M Series C Tranche B covenant milestone in 2027-Q3. Standard shortcuts overstate opening base, book premature Q1/Q2 additions, and ignore unscreened 36-month renewal walls, mistakenly pulling the crossing forward to 2027-Q1 (GBP 43.20M on the raw reflex workflow or GBP 42.30M on the partial-crosswalk, flat-lag, tenure-logit workflow) or 2027-Q2 (GBP 42.44M when partial-crosswalk B0 = GBP 39.06M is paired with reconciled N_contracted = GBP 4.92M and discrete-time tenure-logit R_net = 0.9606).

## Alternative Answers / Paths

Valid routes:
1. Using exact calendar-quarter date arithmetic (`2027-01-01 + lag` days mapped to calendar months) instead of 91-day quarter intervals yields cumulative recognized additions of GBP 1.72M in Q1, GBP 4.92M in Q2, GBP 10.21M in Q3, and GBP 14.80M in Q4, all inside band and confirming 2027-Q3.
2. Substituting 360-day, 364-day, or 365.25-day proration conventions on mid-December expansion stubs and applying small AR timing haircuts shifts B0 by less than GBP 0.02M and confirms 2027-Q3.
3. Replacing Weibull susceptible latency in the unpartitioned six-feature Mixture-Cure MLE with log-logistic or log-normal latency yields 2027-Q4 NDR of 0.8715 and 0.8710 respectively, inside band and confirming 2027-Q3.
4. Replacing the logit cure-incidence link with probit or cloglog yields 2027-Q4 NDR of 0.8711 and 0.8715 respectively, inside band and confirming 2027-Q3.
5. Applying L2 regularization (penalty 0.10 or 0.40), Huber-robustified expansion losses, or domain-partitioned feature assignment in the Mixture-Cure MLE yields 2027-Q4 NDR of 0.8711, 0.8712, and 0.8692 respectively, all inside band and confirming 2027-Q3 within the GBP 42.95M to GBP 43.34M range.

Tempting wrong approaches:
1. Summing raw active 2026-Q4 billings without bank-wire parent-subsidiary closure (`B0 = GBP 39.74M`), booking unslipped CRM TCV/term with all scheduled ramps and gross mean API ratchets (`N = GBP 4.00M / 7.32M / 16.49M / 19.76M`), and extrapolating trailing 12-month seasoned NDR (`0.9864 / 0.9730 / 0.9634 / 0.9537`) projects GBP 43.20M in 2027-Q1 and GBP 45.98M in 2027-Q2, wrongly calling 2027-Q1. This approach is ruled out by `series_c_covenant_and_arr_memo.pdf` Sections 2.1 and 3.1-3.4 and two empirical data checks: Q4 bank settlements in `bank_ar_settlements_2026.csv` close at `GBP 8.9452M` (exposing 74 zero-cash consolidated shadow shells totaling `GBP 3.05M`), and observable 2024-2026 12-month renewals in `subscription_renewals_2024_2026.csv` exhibit a `+27.84 pp` Gate-3 minus Gate-1 screening survival jump (`0.00 pp` predicted by trailing flat NDR).
2. Applying only the partial 32% automated migration crosswalk (`B0 = GBP 39.06M`, missing 50 unmapped zero-cash shadow shells), using a flat overall mean onboarding lag with immediate Q1 uncapped-production mean ratchets (`N = GBP 3.91M / 6.86M / 13.53M / 17.26M`), and fitting discrete-time tenure logistic regression plus renewal-only OLS (`R_net = 0.9829 / 0.9606 / 0.9449 / 0.9310`) projects GBP 42.30M in 2027-Q1 and GBP 44.38M in 2027-Q2, wrongly calling 2027-Q1. This approach is ruled out by `enterprise_order_form_terms_extract.pdf` Section 4 (which pins burst-capped sustained 3-month minimum production usage and anniversary-quarter recognition) and two empirical data checks: `bank_ar_settlements_2026.csv` shows GBP 0.00 settled cash on the 50 unmapped consolidated shells, and `subscription_renewals_2024_2026.csv` refutes tenure logistic regression on the Gate-3 minus Gate-1 screening jump (`+17.31 pp` predicted vs `+27.84 pp` observed).
