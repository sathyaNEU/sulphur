<!-- Calibration replay, 2026-12-04: the determinism-judge in holistic mode, run blind in a scratch copy of architecture 5's first-pair cut (commit 04ba9cc: prompt.txt 9302eaac, target.zip cab943e8, the four graded blocks unchanged since READY e273c68; the pair is arch5_pair1_response_1.md and _2.md here). It was told not to open this folder or any other task folder, and nothing in its report draws on them. Compared with the platform's Holistic Audit v2 on the same cut (holistic_audit_v2_2026-11-22.md) in .claude/skills/determinism-check/references/holistic-calibration.md. The report below is the judge's, verbatim. -->

In-house replay of the platform's Holistic Audit v4, 2026-12-04; prompt.txt 9302eaac995f1c56f18fdb94152165b0, target.zip cab943e8c1cb33b4f317aa9202b97ec4, submission.md 0ea612ecd0e6af82b4921b1d6c736953; pair runs/run1.md (a8cd1ad3b38a4ab7802ea28c97c24775) and runs/run2.md (b5b524ee72b6708bc4cd2868a30dad8e); the runs' files supplied: no

**verdict:** failed

**score:** 2

**summary:**
- correctness: passed
- determinism: not_pinned
- rubric scores: Run 1 0.58, Run 2 0.46, mean 0.52, stumped passed (provisional until the fork is closed)
- depth: level 4 (DEEP)
- verdict: failed

**correctness:** passed

**figures_checked:**
- Assembly: 29,580 panel merchants (34,148 ids before the Tolka Pay map), 3,360,865 merchant-weeks, 2,473 manifest lines / 2,464 runs, 644 pairs: mine 29,580 / 34,148 / 3,360,865 / 2,464 / 644; author the same; agree
- Label revisions, points: mine 9.987; author 9.98; agree (rounding)
- Retunes, points: mine 4.473; author 4.47; agree
- Training data, points (bootstrap net of replicate seed part, window overlap c(1/N1+1/N2-2S/N1N2)): mine 6.615; author 6.62; agree
- Optimisation noise, points (gap curve b h + A(1-p^h), A(1-p^2) = replicate MS, gaps 1 to 26, 1/MS^2 weights, settled weeks): mine 6.89 (p 0.79 to 0.95); author 6.89; agree
- Feature releases, points (roadmap, pinned weeks netted by the lag model): mine 6.60; author 6.65; disagree (non-decisive, inside the author's band)
- Pinned-view share of 2027 retrains (52 pair refreshes, lag model): mine 55.8; author 55.0; disagree (non-decisive, inside band; the author's slip of 1.21 weeks reproduces at 1.214)
- Shares of model-side movement (labels / noise / releases / training / retunes): mine 39.1 / 18.6 / 17.3 / 17.1 / 7.8; author 39.1 / 18.6 / 17.3 / 17.2 / 7.8; agree
- Merchants' own share of all movement: mine 43.24 (the three 2026 closed pairs, section 5.2); author 43.9 (43.7 on the three pairs); disagree (non-decisive, inside band)
- Tier changes 2027: mine 13.93 (family rates scaled by root of movement) and 13.64 (per-pair Gaussian on the 21 Sep 2026 panel); author 14.0; agree
- Tier changes with plan and escalation sources removed: mine 9.62 (scaled) and 9.46 (Gaussian); author 9.7; agree
- Shortcut figures the author states: training face value 15.73 (author 15.72), noise fresh once 3.57, noise 13 replicate variances 12.87, free fit 8.77 implying replicate 17.44, line through gaps 8 to 26 5.96, releases 4.00 on planned weeks and 4.46 on completed dates, pinned 90.9 / 87.1, settled-week MS(13) 509.15 and MS(1) 42.34: all reproduce

**mismatches:** three small disagreements, none of which changes the recommendation. Releases 6.60 against 6.65 and pinned share 55.8 against 55.0 come from lag-model details: I rounded the slip to 2 refreshes and measured lag from the refresh after completion, while the author used 1.21 and the ISO week of completion. Both values sit inside the author's bands, and the data support either. Own share 43.24 against 43.9 is three closed pairs against every thirteen-week gap of the settled weeks; my three-pair figure is 0.5 under the author's stated 43.7. Inside band. Band notes: the per-pair Gaussian tier route (the one both runs used, validated on 2026 to within 0.04 pp) gives 13.64, just under the author's 13.7 floor; the pooled-median take-up lag gives a pinned share of 60.16, just over the author's 60.0 top, and the calendar-2027 scope gives 57.6 to 62.1 under the lag variants. All are band notes, not errors.

**decision_reproduces:** yes (on the author's reading of pinned views)

**determinism:** not_pinned

**unpinned_forks:**
- What a pinned feature view does to a roadmap release. The author's rule: a release moves a family's scores only in the weeks it is not on pinned views. The rival reading is that pinned views do not take releases out of the year. Under it, every roadmap release moves its families when filed, or it lands when the pin is moved, which gives the same annual mean-square. Computed from the release shadows and the roadmap's 24 releases, that gives feature releases 10.27 points (pairs 10.31, 10.18, 9.61, 10.94), so feature releases go to **escalation**, not a remediation plan. The linked figures move too: releases 33.3 per cent of model-side movement, labels 31.5, merchants' own share 38.05 (outside the author's 41.9 to 46.7), tier changes 14.90 scaled or 14.59 Gaussian. The reduced figure is unchanged at 9.62 or 9.46. Both runs used this reading and reported 10.27 exactly. The pack says nothing on the mechanism: the only text is the calendar title "Pinned feature views for training and scoring", and all 2,464 manifest runs, the instrument shadows included, run on `feature_views: live`, so no shipped figure can show the interaction. NO PIN FOUND.
- Giveaway files: none.

**convention_check:**
- Feature releases not netted for pinned views (both runs 10.27, escalation): **unstated**. The author relies on "a roadmap release moves a family's scores only in the weeks it is not on pinned views", which is in no file. Lines that support the runs: standard section 2.1, "The assessment year's feature releases are the feature platform's roadmap for that year as filed", with the roadmap listing `model_families_touched` for releases in weeks after each family's planned pin; and section 1.2, a release is "a change to a feature group a family's model reads". The runs justified their reading from the pack. Run 1: "no pinned-view instrument exists in the filed 2026 record, so no defensible effect size is available". Run 2: "PC-26-058 files a change, not a measured source-movement delta". The fork decides a placement, so it makes determinism not_pinned.
- Pinned-view share taken at the calendar's planned weeks (both runs 92.86, calendar 2027): **forced**. The prompt asks what "will run" on pinned views. The calendar's planned_week is "The ISO week the change is planned". In the manifests, the 42 past family rollouts of PC-24-031, PC-24-047 and PC-25-012 were first used 2.7 to 30.7 weeks after completion (median 13.4). None was in use in its planned week, completion ran 1.21 weeks after plan, and lag rises with custom training components (median 4 weeks with none, 26 with five). A face-value read is refuted as a forecast. Scope note: calendar 2027 (4 Jan to 27 Dec) against the four pairs' refreshes (28 Dec 2026 to 20 Dec 2027) moves the lag-model share by about 1.8 points, inside a fair band.

**run_scores:**
- Run 1 0.58, Run 2 0.46, mean 0.52, usable runs 2
- stumped: passed (provisional: the release fork is banded both ways until it is pinned)
- instruction-following points assumed: 6 per run
- criteria graded from the runs' files: none (no files saved; both graded from the response alone)

**lost_points:**
- Run 1:
  - Placement call, 17: escalates optimisation noise ("Optimisation noise 12.87 points ... escalation") where the record puts it in a remediation plan.
  - Optimisation noise points, 12: 12.87, outside 5.9 to 7.5. It is 13 refreshes each adding a full replicate-pair variance (sqrt(13 x 12.74)).
  - Pinned-view share, 13: 92.86 (676 of 728), the calendar's planned weeks taken at face value, outside 53 to 62.5.
- Run 2:
  - Placement call, 17: optimisation noise and training data on monitor ("no source lands in Remediation plan").
  - Optimisation noise points, 12: 3.57, one replicate-pair variance carried once per pair, outside 5.9 to 7.5.
  - Training data points, 12: 4.77, outside 6.3 to 7.5. The figure equals the square root of half the gross window-turnover mean-square (4.78 in code). Its stated formula, half of MS x (added + dropped)/N, works out to the full MS x T/N, so its arithmetic cannot be pinned from the response.
  - Pinned-view share, 13: 92.8571, calendar planned weeks at face value, outside 53 to 62.5.

**deciding_step:** Each 2027 source's movement between quarter-end snapshots must be built from instruments that measure something else. The replicate pairs measure one refit's fresh noise, which persists through warm starts (the gap curve). The bootstrap pairs measure a whole-window resample, while snapshot pairs turn over thirteen weeks of rows. The calendar's pinned-view weeks are a plan that past rollouts ran well behind. The placement of feature releases also rests on an unpinned reading of what pinned views do to a release.

**decisive_steps:**
- Optimisation-noise persistence (CC2): decisive. Shortcuts 3.57 (fresh once, monitor) and 12.87 (13 replicate variances, escalation) against 6.89 (plan). Sweep: 20, 26 or 30 gaps, weighted or flat, all 6.85 to 7.00. Window starts: 13 weeks after the last cold retrain with no floor 6.87 weighted and 6.15 flat (the author's 6.15 reproduces); first warm retrain 6.39 weighted and 6.57 flat; 2026 only 6.38; settled weeks to 21 Sep 2026 7.13; the earlier load kept on the re-sent dates 6.85. The whole record from July 2024 gives 4.72, but it fits warm-start persistence across each family's cold-start weeks (503 production runs with warm_start false, the last of them between Nov 2024 and Aug 2025), where no weights carry, so the manifests rule it out. Line through gaps 8 to 26 5.96. Free fit 8.77, refuted by its implied replicate 17.44 against 12.74 measured. The fresh-once route predicts MS(1) 50.93 against the record's 42.34, and its 12.74 floor shows nowhere (2MS(1)-MS(2) = 0.71). A line through the origin fits every family 10 to 50 times worse than the best p, and the curve's bend tracks replicate variance across families (r 0.92; t 2.24 net of slope). Run 1 wrong, Run 2 wrong.
- Training-data window turnover (CC1): decisive. Face value 15.73 (escalation) against 6.62 (plan). Gross 6.76, Dec 2027 book 6.54, latest bootstrap week 6.60. The half-scaled route gives 4.78 (monitor). Run 1 right (6.75), Run 2 wrong (4.77).
- Pinned-view take-up forecast (CC3): decisive for its requested figure. Planned weeks 90.9 (pair weeks) or 92.86 (calendar year) against 55.0. Lag-model variants 55.8 to 60.2 on pair weeks, 57.6 to 62.1 on calendar 2027. It moves the release placement only under the unpinned netting rule. Run 1 wrong, Run 2 wrong.
- Feature-release netting under pinned views: an unpinned reading, not a step (10.27 against 6.65). Both runs took the rival.
- Label revisions and retunes: routine (every route lands 9.99 and 4.47). Both runs right.
- Merchants' own share and the source shares: routine given the sources (sections 5.1 and 5.2 define them). Both pass with error carried forward.
- Tier changes and the counterfactual: routine modelling, robust (13.6 to 14.9 all routes). Both runs right, the counterfactual on their own placements.

**rule_application:** clear. The standard defines the metric, the bands, the shares and the covenant test. It leaves to the analyst how each instrument maps to a 13-week snapshot movement and how the pinned weeks are forecast.

**one_thing_flip:** none among the decisive steps. The release placement's dependence on one reading of "pinned feature views" is reported under determinism.

**hidden_factor:**
- Noise persistence across warm-started refits: constructed (a fictional organisation, generated record). The persistence differs by family (0.79 to 0.95) and the bend scales with each family's replicate variance. Only in the deciding units: no, it runs through all 14 families. Detection: modelling (gap-curve fit). Fix: modelling. clear.
- Rollout lag rising with custom training components: constructed. Medians run 4, 9.7, 13.1, 15.1 and 26 weeks for 0, 1, 2, 3 and 5 components, with log-scale spread 0.40. Only in the deciding units: no, all families on three past changes. Detection: targeted query (calendar against the manifests' first use). Fix: modelling (lag model with spread). clear.

**sub_results:**
- S1, retune and label-revision movement from their shadow and freeze pairs: hard no; checkable yes; areas 3, 11; items: labels 9.98, retunes 4.47
- S2, training-data movement from bootstrap pairs and window turnover: hard yes; checkable yes; areas 4, 7, 10; items: training 6.62 (CC1)
- S3, optimisation-noise persistence fitted on the panel's gap curve: hard yes; checkable yes; areas 7, 8, 12; items: noise 6.89 (CC2)
- S4, pinned-view take-up forecast from past rollouts: hard yes; checkable yes; areas 6, 8, 10; items: pinned share 55.0 (CC3)
- S5, feature-release movement over the roadmap and the pinned weeks: hard no (follows S4 and the reading); checkable yes; areas 11, 13; items: releases 6.65
- S6, merchants' own change and the model-side shares: hard no; checkable yes; areas 3, 11; items: own share 43.9, the five shares
- S7, the placements: hard no; checkable yes; area 13; items: the recommendation
- S8, tier-change expectation and counterfactual: hard no; checkable yes; areas 7, 10, 14; items: 14.0, 9.7

**run_losses (Run 1, the stronger run):**
- Placement call, S3, cascade
- Optimisation noise points, S3, own
- Pinned-view share, S4, own

**loss_concentration:** S3; 29 of 42 points lost; 0.69; moderate (information only)

**test_time_scaling:** scales. A quick pass lands labels, retunes and the tier figures, then reads the instruments at face value (training 15.73 escalation, noise 3.57, the calendar's pinned weeks). A careful afternoon adds the window turnover for training. Only sustained work fits the noise persistence on the gap curve and forecasts the pinned-view take-up from past rollouts.

**depth_tier:** DEEP

**depth_flag:** none. Run 1's losses sit on two sub-results (S3 and S4), and Run 2's spread across S2, S3 and S4.

**analysis_type:** Forecasting & Predictive. **answer_shape:** a placement per source with its movement, shares and two covenant projections. **difficulty_profile:** measurement and modelling (instruments mapped to the estimand, persistence fitted, take-up forecast). **data_modality:** tabular panel and manifests (CSV, JSONL, XLSX) with two PDF documents.

**run_first_break:**
- Run 1: method_shortcut; noticed yes; "noise and training are treated as accruing per refresh ... If noise in fact mean-reverts strongly rather than accumulating, its points ... would fall ... I flag this as the least directly identified dynamic" (12.87 = sqrt(13 x 12.74), reproduced).
- Run 2: method_shortcut; noticed yes; "Endpoint noise is carried once per pair, not multiplied by 13" (3.57 = sqrt(12.74), reproduced). Its training miss (4.77) cannot be pinned from its stated formula.

**recommendations:**
- must_fix:
  1. Pin, in business wording, what pinned feature views do to a feature platform release. Put it in the platform change calendar (the change description or the Legend), the 2027 roadmap or the prompt. For example: "While a family's training and scoring run on pinned feature views, feature platform releases are not applied to it." Also say whether a release held out by a pin reaches the family later in 2027 or not at all, because that is a second reading under the same rule (a release that lands later gives about 10.27 again). Without this, feature releases sit at 6.65 (plan) on your reading and 10.27 (escalation) on the reading both runs took.
- improve:
  1. Widen the pinned-view share band to admit the pooled-median lag (60.2) and the calendar-2027 scope (57.6 to 62.1), or state in the prompt that 2027's retrains are the refreshes of the four snapshot pairs.
  2. Lower the floor of the 2027 tier-change band to 13.5: the per-pair Gaussian route on the 21 Sep 2026 panel gives 13.64 with your own variances.
  3. State label revisions as 9.99 (9.987 in code).

**reasoning:** Step 0 passes: the golden is complete and the pack is this task's. Every deciding figure reproduces from the shipped files, often to the second decimal. That covers the assembly counts, the instrument mean-squares, the window-overlap training figure (6.62), the constrained gap-curve noise figure (6.89, p 0.79 to 0.95) and the lag-model pinned share (55.8 against 55.0). I verified the shortcut figures the Final Recommendation and the deciding steps rest on: 15.72, 3.57, 12.87, 8.77 and 17.44, 5.96, 6.15, 4.00, 4.46, 90.9, 87.1, 50.92 and 42.34. I did not compute the author's 9.67; the as-it-stands 14.2, 62.5 and 473.11; 49.2 and 39.2; check 7's 279.06, 270.43 and 42.23; the reflex tier 13.6 and 6.9; or the leave-one-out back-test. None of them can move a verdict that already fails on determinism. Determinism fails on one decision point. The author removes a release's movement in the weeks a family is on pinned views, but nothing in the pack states that pinning holds a release out, and no run in the record was ever on pinned views. Both runs declined to net and filed 10.27, escalation, and section 2.1 makes the year's releases the roadmap as filed. The two runs' noise and pinned-share readings are ruled out by computed figures: the gap curve's missing floor, its bend tracking replicate variance, and past rollouts running months behind plan. Run 2's training halving is unexplained by its own formula. The rubric, banded both ways on the fork with error carried forward, scores 0.58 and 0.46 (mean 0.52), provisional. Depth is level 4: noise persistence, training turnover and the take-up forecast are each hard, each move a requested figure, and the runs lost on noise in opposite directions.

**feedback:** Your task asks for real modelling in several places. The warm-start noise has to be fitted from the score history, the training-data figure has to come from window turnover rather than the bootstrap's face value, and the pinned-view share has to be forecast from how past platform changes actually rolled out. Both responses lost points on those steps, and your figures reproduce. The problem is the feature-release placement. Your answer removes a release's movement in the weeks a family is on pinned views, but no file says that pinned views hold a release out. The calendar only names the change "Pinned feature views for training and scoring", and every run in the manifests is on live views. Both responses kept all 24 roadmap releases and filed 10.27 points, escalation, against your 6.65, a remediation plan. The standard's section 2.1 supports them: the year's releases are the roadmap as filed. Add one business-wording sentence to the calendar, the roadmap or the prompt saying what happens to a release while a family is pinned. Also say whether a held release reaches the family later in the year. Then the placement is forced. For what we are looking for, see https://project-sulfur.learn.joinhandshake.com/nov-09-updates.

Routes: must_fix 1 (the pinned-view release pin, a pack or prompt change) through `/fix-determinism`; improve 1 to 3 (the pinned-share and tier bands, the label rounding) in the blocks through `submission-writeup`.
