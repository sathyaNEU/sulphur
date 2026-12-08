# task35 determinism check, pass 2 (determinism mode)

In-house replay of the platform's Holistic Audit v6 (Step 0, Part A, Part B; the runs' reading and the convention check
on the runs wait for the holistic pass), 2026-12-08. prompt.txt a95941f8d4d0b8c2efd7f1ca1569e8ff, target.zip
a4b5ef455b9893f9fa31fdd39101f01a, submission.md 37b766e2779c45ff2b7d2760ae483446 (from the workspace manifest, matching
the task folder). Gates A to E read beside the audit. Isolation held: only the workspace's inputs and the four answer
fields were read; pass 1's report was not opened (its items are taken from the brief).

**Verdict: DETERMINISTIC.** **Disposition: FIX_NOW** (answer-block edits only: two step-2 bands, one step-1 band edge,
and five quoted figures that do not reproduce or read two ways). No fork moves the call; nothing in the prompt or pack
has to change.

## Audit lines

- **correctness:** passes. Every deciding figure reproduces from `inputs/` (table below). The call (review s117, s122,
  s131; not s104, s140, s153) follows from the figures and the 30,000 pound rule in LP-07 8.2 and the prompt.
- **figures_checked:** 2026 no-receipt refunds of the six stores; the chain's 2026 hand-backs at lags 0 to 3; the 36
  weekly shares; the exchange netting (golden form, plain-mean and twenty-cell forms); both deposit identities; every
  "what is left"; the quick reads and both tempting wrong approaches; the refuting figures in step 1 sub-step 4, step 2
  sub-steps 2 and 4, and the box.
- **mismatches (none decisive):**
  1. "Full value or more leaves out 3,287 against 2,096 between 0.8 and full value (16.2)": I get 2,831 forward
     against 1,682 reverse (17.1 SE) for sales at 0.8 to under 1.0 of the refund within 20 minutes; with 1.0 included
     it is 11,763 against 2,514. Same conclusion, figure does not reproduce.
  2. "chance of a qualifying sale runs from 0.10 to 0.51 across refund values (chi-square 2,297 on 5 degrees of
     freedom)": the bins are not stated. On refund-value sextiles I get 0.144 to 0.455, chi-square 1,958 on 5 df.
  3. Step 2 sub-step 2, reverse 10-minute pairs at s131: 71.30, not 71.2 (39.48 with the 0.8 floor matches 39.4).
  4. "s140 2.869 against 2.685": surge weeks left out gives s140 2.819 (2025-26 surge weeks out), 2.884 (both winters'
     surge weeks out, a 0.199 gap, not within 0.18), 2.776 (2025-26 surge and calm weeks out). Name the weeks.
  5. Autocorrelation ranges: over all 36 stores I get levels -0.20 to 0.17 and first differences -0.65 to -0.36
     (author: -0.14 to 0.17 and -0.60 to -0.42). State the population or correct.
  6. Exchange value s117 36.17 against the golden 36.13 (s131 37.60 against 37.59; s153 58.94 exact; plain mean
     35.27, 37.09, 58.68 against 35.21, 37.07, 58.68). A convention detail, inside rounding of the band; no action.
- **decision_reproduces:** yes. What is left: s117 81.8, s122 60.3, s131 67.7; s104 -2.0, s140 -2.7, s153 3.8.
- **determinism:** pinned.
- **unpinned_forks:** none that move the call. Two step-2 families the box itself declares valid land outside their
  bands (graded figure only, call unchanged): the chance model at 40 minutes with any value gives s117 45.23 to 47.36
  (band 28.55 to 39.79); the reverse-order baseline celled by refund value at 30 minutes and any value gives s153 63.74
  (band 56.44 to 63.13). One step-1 form at the band edge: s104 5.090 (2024-26 with constant and trend; band to 5.080).
- **giveaways:** none. The exception list names the six stores only; no file states a share, an exchange value, a
  deposit payback or the call; no scripts ship.

## Step 0

Answer present (call, nine graded figures, chain total, full step-by-step, box). Inputs belong to the task: s104 to
s153, PB-117, PB-140, LP-07 clauses 3.2, 5.1, 5.2, 6.2, 8.2, the file names and the 2026 window all appear in the
pack. Pass.

## Part A: reproduction

| Figure | Mine | Author | Agree |
|---|---|---|---|
| no-receipt lines after receipt, void, training out | 387,759 (458,091 - 65,439 - 4,247 - 646) | 387,759 | yes |
| web returns: re-scans, post lines | 880 identical duplicates; 133,798 post | same | yes |
| chain 2026 hand-backs, lag 2 (0, 1, 3) | 2,509.56 (2,500.14, 2,504.39, 2,501.46) | 2,509.6 (2,500.1 to 2,509.6) | yes |
| share s104 / s122 / s131 (per cent) | 4.917 / 1.734 / 4.466; 36 sum 1.035 | same | yes |
| last week kept, s122 | 1.699 | 1.699 | yes |
| exchange s117 / s131 / s153 (thousand pounds) | 36.17 / 37.60 / 58.94 | 36.13 / 37.59 / 58.94 | yes (rounding of a convention) |
| deposits paid back s117 / s140 | 14.19 + 112.86 - 85.48 - 25.55 = 16.02; 6.73 + 34.03 - 34.15 - 0 = 6.61 | same | yes |
| 2026 no-receipt refunds s104 to s153 | 153.35, 268.80, 134.19, 217.36, 109.00, 133.75 | implied by the Combine | yes |
| what is left (s104, s117, s122, s131, s140, s153) | -2.0, 81.8, 60.3, 67.7, -2.7, 3.8 | same | yes |
| quick reads: till-sales shares; 10-minute pairing; taken less applied | 2.81/3.40/5.62; 102.2/96.6/79.3; 27.38/-0.12 | same | yes |
| Combine's "each step left out" sets | s122 18.5, s104 50.9; s131 8.7 (s122 alone); s117 70.4, s140 4.0; both hard steps out: s117 alone | same | yes |
| surge-difference rival | 322.3, 0.674 per cent, 27,593.6, 136.4; s117 6.485, s140 1.081, s140 left 37.5; 2024-25 s131 6.054, left 27.8 | same | yes |
| its refuting figures | s140 +1.70 points t 9.1; s131 -1.69 t -7.8; 0.416 and 0.440; H-only sum 1.504 | same | yes |
| value-match rival | median 37 candidates, exactly one for 0.044 per cent | 37, 0.04 per cent | yes |
| journal pair counts | 8,920/9,019 (-0.7); 2,520/2,497 (0.3); 9,821/9,151 (4.9); 5,209/4,568; 6,593/1,035; 8,629/5,961 | same | yes |
| strict match s131 / s153 | 9.44 / 13.75 | 9.4 / 13.7 | yes |

Internal consistency holds: 18 x 28 x 5 = 2,520 readings; the recommendation's figures agree across the blocks.

## Part B: determinism

**Committed answer:** review s117, s122, s131 (left 81.8, 60.3, 67.7 against 30.0); not s104, s140, s153 (-2.0, -2.7,
3.8). **Deciding steps:** the store share of the chain's hand-backs (step 1) and the chance netting of refund-then-sale
pairs (step 2). The deposit step is an identity.

### Fork list (run in code, 22 rows)

| # | Fork | Figures it gives | Band? | Call | Pin |
|---|---|---|---|---|---|
| 1 | Who counts: receipt, voided, training lines | 387,759 lines | n/a | same | LP-07 3.1, 7.1, 7.2 (stated) |
| 2 | Re-scanned returns kept | 880 identical rows | n/a | same | identical return_id rows (forced) |
| 3 | Hand-back lag 0, 1, 2, 3 days (year boundary) | chain 2,500.1 to 2,509.6; shares s104 4.809 to 4.943, s122 1.694 to 1.746, s131 4.289 to 4.504 | in | same | not pinned, not needed (inside bands) |
| 4 | Share estimator neighbours, weekly levels: constant; last week's sales; 2024-26 with and without constant; 2026 alone; 2025 alone; Huber; NNLS; AR(1) GLS with and without constant; WLS 1/T and 1/T squared; trend; trend and constant; 2024-26 trend and constant; year dummies 2024-26 and 2025-26; month dummies 2025-26 and 2024-26; quarter dummies; Christmas and January weeks out; surge weeks out; lines not value | s104 4.731 to 5.090, s122 1.412 to 2.049, s131 4.024 to 4.535 | in except s104 5.090 (trend and constant, 2024-26) by 0.010 | same in every form | method open; bands |
| 5 | Adding-up constraint (36 shares sum to 1): joint OLS, variance-weighted, rescaled | s104 4.749 to 4.817, s122 1.626 to 1.674, s131 4.260 to 4.367 | in | same | not needed |
| 6 | Daily fits, weekly sales spread equally over trading days or by opening hours, lag 1 to 3 | s104 4.769 to 5.058, s122 1.727 to 1.886, s131 4.451 to 4.835 | in | same | not needed |
| 7 | Monthly levels 2025-26 and 2024-26, with and without the identity's monthly deposit paybacks netted first | s104 4.820 to 4.828, s122 1.722 to 1.961, s131 4.063 to 4.217 | in | same | not needed |
| 8 | First differences | s122 1.198, s104 4.901, s131 4.282 | s122 out | same | differenced residuals -0.65 to -0.36 against levels -0.20 to 0.17: over-differencing (field practice) |
| 9 | Own-sales term dropped | sum of shares 1.504; every store left negative | out | flips (none reviewed) | 1.504 of the chain (data identity) |
| 10 | Shares in proportion to till sales | s104 2.81, s122 3.40, s131 5.62; reviews s104, s117, s131 | out | flips | fitted shares differ by z 13.4, -11.2, -5.6 (data check) |
| 11 | **Strongest rival:** the post-Christmas surge as a natural experiment (difference over the chain's own surge excess) | 2025-26: s140 1.081, left 37.5 (adds s140); 2024-25: s131 6.054, left 27.8 (drops s131); both winters pooled: s104 4.538, s122 2.099, s131 5.043, s140 1.605, left 24.4 | out | single winters flip; pooled same | estimand is the 2026 share: the 2024-25 window lies wholly outside 2026, the 2025-26 window is ten weeks of it; held-out loading +1.70 (t 9.1), -1.69 (t -7.8), pooled +1.23 (t 6.2) at s140. Even taking s140 at 1.08 per cent for those ten weeks and the fit's 2.83 for the rest, its 2026 share is near 2.5 and left near +2: same call |
| 12 | Value matching (returns, exchanges, deposits) | equal split: s131 alone; unique: all six | out | flips | price ladder: median 37 candidates a return, 906 of 916 deposits with more than one (non-identified) |
| 13 | Exchange window 10, 15, 20, 25, 30, 40 minutes | chance model s117 31.20 to 47.36, s131 31.66 to 41.13, s153 57.15 to 61.97 | s117 out at 40 min any value | same | forward/reverse excess ends at 15 minutes (6.5 SE at 10 to 15, 0.3 at 15 to 20, -0.7 at 20 to 30) |
| 14 | Value floor 0.6, 0.8, any, full | within row 13; full value refuted | see 13 | same | excess at 0.8 to 1.0: 2,831/1,682 (17.1 SE); none below 0.8 (0.3) |
| 15 | Cell chance plain mean, twenty cells | s117 35.27/36.37, s131 37.09/37.84, s153 58.68/59.19 | in | same | not needed |
| 16 | Baseline family: reverse order, other till, a week either side; pooled or celled | pooled: s117 27.98 to 37.13, s131 30.41 to 44.96, s153 55.39 to 63.88; celled by refund value: s117 29.77 to 37.84, s131 35.07 to 45.14, s153 57.77 to 63.74 | pooled out (refuted); value-celled s153 63.74 out | same | the baseline chance falls from 0.455 to 0.144 across refund-value sextiles (chi-square 1,958, 5 df), so one pooled rate is biased |
| 17 | Uncorrected forward minus reverse (masking ignored) | s117 24.55, s131 22.50, s153 40.17; left s153 22.6 | out | same | E[forward - reverse] = X(1 - p): an overlap error |
| 18 | Sale-then-refund pairs as exchanges | backwards netting -1.75 to -5.02 at the six stores; reverse excess nil (rows 13, 14) | n/a | same | data check |
| 19 | Receipted refunds as exchange refunds | chance-netted -0.01 to -0.43 per store | n/a | same | nil excess; the prompt's "what is left of its no-receipt refunds" |
| 20 | Deposits: taken less applied; 2026 orders unapplied; 2026 orders unapplied less year-end open | s117 27.38, 40.77, 15.22; s140 -0.12, 6.07 | out | same (s117 70.4) | open-deposit workbook; the 15.22 form omits 0.80 of pre-2026 orders cancelled in 2026 (identity) |
| 21 | Threshold basis and inclusivity | nearest valid approach to 30.0: s140 at about 11.4 (month-dummy share 2.215 with the lowest valid netting 35.42) | n/a | same | LP-07 8.2, prompt (stated) |
| 22 | Seeds | no random step | n/a | same | none needed |

Every constant the blocks use (20 minutes, 0.8, ten cells, two days, the fit window) is either measured in the journal
or the returns log, or run as a fork above without moving the call. No constant only the generator knows.

### Pass 1 items on this cut

| Item (from the brief) | Status |
|---|---|
| Bands widened to the defensible families | Step 1 closed (s104 edge 5.090 against 5.080, cosmetic); chain total and step 3 closed. Step 2 open at two corners: s117 at 40 minutes and any value (45.23 to 47.36) and s153 at the value-celled reverse baseline, 30 minutes and any value (63.74). |
| Each refused form with a refuting figure from the files | Closed in substance; every refuting figure reproduces except the full-value count (2,831/1,682, not 3,287/2,096) and the other-till gradient (bins unstated: 0.144 to 0.455, chi-square 1,958 on sextiles). |
| Surge and value-match approaches in the box | Closed; every figure reproduces exactly. |
| Stacked readings stated in the Combine | Closed; 2,520 readings, nearest approach s140 at 11.3 consistent with my widest valid stack (about 11.4). |

### Margin (note, not a fail)

No defensible variant crosses the line. Against the house's twice-the-spread rule the margin is thin at two stores:
s140 (golden -2.7, valid range about -9.9 to 11.4, spread 21, gap 32.7) and s122 (golden 60.3, valid range about 47
to 71, spread 24, gap 30.3). Both stay on the author's side in every stack.

### Prompt-instruction replay

"we review a store when what is left of its 2026 no-receipt refunds comes to more than 30,000 pounds": followed. "its
share of the web returns handed back across all our stores in 2026": the golden fits 2025-26 weeks; a literal 2026-only
fit gives s104 5.011, s122 1.624, s131 4.415, inside the bands, same call. No departure.

### Gates A to E

A passes (minor quoted-figure mismatches above, blocks only). B passes: every deciding fact is in LP-07, `stores.csv`,
the open-deposit workbook, the journal and the logs; the hand-back lag is unstated but runs as a fork without effect;
"covert refund review" is LP-07's own term. C passes: no defensible rival crosses; the single-winter surge forms that
flip are refuted by the estimand and held-out loading. D passes: the splits trace to estimator choices, not to a word.
E passes: one call, each CSV field defined by the prompt and LP-07.

## Fix

Where: **solution** (answer blocks only). No prompt or input change.

1. **Step 2 bands.** Either widen s117 to 28.55 to 47.5 and s153 to 56.44 to 63.8 (both still exclude the 10-minute
   pairing, 102.2 and 79.3, and the strict match, 9.1 and 13.7), or narrow the stated families with a figure: "the
   chance model is run at 15 to 40 minutes with the 0.8 floor and at 15 to 30 minutes with any value; at 40 minutes
   and any value the value-weighted chance is 0.71 at s117 and 12.5 per cent of its refund value sits in cells of 0.9
   or more, so the netting is not identified", and state the reverse-order baseline's value floor range so that 30
   minutes with any value at s153 is inside or out by a stated reason.
2. **Name the cells of the baseline routes** in Alternatives 3 and 4 ("celled by the chance model's ten cells" or
   "by refund-value tenths"), since the pooled form lands at s153 55.39 to 56.39 and is refused only by the value
   gradient; and name the bins behind "0.10 to 0.51, chi-square 2,297 on 5 degrees of freedom".
3. **Correct or define** "3,287 against 2,096 ... (16.2)" (I get 2,831 against 1,682, 17.1 SE, at 0.8 to under 1.0
   within 20 minutes).
4. **s104 band** upper edge to 5.10 (2024-26 with constant and trend gives 5.090), or refuse that form with a figure.
5. **Small figures:** s131 reverse 10-minute pairs 71.3 (not 71.2); say which weeks give "s140 2.869" (both winters'
   surge weeks out give 2.884, a 0.199 gap, so "within 0.18" needs the weeks named or 0.20); state the population of
   the autocorrelation ranges (all 36 stores: levels -0.20 to 0.17, differences -0.65 to -0.36).
6. **Surge refutation (Tempting wrong approach 1):** lead with the estimand (the 2024-25 window is outside 2026; the
   2025-26 window is ten weeks of the year, and s140 at 1.08 per cent there with 2.83 elsewhere still leaves it near
   +2), then the held-out loading. Do not present the held-out check as one only the full fit passes: fitted outside
   the windows, the full form's s140 residual loads -1.20 points (t -3.4) inside them. Add the two-winter pooled form
   (s140 1.605, left 24.4, same call) as a note.
