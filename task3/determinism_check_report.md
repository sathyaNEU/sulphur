# task3 determinism check (Holistic Audit v6, Step 0, Part A and Part B), 2026-12-08

Cut judged: prompt.txt fc07668207b743322337ff8c72bc967e, target.zip 7b34c723971631aa7d622def92b1a205,
submission.md bb9735ad7ba0820f634f01de808c929b (answer fields: Final Recommendation, Supplementary Questions,
Step-by-Step, Alternative Answers / Paths; tags left out). Workspace from `holistic.py --mode determinism`, 15 input
files; the pack unzipped fresh and worked from a scratch copy. This pass replaces the report judged on 63b21c9 /
950994f (kept in git, 0ca3d09), as the brief asked.

**Verdict: NOT_DETERMINISTIC. Disposition: SEND_BACK** (one pack or prompt change for step 2's reading at the
sweep's start, below). Three block-only items are listed under Fix; they are FIX_NOW items in their own right but do
not change the disposition.

## Step 0

Answer present, with figures. The inputs belong to the task: the eight corridors, the routes, RP-1, PCS-2, the plan
and the cost schedule all appear in the pack. Pass.

## Part A: correctness

Deciding figures: the call (Ashby, Brook, Calder, Garrow funded; Dunmore, Elm, Fenner, Holt not), the 8 x 3 asked
figures, the lost revenue against each line, and the 2027 cost lines (cost / 0.60, RP-1 3.1).

| Figure | Mine (derived first) | Author | Agree |
|---|---|---|---|
| Step 1 conformance: rows after out of service and the second upload; after the renumbered merge; trip groups | 90,997; 88,384; 4,360 | same | yes |
| Ashby recorded passages in; groups with out < in; in/out gap by type A to D; recorded closing gap | 1,340k; 57.7%; 6.81 / 4.53 / 3.18 / 2.14; 6.285 | 1,340; 57.7; 6.8 / 4.5 / 3.2 / 2.1; 6.28 | yes |
| Step 1 boardings (thousand), base fit as the block describes it | Ash 1,583, Bro 1,292, Cal 1,091, Dun 1,464, Elm 1,173, Fen 1,797, Gar 1,248, Hol 1,966 | 1,585 / 1,294 / 1,093 / 1,466 / 1,175 / 1,798 / 1,250 / 1,967 | yes (all inside the bands, 0.1 to 0.2% low) |
| Closing gap corrected; type disagreement | 0.50; 3.17 | 0.50; 3.0 | yes (the disagreement within rebuild tolerance) |
| Step 2 share (%) at plain clothes, the boarding stop, hour 0, bands weighted by recorded passages in | 7.93, 20.76, 21.51, 5.88, 7.19, 3.15, 11.37, 5.03 | same | yes, exactly |
| Step 2 conformance: rows, riders checked, without a fare, paper rows / sweeps; Pearson dispersion | 216,257; 2,615,709; 173,580; 3,938 / 140; 0.9652 | same; 0.965 | yes |
| Step 2 condition profile, fit against recorded | 0.83 against 18.70 | same | yes |
| Step 3 2026 weekday hours by corridor | 75.67, 72.95, 69.00, 66.47, 90.75, 90.70, 68.53, 92.35 | same | yes |
| Step 3 change hours per route (16 rows) | +4.60 ... +4.25, every row | same | yes |
| Step 3 change (%) and factor | +8.62/1.047, +8.90/1.048, -9.61/0.973, -4.68/0.993, +3.21/1.025, +5.18/1.033, -7.66/0.981, -2.00/1.004 | same | yes, exactly |
| Lost revenue vs line (CAD k) | Ash 221.1 v 204.8; Bro 547.6 v 204.8; Cal 430.2 v 189.0; Dun 175.1 v 195.3; Elm 159.0 v 211.2; Fen 108.4 v 198.5; Gar 249.7 v 198.5; Hol 190.6 v 217.5 | 221.4, 548.4, 430.8, 175.4, 159.4, 108.4, 250.0, 190.7 | yes |
| The call | A, B, C, G | A, B, C, G | yes |

Internal consistency: every figure is stated the same way across the fields; the leave-out claims (step 1 alone gives
B, C, G; step 2 alone B, C; step 3 alone the call) reproduce; the box's claims reproduce (route 3 closed on the larger
side 1,592; the miss as a share 1,584; riders-checked weighting 8.66 / 11.87; whole-hour categories 7.44 / 10.70;
minute 0 with half hours 7.85 / 11.28; uniformed at hour 0 Garrow 8.90; hour one 9.98; wrong approach 2's factor
1.7074, funding B, C, G, and 1.759 funding A, B, C, G, H with Holt 219.2 against 217.5; the conditions lower the
record by 34.6 to 46.0 per cent by corridor). Correctness: the author's figures reproduce.

**Step 3 replayed under every reading the Planning basis leaves open** (80 combinations): months as twelfths, by
weekdays or by calendar days give the eight factors at three decimals (max drift 0.0004). Every band's running time
is constant within route, direction and band in the timetable (spread 0), so the added trip's running time is forced
(mean, median, min, max all equal); a route-average running time breaks the basis's "that band's scheduled running
time" and moves 6 to 7 factors by 0.001 to 0.003. Trips in place of hours (Ashby 1.023, Garrow 1.003) and the whole
year (1.059, 0.959) break the basis's definitions, as the box says. Additive growth (1 + 0.012 + 0.40 x change) moves
1 or 2 factors by 0.001 and is ruled out by the basis's "x". No route carries both a trip change and minutes on every
trip, so the order is never in question. Step 3 is forced.

## Part B: determinism

**Committed answer:** fund Ashby, Brook, Calder, Garrow. Ashby is the nearest to its line (221.4 against 204.8, 8.1%
over); Garrow 26% over; Holt and Dunmore 12% and 10% under.

**Deciding step for the knife edge:** step 2's reading of the share "when no inspection is under way on the vehicle
and none has been seen on the corridor that day" (RP-1 2.3) for plain-clothes pairs at the sweep's first minute.
Plain-clothes pairs are never observed before 60 minutes into a sweep (their minimum `min_since_sweep_start` is 60.0;
uniformed teams run from 0). So the plain-clothes rate at hour 0 is read only by extrapolation, and the blocks'
extrapolation rests on one assumption no file states: that the plain-clothes effect is the same at every hour into the
sweep (one dress term, one shared hours line).

**The data reject that assumption at 5 per cent, and dropping it crosses the line.** Fitting the hours curve
separately by dress:

| Hours-by-dress model (same corridor x band levels, ride terms) | LR vs base (dev / 0.965), df, p | Cluster Wald (by sweep) | Condition profile | Ashby share | Ashby lost v line | Call |
|---|---|---|---|---|---|---|
| base (parallel line) | | | 0.83 | 7.93 | 221.1 v 204.8 | A B C G |
| dress-specific slope (P:hrs) | 1.8, 1, 0.18 | | 0.84 | 7.79 | 217.4 | A B C G |
| shared quadratic + dress slope | 6.97, 2, **0.030** | | 0.75 | 7.62 | 212.5 | A B C G (5 of 8 shares out of band) |
| **separate quadratic per dress** | **9.72, 3, 0.021** | **p 0.023** | **0.65** | **7.26** | **202.6** | **B C G** |
| separate cubic-in-shape per dress | 9.73, 4, 0.045 | | | 7.27 | 202.8 | B C G |
| piecewise-linear, dress-specific (knots 2 h, 4 h) | 8.87, 4, 0.064 | | | 7.27 | 202.9 | B C G |
| natural spline df 4 + dress-specific curvature | 9.9, 5, 0.078 | | 0.64 | 7.29 | 203.4 | B C G |
| full dress-specific piecewise | 10.8, 5, 0.055 | | | 7.37 | 205.5 | A B C G |
| separate quadratic, the dress ratio held at its 1-hour value below 60 min | | | | 7.59 | 211.7 | A B C G |

The separate-quadratic fit is significantly better than the base on the blocks' own test (likelihood ratio at 5 per
cent, deviance scaled by 0.965), survives clustering by sweep (Wald p 0.023 on the three terms), beats the base on the
blocks' own condition profile (0.65 against 0.83), and extrapolates the plain-clothes first hours better on a backward
hold-out (fit on plain-clothes rows from 2 hours, predict their 1 to 2 hour rows: predicted over observed 1.023 against
1.035 for the base, held-out deviance 7,702.7 against 7,708.6). Its cluster-robust interval on Ashby's share is 6.76 to
7.76, against the flip point of about 7.35. Every step 1 rebuild I ran keeps this crossing (the 12 inside step 1's bands: Ashby
0.984 to 0.995 of its line; the refused own-side load, 0.947). Nothing in the prompt, RP-1, PCS-2 or the data rules it out: no file says the
plain-clothes effect is constant through a sweep, and the slice that would settle it (plain clothes in the first hour)
is not in the pack. "The base fits more simply" is not a pin. **NO PIN FOUND.** It drops Ashby: the call becomes
Brook, Calder, Garrow. This is a thin-and-contested margin in the Gate C sense: the decisive quantity has more than one
valid estimation and the valid range straddles the line.

The blocks list 70 step 2 rebuilds "with their splits by ... dress, the hours' form"; whatever they ran, the dress
-specific curvature that the data support at 5 per cent is not in the box or the battery's stated range, and the
battery's "971 variants, every one funds A, B, C, G" does not hold once it is added.

### Fork list (run in code; figures are mine)

| # | Fork | Class | Result | Leaves a band? | Call | Pin |
|---|---|---|---|---|---|---|
| 1 | Step 1 load as each side's own passages per door | basis | Ash 1,515k; type disagreement 7.2 v 3.2 | 6 of 8 under | same | data check (type agreement), F1 holds |
| 2 | Step 1 first knot 0, 1, 3 or 4 (the zero-below constant) | constant | Ash 1,575 to 1,584 | no | same | inside bands |
| 3 | Step 1 knot set (2-6-12-24; single knot 2) | curve form | Ash 1,589 / 1,592 | no | same | inside |
| 4 | Step 1 miss as share of true passages; monthly load grain | curve form, grain | 1,584; 1,582 | no | same | box routes 1, 2 |
| 5 | Step 1 weights none or 1/total | weights | 1,582; 1,583 | no | same | inside |
| 6 | Step 1 closing on the larger side, on the in side | closing | 1,592; 1,583 | no | same | box route 3 |
| 7 | Step 1 load per vehicle, not per door | unit | 1,582 | no | same | inside |
| 8 | Step 1 older types calibrated to type D's balanced count | estimator neighbour | Ash 1,463k (Ashby 204.6 v 204.8) | all under | B C G | refuted by type D's own out-short-of-in gap, 2.14% (the counters miss on D too) |
| 9 | Step 1 trip balance to the mean, no curve | textbook | Ash 1,308k | all | B C G (with step 2 as recorded) | refuted: gap 6.28 v 0.50, type A 21.5 off type D v 3.0 (reproduced) |
| 10 | Step 2 read at a uniformed team, hour 0 | reading | Gar 8.90, Ash 6.20 | all | B C | pinned: prompt "when they see no inspector about"; uniformed teams record 7.53 v 9.01 at the boarding stop 1 to 2 h in |
| 11 | Step 2 read at hour one | window | Ash 6.96 | all | B C G | pinned: RP-1 2.2 and 2.3, the sweep starts at the first boarding |
| 12 | Step 2 hours form: quadratic, cubic, spline df 4 (shared) | curve form | Ash 7.87 / 7.90 / 7.90 | no | same | inside |
| 13 | Step 2 hours as log(1 + h) | curve form | Ash 8.42, Gar 12.17 | yes | same | not refuted by a file; dev 416 worse, condition profile 2.93; band or refutation needed only if kept |
| 14 | Step 2 whole-hour categories; minute 0 + half hours | curve form | 7.44; 7.85 | yes; no | same | as the blocks say |
| 15 | Step 2 dress-specific slope; shared quadratic + dress slope | curve x dress | 7.79; 7.62 (5 of 8 out) | no; **yes** | same | **NO PIN; LR p 0.030, better profile** |
| 16 | Step 2 separate hours curve per dress (quadratic, spline, piecewise, cubic) | curve x dress | Ash 7.26 to 7.37 | yes, 6 to 8 of 8 | **B C G** in 4 of 5 | **NO PIN FOUND** |
| 17 | Step 2 stops ridden as categories; no dress-by-stops term | form | 7.93; 8.28 (Bro 21.67, Gar 11.87 out) | no; yes | same | second refuted by fit (dev 158 worse, profile 2.0) only |
| 18 | Step 2 negative binomial; hours by corridor; hours by band; dress by corridor | family, splits | 7.93; 7.88; 7.93; 8.07 | no | same | inside |
| 19 | Step 2 first five hours only; handheld rows only; boarding-stop rows only | rows | 7.91; 7.93; 7.97 | no | same | inside |
| 20 | Step 2 bands weighted by riders checked; by corrected boardings | weights | 8.66 / 11.87; (box) 11.39 | yes; no | same | pinned by RP-1 2.4 (boardings times the band rate), F3 holds |
| 21 | Step 3 months by weekdays or days; band running time mean/median/min/max | annualisation, constant | factors unchanged | no | same | forced |
| 22 | Step 3 route-average running time; additive growth | rule | 0.001 to 0.003 off | factors have no band | same | ruled out by the basis's wording |
| 23 | One network factor on the recorded shares (1.707 / 1.759) | wrong approach 2 | B C G / A B C G H | yes | moves | refuted: the conditions lower the record by 34.6 to 46.0% by corridor |

Prompt-instruction replay: "under the funding rule" (RP-1 3.1, cost over 0.60), "the factor by which the 2027 service
plan changes its boardings" (the Planning basis), "the share ... when they see no inspector about" (RP-1 2.3) and "one
committed figure each" are each followed literally by the blocks. No departure.

Reproducibility: nothing random in any step; no seed needed. Data anomalies (out-of-service rows, the second upload,
renumbered routes, lower-case codes, "B+n" stop codes, paper rows with whole minutes) each have a forced resolution
and none moves a graded figure. Giveaways: none (no file states the call, a funded set or a lost-revenue figure).

### F1 to F5 as now written

- **F1** closed: step 1's load "passages in and out per door per trip" rebuilds (Ash 1,583 against 1,585); the
  own-side load is refuted by type agreement (mine 7.2 against 3.2, the blocks 6.9 against 3.0).
- **F2** closed: the closing gap and the type disagreement rebuild from their definitions (6.285 recorded, 0.50
  corrected; 21.5 balanced, 3.17 fitted against the stated 3.0, inside rebuild tolerance).
- **F3** holds for the weighting (RP-1 2.4, exact reproduction) and the minute-0 category check (7.85 / 11.28). It
  does not close the reading at hour 0 for plain clothes: see the finding above.
- **F4** stated, but the claim "every one of 971 funds A, B, C, G" is true only of the families the blocks chose; the
  dress-specific hours family is missing from them and crosses.
- **F5** closed: 1.707 and its sizing reproduce (Holt 219.2 against 217.5 at 1.759).

## The audit's lines

- correctness: reproduces (every requested figure inside its band; step 2 and step 3 exact).
- figures_checked: 24 asked figures, 8 lost-revenue lines, the call; all agree.
- mismatches: none in value; F4's battery claim is over-broad (above).
- decision_reproduces: yes, under the blocks' model.
- determinism: **not_pinned**.
- unpinned_forks: step 2, the plain-clothes hours curve fitted separately from the uniformed one (data support p 0.021,
  cluster p 0.023, better condition profile and backward hold-out): Ashby 7.26 per cent, lost revenue 202.6 against
  204.8, call Brook, Calder, Garrow. Same family, piecewise and spline forms: 202.9 and 203.4, same call.
- giveaway file: none.

## Fix

1. **SEND_BACK, the pack (step 2):** the plain-clothes rate at the start of a sweep has to be measured, not
   extrapolated across an hour with no plain-clothes rows. Either ship plain-clothes checks in the first hour of some
   sweeps (pairs that open a sweep, a real deployment pattern), so the condition is a slice the data hold; or, if the
   generator means the plain-clothes effect to be constant through a sweep, find why the cut carries a dress-by-hours
   curvature significant at 5 per cent (cluster Wald p 0.023) and remove it at the source, then re-run the
   dress-specific family above and show every member keeps Ashby over its line. A prompt or document line cannot pin
   it without naming the method; if a line is used it must state a fact of the world (for example, that riders
   cannot tell a plain-clothes pair from other riders at any hour of a sweep), never the model.
   Whichever route, rerun forks 15 and 16 on the new cut; Ashby's 8 per cent margin is inside the step's
   extrapolation spread (7.26 to 7.93), so a design that widens it also closes the finding.
2. **FIX_NOW (blocks), once 1 is done:** step 2's bands must take the shared-quadratic-plus-dress-slope fit (Ash 7.62,
   Bro 19.96, Cal 20.68, Dun 5.66, Elm 6.91) or name a figure from the files that refutes it; the blocks' own LR test
   admits it (p 0.030) and it beats the base on the condition profile (0.75 against 0.83).
3. **FIX_NOW (blocks):** if log(1 + hours) (Ash 8.42, Gar 12.17) is to be refused, name the figure that refutes it in
   the box (its condition profile 2.93 against 0.83); and give step 3's factors their tolerance (exact at three
   decimals under the basis, with the 0.001 that additive growth or a route-average running time produces stated as
   outside it).

DETERMINISTIC or NOT_DETERMINISTIC: **NOT_DETERMINISTIC**. Disposition: **SEND_BACK** (fix 1), with fixes 2 and 3
in the blocks.
