# task3 determinism check, pass 4 (re-judge after the re-cut)

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, Part B), 2026-12-08;
prompt.txt fc07668207b743322337ff8c72bc967e, target.zip bcfef87249b595a2d028fd4f83341c24, submission.md
3709c4493b153ab81a05c060197405e3; workspace /tmp/holistic-task3-determinism-h4wx4_mt (15 inputs); no runs yet.
Every figure below was computed in code from the shipped files (work/ in the workspace; Python run with -I).

**Verdict:** DETERMINISTIC. The call (fund Ashby, Brook, Calder, Garrow; not Dunmore, Elm, Fenner, Holt) is forced:
every rival that crosses the line is ruled out by a quoted line, a data identity or a computed figure.

**Disposition:** FIX_NOW (answer blocks only). Step 2's bands miss three defensible rivals that keep the call (the
binomial logit, the within-sweep fixed-effects fit, the author's own knots with the whole hours curve free by dress),
and the alternatives box says "the 8 forms of curve and dress the rows keep" all land inside the bands, which holds
only for the global forms.

**Scores:** none (pre-run pass; Part C waits for the runs).
**Spread:** across the defensible step 2 forms Ashby's share runs 7.76 to 8.33 per cent (base 8.05, about -3.6 to +3.5
per cent; twice the spread about 7.2 per cent). At the golden the nearest corridors clear their lines by 9.0 per cent
(Dunmore, 177.7 against 195.3 thousand) and 9.9 per cent (Ashby, 225.0 against 204.8), both beyond twice the spread:
not thin. At the worst defensible form Dunmore is still 5.8 per cent under (183.9) and Ashby 5.9 per cent over
(216.8).

## Step 0
Answer present (recommendation, three steps with figures, combine, alternatives). Inputs belong: the eight corridors,
RP-1, PCS-2, the plan and the cost schedule all match the prompt and the blocks. Pass.

## Part A: correctness
All reproduced exactly:
- **Step 1, boardings (thousand):** Ashby 1,585; Brook 1,294; Calder 1,093; Dunmore 1,466; Elm 1,175; Fenner 1,798;
  Garrow 1,250; Holt 1,967.
  - Conform: 91,914 rows, then 90,997, then 88,384 rows in 4,360 trip groups.
  - The fit's checks: closing gap 6.28 as recorded, 0.50 after the fit; type disagreement 21.5 as recorded, 3.0
    after; out below in on 57.7 per cent of trip groups; types A to D 6.8, 4.5, 3.2 and 2.1 per cent.
  - Rivals: own-side load 1,517 (disagreement 6.9); miss as a share of true passages (refitted nonlinearly) 1,586;
    larger side 1,594.
- **Step 2, share without a valid fare when no inspector is seen (per cent):** 8.05, 21.03, 21.83, 5.96, 7.11, 3.24,
  11.16, 5.15.
  - Model: Poisson, log link, a level per corridor and band, plus team dress, stops ridden, dress by stops ridden and
    hours into the sweep. Read at plain clothes, the boarding stop, minute 0, and weighted by the recorded passages
    in.
  - Scale 0.966. Condition profile 0.65 for the fit, 19.09 for the recorded shares. Garrow's recorded share 6.69.
  - Rival readings: uniformed 8.67 (Garrow); hour one 9.75; checked-rider weights 8.79 / 11.46.
  - Hours forms: log(1 + h) up 461.3 scaled, profile 2.89; square root up 637.7; hour categories 0, 1, 2, 3, 4+ up
    367.6 (Ashby 7.49), and with minute 0 as its own category up 266.9 (Ashby 8.00).
  - Dress-by-hours fits: 0.0 on 1 term; quadratic by dress 0.8 on 3 terms (8.10); bends free by dress 8.07; cubic by
    dress 7.97; first five hours 11.14; corrected-boardings weights 11.18.
- **Step 3, factors:** 1.047, 1.048, 0.973, 0.993, 1.025, 1.033, 0.981, 1.004.
  - Corridor hours: 75.67 to 92.35. The 16 changes, from +4.60 to -5.83, match the blocks.
  - Rivals: weekday-weighted months give the same factors; whole year gives Ashby 1.059 and Garrow 0.959; weekday
    trips give 1.023 and 1.003.
- **Combine, lost revenue against the line (CAD thousand):** 225.0/204.8, 555.3/204.8, 437.0/189.0, 177.7/195.3,
  157.9/211.2, 111.6/198.5, 245.5/198.5, 195.2/217.5.
  - One network factor (1.680): adds Holt (219.5 against 217.5). Its refutation is the corridor lowering, 33.0 per
    cent (Holt) to 44.9 per cent (Ashby).
- **Internal consistency:** the recommendation follows RP-1 section 3 (60 per cent of lost revenue covers cost, the
  same as lost revenue against cost over 0.60). Figures agree across the blocks.

## Audit lines
- **correctness:** correct.
- **figures_checked:** all deciding figures, every alternative-box figure except the "earliest plain-clothes checks"
  9.19. That one is not computed because its row selection is not stated, and the reading is ruled out by RP-1 2.2
  and 2.3 whatever its value.
- **mismatches:** none in the figures. One claim is overstated: "the 8 forms of curve and dress the rows keep put
  Ashby at 7.97 to 8.10 with every corridor inside its band". The author's own knots (1, 2, 4 hours) with every slope
  free by dress are kept by the rows too:
  - deviance -2.5 on 7 terms; profile 0.71;
  - shares Ashby 8.33, Calder 22.60, Dunmore 6.17, Elm 7.36, Garrow 11.56, Holt 5.33, so 6 of 8 above their bands;
  - same call.
- **decision_reproduces:** yes.
- **determinism:** pinned (see the fork list; the call-crossing rows are all refuted).
- **unpinned_forks** (graded figures only, never the call):
  1. Step 2 by binomial logit (the neighbour family): Brook 20.23 and Calder 21.00, 2 of 8 below their bands; Ashby
     229.4 against 204.8, same call. The log link fits better (binomial log-likelihood -239,076.0 against -239,102.7
     at equal terms), but no shipped document says the link is chosen that way.
  2. Step 2 with the hours slope estimated within sweeps (conditional Poisson with sweep fixed effects; slope -0.116
     against -0.135 pooled): Ashby 7.76 and Brook 20.34, 2 of 8 below their bands; Ashby 216.8 against 204.8, same
     call.
  3. Step 2 with the author's own knots and the whole curve free by dress: 6 of 8 above their bands, same call.
- **giveaways:** none (no file states the call or a deciding figure; the network map, feedback, fault log, ledger and
  on-time file are distractors).
- **seeds:** nothing random; every fit is deterministic.

## Fork list (each row run in code; "band" = a graded figure leaves its band; "call" = the funding set changes)
| # | Fork | Figure | Band | Call | Answer |
|---|---|---|---|---|---|
| 1 | S1 counts as recorded (passages in) | Ashby 1,340 | out | flips: B, C, G | refuted: closing gap 6.28 against 0.50; out below in on 57.7% of trip groups |
| 2 | S1 load as each side's own passages | Ashby 1,517 | 6 of 8 out | same | refuted: type disagreement 6.9 against 3.0 |
| 3 | S1 load as vehicle onboard load (rival family) | Ashby 1,159 | out | flips: B, C | refuted: closing gap 3.54 against 0.50; corrects below recorded counts |
| 4 | S1 miss as share of true; with month load | 1,586; 1,585 | in | same | valid route |
| 5 | S1 close on larger side; unweighted; month groups | 1,594; 1,585; 1,583 | in | same | valid route |
| 6 | S1 knots (four other sets) | Ashby 1,579 to 1,587 | in | same | valid route |
| 7 | S2 recorded share | Ashby 4.44, Garrow 6.69 | out | flips: B, C | refuted: profile 19.09 against 0.65; RP-1 2.3 |
| 8 | S2 read at a uniformed team | Ashby 6.25 | out | flips: B, C | pinned: prompt "when they see no inspector about"; RP-1 2.3 "none has been seen" |
| 9 | S2 read at hour one | Ashby 7.03 | out | flips: B, C, G | pinned: RP-1 2.2 (sweep starts at first boarding) with 2.3 |
| 10 | S2 hours log(1 + h) | Ashby 8.71; Dunmore 192.4/195.3 | 8 of 8 out | same | refuted: +461.3 scaled deviance on equal terms; profile 2.89 |
| 11 | S2 hours square root | Ashby 8.96; Dunmore 198.0/195.3, Holt 220.6/217.5 | out | flips: adds D, H | refuted: +637.7 on equal terms; profile 2.88; 19,291 uniformed rows at minute 0 observe the curve there |
| 12 | S2 log(1 + h) free by dress | Ashby 9.89 | out | flips: adds D, H | refuted: +359.5 deviance against the base; profile 2.35 |
| 13 | S2 hour categories; with minute 0 | 7.49; 8.00 | 8 of 8 out; in | same | refused, +367.6 / +266.9 scaled; reported in the blocks |
| 14 | S2 global dress-free forms (linear, quadratic, cubic by dress; plain-clothes rows only; bends free by dress) | Ashby 7.97 to 8.10 | in | same | valid routes |
| 15 | S2 author's knots 1, 2, 4 with every slope free by dress | Ashby 8.33 | 6 of 8 out | same | NO PIN FOUND for the figure: band (FIX_NOW) |
| 16 | S2 local dress-free curves read where no plain-clothes row sits: knot at 0.75 h; B-spline df 4 and df 5 by dress | 9.37 (flips: adds D, H); 8.79 (Dunmore 194.1/195.3, same); 12.88 (flips: adds D, E, H) | out | see figure | does not count: standard practice does not carry a group-specific flexible curve beyond the group's support (plain clothes start at 30.0 min). No dress-by-hours term is supported in any form (deviance -0.2 to -4.3). The read's standard error is 0.146, 0.123 and 0.435 on the log scale against 0.006, with 95% intervals of 7.05 to 12.49, 6.89 to 11.17 and 5.47 to 30.13 that hold the base. Under the parallel fit the earliest plain-clothes bins sit at observed over expected 1.01, 1.04 and 0.98 |
| 17 | S2 hours slope within sweeps (sweep fixed effects) | Ashby 7.76, Brook 20.34 | 2 of 8 out | same | NO PIN FOUND for the figure: band (FIX_NOW) |
| 18 | S2 binomial logit (neighbour family) | Brook 20.23, Calder 21.00 | 2 of 8 out | same | NO PIN FOUND for the figure: band or a stated refuting figure (FIX_NOW) |
| 19 | S2 stops categorical; stops log(1 + s) | Ashby 8.04; 8.05 | in | same | valid |
| 20 | S2 no dress-by-stops term | Ashby 8.31 | 4 of 8 out | same | refuted: deviance +155.2 on 1 term dropped |
| 21 | S2 weights: riders checked; corrected boardings | Ashby 8.79; Garrow 11.18 | 4 of 8 out; in | same | pinned: prompt "share of its riders", RP-1 2.4 sums boardings |
| 22 | S2 window: 2026 checks only; handheld rows only; first five hours | Garrow 11.36; 11.14; 11.14 | in | same | window pinned by RP-1 2.3 ("last three calendar years") |
| 23 | S2 one network factor (1.680) | Garrow 11.23, Holt 219.5/217.5 | out | flips: adds H | refuted: the lowering runs from 33.0% to 44.9% by corridor |
| 24 | S3 whole year; weekday trips | Ashby 1.059 / 1.023 | out | same | pinned: Planning basis ("takes effect on the first day of the month", "scheduled running time") |
| 25 | S3 weekday-weighted months; route-average running time; additive growth | 1.047; 1.045; 1.047 | same; 0.001 to 0.003 off | same | pinned by the Planning basis wording |
| 26 | Constants: 0.60, cost, fare (RP-1 3.1, cost schedule); 1.2% and 0.40 (Planning basis); doors (fleet register) | as filed | n/a | n/a | all filed; the knots and the admission constants (1.25, 5.0, 1.0) set bands only (row 6) |

**Strongest rival run:** the within-sweep fixed-effects design for step 2 (row 17). It is the most rigorous standard
design the pack affords against the pooled fit, and it keeps the call (Ashby 216.8 against 204.8). For step 1 the
strongest rival is the onboard-load family (row 3), refuted by the closing identity.

**Prompt-instruction replay:** "under the funding rule" is followed literally (RP-1 section 3). "One committed figure
each and not a range" is met. No departures.

**Data anomalies:** each has a forced resolution:
- out-of-service runs: PCS-2 1.2;
- second uploads: identical summaries;
- renumbered routes: route register;
- lower-case sensor types and dress, paper "B"/"B+k" stops and whole minutes: RP-1 5.1. Dropping the paper rows
  leaves every figure in band (row 22).

## Fix
Where: solution (answer blocks only); no prompt or pack change.
1. In step 2's sub-step 4 and alternative 5, replace the "8 forms ... every corridor inside its band" claim with the
   actual split:
   - The global forms (one curve shape over the whole day, free or not by dress) land at Ashby 7.97 to 8.10.
   - The local dress-free forms whose plain-clothes segment is fitted on under an hour of rows and carried back
     across the 30 minutes with no plain-clothes row are not estimates of the condition. State the read standard
     error (0.068 to 0.435 against 0.006) as the reason.
   - Alternatively, admit the 1, 2, 4 hour fully free hinge to the bands.
2. Widen step 2's bands to admit the defensible rivals that keep the call:
   - lower edges: Brook to 20.2 or below (logit 20.23, sweep-FE 20.34); Calder to 21.0 or below (logit 21.00); Ashby
     to 7.75 or below (sweep-FE 7.76).
   - upper edges, if fix 1 admits the fully free hinge: Ashby 8.33, Calder 22.60, Dunmore 6.17, Elm 7.36, Garrow
     11.56, Holt 5.33.
   - Or state a refuting figure in the blocks for each rival. For the logit that is the binomial log-likelihood gap of
     26.7 at equal terms, but the audit does not count fit alone without a shipped rule.
   - Every wrong approach stays outside the widened bands: uniformed 6.25, hour one 7.03, hour categories 7.49,
     recorded 4.44, log(1 + h) 8.71.
3. Add the binomial logit and the sweep fixed-effects design to the valid routes with their figures. Six valid routes
   are already listed, so merge two of the existing step 2 routes.
