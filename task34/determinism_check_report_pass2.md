# task34 determinism check, pass 2 (Holistic Audit v6, determinism mode)

In-house replay, 2026-12-08; prompt.txt 5d21cbf4d84416349c8ee4144aeb6c91, target.zip aa7909ec2f86bd22ff12beb29196d418,
submission.md 955805c636f894e98460ef7c35f08984; 14 input files; no runs yet. Workspace
`/tmp/holistic-task34-determinism-976ms_ox` (scripts in `work/`).

- **Verdict:** NOT_DETERMINISTIC
- **Disposition:** SEND_BACK. The Investor hold does not survive a route the blocks list as valid: the interest-only
  table of step-up band by months since conversion. With the bands drawn around the 2027 step-up (0.45 to 0.60), it
  files Investor at 77.0 to 78.2 per cent of carried, which is a release. No figure in the shipped files refutes it.
  Six FIX_NOW block repairs follow; they come second.

## Step 0

The answer is present with figures. The inputs belong to the task: Murray Plains Bank, the six books, CR-POL-14,
CRS-HL-03, HL-KTS-09, and every file and figure the blocks name are in the pack. No giveaway file: the allowance
workbook holds only the carried amounts, and the commissions file and the labour-market monitor are distractors that
state no answer.

## Part A: correctness

My own rebuild from the files: tape deduplicated to the month-end row, legacy codes mapped, Eastlake re-key joined;
a stop is a month with under 0.3 instalments paid, not counting an advance redrawn to exactly zero with no arrears;
stop and resume Poisson hazards; mechanics per HL-KTS-09 and CRS-HL-03; 2027 held at balance-date settings.

**Counts and identities: all reproduce exactly.**
- Performing loans: 17,603 principal-and-interest, 7,229 interest-only.
- Stopped loans: 177, of which 44 are shown current.
- Standard variable loans: 10,492. Of these, 83.2 per cent hold at least one instalment in advance (mean 1.82), and
  9,633 have an instruction above today's instalment.
- Interest-only: 1,864 convert in 2027 at a step-up of 0.530, against 0.170 for 2023 to 2025; 803 converted in 2025.
- Hazard data: 418,832 interest-only loan-months with 959 defaults.
- Valuations: 7,280 repeat pairs, gap 0.0183 under three years and 0.1204 at eleven years and over. Valuer variance
  0.0043; stray 0.0126 regional, 0.0059 and 0.0061 metropolitan.
- Sales: 2,447. Ratios 0.862, 0.856 and 0.786; sale noise 0.0069; mean squared residual 0.0544; costs AUD 9,098 plus
  4.48 per cent of the price.
- Cases defaulted by June 2024: 3,948, of which 0.507 reinstated.
- Balance-weighted valuation age: Eastlake legacy 9.9 years, the other books 1.8 to 5.6.
- Combine arithmetic checks: 95.8, 155.8, 155.2, 96.4, 47.8 and 102.6 per cent.

**figures_checked** (mine against the author's):

| Figure | Mine | Author | Result |
|---|---|---|---|
| P&I default rate, Variable owner-occupier | 1.499 | 1.470 | agree, in band |
| P&I, First home | 2.329 | 2.396 | agree |
| P&I, Construction and land | 1.769 | 1.730 | agree |
| P&I, Investor | 1.590 (seed 11: 1.552) | 1.647 | 0.4% under band floor; Monte Carlo noise, note only |
| P&I, Rural and lifestyle | 1.568 | 1.531 | agree |
| P&I, Eastlake legacy | 1.856 | 1.848 | agree |
| IO default rate, Investor | 4.492 to 4.653 (blocks' form) | 4.840 | in band at the 2022-07 window, just under at the full window |
| IO, First home | 4.149 to 4.235 | 4.573 | **under band** |
| IO, Construction and land | 2.077 to 2.357 | 2.192 | upper end over band |
| IO, Rural and lifestyle | 3.351 to 3.574 | 4.264 | **under band; 16 to 21% gap not explained** |
| LGD, Variable owner-occupier | 1.290 | 1.314 | agree |
| LGD, First home | 3.461 | 3.490 | agree |
| LGD, Construction and land | 2.535 | 2.574 | agree |
| LGD, Investor | 2.246 | 2.278 | agree |
| LGD, Rural and lifestyle | 2.836 | 2.854 | agree |
| LGD, Eastlake legacy | 3.128 | 3.147 | agree |
| Actions | all six reproduce | | agree |

The actions on my own build: Variable owner-occupier 95.9 hold, Investor 88.5 hold, Eastlake legacy 102.4 hold,
First home 148.6 top up, Construction and land 154.5 top up, Rural and lifestyle 45.6 release.

**mismatches** (claims in the blocks that do not rebuild):
1. Valid route 3 (table of step-up band by months since conversion, "Investor 5.337"). Not reproduced: across twelve
   bandings and both windows my table runs give 3.762 to 4.848. The blocks never name the bands.
2. Step 2 sub-step 3 and wrong approach 2 ("133 against 35.8 ... 109 against 9.2 at 0.50 and over"). The counts do not
   rebuild. My first-year stops are 126 at step-ups under 0.25, and 137 at 0.50 and over on the full window (30 from
   July 2022). The one-effect model expects 188.8 and 70.8 there.
   - Months 24 to 59: the blocks' "22 and 65" give 22 and 101 on my reading.
   - The pin still holds in substance: the one-effect model fails the step-up split.
3. "2,006 standing over-payers". The sentence's rule, read literally, gives 2,112.
4. "148 stops in advance". The sentence gives 202 stops with the same 38 defaults. The roll rate expects 135.4, so the
   check stands.
5. "Mean 10.9 months to sale". This is calendar months from the default month to the sale month (10.92); the day
   count gives 10.27. It is not stated, and the day count moves four loss given default figures below their floors
   (row 15 below).

## Part B: determinism

**Committed answer:** top up First home and Construction and land; release Rural and lifestyle; hold Variable
owner-occupier (95.8), Investor (96.4) and Eastlake legacy (102.6).

**Deciding steps:** Variable owner-occupier rests on the P&I rate; its line is a top up at about 1.84. Investor rests
on the IO rate; its line is a release below about 3.95 at the blocks' other inputs. Eastlake legacy rests on the loss
given default; its line is a release below about 2.45.

**Fork list, run in code** (balance-weighted figures; "% of carried" uses the blocks' other inputs unless stated):

| # | Alternative (class, source) | Figure | Call | Pin |
|---|---|---|---|---|
| 1 | P&I: no repayment-habit split (estimator; box route 2) | OOV 1.536 | hold | inside band |
| 2 | P&I: every instruction above today's instalment counted as over-payer (box wrong 2) | OOV 1.811 (118.0%; blocks 1.847, 120.4%) | hold or top up | Data: the cut-only loans in Aug to Dec 2026 recorded 117 stops against 117.1 expected at the base rate and 216.4 under this flag. Pinned. |
| 3 | P&I: advance holding (one instalment or more) as the stop covariate (you; the strongest standard rival on step 1) | OOV 1.957, 127.6% | **top up** | Data: before the cuts, habitual over-payers stop at 0.511% a month holding one instalment or more and 0.528% holding less. On the cut-only loans holding one or more, 29 stops against 42.8 under this model and 24.0 at base. Pinned. |
| 4 | P&I: habit and advance fitted together (you) | OOV 1.609, 104.9% | hold | **Outside the 1.426 to 1.558 band**; no refuting figure (advance coefficient 0.194, standard error 0.076). Band fix. |
| 5 | P&I: fit on the last 36 months; or including the legacy months of H1 2022 (window) | OOV 1.471; 1.544 | hold | inside band |
| 6 | Repayment instructions not held, so no advance build in 2027 (scenario) | OOV 1.872, about 122% | top up | CR-POL-14 7.1 "each customer's repayment instruction [is] held at their levels at the reporting date". Pinned. |
| 7 | Advances not applied before counting unmet instalments (definition; Pinning list) | OOV 2.959 | top up | CR-POL-14 3.1 "three instalments are unmet after any instalments held in advance have been applied". Pinned. |
| 8 | Cohort default rates by book, grade and arrears (box wrong 1) | OOV 2.355 (blocks 2.488) | top up | First-miss check: 38 defaults against a roll rate of 135.4 on my stops (blocks 90.7). Pinned. |
| 9 | Seed 11 instead of 3408 (reproducibility) | OOV 1.509, Investor P&I 1.552, Investor IO 4.689 | hold | Same call. |
| 10 | IO: one conversion effect whatever the step-up (box wrong 2) | Investor 3.367 (2022-07) or 3.738 (full window), 69 to 76% | release | Data: first-year stops by step-up, e.g. 137 observed against 70.8 expected at 0.50 and over. Pinned. |
| 11 | IO: log-linear step-up effect, the default Poisson form (estimator) | Investor 5.410 (2022-07) or 4.004 (full window), 81.0% | hold, thin | Data: under 0.25 in the first year, 126 observed against 82 to 90 expected. Pinned. |
| 12 | **IO: step-up band by months-since-conversion table (box valid route 3; the strongest rival on step 2)** | Investor 3.762 to 4.848 across bandings. Bands [0.15, 0.30, 0.45, 0.60] on the blocks' own 418,832 loan-months give 3.825 to 3.855 (seeds 3408, 11, 2027), 77.7 to 78.2%. Bands [0.20, 0.45] from July 2022 give 3.762 to 3.806, 77.0 to 77.3%. | **release** | **NO PIN FOUND.** A table fits each cell, so the blocks' checks cannot fail it. The cell that holds 0.53 (step-ups 0.45 to 0.60, first 24 months after conversion) has 23 stops against 31.7 under the blocks' fitted curve, so the data lean toward the lower figure. |
| 13 | IO: conversion at 20 years left instead of 25 (term; Pinning list) | step-up 0.748 against 0.530 | not run | HL-KTS-09 3.1 "repay the amount borrowed over 25 years". Pinned. |
| 14 | IO: payouts dropped from the count | Investor 4.919, Construction and land 2.879 | hold | CR-POL-14 5.2 is a share of balance at the reporting date. Pinned. |
| 15 | LGD: months to sale on a day count (10.27) instead of calendar months (10.92) (convention) | OOV 1.245, Investor 2.174, Construction and land 2.444, First home 3.364, Eastlake legacy 3.061 | same | **Under the floors for OOV, Investor, Construction and land and First home.** Not stated. FIX_NOW. |
| 16 | LGD: one sale spread at every age (box wrong 2) | Eastlake legacy 1.359 (blocks 2.118) | release | Repeat valuations stray from 0.0183 to 0.1204. Pinned. |
| 17 | LGD: spread read from the sales, a line by class (box route 6) | Eastlake legacy 2.745, 89.5% | hold | **Under the 2.765 floor.** Band fix. |
| 18 | LGD: valuation indexed to the default month | Investor 2.016, OOV 1.147 | hold | CR-POL-14 6.3 holds the indices to the sale. Pinned. |
| 19 | LGD: age read today, sale noise kept | OOV 1.134, Investor 2.016 | hold | Mean squared residual 0.0479 expected against 0.0544 observed. Pinned. |
| 20 | LGD: reinstatement share from all closed cases (0.527) | Investor 2.088, OOV 1.195 | hold | CRS-HL-03 4.2 sets a 30-month horizon; open cases are censored. Pinned. |
| 21 | Version basis: rate-change row instead of the month-end row | no Dec 2026 duplicates | none | Month-end close forced. |

**Margin:**
- Variable owner-occupier: 93.4 to 106.8% across the unpinned forks, clear of both lines.
- Eastlake legacy: 89.5 to 108.6%, clear.
- First home, Construction and land and Rural and lifestyle: far from their lines.
- Investor is the problem. The family the blocks call valid (row 12) spans 77.0 to 96.3% of carried, and its
  bandings near the 2027 step-up sit under the 80% line.
  - My build of the blocks' own form runs 4 per cent under the author's (4.65 against 4.840). Scaled up by that, the
    same tables sit at 79.5 to 80.8%: a knife edge, not a margin.
  - Combined with Investor loss given default at 2.246 (my rebuild), every one of those bandings is a release.
  - Twice the spread of the Investor variants (about 20 points) is wider than the 16.4-point gap.

**Convention check:** not applicable yet (no runs).

**Prompt-instruction replay:** a literal reading of "within 20 per cent of the amount carried" is policy 8.2 (80 to
120, inclusive) and the blocks follow it. "Estimated from the records to date" is followed. The "CSV by book" matches
the policy's schedule lines (book by repayment type). No departure.

**Reproducibility:** seed and replication counts are stated (3408, 400 and 600). Seeds 11 and 2027 move no call.

**Data anomalies:** each resolution is stated or forced.
- Legacy status codes: reference_codes.
- Eastlake re-key: former_loan_id.
- Rate-change rows: month-end close.
- Same-day repeat valuations: 747, taken once.
- An advance redrawn to exactly zero with no arrears and no RDW line (about 130 a year): it cannot be a stop under
  HL-KTS-09 4.2. Counting it as one doubles the cut-only holdout (248 against 117), and only excluding it reproduces
  the blocks' 177 and 44.
- Re-stop rate behind on arrears in H1 2022 (legacy platform): 19.8% a month, against about 1% after. Texture, not
  deciding (row 5).

**determinism:** not_pinned. **unpinned_forks:** row 12 (Investor release at 77.0 to 78.2% of carried). Row 4 and row 17
are out of band with the same call.

## Fix

**SEND_BACK. Where:** input_files (stump-architect: a margin decision).

The Investor call hinges on about 1,900 loan-months and 23 stops after conversion at step-ups of 0.45 to 0.60. Two
fixes, either sufficient:
- **More history at high step-ups.** The history needs enough conversions near the 2027 step-up that every reasonable
  table or curve files Investor on the same side. Today: March to June 2022 and December 2026 only.
- **Move the Investor line.** Set Investor's carried allowance so that 3.76 to 4.85 per cent, and the blocks' 4.840,
  all land inside 80 to 120 per cent with room. In this build that is about AUD 3.4 to 4.0 million against the
  current 4.2.

**FIX_NOW in the blocks after the re-cut:**
1. Name the bands behind valid route 3, or drop its 5.337.
2. Make the one-effect check rebuild. State the window and bands behind "133 against 35.8" and "109 against 9.2",
   and behind "22 and 65".
3. Write the over-payer rule so that it rebuilds 2,006. The tolerance and the "some month" scope give 2,112 here.
4. State the stop definition behind "148 stops" (202 here).
5. State "calendar months from the default month to the sale month" for the 10.9. Or widen the loss given default
   floors to take the day count: OOV 1.245, Investor 2.174, Construction and land 2.444, First home 3.364.
6. Widen these bands:
   - OOV P&I to take 1.609 (row 4).
   - Eastlake legacy loss given default to take 2.745 (row 17).
   - The IO bands for First home, Rural and lifestyle and Construction and land to take the curve and table routes:
     First home 3.92 to 4.73, Rural and lifestyle 3.0 to 4.03, Construction and land 2.05 to 2.41 in this build.
