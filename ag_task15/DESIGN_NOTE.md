# ag_task15: CairnDesk Inc. FY2027 Proactive Retention Operating Tier Selection

## Draw

Analysis type: opportunity-sizing-decision (Opportunity Sizing & Decision Support)
Answer shape: scenarios-flip (Scenarios with the point where the call flips)
Weight: metric-or-rule-design (Metric or rule design)
Data-native sentence: This task is data-native because selecting CairnDesk's FY2027 retention operating tier depends on three empirical quantities buried in distinct B2B SaaS operational telemetry, billing, and Save-Desk records that cannot be read off any summary table or rule sheet.
People: Danielle Simmons (VP of Product Operations), Brian Mendez (Director of Customer Retention Engineering), Patricia Yang (Principal Product Analyst), Dennis Wiley (Head of Customer Success Operations).

## Stump core

Exact output of `python3 ag_task15/generator/core.py`:

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Tier_A | top-k | 173 | 31 | 566.9 | 621.1 | 566.9 | forced |
| Tier_B | top-k | 176.4 | 43.7 | 645.1 | 714.5 | 645.1 | forced |
| Tier_C | top-k | 266.1 | 64.9 | 733.2 | 817.8 | 733.2 | S1 |
| Tier_D | top-k | 84.02 | 49 | 899 | 1000 | 899 | S3 |
| Tier_E | top-k | 205.5 | 88.8 | 803.3 | 915.7 | 803.3 | S2 |

| Run route | Call | Tier_A | Tier_B | Tier_C | Tier_D | Tier_E |
|---|---|---|---|---|---|---|
| cutoff | wrong | 774.3 | 910.5 | 1057 | 1274 | 1233 |
| generous | wrong | 1543 | 2057 | 2696 | 2320 | 3441 |
| hedge | wrong | 621.1 | 714.5 | 817.8 | 1000 | 915.7 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1a | Step1 | 139.8 | 134 to 141.8 | moves | - | - | lost |
| F1b | Step1 | 1.293e+04 | 1.237e+04 to 1.334e+04 | moves | - | - | lost |
| F1c | Step1 | 85.33 | 77.01 to 87.12 | moves | - | - | lost |
| F2a | Step2 | 6.448 | 6.009 to 7.401 | - | moves | - | lost |
| F2b | Step2 | 6.538 | 5.882 to 8.131 | - | moves | - | lost |
| F2c | Step2 | 6.171 | 4.819 to 6.799 | - | moves | - | lost |
| F3a | Step3 | 56 | 53.5 to 56.5 | - | - | moves | lost |
| F3b | Step3 | 66.67 | 66.5 to 67.5 | - | - | moves | lost |
| F3c | Step3 | 73.33 | 72.5 to 73.5 | - | - | moves | lost |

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
| cutoff run route | wrong | 18 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 18 |

CORE PASS level 5  ag_task15

Unobserved part: Three distinct quantities are never directly observed in any shipped table: (1) each renewal workspace's true latent underlying weekly seat-utilization rate theta_i beneath small-sample metering noise (determining vulnerable FY2027 ARR below 55%); (2) the pre-existing admin-reachability defect indicator U_i among unreached SHIFT_OVERFLOW_UNWORKED queue tickets (determining causal renewal lift per completed Save-Desk contact); and (3) counterfactual PulseGuard EWMA reference baseline states (m_t, s_t) under candidate alert dials tau_K != 1.85 (determining true severe-churn-spiral capture rates).
Instruments: (1) Weekly seat-metering panel (`seat_metering_weekly_2026.csv`, 4,733 rows across 900 workspaces) paired with `fy2027_package_tiers_and_arr_book.xlsx` observes noisy short-window averages (n_i in 2..18 weeks), so raw averages overshoot ($20,009.5k vs $12,933.5k) and REML BLUP point thresholding undershoots ($7,921.1k); (2) Save-Desk daily queue attempts (`savedesk_queue_attempts_2025_2026.csv`, 28,793 rows across 700 days) joined to 100%-complete `billing_renewal_outcomes.db` observes UNREACHABLE_ADMIN only on reached tickets before daily shift cutoff, so pooled OLS lands at +7.89 pp and cleaned overflow dropping unreachable rows explodes to +18.44 pp (vs +6.45 pp golden); (3) Daily raw intake telemetry (`workspace_telemetry_daily_2026.csv`, 64,800 rows) paired with `alert_engine_audit_2026.ndjson` logs historical baselines at incumbent dial tau_0 = 1.85, so static re-thresholding falsely predicts 91.3% capture at Tier_D dial 2.75 (vs 56.0% recursive replay).
Referee: No shipped file observes any target quantity (`observes_target: False`). Specification correctness is verified by three orthogonal observable diagnostics: (1) Step 1 posterior-vs-latent variance closure ratio Var_implied / tau_hat^2 (truth 1.000, golden 1.001, error 0.001 vs BLUP rigorous 0.527 [err 0.473], raw direct/hedge 2.033 [err 1.033], cutoff 0.651 [err 0.349], generous 1.626 [err 0.626]); (2) Step 2 pre-cutoff covariate balance SMD on exec_sponsor_score across overflow cutoffs (full-queue golden 0.0039 vs cleaned-overflow 0.4109 and pooled 0.4082); (3) Step 3 flagged-day transition baseline RMSE predicting logged_baseline_mean_{t+1} (recursive exclusion 0.0000 vs unexcluded rolling update 2.8433).
Strongest standard route: On open members Tier_C ($266.1k golden) and Tier_D ($84.0k golden), the strongest standard workflow (fitting REML mixed-effects and thresholding BLUP point predictions at 55%, isolating overflow days while dropping UNREACHABLE_ADMIN rows as Layer-1 cleaning before Day-FE covariate OLS, and statically re-thresholding historical logged z-scores validated at 99.99% on incumbent dial 1.85) values Tier_C at $733.2k and Tier_D at $899.0k, selecting Tier_D and scoring 10/100; it is refuted directly by BLUP variance compression (0.527 vs tau_hat^2), pre-cutoff sponsor-score imbalance (SMD 0.4109), and exact zero-delta baseline freeze on flagged days in `alert_engine_audit_2026.ndjson`.
Said out loud: S1 ("Thresholding Empirical Bayes shrunken BLUP point estimates undercounts vulnerable workspaces due to shrinkage under-dispersion"): still leaves 4 dependent steps (reconcile v2/v3 metering units, fit unequal-n variance components tau^2 and sigma_w^2, compute workspace-specific posterior mean and posterior variance v_i^post, integrate weighted tail probabilities sum_i ARR_i * Phi((55 - theta_hat_i)/sqrt(v_i^post))); reverting to raw averages overshoots to $20,009.5k and flips to Tier_E (0% of Step 1 kept). S2 ("Dropping UNREACHABLE_ADMIN rows from Save-Desk overflow queues breaks pre-cutoff balance because unreached overflow rows keep unmarked unreachable accounts"): still leaves 4 dependent steps (isolate overflow days from non-overflow healthy-deferral days, verify pre-cutoff balance with unreachable rows retained, estimate day-stratified reduced-form ITT and first-stage contact probability by segment, take Wald-Bloom 2SLS ratios); computing raw unscaled ITT (+4.07 pp) misses the call (picks Tier_A) and keeps 33% of Step 2. S3 ("The alert engine excludes historically flagged days from its rolling EWMA baseline mean and variance, so looser dials absorb early drops and mask later spirals"): still leaves 4 dependent steps (join raw intake CSV to NDJSON audit log, regress unflagged state updates to invert both alpha_m = 0.24 and alpha_v = 0.28, verify zero freeze on flagged transitions, recursively replay both mean and variance across all 5 dials on raw intake rather than post-triage telemetry); mean-only updating holding SD fixed misses 100% of Step 3 (0% kept).
Worth: S1 moves Tier_C by $225.0k (3.5x family spread $64.9k; F1b band $12,370k to $13,340k vs BLUP $7,921.1k); S2 moves Tier_E by $1,480.0k (16.7x family spread $88.8k; F2a band 6.01 to 7.40 pp vs cleaned overflow 18.44 pp); S3 moves Tier_D by $277.0k (5.7x family spread $49.0k; F3a band 53.5% to 56.5% vs static 91.3%). Golden margin of Tier_C ($266.1k) over runner-up Tier_E ($205.5k) is $60.6k across all 22 defensible variants (min margin $36.7k, margin spread $23.9k, 2.53x spread).
Regimes: Second stump architecture across five discrete tiers: Tier_A (dial 2.45, q=0.50, $105k) wins when S1 or S1+S3 or over:S2 or over:S3 fails; Tier_E (dial 1.60, q=0.98, $590k) wins when S2 or S1+S2 or over:S1 fails; Tier_D (dial 2.75, q=0.94, $355k) wins when S3 or S2+S3 or S1+S2+S3 (reflex/rigorous/direct/cutoff/hedge) fails; Tier_C (dial 1.95, q=0.78, $315k) wins uniquely under golden and all 22 defensible variants.
Sharp: S1: (1) unobservable latent rate theta_i beneath unequal small-n noise; (2) BLUP variance shrinks to 0.527*tau^2 vs posterior predictive 1.001*tau^2; (3) fails both downward (BLUP -> Tier_A) and upward (raw -> Tier_E); (4) 7 valid hierarchical estimators converge within 2.5%; (5) zero validation handle. S2: (1) unobservable pre-existing reachability U_i in unreached overflow arm; (2) dropping UNREACHABLE_ADMIN drives exec_sponsor_score SMD from 0.0039 to 0.4109; (3) fails upward (cleaned overflow -> Tier_E) and downward (raw ITT -> Tier_A); (4) 7 valid IV estimators converge within 0.6 pp; (5) zero validation handle. S3: (1) unobserved counterfactual EWMA states at tau != 1.85; (2) audit-log flagged-day transitions prove dm RMSE = 0.0000 vs 2.8433 unexcluded; (3) fails upward (static -> Tier_D) and downward (post-triage smoothed replay -> Tier_A); (4) 7 audit-consistent EWMA variants converge within 1.5 pp; (5) zero validation handle.
Earns: Golden = 100; Step 1 lost alone = 60; Step 2 lost alone = 60; Step 3 lost alone = 60; Step 1+Step 2 lost = 35; Step 1+Step 3 lost = 35; Step 2+Step 3 lost = 35; S1 fixed alone = 35; S2 fixed alone = 35; S3 fixed alone = 35; Reflex route = 10; Rigorous standard route = 10; Generous route = 10; Cutoff route = 18; Hedge route = 18.

## Build brief

World: CairnDesk Inc. (Austin, Texas; USD), a B2B enterprise collaborative workflow SaaS platform finalizing its FY2027 (1 January 2027 to 31 December 2027) proactive retention operating tier as of 31 December 2026 across five candidate bundles (Tier_A through Tier_E) pairing a PulseGuard alert-trigger dial tau_K, a dedicated Save-Desk completed-contact coverage factor q_K, and an annual fixed operating cost Cost_K. Three disjoint internal data systems feed the three independent analyses: (a) the v2/v3 Seat Metering service monitoring 900 active FY2027 annual-renewal workspaces ($82.77M total ARR book), (b) the Customer Success Save-Desk CRM queue and Billing Renewal SQLite ledger covering 700 historical business days (28,793 queue tickets across FY2024-Q4 to FY2026-Q3), and (c) the PulseGuard production telemetry pipeline and alert-engine audit log tracking 360 monitored customer workspaces over 180 consecutive business days (64,800 rows, 150 dated severe churn spirals).
Frozen: Exact core.py parameters (SEED=20261217; Step 1: 560 MM + 340 ENT workspaces, mu=[62.0, 63.6], tau=7.8, sigma_w=15.2, floor=55.0%, N_breach=139.80, ARR_breach=$12,933.5k, N_MM=85.33; Step 2: 700 days with 340 overflow + 360 non-overflow healthy-deferral triage days, tau_MM=7.00 pp, tau_ENT=5.60 pp, p_u=[0.42, 0.29], golden LATE_all=6.45 pp, LATE_MM=6.54 pp, LATE_ENT=6.17 pp, cleaned overflow=18.44 pp; Step 3: 360 accounts x 180 days, alpha_m=0.24, alpha_v=0.28, incumbent tau_0=1.85, 150 spirals, golden capture Tier_D=56.0%, Tier_A=66.7%, Tier_B=73.3%, Tier_C=89.3%, Tier_E=97.3%; TIERS costs [$105k, $215k, $315k, $355k, $590k] and q=[0.50, 0.64, 0.78, 0.94, 0.98]; Golden winner Tier_C at +$266.1k, margin +$60.6k over Tier_E).
Files: Generate 14 realistic files under `ag_task15/target/` across 7 formats with clean B2B SaaS domain hygiene (mid-year metering unit cutover, ID prefix alignment, epoch-to-UTC timestamp conversion, relational SQLite/XLSX joins): (1) `cairndesk_fy27_retention_operating_plan.pdf` (sole governing PDF, LibreOffice Writer, pinning the FY2027 decision rule maximizing Net Economic Value, exact formula `ARR_breach * LATE_contact * q_K * Capture(tau_K) - Cost_K`, 55.0% active-seat utilization floor, 11-day severe spiral capture window definition, completed live contact unit, and as-of 31 December 2026 scope -- purely WHAT, zero method hints); (2) `fy2027_package_tiers_and_arr_book.xlsx` (Excel workbook with shared strings: `Package_Tiers` for Tier_A..Tier_E parameters and `FY2027_Renewal_Book` for all 900 active renewal workspaces with segment, licensed seats, and exact FY2027 ARR); (3) `seat_metering_weekly_2026.csv` (4,733 rows; mid-year v2->v3 schema cutover where pre-July rows store decimal proportion `0.00-1.00` in `util_ratio` and July+ rows store percentage `0-100` in `active_seat_pct`); (4) `seat_agent_v3_rollout_dates.json` (JSON rollout schedule documenting each workspace's v3 metering onboarding week); (5) `savedesk_queue_attempts_2025_2026.csv` (28,793 rows -- large messy CSV #1 > 20k rows; daily queue tickets with arrival sequence, CRM workspace ID `ws_XXXXX`, disposition codes `CONTACTED_RESCUE_COMPLETE`, `UNREACHABLE_ADMIN`, `SHIFT_OVERFLOW_UNWORKED`, `MANUAL_DEFER_HEALTHY`); (6) `billing_renewal_outcomes.db` (SQLite database with tables `workspace_renewals` containing 100% complete renewal indicators keyed by `WS-XXXXX` and `account_crm_snapshots` holding pre-cutoff covariates `prior_30d_logins`, `support_tickets_90d`, `exec_sponsor_score`, `account_tenure_months`, `contract_arr_usd`, `segment`); (7) `cs_pod_shift_calendar_2025_2026.csv` (daily Save-Desk staffed pod count explaining variable daily shift capacities 24..40); (8) `workspace_telemetry_daily_2026.csv` (64,800 rows -- large messy CSV #2 > 60k rows; raw daily workflow engagement index across 360 accounts x 180 business days with consistent ISO dates); (9) `alert_engine_audit_2026.ndjson` (64,800 JSON-lines records logging `account_id`, epoch `ts_ms`, `logged_baseline_mean`, `logged_baseline_sd`, `logged_z_score`, `alert_fired` at incumbent dial 1.85); (10) `severe_churn_incidents_2026.csv` (150 dated severe churn spiral onset and collapse windows); (11) `telemetry_post_triage_cleaned.csv` (ops-smoothed post-override export interpolating flagged drops partway back to baseline, realistic ops artifact); (12) `marketing_web_funnel_2026.tsv` (unlabelled SaaS trial-signup funnel distractor); (13) `feature_flag_rollouts_2026.json` and (14) `nps_quarterly_verbatims_2026.csv` (two additional unlabelled Product Analytics distractors, zero data dictionaries/manifests/readmes).
Never filed: Never mention posterior tail-probability integration, shrinkage under-dispersion, BLUP variance compression, empirical Bayes, ITT, Wald/Bloom IV, asymmetric eligibility observability, pre-cutoff covariate balance, EWMA decay alphas (0.24 / 0.28), or flagged-day baseline exclusion anywhere in `prompt.txt`, `cairndesk_fy27_retention_operating_plan.pdf`, or any filename/column/comment. Never ship a README, manifest, data dictionary, or validation handle.
Goldens: Two deliverables matching `prompt.txt`: (1) `cairndesk_fy2027_tier_evaluation.csv` (5 rows comparing Tier_A..Tier_E: alert dial, coverage factor, severe churn capture rate, gross retained ARR, annual cost, net economic value, recommendation flag); (2) `cairndesk_fy2027_retention_model.xlsx` (openpyxl with shared strings, live Excel formulas tying cleanly to inputs, opening on `Executive Summary` with Tier_C recommendation and key findings, followed strictly by authentic business tabs `Tier Economics`, `Renewal Book Exposure`, `Save Desk Impact`, and `Alert Capture Replay`).
Free: Non-persona workspace company names, regional account tags, CRM ticket ID formatting details, chart styling in the workbook, and realistic SaaS copy inside the unlabelled distractors.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Vulnerable FY2027 renewal book below 55% seat utilization | hard | S1 | Expected breaching workspace count 139.80 (band 134.0 to 141.8), expected vulnerable FY2027 renewal ARR $12,933.5k (band $12,370k to $13,340k), expected Mid-Market breaching count 85.33 (band 77.01 to 87.12) | 25.0 |
| Independent step 2: Causal Save-Desk renewal lift per completed contact | hard | S2 | Overall causal renewal lift +6.45 pp (band 6.01 to 7.40 pp), Mid-Market lift +6.54 pp (band 5.88 to 8.13 pp), Enterprise lift +6.17 pp (band 4.82 to 6.80 pp) | 25.0 |
| Independent step 3: Counterfactual severe-churn-spiral alert capture rates | hard | S3 | True recursive capture rates at counterfactual dials: Tier_D (tau=2.75) 56.00% (band 53.5% to 56.5%), Tier_A (tau=2.45) 66.67% (band 66.5% to 67.5%), Tier_B (tau=2.25) 73.33% (band 72.5% to 73.5%); also Tier_C (tau=1.95) 89.33%, Tier_E (tau=1.60) 97.33% | 25.0 |

Pair test: Verified arithmetically in `generator/core.py` (every figure moves ONLY with its own step's stump and is 100% invariant to the other two steps' stumps): Step 1 alone lost -> Tier_A (+$83.6k vs Tier_C +$50.5k, Step 2 & 3 figures untouched); Step 2 alone lost -> Tier_E (+$1,685.0k vs Tier_C +$1,346.9k, Step 1 & 3 figures untouched); Step 3 alone lost -> Tier_D (+$361.0k vs Tier_C +$283.5k, Step 1 & 2 figures untouched); Step 1+Step 2 lost -> Tier_E (+$803.3k vs Tier_C +$702.8k); Step 1+Step 3 lost -> Tier_A (+$130.0k vs Tier_C +$51.5k); Step 2+Step 3 lost -> Tier_D (+$1,692.6k vs Tier_C +$1,396.5k).
Combine: Multiplicative non-additive FY2027 Net Economic Value per package K is `Net_Value(K) = ARR_breach * (LATE_all / 100) * (q_K * C_3(tau_K)) - Cost_K`, yielding Tier_C +$266.1k > Tier_E +$205.5k > Tier_B +$176.4k > Tier_A +$173.0k > Tier_D +$84.0k; Combine figures depend on all three steps and are never graded as step criteria (only the single 15-point Recommendation item grades the combined choice).
Points shape: Step 1 = 25.0 (3 items at 8.33 pts each), Step 2 = 25.0 (3 items at 8.33 pts each), Step 3 = 25.0 (3 items at 8.33 pts each), total steps = 75.0, largest item = 8.33 (< 20), Final Recommendation = 15.0, Instruction Following = 10.0; one hard step lost = 60; any two hard steps lost = 35; reflex route = 10.

## Alternative paths

Valid routes: (1) Step 1 full ML or pooled REML or ANOVA Method-of-Moments or calendar-week-demeaned REML or Hierarchical Bayes grid or segment-specific tau_g^2 REML + posterior tail integration: ARR_breach spans $12,528.2k to $13,179.1k, N_breach 135.32 to 140.51, all selecting Tier_C; (2) Step 2 Day-FE 2SLS without covariates, unweighted pooled Wald, Mantel-Haenszel day-stratified Wald, local cutoff bandwidths |seq - cap| <= 20 or <= 16, or heavy-overflow days (>= 16 overflow tickets): LATE_all spans 6.24 pp to 7.17 pp, all selecting Tier_C; (3) Step 3 median-ratio EWMA, trimmed-OLS EWMA, 2-decimal rounded state replay, audit-day-20 initialized replay, equal-alpha EWMA, or H1-fitted EWMA: Tier_D capture spans 54.00% to 56.00% and Tier_A 66.67% to 67.33%, all selecting Tier_C (minimum margin across all 22 combined variants is +$36.7k).
Wrong approaches: (1) Rigorous standard workflow thresholding REML BLUP point estimates ($7,921.1k vulnerable ARR), dropping UNREACHABLE_ADMIN rows before overflow Day-FE covariate OLS (+18.44 pp lift), and statically re-thresholding logged z-scores validated at 99.99% on incumbent dial 1.85 (91.3% Tier_D capture) selects Tier_D (+$899.0k perceived vs +$84.0k true); ruled out by BLUP under-dispersion (Var ratio 0.527 vs tau_hat^2), pre-cutoff sponsor-score imbalance (SMD 0.4109 vs 0.0039 full-queue), and exact zero-delta baseline freeze on flagged days in `alert_engine_audit_2026.ndjson`; (2) Naive direct route using raw observed seat-utilization averages ($20,009.5k), all-days pooled OLS (+7.89 pp), and static z-score re-thresholding selects Tier_D (+$1,000.2k); ruled out by raw over-dispersion (Var ratio 2.033 vs tau_hat^2), non-overflow healthy-account deferral confounding (SMD 0.4082), and audit-log flagged-day freeze.

## Deep reasoning

Task type: churn-propensity-uplift-modeling (Product Analytics, serving opportunity-sizing-decision)
Depth level: 5 (three independent hard steps on disjoint archives, all three necessary, zero cancellation across all 2^3 combinations, distinct wrong answers Tier_A / Tier_E / Tier_D on single drops, 22-variant battery holding Tier_C at 2.53x margin-to-spread)
Domain test: Sizing a B2B SaaS proactive retention operating tier integrates workspace seat-utilization hierarchical tail ARR under staggered metering-agent rollout, Save-Desk shift-capacity overflow reachability IV with complete billing renewal outcomes, and PulseGuard engagement-drop alert baseline-exclusion replay; swapping nouns into another field breaks the physical link between seat-metering precision, CRM contactability in CS triage queues, and engagement-drop alert fatigue.
Swap: Replacing CairnDesk's SaaS workspaces, Save-Desk outreach queues, and engagement alert dials with hospitals or retail stores collapses because staggered v3 seat-metering precision, bounced admin SSO contacts inside CS shift queues, and gradual user-workflow attrition spirals inside an EWMA health monitor are specific to B2B subscription product analytics.
Where the weight sits: metric-or-rule-design -- selecting the optimal operating dial and coverage tier requires estimating three structural quantities where standard metrics (BLUP point thresholds, cleaned-overflow regression, static z-score backtests) break down systematically.
Layer 1: Mid-year v2-to-v3 seat-metering unit cutover (decimal proportion vs percentage points), cross-system workspace ID formatting (`ws_00412` in NDJSON/CSV vs `WS-00412` in SQLite), Unix epoch millisecond to ISO UTC date alignment, and multi-table SQLite plus multi-sheet workbook extraction (all non-deciding hygiene).
Not one thing: Three independent hard steps across three disjoint archives each carry 25% of the rubric; catching any single step alone raises the reflex score from 10 to 35 and still lands on a wrong tier (Tier_D, Tier_A, or Tier_E).
One-fact test: Telling a solver any single stump mechanism rescues at most 1 of 3 hard steps (25 points) and still fails both the step band under a 1-step shortcut (0% kept on S1 and S3, 33% on S2) and the combined decision call.
Not semantics: Every business term (55.0% utilization floor, completed live contact unit, 11-day severe churn spiral capture window, FY2027 Net Economic Value formula) is pinned explicitly in `cairndesk_fy27_retention_operating_plan.pdf`; reading every word cleanly still leaves all three statistical traps intact.
Not rule application: Applying the filed FY2027 Net Economic Value formula is elementary multiplication once the three unknown structural quantities are estimated; all difficulty lies in valid statistical estimation and counterfactual replay.
Estimand: Expected FY2027 Net Economic Value V(K) = ARR_breach * (LATE_contact / 100) * (q_K * C_3(tau_K)) - Cost_K across five filed operating tiers Tier_A through Tier_E, selecting the unique maximizer Tier_C.
No decoy: Zero official decoys or misleading memos are shipped (`official_decoy: false`, `validated_decoy: false`); every wrong route arises organically from standard rigorous defaults and is refuted by observable internal checks.
No replay: Nothing asks the solver to reverse-engineer an unwritten stakeholder score or reproduce a quoted summary figure; Step 3 identifies an undocumented adaptive telemetry state update empirically from production audit logs strictly to forecast unseen counterfactual dials.
Pinned: Every threshold (55.0% floor, incumbent dial 1.85), tier parameter (tau_K, q_K, Cost_K), population (900 active renewal workspaces, 700 Save-Desk days, 150 severe spirals), capture window (11 days), and valuation formula is pinned in the governing PDF or lookup workbook, while every estimator is left open.
Run forecast: Frontier careful runs are projected to average 10 to 35 (well below the 50% bar), typically falling for REML BLUP point thresholding (S1), cleaned-overflow dropping UNREACHABLE_ADMIN rows (S2), and static z-score re-thresholding validated at 99.99% on incumbent dial 1.85 (S3).
Strategy label: UNTESTED (all three open lessons are newly registered and outside all 55 closed strategies and all approved/submitted/RUNS builds).
Lesson: Three genuinely open analytical lessons taught cleanly together: posterior_tail_probability_integration, asymmetric_post_cutoff_eligibility_itt, and recursive_baseline_exclusion_feedback.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Vulnerable FY2027 renewal book below 55% active-seat utilization: 139.80 workspaces, $12,933.5k ARR, 85.33 Mid-Market workspaces | missingness-measurement | 55.0% floor and 900-workspace renewal book in governing PDF and XLSX | N: 134.0-141.8; ARR: $12,370k-$13,340k; MM: 77.01-87.12 | method shortcut and self-confirming check: fits REML mixed model passing ICC/residual checks, then thresholds shrunken BLUP point predictions ($7,921.1k, -38.8%) instead of integrating posterior tail probabilities | - | Step 1 result (25 pts) |
| R2 | Causal Save-Desk renewal lift per completed live contact: +6.45 pp overall, +6.54 pp Mid-Market, +6.17 pp Enterprise | causal-reasoning | Completed live contact unit in governing PDF; 100% billing renewals in SQLite | Overall: 6.01-7.40 pp; MM: 5.88-8.13 pp; ENT: 4.82-6.80 pp | method shortcut and dismissed own evidence: isolates overflow days yet drops UNREACHABLE_ADMIN rows as routine cleaning (+18.44 pp, 2.86x inflated) despite breaking pre-cutoff covariate balance | - | Step 2 result (25 pts) |
| R3 | Counterfactual severe-churn-spiral alert capture rates at candidate dials: Tier_D 56.00%, Tier_A 66.67%, Tier_B 73.33% (Tier_C 89.33%, Tier_E 97.33%) | modeling | 11-day spiral window in governing PDF; 150 spirals and 64,800 telemetry/audit rows | Tier_D: 53.5-56.5%; Tier_A: 66.5-67.5%; Tier_B: 72.5-73.5% | self-confirming check and unfinished chain: statically re-thresholds logged z-scores validated at 99.99% on incumbent dial 1.85 (Tier_D 91.3%) without reconciling audit-log flagged-day baseline freeze | - | Step 3 result (25 pts) |
| R4 | Orthogonal diagnostic closure across archives: Step 1 variance ratio 1.001, Step 2 full-queue balance SMD 0.0039, Step 3 flagged-transition baseline RMSE 0.0000 | validation | Observable internal consistency equations on raw panels and audit logs | Ratio: 0.98-1.02; SMD: < 0.05; RMSE: < 0.05 | self-confirming check: relies on standard mixed-model fit, cleaned-overflow t-stats, and incumbent-dial alert match while omitting variance closure, full-queue balance, and flagged-day state transitions | independent: raw metering panel, CRM pre-cutoff snapshots, and NDJSON audit log | Supporting check (0-pt diagnostic backing Steps 1-3) |
| R5 | FY2027 retention operating tier selection maximizing Net Economic Value: select Tier_C (+$266.1k net surplus, +$60.6k ahead of runner-up Tier_E at +$205.5k) | synthesis | Multiplicative valuation rule and Tier A-E parameters in governing PDF and XLSX | Unique winner Tier_C across all 22 defensible variants (min margin +$36.7k) | unfinished chain and method shortcut: combining biased Step 1-3 outputs selects Tier_D (+$899.0k perceived under reflex/rigorous/direct), Tier_A (S1 lost), or Tier_E (S2 or S1+S2 lost) | R1, R2, R3 | Final Recommendation (15 pts; Combine, not graded per step) |

Carry-forward: Step 1 (25 pts) owns F1a (N_breach), F1b (ARR_breach_k), and F1c (N_breach_mm), moved solely by S1; Step 2 (25 pts) owns F2a (LATE_all_pp), F2b (LATE_mm_pp), and F2c (LATE_ent_pp), moved solely by S2; Step 3 (25 pts) owns F3a (C_3(Tier_D)), F3b (C_3(Tier_A)), and F3c (C_3(Tier_B)), moved solely by S3; R5 is a Combine recommendation (15 pts) moving whenever any single stump or pair of stumps is missed.

## Hidden factor record

No hidden factor: No single planted anomaly, special subgroup, or one-off hidden factor sits in the data; all three analytical mechanisms (unequal small-sample metering precision across all 900 renewal workspaces, pre-existing admin contactability defects across all 700 Save-Desk days, and recursive EWMA flagged-day baseline exclusion across all 360 monitored telemetry accounts) operate uniformly across the entire operational dataset and require full statistical modeling or recursive state replay to estimate.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Vulnerable FY2027 renewal book | Missed | Missed | Right |
| R2 Causal Save-Desk renewal lift | Missed | Missed | Right |
| R3 Counterfactual alert capture rates | Missed | Missed | Right |
| R4 Orthogonal specification diagnostics | Missed | Partly | Right |
| R5 Tier_C recommendation and net value | Missed | Missed | Right |
| Roughly | 0 of 5 | 0.5 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming any single mechanism (posterior tail integration, keeping UNREACHABLE_ADMIN in overflow IV, or EWMA flagged-day exclusion) rescues 1 of 5 results (25 of 100 rubric points, under one-third, and still misses the recommendation).
Pair estimate: 35 (rigorous standard route scores 10 on the v6 rubric; even if one of the two platform runs cracks one of the three independent hard steps, its score is 35 and a pair average sits between 10 and 35, well below the 45 target and 50 bar).

## Data provenance

Source: Generated via a seeded B2B SaaS operational simulation (`SEED = 20261217`) modeling CairnDesk's seat-metering rollout, Save-Desk daily shift-overflow triage queue, and PulseGuard daily engagement alert engine.
Behaves like the real thing: Simulates realistic enterprise and mid-market lognormal contract ARR distributions, 52-week sinusoidal B2B SaaS seasonality, unequal metering-agent rollout tenures, day-of-week CS staffing fluctuations, organic multi-day engagement attrition spirals alongside abrupt executive-exit crashes, and 2-decimal production telemetry logging.
Genuine patterns: (1) Enterprise workspaces hold 3.1x larger contract ARR, longer v3 metering histories, higher baseline seat utilization (+1.6 pp), and lower admin unreachability (29% vs 42%) than Mid-Market workspaces; (2) Calendar-week SaaS activity exhibits a subtle 1.4 pp seasonal wave across the 52-week year while daily workspace engagement carries AR(1) serial persistence (phi = 0.12); (3) On non-overflow days with slack Save-Desk capacity, CS reps manually defer visibly healthy green accounts to concentrate live rescue sessions on distressed workspaces, creating organic confounding by indication alongside daily shift-capacity variation (24 to 40 tickets/day); (4) Severe churn spirals comprise an organic mix of abrupt crashes (24%) and heterogeneous 11-day gradual attrition glide paths (76%).
Problems by process: The mid-year v2-to-v3 seat-metering migration changed ratio storage from decimal proportions (`util_ratio`) to percentage points (`active_seat_pct`), CRM vs billing databases use distinct workspace ID conventions (`ws_XXXXX` vs `WS-XXXXX`), production alert audit logs emit Unix epoch milliseconds in NDJSON while telemetry exports write ISO dates in CSV, and an ops post-triage export interpolates historically flagged days back toward baseline.
Breadth: 14 usable files across 7 categories/formats (`pdf`, `xlsx`, `csv`, `db`, `ndjson`, `json`, `tsv`), including two large messy operational CSVs exceeding 20,000 rows (`workspace_telemetry_daily_2026.csv` at 64,800 rows and `savedesk_queue_attempts_2025_2026.csv` at 28,793 rows) plus three unlabelled Product Analytics distractors.

## Template check

Chain signature: missingness-measurement -> causal-reasoning -> modeling -> validation -> synthesis
Question form: what (leading question: "What proactive retention operating tier should CairnDesk commit to for FY2027 to maximize expected net retained ARR after package costs?")
Nearest build: `skeleton.py check` returns severity `none` against every build on file and all 19 client examples (nearest driver cosine similarity 0.04); differs structurally from every committed and recent build on `(multiplicative_or_ratio_composition, pick_one_of_few_options)` with three brand-new open lessons, `csv+xlsx` deliverables, and custom B2B SaaS domain hygiene.

## Frontier check

Precedents: Step 1 loses via abstract failure classes L28 (self-confirming check: REML mixed-model ICC/residual checks pass while BLUP point thresholding collapses variance) and L08 (method shortcut: thresholding shrunken point predictions instead of integrating posterior tails); Step 2 loses via L09 (method shortcut: dropping unreachable rows as cleaning) and L01 (dismissed own evidence: ignoring broken pre-cutoff covariate balance SMD 0.4109); Step 3 loses via L29 (self-confirming check: 99.99% static match at incumbent dial 1.85) and L11 (unfinished chain: omitting variance update or replaying post-triage smoothed data).
Shallow path checks: Standard careful workflows check REML convergence, ICC, and residual normality (all pass on Step 1), verify overflow-day cutoff jumps and covariate controls after dropping UNREACHABLE_ADMIN rows (high t-statistics pass on Step 2), and confirm 99.99% alert reproduction at incumbent dial 1.85 (passes on Step 3); orthogonal checks immediately refute all three: BLUP empirical variance ratio is 0.527 vs tau_hat^2 (posterior predictive closes at 1.001), pre-cutoff exec_sponsor_score balance jumps from SMD 0.0039 to 0.4109 when unreachable rows are dropped, and `alert_engine_audit_2026.ndjson` shows dm = 0.0000 on 100% of flagged transitions vs 0.24*(x_t - m_t) on unflagged transitions.
Assumption made false: (1) That thresholding optimal MSE Empirical Bayes point predictions recovers unbiased tail counts and ARR exposure (false by Jensen/shrinkage under-dispersion, tested by empirical variance vs tau_hat^2 on `seat_metering_weekly_2026.csv`); (2) That removing post-attempt UNREACHABLE_ADMIN records before regression is harmless data cleaning inside an overflow natural experiment (false because unreached overflow rows retain unmarked unreachable accounts, tested by pre-cutoff balance on `account_crm_snapshots` in `billing_renewal_outcomes.db`); (3) That historical anomaly z-scores remain invariant when changing an adaptive detector's trigger threshold (false because flagged-day exclusion couples baseline state to the dial, tested by reconciling `alert_engine_audit_2026.ndjson` against `workspace_telemetry_daily_2026.csv`).
Forcing: Across all 22 defensible variants spanning all three steps, Tier_C wins unanimously with golden net value +$266.1k, runner-up Tier_E +$205.5k (golden margin +$60.6k, min margin +$36.7k, margin spread $23.9k -> 2.53x spread); every single stump drop flips to a distinct wrong tier (S1 -> Tier_A, S2 -> Tier_E, S3 -> Tier_D), every pair drop flips (S1+S2 -> Tier_E, S1+S3 -> Tier_A, S2+S3 -> Tier_D), and every over-correction flips (over:S1 -> Tier_E, over:S2 -> Tier_A, over:S3 -> Tier_A).
Noun swap: Swapping nouns against the nearest accepted client example (`handbook:1`, arrears relief survey budget) transfers zero lessons, zero moves, zero mechanisms, a different decision form (`pick_one_of_few_options` vs `certify_figure_against_line`), a different answer pattern (`shortcuts_land_on_distinct_wrong_answers` vs `no_single_correction_clears`), and only 0.25 non-generic file-role overlap.
Run routes: Implemented and verified in `generator/core.py`: `generous` (conservative posterior shift + cleaned overflow + mean-only replay -> picks Tier_E, earns 10/100); `calibrated` (declared `none` because zero validation handle observes latent utilization, unreached reachability, or counterfactual baselines); `hedge` (raw averages + pooled OLS + static replay -> picks Tier_D, earns 18/100); `cutoff` plus 11 family settings (`cutoff:n_ge_4..10`, `cutoff:bw_6..20`, `cutoff:dz_0.10..0.40` -> every single setting picks Tier_D, main cutoff earns 18/100).
Validation handles: None (`calibration_form: none`, `observes_target: False`). No file reveals true latent utilization rates theta_i, unreached overflow reachability U_i, or counterfactual capture rates at tau != 1.85; every observable diagnostic validates specification physics without covering the decision targets.
Forward window: FY2027 (1 January 2027 to 31 December 2027) net economic value cannot be read from historical FY2026 averages because (a) FY2026 metering observations are noisy short-n windows whose raw breach rate (23.4%, $20.01M) and BLUP breach rate (8.6%, $7.92M) bracket the true latent FY2027 exposure (15.5%, $12.93M), (b) historical Save-Desk renewals mix non-overflow selective triage with shift-capacity cutoffs (+7.89 pp raw vs +6.45 pp true causal LATE), and (c) historical alerts ran solely at tau_0 = 1.85 whereas candidate FY2027 tiers move tau to 1.60..2.75 under recursive baseline feedback.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: Posterior tail-probability integration vs REML BLUP point thresholding | Optimal MSE shrunken BLUP point estimates can be directly compared to the 55% threshold (L28, L08) | Variance closure on `seat_metering_weekly_2026.csv` + `fy2027_package_tiers_and_arr_book.xlsx` (BLUP Var = 0.527*tau^2 vs posterior predictive 1.001*tau^2) | None (clears all 20 tests) | Kept |
| S2: Asymmetric post-cutoff eligibility observability inside Save-Desk overflow queue (ITT / Wald-Bloom IV) | Dropping UNREACHABLE_ADMIN tickets before overflow regression is harmless cleaning (L09, L01) | Pre-cutoff `account_crm_snapshots` in `billing_renewal_outcomes.db` (SMD jumps from 0.0039 full-queue to 0.4109 when unreachable rows are dropped) | None (clears all 20 tests) | Kept |
| S3: Recursive EWMA flagged-day baseline exclusion replay across counterfactual dials | Historical logged z-scores validated at 99.99% on incumbent dial 1.85 remain valid under looser dials (L29, L11) | Reconciling `alert_engine_audit_2026.ndjson` against `workspace_telemetry_daily_2026.csv` (flagged dm RMSE = 0.0000 vs 2.8433 unexcluded) | None (clears all 20 tests) | Kept |
| C4: Survivorship bias in renewal tenure cohorts | Active workspaces represent all ever-signed cohorts | Historical cancellation ledger | Closed strategy OS-03 (survivorship_attrition) and Fellow-ID risk | Not kept |
| C5: Duplicate webhook retries inflating raw weekly login counts | Raw webhook table rows equal unique workspace events | Deduplication check on event_id | Planted/Layer-1 cleaning defect (fails analytical rule & R-reflex screen) | Not kept |

## Stump factorial

Reflex route: Every Layer-1 hygiene task (unit cutover, ID normalization, epoch parsing, multi-table SQLite/XLSX joins) done cleanly, every governing-PDF formula followed literally, and all three analytical steps taken via the rigorous standard shortcut (REML BLUP point thresholding -> $7,921.1k, cleaned-overflow dropping UNREACHABLE_ADMIN -> +18.44 pp, static z-score re-thresholding -> Tier_D 91.3% capture) -> selects Tier_D (+$899.0k vs Tier_C +$733.2k) and earns 10/100 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1: Workspace utilization tail exposure | stump | REML BLUP point thresholding ($7,921.1k) | L28, L08 | Picks Tier_A (+$83.6k vs Tier_C +$50.5k) | Picks Tier_D (+$1,692.6k vs Tier_C +$1,396.5k) | No (4 dependent steps; reverting to raw averages overshoots to Tier_E) |
| S2: Save-Desk causal contact lift | stump | Cleaned overflow dropping UNREACHABLE_ADMIN (+18.44 pp) | L09, L01 | Picks Tier_E (+$1,685.0k vs Tier_C +$1,346.9k) | Picks Tier_A (+$130.0k vs Tier_C +$51.5k) | No (4 dependent steps; unscaled ITT undershoots to Tier_A) |
| S3: Counterfactual alert capture | stump | Static re-thresholding of logged z-scores (Tier_D 91.3%) | L29, L11 | Picks Tier_D (+$361.0k vs Tier_C +$283.5k) | Picks Tier_E (+$803.3k vs Tier_C +$702.8k) | No (4 dependent steps; mean-only update misses all Step 3 bands) |
| M1: Metering v2/v3 unit cutover and ID/epoch normalization | reflex | Unnormalized join | R14 | Same call (cleaning reflex, non-deciding) | Same call (reflex) | Yes (routine Layer-1 hygiene) |

## Open members

Direct route: Reading the pack's most direct evidence raw (raw observed workspace seat-utilization averages below 55% = $20,009.5k, all-days pooled Day-FE covariate OLS lift = +7.89 pp, static z-score re-thresholding = Tier_D 91.3%) values Tier_A +$621.1k, Tier_B +$714.5k, Tier_C +$817.8k, Tier_D +$1,000.2k, and Tier_E +$915.7k, selecting Tier_D (wrong call on both open members Tier_C and Tier_D).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Tier_A | -$93.1k vs Tier_C | $31.0k | +$566.9k (wrong rank) | +$621.1k (wrong rank) | forced |
| Tier_B | -$89.7k vs Tier_C | $43.7k | +$645.1k (wrong rank) | +$714.5k (wrong rank) | forced |
| Tier_C | +$60.6k winner (min +$36.7k) | $64.9k | +$733.2k (loses to Tier_D) | +$817.8k (loses to Tier_D) | S1 |
| Tier_D | -$182.1k vs Tier_C | $49.0k | +$899.0k (wrong winner) | +$1,000.2k (wrong winner) | S3 |
| Tier_E | -$60.6k runner-up | $88.8k | +$803.3k (loses to Tier_D) | +$915.7k (loses to Tier_D) | S2 |

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Active-seat utilization vulnerability floor | 50% vs 55% vs 60% or segment-specific floors | 55.0% active-seat utilization across all active renewal workspaces | Pinned explicitly in `cairndesk_fy27_retention_operating_plan.pdf` Section 2 |
| SF2 | Step 1 hierarchical variance-component estimator | Segment-REML vs Segment-ML vs Pooled-REML vs MoM vs Week-FE REML vs Hierarchical Bayes vs Separate-tau REML | Segment-REML + posterior tail integration ($12,933.5k) | Same call (all 7 variants span $12,528k-$13,179k and select Tier_C) |
| SF3 | Step 1 target estimand (expected tail exposure vs point classification) | Expected ARR of workspaces whose true underlying utilization is below 55% vs count of BLUPs below 55% | Expected latent vulnerable ARR `sum_i ARR_i * P(theta_i < 55 | y_i)` | Pinned as expected ARR of workspaces whose true underlying utilization lies below 55% in governing PDF Section 2; BLUP point thresholding fails variance closure (0.527 vs 1.001) |
| SF4 | Step 2 causal treatment unit | Per queued ticket (ITT) vs per completed live Save-Desk contact (LATE) | Per completed live Save-Desk contact (LATE = +6.45 pp) | Pinned explicitly as incremental renewal probability per completed live Save-Desk contact in governing PDF Section 3 |
| SF5 | Step 2 overflow IV specification | Day-FE+X 2SLS vs Day-FE 2SLS vs Pooled Wald vs Mantel-Haenszel Wald vs local cutoff bandwidths (16/20) vs heavy overflow days | Day-FE + pre-cutoff covariates 2SLS (+6.45 pp) | Same call (all 7 IV variants span 6.24-7.17 pp and select Tier_C) |
| SF6 | Step 2 handling of UNREACHABLE_ADMIN rows | Drop unreachable rows before overflow regression vs retain in reached arm for ITT/2SLS | Retain inside reached arm (`Z=1, D=0`) for full-queue Wald-Bloom IV | Pre-cutoff `exec_sponsor_score` balance in `billing_renewal_outcomes.db` (SMD 0.0039 retained vs 0.4109 dropped) |
| SF7 | Step 3 severe churn spiral capture window | Alert within 11-day onset-to-collapse window `[t_start, t_end]` vs collapse day only vs 30-day window | At least one alert inside each incident's dated `[onset_date, collapse_date]` 11-day window | Pinned explicitly in `cairndesk_fy27_retention_operating_plan.pdf` Section 4 and `severe_churn_incidents_2026.csv` |
| SF8 | Step 3 EWMA parameter recovery and warm-up convention | OLS vs median-ratio vs trimmed-OLS vs 2dp rounded replay vs audit-day-20 init vs equal-alpha vs H1-fit | OLS-fitted `(alpha_m=0.24, alpha_v=0.28)` on unflagged transitions | Same call (all 7 audit-consistent EWMA variants span Tier_D 54.0%-56.0% and select Tier_C) |
| SF9 | Step 3 raw intake vs post-triage smoothed telemetry | Replay on `workspace_telemetry_daily_2026.csv` vs `telemetry_post_triage_cleaned.csv` | Raw intake `workspace_telemetry_daily_2026.csv` | Only raw intake reproduces `alert_engine_audit_2026.ndjson` historical scores and flagged-day state transitions (99.99% match vs < 45% on post-triage export) |
| SF10 | FY2027 package selection rule and net economic value formula | Gross retained ARR vs Net Economic Value (Gross minus Cost_K) vs ROI ratio | Maximize FY2027 Net Economic Value `ARR_breach * LATE_contact * q_K * C_3(tau_K) - Cost_K` | Pinned verbatim in `cairndesk_fy27_retention_operating_plan.pdf` Section 1 and `prompt.txt` ("maximize expected net retained ARR after package costs") |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Operational seat-utilization vulnerability floor c | 55.0% active-seat utilization | `cairndesk_fy27_retention_operating_plan.pdf` Section 2 |
| Candidate package dials tau_K, coverage q_K, annual costs Cost_K | Tier_A (2.45, 0.50, $105k) to Tier_E (1.60, 0.98, $590k) | `fy2027_package_tiers_and_arr_book.xlsx` (`Package_Tiers` sheet) |
| Active FY2027 renewal book ARR and segments | 900 workspaces (560 MM, 340 ENT), $82,769.2k total ARR | `fy2027_package_tiers_and_arr_book.xlsx` (`FY2027_Renewal_Book` sheet) |
| Step 1 latent & within-workspace variance components | tau = 7.55 pp (tau^2 = 56.98), sigma_w = 14.95 pp | Estimated from `seat_metering_weekly_2026.csv` (7-variant spread $12,528k-$13,179k) |
| Step 2 Save-Desk first-stage contact rate and LATE | FS = 0.631, LATE_all = +6.45 pp (MM +6.54, ENT +6.17) | Estimated from `savedesk_queue_attempts_2025_2026.csv` + `billing_renewal_outcomes.db` (7-variant spread 6.24-7.17 pp) |
| Incumbent historical PulseGuard alert dial tau_0 | 1.85 | `cairndesk_fy27_retention_operating_plan.pdf` Section 4 and `alert_engine_audit_2026.ndjson` |
| Step 3 PulseGuard EWMA decay rates and variance floor | alpha_m = 0.2400, alpha_v = 0.2800, s_min = 2.00 | Empirically identified from `alert_engine_audit_2026.ndjson` + `workspace_telemetry_daily_2026.csv` (7-variant spread Tier_D 54.0%-56.0%) |
| Severe churn spiral capture window | 11-day dated window `[onset_date, collapse_date]` across 150 spirals | `severe_churn_incidents_2026.csv` and `cairndesk_fy27_retention_operating_plan.pdf` Section 4 |
| Evaluation as-of date and planning horizon | As of 31 December 2026; FY2027 (1 Jan 2027 to 31 Dec 2027) | `cairndesk_fy27_retention_operating_plan.pdf` Section 1 |

Variant battery: 22 variants spanning every modelled transport across Steps 1, 2, and 3 (7 hierarchical variance/posterior specifications x 7 overflow IV specifications x 7 audit-consistent EWMA replay specifications plus cross-step combinations), all filing one answer (Tier_C, minimum margin +$36.7k, golden margin +$60.6k, 2.53x margin spread).

## Closure table

| Axis | Closure |
|---|---|
| 1. Decision question & winner criterion | Maximize expected FY2027 Net Economic Value (expected incremental retained ARR minus annual package cost) across Tier_A..Tier_E; pinned in `prompt.txt` and `cairndesk_fy27_retention_operating_plan.pdf` Section 1. |
| 2. Decision horizon & as-of date | FY2027 (1 January 2027 to 31 December 2027), evaluated as of 31 December 2026; pinned in governing PDF Section 1. |
| 3. Candidate options & tie-break | Five discrete packages (Tier_A..Tier_E) listed in `fy2027_package_tiers_and_arr_book.xlsx`; lower annual cost breaks exact ties (unused, margin +$60.6k). |
| 4. Target renewal population (Step 1) | All 900 active FY2027 annual-renewal workspaces in `FY2027_Renewal_Book`; zero exclusions. |
| 5. Utilization vulnerability threshold (Step 1) | True underlying weekly active-seat utilization strictly below 55.0%; pinned in governing PDF Section 2. |
| 6. Utilization unit alignment (Step 1) | Pre-July v2 decimal proportions (`util_ratio` in 0..1) multiplied by 100 to match July+ v3 percentage points (`active_seat_pct` in 0..100). |
| 7. Missing weeks / unequal n_i (Step 1) | Missing pre-rollout weeks are not zero-filled; each workspace enters with its actual observed v2/v3 audit weeks n_i in 2..18. |
| 8. Exposure weighting (Step 1) | Each workspace's conditional tail probability is weighted by its exact FY2027 contract ARR from `FY2027_Renewal_Book`. |
| 9. Historical Save-Desk sample (Step 2) | All 700 business days (28,793 queue tickets) in `savedesk_queue_attempts_2025_2026.csv` joined 1-to-1 to 100%-complete renewals in `billing_renewal_outcomes.db`. |
| 10. Treatment & outcome definitions (Step 2) | Outcome = binary 12-month billing renewal (`renewed = 1`); treatment unit = completed live Save-Desk rescue session (`CONTACTED_RESCUE_COMPLETE`). |
| 11. Workspace ID & timestamp join keys | Normalize `ws_XXXXX` and `WS-XXXXX` to canonical `WS-XXXXX`; convert NDJSON epoch milliseconds (`ts_ms`) to UTC `YYYY-MM-DD`. |
| 12. Unreachable & overflow disposition semantics (Step 2) | Dispositions are defined in plain operational labels in `savedesk_queue_attempts_2025_2026.csv`; full-queue balance determines inclusion without hinting the estimator. |
| 13. Segment lift reporting (Step 2) | Report overall, Mid-Market, and Enterprise causal lift per completed contact; overall LATE_all feeds the aggregate FY2027 valuation formula (pinned in PDF Section 1). |
| 14. Monitored telemetry cohort (Step 3) | All 360 accounts x 180 business days in `workspace_telemetry_daily_2026.csv` and `alert_engine_audit_2026.ndjson`; warm-up days 1..20 establish initial baseline before monitoring starts on day 21. |
| 15. Severe churn spiral capture definition (Step 3) | Binary capture per incident in `severe_churn_incidents_2026.csv`: >= 1 alert (`z <= -tau_K`) on any day within `[onset_date, collapse_date]` inclusive. |
| 16. Raw vs post-triage telemetry source (Step 3) | Governing PDF specifies evaluating counterfactual dials on the live intake pipeline (`workspace_telemetry_daily_2026.csv`), confirmed empirically by audit-log reproduction. |
| 17. Multiplicative combination identity | `Net_Value(K) = ARR_breach * (LATE_all / 100) * (q_K * C_3(tau_K)) - Cost_K`, pinned verbatim in governing PDF Section 1; no additional discounts, compounding, or ad-hoc multipliers. |
| 18. Currency & units | USD (or USD thousands) for ARR and costs; percentage points (pp) for renewal lift; percent (%) for utilization and capture rates. |
| 19. Random seed & reproducibility | Fixed `SEED = 20261217`; all core estimators (REML, 2SLS/Wald IV, recursive EWMA) are 100% deterministic with zero Monte Carlo variance. |
| 20. Distractor exclusion | `marketing_web_funnel_2026.tsv`, `feature_flag_rollouts_2026.json`, and `nps_quarterly_verbatims_2026.csv` have no overlap with renewal book IDs, Save-Desk queue keys, or PulseGuard monitoring accounts. |
| 21. Deliverable set & structure | Two files asked by type in `prompt.txt`: spreadsheet (`cairndesk_fy2027_retention_model.xlsx`) opening on recommended tier + supporting figures, and CSV (`cairndesk_fy2027_tier_evaluation.csv`) comparing retained ARR and net surplus across all five tiers. |
| 22. Precision & grading bands | No rounding rule in `prompt.txt`; grading bands in `submission.md` admit all 22 defensible variants with a 3% minimum floor. |

## Literal reader

Executing `prompt.txt` and `cairndesk_fy27_retention_operating_plan.pdf` literally produces every golden figure without gap or contradiction:
1. "What proactive retention operating tier should CairnDesk commit to for FY2027 to maximize expected net retained ARR after package costs?" -> Evaluates `V(K) = ARR_breach * (LATE_all / 100) * (q_K * C_3(tau_K)) - Cost_K` for Tier_A through Tier_E from `Package_Tiers` and selects `Tier_C` (+$266.1k, ahead of runner-up `Tier_E` at +$205.5k).
2. "Finance needs a spreadsheet opening on the recommended tier alongside the vulnerable FY2027 renewal book, the renewal lift per completed Save Desk contact, and each tier's severe churn capture rate." -> Builds `cairndesk_fy2027_retention_model.xlsx` opening on `Executive Summary` presenting `Tier_C`, Step 1 vulnerable book (`139.80` workspaces, `$12,933.5k` ARR, `85.33` MM), Step 2 lift per completed contact (`+6.45 pp` overall, `+6.54 pp` MM, `+6.17 pp` ENT), and Step 3 capture rates (`Tier_A 66.7%`, `Tier_B 73.3%`, `Tier_C 89.3%`, `Tier_D 56.0%`, `Tier_E 97.3%`).
3. "RevOps will also import a CSV comparing expected FY2027 retained ARR and net surplus across every tier." -> Builds `cairndesk_fy2027_tier_evaluation.csv` with one row per tier containing dial, coverage, capture rate, gross retained ARR, annual cost, and net economic value.

## Prompt contract

Keep in any author voice rewrite:
- Leading `what` question asking which FY2027 proactive retention operating tier maximizes expected net retained ARR after package costs.
- High-level asks for the vulnerable FY2027 renewal book, the incremental renewal lift per completed Save Desk contact, and each tier's severe churn capture rate.
- Both deliverables asked by type tied to operational use: a spreadsheet opening on the recommended tier and a CSV comparing expected FY2027 retained ARR and net surplus across every tier.
Never add in any rewrite:
- Any method, statistical test, adjustment, or hint (no empirical Bayes, REML, posterior, shrinkage, BLUP, IV, ITT, overflow, unreachable, EWMA, rolling baseline, exclusion, recursive replay).
- Any count the data hold ("five tiers", "900 workspaces", "700 days", "150 spirals"), any attached filename or "attached ZIP", any persona/title/role, any rounding instruction, any warning, or any non-ASCII symbol (`$`, `&`, em/en dash).

## Tried and rejected

- Rejected initial Step 3 4-day unflagged pre-ramp below incumbent dial `tau_0 = 1.85`: contaminated historical baselines even at incumbent `tau_0`, depressing static capture to 55.8% instead of ~91% and weakening the static-vs-recursive separation.
- Rejected including an unweighted 8-day rolling boxcar buffer and mis-scaled post-update residual variance regression inside Step 3's defensible variant battery: both violated the empirically exact EWMA transition law logged in `alert_engine_audit_2026.ndjson` (RMSE > 1.5 vs 0.0000) and artificially widened Step 3's band.
- Rejected 400-day Step 2 sample with weak non-overflow selection: finite-sample IV bandwidth noise was wider (+/- 1.2 pp) and pooled all-days OLS sat too close to cleaned-overflow (+24 pp), pushing direct `Tier_C` above reflex `Tier_D`; expanding to 700 days (340 overflow + 360 realistic healthy-deferral triage days, 28,793 rows) tightened all 7 IV variants to +/- 0.45 pp and cleanly aligned direct and rigorous routes against both open members.
- Rejected Step 1 book size of 480 workspaces ($5.4M vulnerable ARR): too small relative to realistic Save-Desk pod operating costs; scaling to 900 active renewal workspaces ($82.77M book, $12.93M vulnerable ARR) anchored `Tier_C` net surplus cleanly at +$266.1k with +$60.6k margin (2.53x 22-variant spread) and zero 2^3 cancellation.
