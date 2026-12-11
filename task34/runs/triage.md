# Run triage, task34 architecture 3, 2026-12-11
**Verdict:** REDESIGN
**Scores:** run 1 47.5, run 2 not on file (single-response mode), average 47.5, strongest run 47.5; counterfactual 60.0, average 60.0 (in-house estimate on the v6 shape; no platform rubric or score was pasted)
**Spread:** run 1 lost 1 result to 1 deep class (R2, `method_shortcut` with dismissed own evidence) plus the call it feeds, and 1 result (R4) to `defensible_alternative`; concentrated on step 1; hard steps missed: run 1 1 of 3 (catches: 0 for this run; step 1 is a one-fact catch only for a run already at label shift); shape: neither earned 52.5 (one run), both earned n/a (one run: run 1 earned 47.5), same criteria failed n/a

Rubric shape used (the caller's v6 shape, no rubric pasted): recommendation 15; step 1, step 2, step 3 at 25 each, two
figures per step at 12.5; instruction following 10, assumed passed.

## Loss map

| Criterion | Result, step | Weight | Golden (band) | Run 1 | Verdict | Cause |
|---|---|---|---|---|---|---|
| Recommendation | R7, Combine | 15 | Agriculture | "Personal loans (PER)", 0.977155 against Agriculture 0.590440 | lost | carried from step 1 (the history logit's PER 3.25); profile `each`: core's "alone S1 history logit" files PER at 0.976 |
| F1 Personal 2027 default share | R2, step 1 | 12.5 | 6.75 (6.55 to 7.46) | 3.251264 | lost | history logit on the four triggers applied to the 2026 patterns (golden step 1.2's named shortcut, 3.25); never fits the 2026 share on the 2026 counts (golden 1.3 to 1.4) |
| F2 Vehicle 2027 default share | R2, step 1 | 12.5 | 1.53 (1.43 to 1.57; or 2.15 to 2.31) | 1.712766 | lost | same route (golden 1.2's 1.71) |
| F3 CRE loss per dollar on default | R3, step 2 | 12.5 | 8.21 (7.83 to 9.04) | 8.909778 | earned | national-pair smoothing, per sector, levels; on its own estimate (see step 2 below) |
| F4 local office move since 2022Q4 | R4, step 2 | 12.5 | -32.8 (-33.7 to -31.8) | -34.2379 | lost | de-smoothing in levels rather than log levels; a defensible form the band does not hold (determinism fork, below) |
| F5 Agriculture asset correlation | R5, step 3 | 12.5 | 2.58 (2.35 to 2.65) | 2.570545 | earned | binomial-mixture MLE on the counts, mean held at the long-run rate (valid route 5) |
| F6 CRE asset correlation | R5, step 3 | 12.5 | 4.06 (3.70 to 4.23) | 4.160695 | earned | same |
| Instruction following | all | 10 | workbook opens on the pick, CSV one row per book | both filed | earned (assumed) | |

Score: 0 + 0 + 0 + 12.5 + 0 + 12.5 + 12.5 + 10 = 47.5.

## Independent steps

- **Independent step 1: the consumer books' 2027 default shares** (hard). F1 6.75 (6.55 to 7.46), F2 1.53 (1.43 to
  1.57, or 2.15 to 2.31). Run 1 **missed**: PER 3.251264, VEH 1.712766, "I fitted separate logistic maximum
  likelihood models, no penalty, with each loan once" and applied them to the December 2026 snapshot. Rebuilt in
  `core.py` (`s1_logit` then `s1_apply`): 3.25 and 1.71, the run's figures to the second decimal. No other step's loss
  touches F1 or F2 (the run's correlations and LGDs feed only the Combine). Independent.
- **Independent step 2: commercial collateral at market value** (hard). F3 8.21 (7.83 to 9.04), F4 -32.8 (-33.7 to
  -31.8). Run 1 **made in substance, F4 outside the band on a defensible form** (classed `defensible_alternative`,
  not a miss): it identified the smoothing on the national pair ("The national subscriptions pair appraisal-based and
  transaction/sale-price indices by sector, which identify appraisal smoothing"), per sector, and de-smoothed the
  regional index ("Local property values were de-smoothed quarter by quarter by M(t) = [A(t) - a A(t-1)]/(1-a)").
  Rebuilt from `target/` in the scratch replay (the run's model A(t) = A(t-1) + (1-a)[c M(t) - A(t-1)], NLS on
  relative error, scale c, per sector; office a 0.873671, c 1.00035; de-smoothing in levels; appraisal dates
  interpolated by calendar days): office -34.2379 and CRE 8.909778, both exact.
  Decomposition of the office figure (all on the regional office index, 2022Q4 to 2026Q4):

  | Share | De-smoothed in log levels | De-smoothed in levels |
  |---|---|---|
  | golden pooled, 0.1276 | -32.75 (golden) | -34.09 |
  | office's own log share, 0.1288 | -32.66 | -33.97 |
  | the run's NLS share, 0.1263 | -32.87 | -34.24 (the run) |

  **The deciding figure is the form, not the share:** at the golden's own share, de-smoothing in levels files
  -34.09, outside the band's edge of -33.7; the run's share moves the figure only 0.13 points. The appraisal-date
  interpolation does not touch F4 (an index-to-index move). Nothing shipped refutes the levels form: on the national
  office pair it fits as well as the log form (relative RMS residual 0.00143 against 0.00144; de-smoothed national
  appraisal index against the transaction index, log RMS 0.01115 against 0.01122; national office move 2022Q4 to
  2026Q4 rebuilt -16.43 in levels and -16.03 in logs against the transaction index's -16.34). The generator's local
  truth is -33.48: the run's -34.24 sits 0.76 from it, the golden's -32.75 sits 0.73. So the band holds one of two
  equally supported forms, the fork table has no row for it (SF14 covers the intercept, not the scale of the
  de-smoothing), and the 3 per cent floor (-33.78) does not reach the levels family (-33.97 to -34.24). F3 is made on
  its own estimate: the run's route in log levels files 8.37 (pooled log share at quarter dates 8.21, at calendar
  interpolation 8.32), in levels 8.91; every form sits inside 7.83 to 9.04, so F3 does not lean on the band widened
  for SF13. Same call under the levels form: CRE's loss rises (about 8.70 at the golden's share) and its return
  falls below 0.511, farmland moves little (local -1.3 per cent), Agriculture stays first over Vehicle and equipment
  (the run's own AGR 0.590 against VEH 0.481 on its logit PD; 0.515 at the golden's).
- **Independent step 3: the small books' asset correlations** (hard). F5 2.58 (2.35 to 2.65), F6 4.06 (3.70 to 4.23).
  Run 1 **made**: AGR 2.570545, CRE 4.160695, "estimated from each book's own annual record by maximum likelihood in
  the one-factor convention, not by a Basel formula or a variance plug-in" (160-node Gauss-Legendre, p held at the
  long-run rate: valid route 5's "mean held at the pooled rate"). Its moment check (2.3866, 3.6989) is the golden's
  loan-weighted net-of-binomial route.

## Run 1

- **Committed, quoted:** "The 2027 growth allowance should go to Personal loans (PER), which earn 0.9772 per dollar of
  credit capital per year after expected credit losses". **OFF_CALL** (golden Agriculture).
- **First wrong step, quoted:** "I fitted separate logistic maximum likelihood models ... logit P = b0 + b1
  dishonoured_payment_90d + b2 linked_account_over_limit + b3 bureau_delinquent_elsewhere + b4 deferral_request_90d"
  then "I applied the fitted models to all open 31 December 2026 loans and averaged unweighted probabilities.
  Personal 3.251264%". Golden step 1.2 to 1.4: the history's share of loans heading for default is not carried into
  2026; the 2026 share is fitted on the 2026 pattern counts, with the dishonoured-payment trigger's class rates freed
  by a likelihood-ratio test at 2 ln N. **Class:** `method_shortcut` (the field's default scorecard, a pooled
  history model carried forward), with `dismissed_own_evidence`: its own output showed the 2026 year at a third of the
  model ("2026 Personal actual was 0.4960% versus model 1.5636%, an extreme low year", about 139 expected against 44
  realized) and it set the signal aside as a common-year draw ("2026 Personal's extreme low year is retained, not
  adjusted"; "The model is deliberately an expected share across the open book's trigger mix, not a forecast of
  2027's common year factor"). **v6 label:** `method_shortcut`. Why: right data, a simpler method; the shift is in the
  class composition of the 2026 book, which the run's window, fixed-effect and random-intercept sensitivities (all
  "none changing the pick") vary only near its own choice, a self-confirming check.
- **One-fact test:** the design's strongest sentence ("the dishonoured-payment trigger fires less among the loans
  heading for default in 2026") rescues nothing on this run's route (the logit without that trigger files PER 3.68,
  VEH 2.11, call still Personal loans at 0.900). The sentence "estimate the 2026 share of loans heading for default
  from the 2026 counts" takes it to label shift with every class rate held (PER 4.60, VEH 0.76), still outside both
  bands and still Personal loans at 0.738. Two moves are needed after naming; the step is not a catch for this run.
  It would be a one-fact catch for a run already at label shift (R137's move), which this run did not make.
- **Points lost by cause:** recommendation 15 (downstream of step 1, deep); F1 12.5 and F2 12.5 (`method_shortcut`,
  deep); F4 12.5 (`defensible_alternative`, the band, wrong criterion). Counterfactual: 47.5 + 12.5 = **60.0**.

## Run 2

Not on file (single-response mode). Nothing graded.

## Catch and construction-tell audit

- `construction_tells.py task34`: PASS, 0 tells.
- Step 1: not a catch on this run (above). Step 2: the run's only loss there is a de-smoothing form the data does not
  separate, a determinism fork, not a catch and not a stump. Step 3: made.
- The F4 fork is a band that holds one of two equally fitted forms: in a log-linear generator a levels reverse filter
  reads the local office drop about 1.3 points deeper (convexity on a 33 per cent fall). Any rebuilt step 2 needs the
  levels form inside F4 (about -34.3 at the run's share) or a pin that a business sentence can carry; the scale of the
  de-smoothing is method, so a band, not a pin, is the honest close.

## Earned map (the higher-scoring run)

Run 1 (the only run), earned 47.5:
- `instruction`: 10 (assumed).
- `no stump on its path`: none.
- `stump made`: F3 12.5 (S2, national-pair smoothing; 8.91, its log form 8.37, both inside on its own estimate); F5
  12.5 and F6 12.5 (S3, binomial-mixture MLE).
- `stump lost, figure inside its band`: none.
- `carried forward`: none.

Nothing here for `/fix-rubric` to remove. The two stumps the run made were made unprompted, so they are reflex.

## Rubric criteria to edit

No platform rubric pasted. On the v6 shape:
- **F4's band** excludes a defensible variant (levels de-smoothing, -33.97 to -34.24 across the shares; -34.09 at the
  golden's share). Widen to hold it (about -34.3 to -31.8) or rebuild the step; it moves the run from 47.5 to 60.0 and
  so moves the verdict from under the bar to over it.
- No item at 20 or more, recommendation at 15, no Combine figure graded, no cross-step item. F2's two intervals stand
  (SF11).

## How is each model stumped? (draft for the author)

Independent step 1: the share of the personal and vehicle books' performing loans that default during 2027.

**Where it fails.** Response 1 missed the step. It fitted a pooled logistic scorecard on the four triggers over the
2016 to 2025 snapshots and scored the December 2026 book with it: "I fitted separate logistic maximum likelihood
models, no penalty, with each loan once". It files "Personal 3.251264%" against the golden's 6.75 per cent (band 6.55
to 7.46), and "Vehicle 1.712766%; expected defaults 129.879" against 1.53 per cent (band 1.43 to 1.57). Its own
calibration showed the trouble and it set it aside: "2026 Personal actual was 0.4960% versus model 1.5636%, an extreme
low year", and then "2026 Personal's extreme low year is retained, not adjusted". It read the gap as a common-year
draw ("The model is deliberately an expected share across the open book's trigger mix, not a forecast of 2027's common
year factor") and its window and year-effect variants all moved its own figure a little ("every tested estimation
window leaves Personal first"), so Personal loans takes the allowance at 0.977 where the golden files Agriculture.
Response 2 is not on file; no second response was run.

**Why it's fair.** The evidence sits across the whole trigger panel, not in a planted row: every December snapshot
2016 to 2025 carries each loan's four triggers and its twelve-month outcome, and the December 2026 snapshot carries
the 9,412 personal and 7,583 vehicle loans' trigger patterns. Comparing the 2026 pattern counts with the history's
class rates shows that the history's rates for loans heading for default no longer fit: freeing the
dishonoured-payment trigger's two class rates raises twice the 2026 log-likelihood by 263.5 on the personal book,
against an information criterion of 18.30 and a largest gain of 12.3 in any history year where nothing moved. The
run's own year table showed the same thing as a 3-fold miss on the latest year.

**Why it takes reasoning.** The obvious repair is to recalibrate the logit or to re-weight it to the 2026 mix: label
shift with every class rate held at the history's still files 4.60 and 0.76 per cent and still hands the allowance to
Personal loans (0.738), because the 2026 counts reject holding the dishonoured-payment rates. Naming that trigger alone
does not rescue a scorecard either: the logit without it files 3.68 and 2.11. The step needs the 2026 share fitted by
EM on the unlabelled 2026 pattern counts, a test of which triggers' class rates transport, run at a threshold that
holds its size on the history years, and the moved trigger's rates re-estimated on the 2026 counts.

Response 1 made Independent step 2 (the collateral at market value, F3 in band; F4 lost only on a de-smoothing form the
band should hold) and Independent step 3 (the asset correlations). Independent step 2 for F4: no honest entry (a
determinism fork, not a stump).

## Reflexes (for the caller to record; this triage edits nothing else)

Run 1 made two of the three stumps in `effort.json` `factorial` unprompted. Proposed precedents (kind `reflex`):
- R140, modeling: per-sector appraisal smoothing fitted on the national appraisal and transaction pair (partial
  adjustment with a scale term, NLS on relative error) and the local appraisal index de-smoothed at it, when the pack
  ships a national pair beside a local appraisal-only index. Quote: "The national subscriptions pair appraisal-based
  and transaction/sale-price indices by sector, which identify appraisal smoothing." Source `task34/runs/run1.md`
  (architecture 3 Response 1, 2026-12-11).
- R141, uncertainty: one-factor asset correlation by binomial-mixture maximum likelihood on the annual default
  counts (quadrature, p at the long-run rate), with a moment check net of binomial variance, when a small book's
  default record ships with loans and defaults per year. Quote: "estimated from each book's own annual record by
  maximum likelihood in the one-factor convention, not by a Basel formula or a variance plug-in." Same source.

With S2 and S3 reflex, only S1 stays necessary and insufficient: fewer than two stumps, so the route is REDESIGN
whatever the score.

## Route

**REDESIGN** (`/build task34 from 2`). Reasons in order: (1) the run made S2 and S3 unprompted, so fewer than two
stumps stay necessary; (2) the counterfactual is 60.0 with one hard step missed (level 3 on the evidence); (3) the
47.5 rests on F4, a determinism fork (`defensible_alternative`) that on its own would route `FIX_DETERMINISM`, but
closing it lifts the run to 60 and cannot reach SUBMIT. Keep step 1 (label shift with a transport test on the 2026
counts, which held against a careful run). Carry into the rebuild: F4's band must hold the levels de-smoothing form
(a fork row beside SF14), and the new hard steps must be ones a run that fits a national-pair smoothing and a
binomial-mixture correlation on sight still loses (R140, R141).
