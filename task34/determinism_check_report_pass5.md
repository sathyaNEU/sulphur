# task34 determinism check, pass 5 (determinism mode)

In-house replay of the platform's Holistic Audit v6 (Step 0, Part A, Part B), 2026-12-10. Workspace
`/tmp/holistic-task34-determinism-vjlldiea` built by `holistic.py task34 --mode determinism` (exit 0). manifest md5:
prompt.txt `941e6c60e7fd385ae0b0493526695512`, target.zip `9a47fcf63b06015dad2cea3e3c73b0a3`, submission.md
`8c4d04ea98a3be79daa71a1de17be49d`. Read: the audit prompt, Gates A to E, the 11 inputs. Nothing else of the task.
Every figure below is from my own code in `work/` (Poisson hazard on book, grade, age bin, calendar year, fitted by
IRLS on 655,671 cells; 2027 carried month by month with early repayment at 1.1 per cent a month, the pack's 2025-26
rate, and maturity at age 59).

## Verdict

**DETERMINISTIC, with SOLUTION_WRONG.** The call (move Eastern district, Agri services, Online personal; keep
Northern district, Trade business, Green) reproduces and holds on every defensible route I ran. But the Eastern
chain in step 1 does not reproduce: Eastern district 4.94 on my code against the blocks' 5.28, and the tempting level
read's Eastern figure is 4.11 against the blocks' 3.84 (0.03 under the 4.14 line).

**Disposition: FIX_NOW** (answer-block edits only). No fork that moves the call is left without a pin in the prompt,
the policy or a figure computed from the pack.

## Step 0

Answer present, with figures. The inputs belong to the task: Kowhai Mutual Bank, CRP-07, the six book codes, the 2023
Northland and 2026 Hawke's Bay declarations and every file the blocks name are all in the pack.

## Part A: the deciding figures, derived, then compared

| Figure | Mine | Blocks | Agree |
|---|---|---|---|
| Performing at 31 Dec 2026 | 95,475 loans, NZD 1,369.27m | 95,475, 1369.3m | yes |
| Loan-months at risk, defaults | 6,736,068, 19,021 | same | yes |
| Re-run rows; differ on default | 14,209; never (they differ only on dpd 1 to 9 and C/A letters) | same | yes |
| Lines (1.5 x bal-wtd approval) | ED 4.142, ND 3.617, TB 4.710, AS 2.643, GR 4.249, OP 3.436 | 4.14, 3.62, 4.71, 2.64, 4.25, 3.44 | yes |
| Net FX share, bal-wtd | AS 0.158, TB 0.009 | same | yes |
| TWI Feb to Sep 2026; Dec | +15.9%; 80.33 | same | yes |
| Dollar coefficient (18-6) | 8.866 | 8.87 | yes |
| TB, AS 2027 | 3.815, 3.310 | 3.82, 3.32 | yes (AS 0.01, my flat prepayment) |
| One sensitivity per book | TB 3.265, AS 2.264 | 3.27, 2.27 | yes |
| 2022 importers / exporters | observed 2.987; book fit 1.042; borrower fit 3.025 | 2.987, 1.042, 3.027 | yes |
| Admitted windows (within 1.92 LL) | 18-5 (best), 18-6 (0.38), 18-4 (1.54), 19-5 (1.78); other 18 refused by 2.15 to 59.56 | same four; 2.2 to 59.7 | yes (rounding) |
| GR, OP 2027 | 3.343, 3.670 | 3.34, 3.67 | yes |
| Age curve 15-17 vs 3-5 months | 2.33x | 2.33 | yes |
| 1- vs 3-month bins | LR 51.4 on 40 df, p 0.107 | p 0.11 | yes |
| GR, OP own 2026 rate | 2.307, 3.272 | 2.30, 3.27 | GR off by rounding (2.31) |
| Young own forms p | GR 0.08 to 0.53, OP 0.56 to 0.75 | GR 0.08 to 0.63, OP 0.56 to 0.90 | upper ends differ, all refused either way |
| ND O/E months 18-20, 45-47 | 3.97, 1.27 | 3.97, 1.27 | yes |
| ND O/E months 0-2, 0-10, 11-22 | **2.43, 2.43, 3.14** | 2.05, 2.05, 3.09 | **no** |
| ED O/E months 0-10 | **1.79** (381 defaults on 212.4 expected) | 1.67 | **no** |
| ED scale on ND profile | **0.545** | 0.621 | **no** |
| ED hazard multiple in 2027 | **1.64 to 2.77** | 1.59 to 3.02 | **no** |
| ND half-life (WLS on log, from 18) | 6.56 months | 6.6 | yes |
| **ED 2027** | **4.94** | 5.28 | **no** (inside the 4.81 to 5.79 band) |
| ND 2027 | 3.102 | 3.11 | yes |
| ND hold at 2026 level | O/E 1.311, ND 3.72; back-test 2.22 vs 1.31, 17.96 SE | 3.72; 18.0 SE | yes |
| Floor 0.30 under decay | LR 21.99, ND 3.79 | LR 22.0 | yes |
| Level read: ED, ND | **4.11, 6.46** | 3.84, 6.20 | **no** |
| Own 2026 rates set | ND only (ND 3.79 over 3.62) | ND | yes |

Internal consistency: the call follows from the blocks' figures and from mine. Combine 2's four sets reproduce
(level read: ND, AS, OP; one sensitivity: ED, OP; both: ND, OP; own 2026 rate: ND).

I tried the Step-by-Step's own wording on the Eastern chain (smoothing by summed or mean ratios, centred or one-month,
scale by ratio or least squares, from month 0 or 3; base fitted with every flood month in, with only the Northern
excluded, with both districts out from 2023; balance-weighted O/E). None gives 2.05 for the Northern months 0 to 10
or 0.621 for the scale; the closest grid point is 0.604 (ED 5.22). Since months 18-20, 45-47, the hold, the back-test
and the floor all reproduce to the second decimal, the base is the same; the difference sits in the 2023 Northern
months and the 2026 Eastern months only. **Author error until shown otherwise; the call does not move.**

## Part B

1. **Committed answer:** ED, AS, OP move; ND, TB, GR stay. Decisive figures (mine): ED 4.94 vs 4.14, ND 3.10 vs 3.62,
   AS 3.31 vs 2.64, OP 3.67 vs 3.44; TB 3.82 vs 4.71 and GR 3.34 vs 4.25 are far from their lines.
2. **Deciding steps:** the flood transport and Northern tail (ED, ND), the borrower-level dollar exposure (AS), the
   bank-wide age curve on the young books (OP).

### Fork list (run in code)

| # | Fork | Figures (mine) | Call flips? | Pin |
|---|---|---|---|---|
| 1 | Default counted at balance at default, not at the balance date | OP 3.24 (stays), AS 2.82, ND 2.43, ED 1.97; realised 2026 OP 3.27 -> 2.92 | OP flips | CRP-07 3.4 "each counted at the balance it owed on the balance date"; prompt "weighted by the balances of the book's loans still performing at that date". Pinned. |
| 2 | Early repayment ignored / 1.05 / 1.15 per cent a month | OP 3.91 / 3.68 / 3.66; TB 4.05; AS 3.51; GR 3.57 | no | CRP-07 3.4 "A loan repaid during the year ... stops counting" |
| 3 | 2027 calendar level: 2026 held, mean 2025-26, mean 2019-26, 2024 | OP 3.67 / 3.61 / 3.64 / 4.09; AS 3.31 / 3.26 / 3.28 / 3.69; TB to 4.25; GR to 3.73 | no | same call |
| 4 | Interest rates in place of year effects (floating or OCR, lag 0, 6, 12, held at Dec 2026) | OP 3.59 to 3.65, AS 3.27 to 3.33, TB 3.76 to 3.82, GR 3.31 to 3.35, ND base 2.76 to 2.79 | no | same call; the prompt's "hold interest rates" obeyed |
| 5 | Half-year calendar effects, H2 2026 held | OP 3.66, AS 3.29, TB 3.80 | no | same call |
| 6 | Age bins 1, 2, 3, 4, 6 months | OP 3.68 / 3.68 / 3.67 / 3.65 / 3.57; GR 3.37 / 3.36 / 3.34 / 3.29 / 3.13 | no | LL: 2-month 47.6 and 4-month 113.8 below 3-month; 6-month LR 473 |
| 7 | Fit from 2020, 2021, 2022; consumer books only | OP 3.68 / 3.69 / 3.70 / 3.67; AS 3.32 / 3.27 / 3.24 | no | same call |
| 8 | Young books' own age forms on the curve | OP 3.56 (linear) to 3.79 (quad); GR 2.66 to 3.67, **GR quadratic 4.84** | **GR quad flips** (4.84 > 4.25) | refused: LR 2.76 on 2 df, p 0.25, extrapolated 12 months past GR's last age; prompt "as the record honestly supports". Pinned by the prompt plus standard practice; blocks do not name the figure (FIX_NOW 4). |
| 9 | Northern tail: exponential by likelihood from peaks 17 to 30; WLS from 18 or 24 | 3.07 to 3.17; 3.04 to 3.13 | no | inside band 2.99 to 3.23 |
| 10 | Northern log-link decay | peaks 17-20: 3.28 to 3.35 (back-test z 3.6 to 4.6; 3.9 to 7.2 LL below the exponential); peaks 23-30: 3.11 to 3.19 | no | stays either way |
| 11 | Northern floor: free / fixed 0.1, 0.2, 0.3 / hold | free MLE -0.14 (from 18), 0.03 (24), 0.17 (30, ND 3.37, back-test z 6.7); fixed 3.34 / 3.56 / **3.79**; hold **3.72** | floor >= about 0.26 and hold flip | free floor fit refutes a positive floor (LR vs none 1.65 from 18); fixed 0.30 refused by LR 22.0; hold misses 2026 by 18.0 SE. Refuted by pack figures. |
| 12 | Eastern: its own decay from its peak (months 2 or 3 to 10) | ED 2.69 / 2.56 (stays) | **flips** | the same method on the Northern months 2-10 or 3-10 under-predicts its months 11-22 by 11.0 and 14.0 SE (3,075 observed, 2,522 and 2,389 predicted). Refuted by a pack figure. |
| 13 | Eastern level read from month 0, 1, 2, 3 | 4.11 / **4.31** / **4.28** / **4.18** | the hurried route reaches ED's call from month 1 on | not a golden fork: it moves the wrong approach's figure, not the golden's call (FIX_NOW 2) |
| 14 | Eastern transport grid (smooth 1/3/5, scale ratio/LS, from 0/3, ND fit from 18/24) | ED 4.88 to 5.22, ND 3.04 to 3.13 | no | inside bands |
| 15 | Dollar windows: 22 listed plus 12 neighbours (17-4, 16-5, 16-6, 18-7, 18-3, 17-7, 15-5, 22-6, 18-8, 22-5, 17-3, 19-3) | admitted TB 3.56 to 3.82, AS 3.00 to 3.31; next-door refused (20-5, 20-4, 19-4, 17-6, 17-5) TB 3.56 to 3.81, AS 3.00 to 3.30; **12-0: AS 2.32**; 15-3 and 24-12: AS 2.67 | **12-0 flips AS** | refused by 52.35 LL (LR 104.7) below 18-5; policy 4.4 "as close ... as the record honestly supports". Pinned, but the blocks give no figure for it (FIX_NOW 4). |
| 16 | Simple instead of log moves | 18-6: TB 3.94, AS 3.46; 18-5: 3.79, 3.29 | no | inside bands |
| 17 | Shares over 8 quarters | TB 3.85, AS 3.35 | no | inside bands |
| 18 | One sensitivity per book | AS 2.26 (stays) | **flips AS** | 2022 check: 1.042 predicted vs 2.987 observed (borrower fit 3.025). Pinned. |
| 19 | Exposure by ANZSIC class (each borrower at its class's balance-weighted mean share) | TB 3.33, AS 2.82 | no, but both **outside** their bands (3.46, 2.88 floors) | 2022 check: 1.372 predicted vs 2.987. Refuted by a pack figure; blocks should name it (FIX_NOW 5). |
| 20 | No dollar term | AS 2.29 | flips AS | same 2022 check |

Not computed: restructured loans re-aged from their new number (2,435 of 263,299 register rows, 0.9 per cent; CRP-07
3.5 pins following the first number, and no book's gap to its line is under 6 per cent).

3. **Strongest rival** (rule 2): for the district books, each flood's own record extrapolated (Eastern own decay, fork
   12; Northern hold, fork 11); both are refuted by the Northern flood's own months (11.0 to 14.0 SE and 18.0 SE). For
   the business books, a coarser exposure (book or class, forks 18 and 19), refuted by the 2022 split. For the young
   books, a book-specific age curve (fork 8): no form fits significantly; the one that crosses (GR quadratic) has p
   0.25. None survives.
4. **Population as named:** the six CRP-07 books, loans performing at 31 December 2026, balance-weighted at that date;
   the blocks price exactly that population. No cured loan sits in the performing set (0).
5. **Convention check:** no runs yet; my own first attempt differs from the blocks only on the Eastern chain, which is
   an author error, not a convention.
6. **Prompt-instruction replay:** "more than one and a half times" (strict, no ties); "weighted by the balances ...
   still performing at that date" (fork 1 pinned); "Hold interest rates, the exchange rate and prices": the TWI held at
   80.33 is obeyed; a literal solver who models rates and holds them reaches the same call (fork 4); no price index
   ships. "As close to what 2027 will bring as the record honestly supports" is the business-word selection pin the
   likelihood and back-test refusals rest on. No departure.
7. **Margin:** ND 3.10 vs 3.62, admitted spread 3.04 to 3.19: not thin. ED 4.94 vs 4.14, spread 4.88 to 5.22: not thin.
   AS 3.31 vs 2.64, admitted spread 3.00 to 3.46: gap 0.67 under twice the spread (0.92), **thin, a note**. OP 3.67 vs
   3.44, spread 3.59 to 3.70 on admitted routes (twice: 0.22 against a gap of 0.23), 3.56 to 3.79 with the refused own
   forms: **thin, a note**. No defensible variant crosses.
8. Computed then declined: no runs.
9. **Reproducibility:** nothing random in the blocks; no seed needed.
10. **Data anomalies:** re-run rows (never differ on default), mixed date formats (d/m/Y before April 2021), one-letter
    statuses, restructures (CRP-07 3.5), branch recode (CRP-07 2.1 says the register names the book). All resolved
    by a quoted line or a data identity; none moves a graded figure.
11. **Giveaways:** none; no file states a book's 2027 rate or the call.
12. **Decide:** pinned.

### The admission rule (the caller's question)

The rule is stated per step, not once: step 1.4 (the 2.58 SE back-test), step 2.4 (within 1.92 of the best
log-likelihood), step 3.3 ("none rejecting the curve at 5 per cent"). It is reachable: every threshold is a standard
5 per cent or 1 per cent test a run can apply, and the prompt's "as the record honestly supports" points to it. It
reproduces where the blocks quote it (four windows; p 0.107; LR 22.0; 18.0 SE). Two gaps, neither moving a call:
- Non-nested forms with a different number of parameters fall under neither clause: 2- and 4-month age bins (45 and 30
  parameters against 35) and a rate covariate in place of the year effects (12.3 LL below with 6 fewer parameters).
  The bins are dominated (47.6 and 113.8 LL below); the rate models land OP 3.59 to 3.65.
- The forms the rule refuses that would cross a line are not all named with their figures: GR quadratic 4.84, the 12-0
  window AS 2.32 (the hold 3.72 and the 0.30 floor 3.79 are named).

## Audit lines

- **correctness:** the call reproduces. The Eastern chain does not: ED 4.94 (blocks 5.28), its scale 0.545 (0.621),
  the Northern months 0-10 O/E 2.43 (2.05), the Eastern 1.79 (1.67), the level read 4.11 and 6.46 (3.84 and 6.20).
- **figures_checked:** 31 rows above.
- **mismatches:** the eight Eastern-chain figures above; GR own 2026 rate 2.31 (2.30); young own-form p upper ends
  (0.53 and 0.75 against 0.63 and 0.90); refused-window LL range 2.15 to 59.56 (2.2 to 59.7); borrower 2022 prediction
  3.025 (3.027); AS 3.310 (3.32).
- **decision_reproduces:** yes.
- **determinism:** pinned.
- **unpinned_forks:** none. Pinned forks that would move a call: default at balance at default (OP 3.24, CRP-07 3.4);
  Northern hold (ND 3.72, 18.0 SE) and floors of 0.26 or more (ND 3.79 at 0.30, LR 22.0); Eastern own decay (ED 2.56
  to 2.69, Northern back-test 11 to 14 SE); one sensitivity per book (AS 2.26, 2022 check 1.042 vs 2.987); no dollar
  term (AS 2.29); 12-0 window (AS 2.32, LR 104.7); GR quadratic tilt (GR 4.84, p 0.25).
- **giveaways:** none.

## Findings and fix (where: solution only)

1. **FIX_NOW (SOLUTION_WRONG), step 1.2 to 1.5, Combine 1, Final Recommendation, Alternative 1.** Regenerate the
   Eastern chain from the shipped pack: Northern O/E months 0-2 and 0-10 (mine 2.43, 2.43), months 11-22 (3.14),
   Eastern months 0-10 (1.79), scale (0.545), 2027 multiple (1.64 to 2.77), ED 2027 (4.94), the route range (4.88 to
   5.22). The band 4.81 to 5.79 admits mine; recentre it on the corrected point (at least 3 per cent each side and the
   route spread), and restate "the Eastern district defaults at 5.28" in the Final Recommendation.
2. **FIX_NOW, step 1.3 and wrong approach 1.** The level read reproduces at ED 4.11 (not 3.84) and ND 6.46 (not 6.20).
   ED 4.11 is 0.03 under its 4.14 line, and a level read that drops the partial flood month (O/E 0.92) gives 4.31,
   which moves: the hurried route gets the Eastern call right. The route still fails through the Northern district
   (6.46, moves), so the set claim (ND, AS, OP) holds; restate the figures and say so. (For the build: ED's shortcut no
   longer carries a loss on its own. That is a difficulty question, not part of this verdict.)
3. **FIX_NOW, step 2.4.** Say why the point estimate uses 18-6 when 18-5 fits best (0.38 LL better; TB 3.69, AS 3.16),
   or report the best fit. Either way the figure stays inside its band.
4. **FIX_NOW, state the admission rule once, in the alternatives box.** Write it as one sentence covering nested forms,
   non-nested forms with equal and with unequal parameter counts (for example, likelihood less one per parameter), and
   the Northern back-test. Then name each refused form that crosses a line, with its figure: GR quadratic 4.84 (LR 2.76
   on 2 df), the 12-0 window AS 2.32 (52.4 LL below), the 0.30 floor 3.79, the hold 3.72.
5. **FIX_NOW, alternative 3 or wrong approach 2.** Add the class-level exposure (TB 3.33, AS 2.82, both under their
   band floors) with its refutation (it predicts 1.372 for the 2022 split against 2.987), or widen the bands to admit
   it. The call does not move.
6. **FIX_NOW, minor.** GR own 2026 rate 2.31; own-form p ranges GR 0.08 to 0.53 and OP 0.56 to 0.75 (or name the
   forms that give 0.63 and 0.90); refused windows 2.2 to 59.6; borrower 2022 prediction 3.025.

Notes (no action required): thin margins on Online personal (3.67 vs 3.44; admitted routes 3.59 to 3.70) and Agri
services (3.31 vs 2.64; 3.00 to 3.46), with no defensible variant across either line. Step 3.2's wording
("Online personal 3.27, under its line of 3.44") is now correct and the shortcut moves OP's call.

## Addendum (2026-12-10): the Eastern chain recheck. Findings 1 and 2 withdrawn

The coordinator's diagnosis is right. My `expected()` built the year (and age-bin) dummies from the rows it scored
and dropped the first level present as the reference. On the Northern rows from January 2023 that silently zeroed the
fitted 2023 effect (0.170). On the all-2026 Eastern rows it zeroed the 2026 effect (0.074). I rescored with
`expected_fixed()` in `work/m.py`, which reads every effect from the fitted parameters' names. On the fit sample it
equals the old function to 4e-15, and observed over expected is 1.000 in every year and every book. On the Northern
rows the corrected expected is 1.1849 times mine in months 0 to 11 and the same from month 12 on (85.9 in month 0;
85.14 in month 12). On the Eastern rows it is 1.0763 times mine.

Corrected figures (blocks in brackets):
- Northern observed over expected: months 0 to 2 2.047 (2.05), months 0 to 10 2.053 (2.05), months 11 to 22 3.094
  (3.09). Months 18 to 20 (3.97), 45 to 47 (1.27) and 2026 (1.311) are unchanged.
- Eastern months 0 to 10: 1.667 (1.67). Scale: 0.621 (0.621). 2027 hazard multiple: 1.59 at month 11, 3.02 at the
  profile's peak, 2.45 at month 22 (1.59 to 3.02).
- **Eastern district 2027: 5.265 (5.28).** I read the 0.015 gap as my flat 1.1 per cent a month early repayment.
  Northern 3.102 is unchanged.
- Transport grid (smoothing 1, 3 or 5 months; ratio or least squares; from month 0 or 3; Northern fit from 18 or 24):
  Eastern 5.16 to 5.62 (4.98 to 5.63), Northern 3.04 to 3.13. All inside the bands; the same books move.
- Level read: Eastern 3.83 (3.84, stays), Northern O/E 2.221, rate 6.19 (6.20, moves). Dropping the partial flood
  month gives 4.01, and from month 2 or 3 it gives 3.98 and 3.89. Every level variant stays under the 4.14 line, so the
  hurried route does miss the Eastern call. My "4.31, moves" was the bug.
- Eastern own decay from its peak: 2.59 (from month 2) and 2.49 (from month 3), both of which stay. The same method on
  the Northern months 2 to 10 or 3 to 10 predicts 1,271 and 1,312 defaults in months 11 to 22 against 3,075 observed
  (50.6 and 48.7 SE). A level on the Northern months 0 to 10 misses by 22.9 SE. The refutation is stronger than
  reported above.
- Unaffected: everything the projection carries (it reads parameters by name), the young-book own forms (scored on
  the full fit table), the hold, the back-test, the floors and every business figure. The 2022 ratios (1.042, 3.025,
  1.372) are ratios within one year, so the dropped year effect cancels out of them.

**Revised verdict: DETERMINISTIC (no SOLUTION_WRONG). Disposition: FIX_NOW**, for findings 3 to 6 only (the 18-6
window choice; one admission rule naming GR quadratic 4.84 and the 12-to-0 window's Agri 2.32; the class-level exposure,
which lands at TB 3.33 and AS 2.82; the minor figures). Findings 1 and 2 are withdrawn. One residual note: the blocks'
Eastern route range starts at 4.98, below my grid's 5.16; the band (4.81 to 5.79) admits both.
