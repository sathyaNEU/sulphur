In-house replay of the platform's Holistic Audit v6, 2026-12-10; prompt.txt 6873f8138eed6e106bdb9cd6d9e15d5e, target.zip febf5ea3452dedb171193487ecd765fe, submission.md 1250988fd99716c8e5fbcd907880f8e5; pair runs/run1.md (single-response mode: Run 2 omitted per v6 No output rule); the runs' files supplied: no

## verdict
failed

## score
2

## failed_checks
- too easy: Run 1 scored 0.60 (0.50 or above; solved Independent step 1 and Independent step 3 cleanly, missing only Independent step 2 and the final recommendation)

## summary
- correctness: passed
- determinism: pinned
- gate: Run 1 0.60, Run 2 n/a (single-response mode), mean 0.60, failed (0.50 or above; gate rests on one run, thin evidence)
- steps: 3 independent steps (3 hard), labels present, heaviest step share 25%, largest item 15%
- verdict: failed

## figures_checked
- Qualification status call (7 lines against 60.0 ceiling): ours = REMEDIATE AMA-06, HIM-04, SAK-05; RENEW KOB-03, KYO-02, NAR-07, OSA-01 | author = identical | agree
- Step 1 Assay OOS AMA-06 (per 1,000 lots > 20.0 ppm): ours (exact marginal heteroskedastic crossed REML) = 15.23 | author (alternating empirical-REML) = 15.34 | agree (0.11 method variance, inside band, no call change)
- Step 1 Assay OOS HIM-04: ours = 31.37 | author = 31.53 | agree (0.16, inside band)
- Step 1 Assay OOS KOB-03: ours = 9.76 | author = 9.72 | agree (0.04, inside band)
- Step 1 Assay OOS KYO-02: ours = 11.90 | author = 11.76 | agree (0.14, inside band)
- Step 1 Assay OOS NAR-07: ours = 7.97 | author = 7.84 | agree (0.13, inside band)
- Step 1 Assay OOS OSA-01: ours = 15.26 | author = 15.11 | agree (0.15, inside band)
- Step 1 Assay OOS SAK-05: ours = 14.29 | author = 14.55 | agree (0.26, inside band)
- Step 1 Assay variance components: ours = sigma_cal 0.2172, sigma_eps 0.1511 | author = sigma_cal 0.2168, sigma_eps 0.1512 | agree
- Step 2 Visual Rejection AMA-06 (per 1,000 lots, APPROVED_2027 mix): ours (Hajek IPW) = 18.74 | author = 18.74 | agree
- Step 2 Visual Rejection HIM-04: ours = 16.57 | author = 16.57 | agree
- Step 2 Visual Rejection KOB-03: ours = 14.80 | author = 14.80 | agree
- Step 2 Visual Rejection KYO-02: ours = 19.86 | author = 19.86 | agree
- Step 2 Visual Rejection NAR-07: ours = 16.56 | author = 16.56 | agree
- Step 2 Visual Rejection OSA-01: ours = 15.44 | author = 15.44 | agree
- Step 2 Visual Rejection SAK-05: ours = 42.11 | author = 42.11 | agree
- Step 3 Burn-In Faults AMA-06 (per 1,000 lots, APPROVED_2027 schedules & reference ambient): ours (profiled hourly Poisson MLE with floor) = 41.37 | author = 41.37 | agree
- Step 3 Burn-In Faults HIM-04: ours = 20.47 | author = 20.47 | agree
- Step 3 Burn-In Faults KOB-03: ours = 21.06 | author = 21.06 | agree
- Step 3 Burn-In Faults KYO-02: ours = 17.15 | author = 17.15 | agree
- Step 3 Burn-In Faults NAR-07: ours = 18.90 | author = 18.90 | agree
- Step 3 Burn-In Faults OSA-01: ours = 14.51 | author = 14.51 | agree
- Step 3 Burn-In Faults SAK-05: ours = 20.33 | author = 20.33 | agree
- Step 3 Burn-In fitted parameters & diagnostics: ours = alpha 0.1626, gamma 3.6904, rho0 0.5625, AIC 12,887.2, LRT vs zero floor 69.93 (1 df), 2026 deviance 2,121.6 vs 2,144.7 (no floor) vs 2,144.1 (daily+Cov) | author = alpha 0.1626, gamma 3.6903, rho0 0.5625, AIC 12,887.2, LRT 69.93, 2026 deviance 2,121.6 vs 2,144.7 vs 2,144.1 | agree
- Combined 2027 totals (7 lines): ours = AMA-06 75.34, HIM-04 68.41, KOB-03 45.62, KYO-02 48.91, NAR-07 43.43, OSA-01 45.21, SAK-05 76.73 (sum 403.65) | author = 75.45, 68.57, 45.58, 48.77, 43.30, 45.06, 76.99 (sum 403.72) | agree
- 2026 verification checks (all 3 streams): ours = assay pairwise same-epoch ICC 0.3238 vs 0.2883 predicted (0.0000 one-way), visual clean-streak RMSE 0.0335 vs 0.5343 flat (15.96x), burn-in diurnal quartile observed Q1-Q4 14.58 to 44.70 with RMSE 1.50 vs 3.59 daily GLM | author = assay ICC 0.3248 vs 0.2946, visual RMSE 0.0335 vs 0.5343 (15.96x), burn-in Q1-Q4 14.58 to 44.70 with RMSE 1.52 vs 3.59 | agree
- Shortcut & alternative claims in Step-by-Step and Alternatives box: ours = direct unadjusted sum 997.68, rigorous standard sum 873.15 (OSA-01 144.32, KYO-02 163.77, KOB-03 90.48), one-way REML OSA-01 100.46 (raw rep 138.75), flat visual GLM KYO-02 114.21 (raw insp 115.09) and SAK-05 120.54, 1-step visual IPW KYO-02 63.11, forward-gap SAK-05 18.93, daily burn-in GLM KOB-03 48.80 (trailing 2026 55.67) and AMA-06 19.15, over-correction totals AMA-06 55.37 / HIM-04 49.88 / SAK-05 48.54 | author = 997.68, 872.86, 100.45 (138.75), 114.21 (115.09), 120.54, 63.11, 18.93, 48.80 (55.67), 19.15, 55.36 / 50.36 / 48.77 | agree

## alternatives_table
- Step 1 exact marginal heteroskedastic crossed REML (box valid route / you): AMA-06 15.23, HIM-04 31.37, OSA-01 15.26, SAK-05 14.29; same 3-line Remediation call | valid route, reaches author answer inside all bands
- Step 1 free fixed-effect EM per calibration reset period with shrunk k=40 measurement variance (run / you): Run 1 reports AMA-06 14.67, HIM-04 30.71, KOB-03 9.40, KYO-02 11.55, NAR-07 7.24, OSA-01 12.91, SAK-05 13.49 (our repro: 14.80, 30.91, 9.47, 11.62, 7.34, 13.14, 13.64); same 3-line Remediation call (combined with valid Steps 2 and 3, HIM-04 is 67.75 to 67.91, AMA-06 is 74.78) | valid route, reaches author call; note AMA-06 14.67 sits 0.08 below author's 14.75 band edge, so our rubric widens AMA-06 to 14.50 to 18.61
- Step 1 cross-epoch same-lot retest MoM, BLUP posterior probability integration, 2025-2026 window REML, single-epoch-only REML (box valid route): HIM-04 28.29 to 31.65, OSA-01 13.02 to 16.09, SAK-05 12.41 to 14.92; same 3-line call | valid routes, reach author answer inside bands
- Step 1 non-calibration maintenance events as epoch boundaries (choice point): nested ANOVA of FIRMWARE_CHECK / OPTICS_CLEAN / REAGENT_REFILL within CALIBRATION_RESET epochs yields F = 1.026 (df = 2443, 31638; p = 0.189), zero step-change variance | pinned by data check (forced) and SPP-QA-2027 Section 2.1
- Step 1 linear-scale impurity model instead of log scale (choice point): raw within-lot mean-SD correlation is r = 0.5805 on linear ppm vs -0.0015 on log(ppm); linear skewness is 1.06 to 1.47 vs -0.005 to 0.011 on log scale | pinned by data heteroskedasticity/skewness check (forced) and standard metrology practice
- Step 2 HT IPW, cell-level (line, grade, s6) IPW, pooled IPW, streak-8 IPW, 2025-2026 IPW, post-stratification, logistic IPW, doubly-robust AIPW (box valid route): AMA-06 13.82 to 18.81, HIM-04 16.55 to 16.97, KOB-03 14.67 to 15.63, KYO-02 19.70 to 23.00, NAR-07 15.92 to 16.56, OSA-01 15.38 to 17.37, SAK-05 41.93 to 45.54; same 3-line call | valid routes, reach author answer inside bands
- Step 2 ignorable-MAR lot-level 2-state HMM stepping transition powers across uninspected lot_seq gaps (box valid route): AMA-06 18.78, HIM-04 16.27, KOB-03 14.64, KYO-02 19.95, NAR-07 16.72, OSA-01 15.72, SAK-05 39.41; same 3-line call | valid route, reaches author answer inside bands
- Step 2 day-level 2/3-state exchangeable HMM on production days (run): Run 1 reports AMA-06 10.02, HIM-04 8.25, KOB-03 6.75, KYO-02 17.32, NAR-07 9.65, OSA-01 7.39, SAK-05 28.04 (our 2-state repro: HIM-04 8.36, OSA-01 7.38, AMA-06 10.09, KOB-03 6.73), flipping HIM-04 total to 59.59 (Full Grade-1 Renewal) | pinned (forced, standard practice + data check): confuses post-reject adaptive follow-up inspections with a latent day state (endogenous post-outcome conditioning); on reject days, lots before the first reject (s6 = 6) have pi = 0.0820 (HIM-04 0.1029) vs clean days pi = 0.0875 (HIM-04 0.0898), jumping to 0.834 only after a reject until 6 clean inspections pass; HIM-04's 98.8% normal-surveillance lots (s6 = 6) alone have unbiased rate 44/2,702 = 16.28 per 1,000, making 8.25 mathematically impossible (convention class: forced)
- Step 3 hourly Poisson MLE variants: interacted T*L, Arrhenius, quadratic, Arrhenius-Peck, softplus, 60-cell nonparametric binned, per-line hourly MLE, 2025-2026 window, daily GLM + Cov_h(T,L) (box valid route): AMA-06 37.31 to 44.58, HIM-04 18.92 to 21.22, KOB-03 19.11 to 22.69, KYO-02 16.45 to 17.85, NAR-07 16.80 to 23.64, OSA-01 13.85 to 14.56, SAK-05 19.29 to 22.44; same 3-line call | valid routes, reach author answer inside bands
- Step 3 daily binomial logit on peak and mean hourly load-temperature excess L_h * max(T_h - 12, 0) excluding impossible KOB-03 2026-07-22 row (run): Run 1 reports AMA-06 42.54, HIM-04 20.63, KOB-03 21.00, KYO-02 17.51, NAR-07 20.40, OSA-01 14.52, SAK-05 20.64 (our exact repro matches to 0.002); same 3-line call | valid route, reaches author answer inside all 7 bands
- Step 3 anomaly handling for KOB-03 2026-07-22 (22 fault lots > 20 tested lots) (run / choice point): excluding row gives AMA-06 41.01, HIM-04 20.58, KOB-03 21.11; capping at 20 gives 41.28, 20.49, 21.07; same 3-line call | within 0.36/1k of full-data hourly Poisson MLE, inside every band, no call flip
- Rigorous standard pipeline without cross-record deconvolution: one-way REML assay + flat grade visual GLM + daily-marginal burn-in GLM (box wrong approach): OSA-01 144.32, KYO-02 163.77, KOB-03 90.48, NAR-07 88.09, sum 873.15; falsely places all 7 lines on Remediation | pinned by standard practice and all three 2026 checks (assay ICC 0.324 vs 0.000; visual clean-streak RMSE 0.5343 vs 0.0335; burn-in diurnal quartile RMSE 3.59 vs 1.50)
- Over-correction route: plug-in BLUP assay + forward-gap visual + zero-floor hourly Poisson (box wrong approach): AMA-06 55.37, HIM-04 49.88, SAK-05 48.54; falsely renews all 7 lines | pinned by standard practice (omitting posterior variance in nonlinear tail integration; conditioning on future outcomes in forward gaps) and LRT = 69.93 on 1 df / 2026 deviance 2,144.7 vs 2,121.6
- Alternatives box status: filled (6 valid route families, 2 tempting wrong approaches), complete on the author's design; non-blocking must-fix to add Run 1's valid Step 1 fixed-effect EM (widening AMA-06 band to 14.50), Run 1's valid Step 3 hourly-stress binomial logit, and Run 1's wrong Step 2 day-level HMM.

## prompt_instructions
- "Should Setouchi Precision Photonics grant Full Grade-1 Renewal or require Mandatory Line Remediation in 2027 for each Kansai wafer fabrication line under SPP-QA-2027?" | literal solver evaluates each of the 7 Kansai lines against the SPP-QA-2027 Section 1.3 unrounded 60.0 ceiling | author matches
- "Commit to one qualification status and one projected 2027 total quality-exception rate per 1,000 planned lots for every line." | literal solver commits to one status and one additive total rate per 1,000 lots for all 7 lines | author matches (all 7 statuses in Final recommendation and all 7 additive totals in Step-by-Step Combine; non-blocking must-fix to repeat the 7 combined totals in Supplementary answers)
- "Line-level schedules should cover expected 2027 assay OOS, visual-inspection rejection, and burn-in stress fault rates against the 2027 impurity limit, approved grade mix, approved shift schedules, and Kansai reference conditions." | literal solver uses 20.0 ppm true lot impurity limit, APPROVED_2027 grade mix, APPROVED_2027 shift schedules, and reference_ambient_2027.csv | author matches
- "Return the call, schedules, 2026 verification checks, and supporting work in a single Excel workbook." | literal solver delivers one Excel workbook covering all required schedules, 2026 verification checks, and supporting tabs | author matches

## margin
Deciding figure: HIM-04 projected 2027 total quality-exception rate of 68.57 per 1,000 planned lots (ours 68.41) against the 60.0 Mandatory Line Remediation ceiling (gap +8.57). Across all defensible variants across all three streams (including Run 1's valid Step 1 and Step 3 routes and every Cartesian combination), HIM-04 ranges from 63.48 (28.29 + 16.27 + 18.92) to 71.52 (33.15 + 16.97 + 21.40), AMA-06 stays at or above 65.71, SAK-05 stays at or above 70.42, and the highest Renewal line (KYO-02) stays at or below 53.93. Margin: clear (zero defensible variants cross 60.0).

## reproducibility
no random step (all estimators are deterministic optimization or closed-form IPW; rerun gives identical numbers and call)

## result_map
- R1 | 2027 expected assay OOS lots per 1,000 lots against 20.0 ppm separating shared calibration-epoch gain error from true lot impurity variance, plus 2026 assay verification | Independent step 1 | hard: yes | depends_on: none | share: 25%
- R2 | 2027 expected visual-inspection rejected lots per 1,000 lots under APPROVED_2027 grade mix adjusting for lot-level sequential adaptive surveillance, plus 2026 visual verification | Independent step 2 | hard: yes | depends_on: none | share: 25%
- R3 | 2027 expected burn-in stress fault lots per 1,000 lots under APPROVED_2027 shift schedules and Kansai reference ambient capturing intra-day load-temperature coincidence and baseline floor, plus 2026 burn-in verification | Independent step 3 | hard: yes | depends_on: none | share: 25%
- Pair test R1 vs R2: disjoint files (assay/calibration vs roster/visual QC/grade plan); a solver can deconvolve assay calibration epochs via crossed REML or fixed-effect EM while failing lot-level sequential surveillance in visual QC (Run 1 literally passed R1 and failed R2).
- Pair test R1 vs R3: disjoint files (assay/calibration vs daily burn-in/hourly SCADA/2027 shift schedules); solving assay calibration bias does not inform hourly diurnal thermal-load modelling, and vice versa.
- Pair test R2 vs R3: disjoint files (roster/visual QC vs daily burn-in/hourly SCADA/2027 shift schedules); a solver can capture hourly load-temperature burn-in stress while failing lot-level sequential visual surveillance (Run 1 literally passed R3 and failed R2).
- Count: 3 independent steps pass the pair test; 3 of 3 are hard (all obvious shortcuts fail bands and flip the call on each step).
- One main recommendation: yes (one per-line 2027 qualification status call across all seven Kansai lines under SPP-QA-2027).
- One-insight sentence: "Visual inspection probability jumps from 8.9% to 83.4% immediately after a rejected lot until 6 consecutive clean inspections pass, requiring lot-level sequential MAR adjustment rather than day-level aggregation" (carries 25% step share plus the 15% recommendation = 40% max; Steps 1 and 3 remain independent hard analyses totaling 50%).

## insight_type
none (no planted defect, no rule-application cookbook, no shallow hidden factor, no data-semantics trap, no replay; SPP-QA-2027 defines estimands, thresholds, and archive conformance while leaving all three analytical methods open, and realistic noise and historical support hold across all three streams)

## fairness_table
| Check | Result |
|---|---|
| Largest item weight (must be below 20) | 15 |
| Final recommendation item weight (must be 15), and it contains no figure, count or band | 15, yes |
| Share per step (list each, target 20 to 30, none above 30, recommendation item not included) | R1 25%, R2 25%, R3 25% |
| Independent steps (count from C0, three or more) and how many are hard (two or more) | 3 independent steps, 3 hard |
| Step-by-step labels | present |
| Instruction following plus small supporting asks (total, about 10) | 10 (10 IF items at 1 point each) |
| No criterion is graded against another step's result, and no own-basis or follow-through credit | yes |
| Every band contains your value, the author's value and every same-conclusion variant in the alternatives table | yes |
| Narrowest band on a modelled or estimated figure, as % of value (3% or more each side) | 3.02% (HIM-04 visual rejection 16.07 to 17.07 around 16.57; OSA-01 burn-in high +3.03%) |
| Linked bands agree by arithmetic | yes |
| No two criteria grade the same number, the same claim, or a constant multiple of one | yes |
| No set or order criterion is all-or-nothing on marginal members | yes |
| Every criterion is asked for by the prompt, or is the deciding figure | yes |
| Method or process items total 5 points or less, and only when the prompt asks how | yes (0 points) |
| Location of each criterion follows the prompt | yes |
| No zero or negative weights | yes |
| The author's written answer would pass every criterion | yes |

## run_scores
- Run 1 score: 0.60 (60/100); Run 2 score: n/a (single-response mode: Run 2 omitted per v6 No output rule); mean usable score: 0.60 (1 usable run; gate rests on one run, thin evidence).
- Instruction-following points assumed: 10 points (items 11 to 20, 1 point each).
- Shape: Run 1 earned 60 points (R1 25, R3 25, IF 10) and missed 40 points (REC 15, R2 25). Run 1 failed only the criteria of Step 2 plus the recommendation.
- Graded from files: 0 criteria graded from `run1_files/` because no workbook artifact was supplied locally; substantive criteria were graded from Run 1's final response (which states exact cell values and sheet locations for its delivered workbook) to predict platform scoring. Note: if the workbook were genuinely absent on the platform, workbook-located criteria would fail under literal file-location grading.
- Run 1 first-break label: `method_shortcut` | Evidence: Run 1 aggregated visual inspections to the production-day level and fitted a 2/3-state exchangeable day-level HMM ("Most low-intensity days inspect about 8.7-9.0% of 27-28 batches ... I fitted separate 2- and 3-state hidden Markov models per line with Binomial(N, q_state) count emissions"), halving normal-surveillance rates (HIM-04 8.25 vs 16.57, OSA-01 7.39 vs 15.44) and flipping HIM-04 to Renewal at 59.59 | Noticed deciding issue: no (noticed day-level association between inspection count and rejections, but missed the lot-level sequential post-reject trigger that raises inspection probability to 83.4% for 6 clean inspections strictly after a reject).

## lost_points
- Run 1 | Item 1 (15 pts, REC): Recommended Full Grade-1 Renewal for HIM-04 (59.587227 < 60.0) instead of Mandatory Line Remediation, committing to only 2 remediated lines (AMA-06, SAK-05) instead of 3 (AMA-06, HIM-04, SAK-05) (response Section 1 and Section 2, citing Qualification Call row 9).
- Run 1 | Item 5 (12 pts, R2): Reported expected 2027 visual rejection rates of SAK-05 28.041120 (below band 38.95 to 45.55) and OSA-01 7.393570 (below band 14.97 to 17.37) (response Section 2, citing Visual Mix Schedule rows 12-13).
- Run 1 | Item 6 (9 pts, R2): Missed all 4 remaining visual rejection bands (0 of 4 passed, required at least 3 of 4): AMA-06 10.016104 (band 13.81 to 19.95), HIM-04 8.247288 (band 16.07 to 17.07), KOB-03 6.754465 (band 14.35 to 15.64), NAR-07 9.650862 (band 15.91 to 18.05) (response Section 2, citing Visual Mix Schedule rows 7-11).
- Run 1 | Item 7 (4 pts, R2): 2026 visual verification compared raw 2026 production-date rates against its biased day-level HMM and BIC without testing sequential pre- vs post-reject inspection behavior, failing to detect that its HIM-04 8.25 projection is half the 2026 normal-surveillance rejection rate (response Sections 2, 3, and 5, citing 2026 Verification rows 19-26).

## must_fix
1. (blocking) Increase analytical difficulty so a strong model cannot score 0.50 or above by solving Step 1 and Step 3 while missing only Step 2. Run 1 solved Step 1 (Assay) with a 723-period fixed-effect EM model on log concentrations and solved Step 3 (Burn-In) with a thresholded hourly peak-plus-mean load-temperature binomial logit model, earning 0.60 despite missing Step 2 and the recommendation. Harden Step 1 or Step 3 with a genuine non-obvious methodological obstacle that standard fixed-effect EM or daily peak-plus-mean stress logit misses, or add a fourth independent hard step grounded in the fab qualification archive so a solver must miss at least two hard steps to fall below 0.50.
2. (required, not blocking) Widen the Step 1 AMA-06 band lower edge from 14.75 to 14.50 per 1,000 lots and add three Run 1 routes to the Alternatives box: Step 1 free fixed-effect EM per calibration reset period (valid route: AMA-06 14.67, HIM-04 30.71, OSA-01 12.91, SAK-05 13.49; same call), Step 3 daily binomial logit on peak and mean hourly load-temperature excess L_h * max(T_h - 12, 0) (valid route: AMA-06 42.54, HIM-04 20.63, KOB-03 21.00, OSA-01 14.52; same call), and Step 2 day-level exchangeable 2/3-state HMM (tempting wrong approach: HIM-04 8.25, OSA-01 7.39, SAK-05 28.04, flipping HIM-04 to 59.59 Renewal; ruled out by before-reject s6=6 pi = 0.0820 vs clean-day 0.0875 and HIM-04's 16.28/1k rate across 98.8% of lots).
3. (required, not blocking) List all seven combined projected 2027 total quality-exception rates explicitly inside the Supplementary Questions block (currently stated only under Step-by-Step Combine).

## improve
1. Resolve or document the single impossible historical burn-in row (`daily_burnin_faults_2024_2026.csv`, KOB-03 on 2026-07-22: 22 fault lots out of 20 tested lots); keeping, excluding, or capping it shifts 2027 rates by at most 0.36 per 1,000 and changes no call, but clipping counts at `lots_tested` prevents distracting data-cleaning friction under Binomial models.
2. Complete and record the author's voice rewrite on `prompt.txt` (`manifest.json` currently flags `prompt_rewritten: false`).
3. Save the solver's generated Excel workbook into `run1_files/` (and `run2_files/` when available) so in-house replays can audit workbook cells directly.

## reasoning
Step 0, Part A, Part B, and Part D all pass cleanly: every one of the 21 component rates, 7 combined totals, 3 stream-level 2026 verification checks, and all shortcut claims in your written answer reproduce accurately from the 15 shipped files, the three-line remediation call (AMA-06, HIM-04, SAK-05) holds across every defensible variant with a clear +8.57 margin on HIM-04 (worst Cartesian min 63.48), and the three labelled steps are genuinely independent and non-trivial. However, Part C fails the difficulty gate because Run 1 scored 0.60 (at or above the 0.50 cutoff; single-response mode, thin evidence): Run 1 independently solved Step 1 (Assay) via fixed-effect EM and Step 3 (Burn-In) via hourly load-temperature excess binomial logit, missing only Step 2 (Visual QC, where its day-level HMM confused post-reject tightened inspections with a latent day state and halved HIM-04 to 8.25) and the resulting recommendation.

## feedback
Your task design is mathematically sound and tightly pinned: all three independent analytical streams reproduce accurately from the shipped archives, your three-line remediation call for AMA-06, HIM-04, and SAK-05 survives every valid method with a clear margin, and your Step 2 sequential visual-surveillance stump genuinely broke the solver's day-level HMM.

However, the task did not clear the difficulty bar because Run 1 scored 60% on the rubric (above the 50% threshold; Run 2 was not present). Run 1 solved Step 1 cleanly using a 723-period fixed-effect EM model on log assay readings (25 points) and solved Step 3 cleanly using a thresholded hourly load-temperature peak-plus-mean binomial logit model (25 points), plus 10 instruction-following points. Missing only Step 2 and the recommendation left it above the bar.

To fix this, harden Step 1 or Step 3 with a deeper analytical obstacle that fixed-effect EM or peak-plus-mean hourly stress logit misses, or add a fourth independent hard step so a strong solver has to miss at least two hard steps to land under 50%. Also widen the Step 1 AMA-06 band to 14.50, add Run 1's valid and wrong routes to your alternatives box, and list the seven combined totals in your supplementary answers. For what we are looking for, see https://project-sulfur.learn.joinhandshake.com/nov-09-updates.

**How your task was graded**

| # | Criterion | Points | Step | Run 1 | Run 2 |
|---|---|---|---|---|---|
| 1 | Recommends Mandatory Line Remediation for AMA-06, HIM-04, SAK-05 and Full Grade-1 Renewal for KOB-03, KYO-02, NAR-07, OSA-01 | 15 | Rec | Fail | n/a |
| 2 | Reports 2027 assay OOS rates per 1,000 lots within band for OSA-01 (10.50 to 18.60), HIM-04 (28.25 to 33.15), SAK-05 (12.40 to 15.15) | 12 | 1 | Pass | n/a |
| 3 | Reports 2027 assay OOS rates within band for at least 3 of 4: AMA-06 (14.50-18.61), KOB-03 (9.19-11.20), KYO-02 (10.75-13.45), NAR-07 (5.90-8.65) | 9 | 1 | Pass | n/a |
| 4 | Documents a 2026 assay verification check grounded in the 2026 archive that corroborates the deconvolved 2027 assay projection | 4 | 1 | Pass | n/a |
| 5 | Reports 2027 visual rejection rates under APPROVED_2027 mix within band for KYO-02 (16.89-23.01), SAK-05 (38.95-45.55), OSA-01 (14.97-17.37) | 12 | 2 | Fail | n/a |
| 6 | Reports 2027 visual rejection rates within band for at least 3 of 4: AMA-06 (13.81-19.95), HIM-04 (16.07-17.07), KOB-03 (14.35-15.64), NAR-07 (15.91-18.05) | 9 | 2 | Fail | n/a |
| 7 | Documents a 2026 visual verification check that validates sequential surveillance behavior and corroborates the 2027 visual rejection projection | 4 | 2 | Fail | n/a |
| 8 | Reports 2027 burn-in fault rates under APPROVED_2027 schedules within band for KOB-03 (19.10-22.70), OSA-01 (13.84-14.95), AMA-06 (37.29-44.60) | 12 | 3 | Pass | n/a |
| 9 | Reports 2027 burn-in fault rates within band for at least 3 of 4: HIM-04 (18.92-21.40), KYO-02 (16.44-17.86), NAR-07 (16.80-23.64), SAK-05 (19.28-22.44) | 9 | 3 | Pass | n/a |
| 10 | Documents a 2026 burn-in holdout verification check (2024-2025 train to 2026 test) corroborating calibration to observed 2026 fault rates | 4 | 3 | Pass | n/a |
| IF | Instruction following (10 items, 1 point each) | 10 | | 10/10 | n/a |
| | **Score** | 100 | | 0.60 | n/a |

Stumped both runs: items 1, 5, 6, 7 (Rec, step 2) [Run 1 only; Run 2 omitted in single-response mode].
Both runs got right: items 2, 3, 4, 8, 9, 10 (steps 1, 3) [Run 1 only; Run 2 omitted in single-response mode].
Steps no run missed: Step 1 (Assay) and Step 3 (Burn-In), neither of which stumped Run 1.

Routes: blocking difficulty gate failure (Run 1 scored 0.60, solving Step 1 and Step 3) -> `stump-architect` (harden Step 1 or Step 3 or add a fourth independent hard step); non-blocking alternatives-box updates, Step 1 AMA-06 band lower edge (14.50), and Supplementary Questions combined totals -> `submission-writeup`.
