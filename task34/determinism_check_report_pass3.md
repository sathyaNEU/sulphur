# task34 determinism check, pass 3 (re-judge after the stage 4 fix pass)

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, Part B), 2026-12-10.
Workspace `/tmp/holistic-task34-determinism-a9e9ytyu` built by `holistic.py task34 --mode determinism` (exit 0).
Manifest md5s: prompt.txt 941e6c60e7fd385ae0b0493526695512, target.zip ba2d6a49576b2711be76fcf57c7c4dbd,
submission.md 6cc8c1260511555fff29a9bbb58aeda8; 11 input files. Read: the workspace only (prompt, pack, answer
fields) plus Gates A to E of `guidelines/determinism_judge_system_prompt.md`. Code in the session scratchpad,
`python3 -I`; no task file edited.

## Verdict

**NOT_DETERMINISTIC.** **Disposition: SEND_BACK** (to `/fix-determinism`, pack change), with FIX_NOW items on the
blocks to fold into the same pass.

There are two estimated steps where defensible forms fall on both sides of the line, and no quoted line or computed
figure rules either one out:
1. **Northern district (step 1).** The author's own valid route 2 says "exponential decay fitted by likelihood or
   weighted least squares from any peak month from 17 to 30, decaying to a floor" and claims 3.11 to 3.55. It does not
   reproduce. Weighted least squares to a floor from month 26 gives 3.72 (3.70 on the base without the dollar term),
   and from month 29 it gives 3.69, against the line of 3.684, so the Northern district moves. Holding the excess at
   its last six months (observed over expected 1.328) gives 3.71, and at its last three months 3.75. The record
   cannot separate a full fade from a persistent floor: fitted from the peak (month 18), a floor of 0.30 costs only
   2.07 in likelihood ratio (p about 0.15), and the 2026 within-year slope is -0.015 a month (p 0.28).
2. **Online personal (step 3).** The author's valid route 4 lists "each young book's own slope on the age curve
   fitted on its own months" (claimed 3.60 to 3.83). Fitted as a curve multiplier it gives 3.595, which reproduces.
   Fitted as a book-specific linear age tilt, which is the other natural reading of "own slope", it gives 3.254;
   capping the tilt at the last observed age gives 3.297; holding the book's own observed-over-expected at ages 12 to
   23 (0.797) gives 3.229. All three are under the line of 3.322, so the book stays. The book's aged-loan deviation is
   0.769 times (p 0.058, year-controlled): not confirmed and not refuted.

Either fork changes the set of books that move. ED, TB, AS and GR are forced: every rival that crosses for those
books is refuted by a figure computed below.

## Audit lines

- **correctness:** The golden reproduces on its stated method. My values against the author's: ED 5.335 (5.34),
  ND 3.09 to 3.27 depending on the log-linear weighting (3.16), TB 3.836 (3.83), AS 3.318 (3.31), GR 3.118 (3.12),
  OP 3.777 (3.78). Lines: ED 4.141, ND 3.684, TB 4.297, AS 2.822, GR 4.255, OP 3.322, all matching. The call follows
  from the author's figures. Gate A passes on the main figures. The blocks carry claims that do not reproduce (see
  mismatches).
- **figures_checked:** 3,763,868 ledger rows; 7,668 re-run rows (all ARR duplicates of a CUR row, first-in-file
  kept); 1,321 renumbered loans (no chains; book, grade and approval rate identical across numbers); 3,709,416
  loan-months at risk; 9,475 defaults; 51,485 performing at 31 Dec 2026, NZD 749.36m (no post-default cures exist, so
  "performing" is unambiguous). Northern observed over expected: 1.81 at months 0 to 2, 3.08 at months 18 to 20,
  1.34 at months 45 to 47, 1.667 at months 0 to 10, 2.340 at months 11 to 22. Eastern months 0 to 10: 1.677.
  Scale 0.9785. Eastern 2027 hazard multipliers 1.61 to 3.07. Shares: AS 0.1558, TB 0.0037. TWI: -9.9% over 2021,
  +15.9% Feb to Sep 2026, 80.33 in Dec. Dollar coefficient 8.64 (8.60). 2022 importer-over-exporter ratio 2.783
  observed (76 and 149 defaults); book-level prediction 1.054; borrower-level prediction 2.947 (author 2.930, within
  aggregation rounding); borrower grain 2.76. Quick reads: ED 3.903, ND 5.232, TB 3.260, AS 2.425, GR 2.816,
  OP 3.153. Age ratio at 12 to 14 months: 2.027. All reproduce.
- **mismatches:**
  1. Valid route 2 (ND floor forms, claimed max 3.55): reproduces up to 3.72, which crosses the line (the SEND_BACK).
  2. Combine step 3 ("All 83 defensible forms ... move the same three books; the nearest any comes to its line is
     Northern district at 3.55"): false. WLS floor forms from months 26 and 29 cross for ND, and the linear own-tilt
     forms cross for OP.
  3. Valid route 4 (OP own slope 3.60 to 3.83) holds only for the curve-multiplier form; the tilt form gives 3.25.
  4. Step 2.4 says the likelihood test "admits the moves from 18 to 6 and 19 to 6 months back and refuses the other
     windows tried by 2.0 to 15.5". On a full grid, windows within 1.92 log-lik of the best (18 to 6) also include
     18-5 (0.34), 20-5 (0.42), 19-5 (0.56), 20-4 (0.80), 20-6 (1.16), 19-4 (1.29), 18-4 (1.62) and 21-4 (1.78).
     These give TB 3.58 to 3.79 and AS 3.01 to 3.26, outside the bands TB 3.72 to 3.99 and AS 3.21 to 3.51. The call
     is unchanged.
  5. Step 1.4: the half-life of 8.2 months does not reproduce from the description. A weighted log-linear fit from
     month 18 gives 7.5 months (ND 3.09); a Poisson likelihood fit gives 9.3 (ND 3.27). The fit's weights and start
     are not stated.
- **decision_reproduces:** yes on the author's own method; no across the defensible forms (ND and OP).
- **determinism:** not_pinned.
- **unpinned_forks:**
  - ND excess to a floor (WLS from month 26): 3.72, ND moves, set becomes ED, ND, AS, OP. On the no-dollar base, 3.70.
  - ND excess to a floor (WLS from month 29): 3.69, moves.
  - ND hold of the last six months' level (1.328): 3.71, moves. Hold of the last three months (1.341): 3.75.
    Hold of all of 2026 (1.395): 3.89.
  - OP own linear age tilt: 3.254, stays, set becomes ED and AS. Tilt capped at age 23: 3.297, stays. Own aged
    observed-over-expected 0.797 held: 3.229, stays.
- **giveaways:** none. No input file states a call, a rate, or a copy of a deliverable, and none is a script.

## Part B tables

**Committed answer:** move ED (5.34 against 4.14), AS (3.31 against 2.82), OP (3.78 against 3.32); keep ND (3.16
against 3.68), TB (3.83 against 4.30), GR (3.12 against 4.26).

**Fork list (run in code; ND/OP/AS/TB figures are 2027 rates in per cent)**

| # | Fork | Variants run | Figures | Leaves band? | Call flips? | Pin / class |
|---|---|---|---|---|---|---|
| 1 | Who counts (performing at the date) | CUR/ARR with no earlier default | 51,485, NZD 749.36m; no cures in ledger | no | no | CRP-07 3.1, 3.2 |
| 2 | Renumbered loans | followed under the first number vs age reset at the new number | ED 5.338, ND 3.091, OP 3.769, TB 3.841, AS 3.322 | no | no | CRP-07 3.5 |
| 3 | Re-run rows | keep first vs keep re-run | identical (both performing, dpd under 90) | no | no | same call |
| 4 | Weights | balance vs count | unweighted lines ND 3.64, AS 2.78, OP 3.33 | n/a | no | prompt pins balance |
| 5 | Exits | prepay 0.011, book-specific, 0.015, none | none: TB 4.07, AS 3.515, ED 5.705, OP 4.01; 0.015: AS 3.25, TB 3.76, OP 3.70 | none leaves the TB and AS bands | no | CRP-07 3.4 forces exits |
| 6 | Flood base | with vs without the dollar term | ND 3.27 vs 3.32 (Poisson from 18); ED unchanged; GR/OP 3.12/3.79 | no | no | same call |
| 7 | Dollar fit start | 2019, 2020, 2021 | TB 3.84/3.86/3.88, AS 3.32/3.34/3.30 | no | no | same call |
| 8 | Dollar window (likelihood-admitted) | 10 windows within 1.92 log-lik | TB 3.58 to 3.90, AS 3.01 to 3.39 | yes (both bands) | no | FIX_NOW band |
| 9 | Dollar window (refused) | 12-0, 12-3, 15-3, 24-12 | AS 2.36, 2.49, 2.70, 2.71 (stays) | yes | yes | refuted: by 35.8, 26.1, 13.2, 18.6 log-lik |
| 10 | Share basis, move form, age bins | s8, simple move, bins 2/6 | TB 3.83 to 3.95, AS 3.31 to 3.47 | no | no | same call |
| 11 | One sensitivity per book (wrong approach 2) | book-level dlog coefficient | TB 3.26, AS 2.43 | yes | yes | refuted: 2022 ratio 2.783 vs predicted 1.054 (borrower fit 2.947) |
| 12 | ED excess form | Northern profile, smoothing 1/3/5, ratio or LS scale, from month 0 or 3 | 5.24 to 5.78 | no | no | valid |
| 13 | ED excess: level or own trend (wrong approach 1) | level over months 0 to 10; hold months 8 to 10; own log-linear from 1 or 3 | 3.90, 3.06, 2.12, 1.65 | yes | yes | refuted: the same own-trend method on Northern months 1 to 10 (or 3 to 10) predicts 1.02 (1.19) for months 11 to 22, against 2.34 observed |
| 14 | ND decay to 1 | Poisson or WLS from months 17 to 30, both bases | 3.17 to 3.38 | no | no | valid |
| 15 | ND decay to a floor | Poisson or WLS from months 17 to 30, both bases | up to 3.72 (WLS from 26), 3.69 (WLS from 29) | yes | **yes** | **NO PIN FOUND**: floor 0.30 not rejected from the peak (LR 2.07) |
| 16 | ND flat hold | 2026 year; last 6; last 3 months | 3.89, 3.71, 3.75 | yes | **yes** | **NO PIN FOUND**: 2026 slope p 0.28; half-years 1.464 then 1.328 with overlapping CIs (plus or minus 0.19) |
| 17 | ND level shift (wrong approach 1) | all flood months | 5.23 | yes | yes | refuted: decay visible, half-years 2.34, 1.72, 1.46, 1.33 |
| 18 | Young age curve | bank-wide, consumer only, bins 2/4/6, 2025 held, mean of 2025 and 2026 | GR 3.03 to 3.17, OP 3.70 to 3.79 | no | no | valid |
| 19 | Young own slope, curve multiplier | gamma on the bank curve, own months | GR 3.43, OP 3.595 | OP at band edge | no | valid |
| 20 | Young own slope, linear tilt | extrapolated; capped at the last observed age; own aged observed-over-expected held | OP 3.254, 3.297, 3.229; GR 3.68, 3.55, 3.82 | yes | **yes (OP)** | **NO PIN FOUND**: OP aged deviation 0.769, p 0.058 |
| 21 | Interest rates held | home-loan rate covariate at lags 0 to 18, held at 6.14, instead of year 2026 | ND 2.95 to 3.00, OP 3.62 to 3.74, AS 3.25 to 3.35, TB 3.75 to 3.84, ED 5.19 to 5.30 | no | no | same call (no rate move in 2026) |
| 22 | Young quick read | own 2026 rate on the Dec 2025 balance | GR 2.82, OP 3.15 | yes | yes (OP) | refuted by the age curve: 2.03x at 12 to 14 months; 2027 ages run to 35 |

**Strongest rival.** The record does not identify the ND excess's end state. Fitted from the peak by likelihood with
a free floor (the most rigorous standard form), the best floor is near 0 (3.27 to 3.29). But the profile likelihood
admits floors up to about 0.33, and that is enough to cross the line. Started at months 23 to 29, the same family
lands at 3.45 to 3.72. No figure computed from the pack refutes a floor of 0.30 to 0.33. "Decays fully because the
model fits as well with two parameters" is a fits-as-well argument, which the audit does not count as a pin.

**Margin (step 7).**
- ND: the line is 3.684. Across the defensible forms the rate spans 3.05 to 3.72. That is a fail, not a thin-margin
  note.
- OP: the line is 3.322; the forms span 3.23 to 3.83. A fail.
- AS: the line is 2.822 and the minimum admitted form is 3.01, a gap of 0.19 against a spread of 0.38. Thin, noted.
- TB: the line is 4.297 and the maximum is 3.95 (4.07 with no exits, which is excluded). Gap 0.35 against a spread of
  0.37. Thin, noted.
- ED: the minimum is 5.24 against 4.14. Clear.
- GR: the maximum is 3.82 against 4.26. Clear.

**Convention check / instruction replay.**
- "Both rates are weighted by the balances of the book's loans still performing at that date": followed.
- "Hold interest rates, the exchange rate and prices where they stood": the TWI is held at 80.33. Rates have been
  unchanged since November 2025, so a rate-held model reaches the same call (row 21). No price index is shipped.
- "As close to what 2027 will bring as the record honestly supports": followed in spirit, but on ND and OP the record
  supports both sides.
- No prompt sentence is set aside.

**Reproducibility.** The golden has no random step (maximum-likelihood fits only), so there was no seed to vary.

**Data anomalies.** Mixed date formats (day-month-year to March 2021), one-letter statuses, the 7,668 re-run rows,
1,321 renumbered loans, and the July 2024 branch recode are each resolved by CRP-07 or by the data. None moves a
graded figure.

## Findings and fixes

1. **SEND_BACK (pack, `/fix-determinism`): the Northern district's 2027 excess is not identified.**
   - Where: `target/loan_month_ledger_2019_2026.csv`, through the generator.
   - The Northern record must make a persistent excess of about 0.30 or more checkably wrong, while the golden's ND
     stays put. Two ways to do it: give the 2026 months a fade the record can see (a within-2026 slope that rejects
     flat, and a floor of 0.30 rejected from the peak at LR 3.84 or more), or move the gap so that the line clears
     the highest floor and hold forms by twice their spread.
   - A prompt pin cannot close this without naming the method ("the excess fades fully").
   - After the fix, the ND band must cover every decay and floor form from months 17 to 30.
2. **SEND_BACK (pack, `/fix-determinism`): Online personal's aged-loan deviation is unresolved.**
   - Where: the young books' generation.
   - OP's own months at ages 12 to 23 run at 0.797 of the bank-wide curve (year-controlled 0.769, p 0.058). A
     book-specific tilt fitted on them crosses the line (3.23 to 3.30 against 3.322).
   - The pack must either leave OP's aged months consistent with the bank-wide curve, so the tilt is refuted (for
     example a tilt test with p well above 0.2), or set OP's margin so that every own-slope form clears the line.
3. **FIX_NOW (blocks, `submission-writeup`, after the pack fix): bands and claims.**
   - TB band: 3.57 to 3.99. AS band: 3.00 to 3.51. These cover the ten windows within 1.92 log-lik. Both still exclude
     the quick reads (3.26 and 2.43).
   - Step 2.4: replace "admits the moves from 18 to 6 and 19 to 6 months back" with the admitted set (18 to 21 months
     back to 4 to 6 months back, within 1.92 of the best) and the refused windows' margins (12-0: 35.8, 24-12: 18.6,
     15-3: 13.2).
   - Step 1.4: state the decay fit's weighting and start month so that the 8.2-month half-life reproduces (the
     weighted log-linear fit from month 18 gives 7.5, the Poisson fit 9.3).
   - Valid routes 2 and 4 and Combine step 3: restate with the reproduced spreads once the pack is fixed.
   - Step-by-step 2.3: author 2.930 against 2.947 here. This is within aggregation rounding; state the borrower fit's
     specification so the figure recomputes exactly.
4. **Note:** "the month-end row kept" (step 1.1) reads two ways, because both duplicate rows carry the same
   month-end. Say "the first row of each loan-month kept, the re-run's arrears row set aside". No figure moves.
5. **Note:** Combine step 2's "with each book's own 2026 rate, Northern district" was not computed. It is a hurried
   route and does not affect the verdict.

**Verdict: NOT_DETERMINISTIC.** SEND_BACK: findings 1 and 2 (pack). FIX_NOW: finding 3 (blocks). Notes: findings 4
and 5.
