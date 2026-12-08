# task3: determinism check (Holistic Audit v6, Step 0, Part A, Part B), 2026-12-08

Scope: prompt.txt fc07668207b743322337ff8c72bc967e, target.zip 63b21c9d76e77b8e0aee41b5f5626ce5 (fresh unzip, 14 files, md5s identical to the holistic.py workspace), submission.md 950994f8fd5e9138fc22ff4e1d2b1271; answer fields read: Final Recommendation, Supplementary Questions, Step-by-Step (Independent steps 1 to 3, Combine), Alternative Answers / Paths. Every figure below is computed in code from the shipped files (scripts under the judge's scratchpad `judge3/work/`).

## Verdict

**DETERMINISTIC. Disposition: FIX_NOW** (answer-block edits only; nothing solvers see changes).

The call (fund Ashby, Brook, Calder, Garrow; not Dunmore, Elm, Fenner, Holt) reproduces, and every rival that moves it is ruled out by a quoted line or a figure from the files. Three rivals push graded figures out of their bands without moving the call (step 1 load measured on one side only; step 2 bands weighted by riders checked; step 2 hours as whole-hour categories), and several figures in the blocks cannot be rebuilt from the blocks alone. Those are block repairs.

## Step 0
Answer present with computed values. Inputs belong (Harrowmere, the eight corridors, every file named in the blocks is in the pack). Pass.

## Part A: figures_checked (mine, then the author's)

| Figure | Mine | Author | Agree |
|---|---|---|---|
| Step 1 conform: rows, out of service, second upload, kept, merged, trip groups | 91,914 / 683 / 234 / 90,997 / 88,384 / 4,360 | same | yes |
| Out below in: share of trip groups; types A to D | 57.7%; 6.8 / 4.5 / 3.2 / 2.1% | same | yes |
| Ashby boardings as recorded; textbook balance | 1,340; 1,308 | 1,340; 1,308 | yes |
| Closing gap as recorded (sum of abs(in minus out) over sum of in plus out, per 100) | 6.28 | 6.28 | yes |
| Closing gap after the fit | 0.20 (year groups), 0.56 (trip groups) | 0.50 | not reproduced, undefined in the blocks |
| Type disagreement, balance against fit | 18.0 against 0.5 on type A (my metric) | 21.5 against 3.0 | not reproduced, undefined in the blocks |
| Step 1 boardings, thousand (curve on passages in plus out per door per trip, year groups) | As 1,585, Br 1,293, Ca 1,093, Du 1,466, El 1,175, Fe 1,798, Ga 1,249, Ho 1,968 | As 1,585, Br 1,294, Ca 1,093, Du 1,466, El 1,175, Fe 1,798, Ga 1,250, Ho 1,967 | yes |
| Step 2 conform: rows, riders checked, no fare, paper rows, paper sweeps | 216,257 / 2,615,709 / 173,580 / 3,938 / 140 | same | yes |
| Garrow as recorded; plain clothes against uniformed at the boarding stop, 1 to 2 h in | 6.71; 9.01 against 7.53 | same | yes |
| Poisson dispersion (Pearson over df) | 0.965 | 0.965 | yes |
| Step 2 shares, per cent (plain clothes, stop 0, hour 0; bands weighted by recorded passages in) | As 7.93, Br 20.76, Ca 21.51, Du 5.88, El 7.19, Fe 3.15, Ga 11.37, Ho 5.03 | same | yes |
| Garrow read at a uniformed team; at hour one | 8.90; 9.98 | 8.90; 9.98 | yes |
| Condition profile 0.83 / 18.70 / 70.75 | not computed: the metric is defined only in the workbook (sheet 6) | | cannot rebuild |
| Step 3 change, per cent; factor | As +8.65, Br +8.89, Ca -9.64, Du -4.69, El +3.23, Fe +5.20, Ga -7.67, Ho -1.98; 1.047, 1.048, 0.973, 0.993, 1.025, 1.033, 0.981, 1.004 | same | yes |
| Brook with every change for the full year | 1.080 | 1.080 | yes |
| Lost revenue against line, CAD thousand | As 221.4/204.8, Br 548.2/204.8, Ca 430.7/189.0, Du 175.3/195.3, El 159.3/211.2, Fe 108.4/198.5, Ga 249.9/198.5, Ho 190.8/217.5 | As 221.4, Br 548.4, Ca 430.8, Du 175.4, El 159.4, Fe 108.4, Ga 250.0, Ho 190.7 | yes (within 0.2) |
| Call | ABCG | ABCG | yes |
| Pairs of admitted rebuilds | 36 x 27 = 972 | 971 | inconsistent |

correctness: the author's values reproduce. mismatches: none on a graded figure; the closing gap after the fit, the type disagreement and the condition profile are not rebuildable because their definitions sit only in the workbook; 971 against 36 x 27 = 972. decision_reproduces: yes.

Valid routes run: route 1 (miss as a share of true passages) Ashby 1,586, call ABCG; route 3 (larger corrected side) 1,589 (author 1,594), in band; route 5 (first five hours) Garrow 11.36; route 6 (bands weighted by corrected boardings) Garrow 11.39. All in band, same call. Wrong approach 1 reproduces (Ashby 1,308, recorded shares, funds Brook and Calder). Wrong approach 2 reproduces at 1.707 (Garrow 11.45, Ashby 204.0 against 204.8, funds B, C, G; the per-corridor gaps Holt 34.6 and Ashby 45.9 reproduce exactly). But its call depends on how the factor is sized (finding F5).

## Part B: determinism

Committed answer: ABCG, resting on Ashby 221.4 against 204.8 (8.1% over, the nearest corridor) and Holt 190.8 against 217.5 (12.3% under).

### Fork list (run in code; figure, call, pin)

| # | Alternative (source) | Figure | Call | Pin |
|---|---|---|---|---|
| 1 | Counts as recorded, passages in (choice point) | Ashby 1,340 | BCG | Data: out falls below in on 57.7% of trip groups, rising from D to A; at the same stop and month the older types read 18.0 per 100 below D on type A. PCS-2 Annex A: accurate single-file, so the miss is crowding |
| 2 | Textbook mean balance (box wrong 1) | Ashby 1,308 | BCG (BC with step 2 as recorded) | Same data checks; balancing does not close types A to C on D |
| 3 | **Strongest rival, step 1**: calibrate A to C to type D at the same stops, D taken as true, then balance | Ashby 1,465, Ga 1,188, Br 1,224 (5 of 8 below band) | ABCG (Ashby 205.2 against 204.8) | Refuted by D's own record: D's out sits 2.1% below its in, and the D-as-true rebuild leaves a closing gap of 3.55 against 0.20 |
| 4 | Curve on the side's own passages per door, not in plus out (you; the blocks read both ways) | As 1,516, Br 1,234, Ca 1,055, Du 1,414, El 1,129, Ga 1,204 (6 of 8 below band) | ABCG (Ashby 211.9) | Cross-type check: older types sit 2.5 to 4.8 per 100 off D against 0.5 to 0.9 for in plus out; closing gap 0.29 against 0.20. A validation figure, not a quoted line, so it is closed in the blocks (F1) |
| 5 | Step 1 knots: first knot 1; no zero segment; knots 2/4/8/16, 3/5/8/12/16/24; unweighted and 1/n weights; trip instead of year groups (constant no file holds) | Ashby 1,566 to 1,587 | ABCG | Same call, in band |
| 6 | Expand counts to the on-time file's trips operated (choice point) | Ashby 2,811 | ABCDEGH | PCS-2 3.1 "Every bus carries an overhead infrared sensor above each of its doors"; counted trips exceed the on-time file's operated trips in 36 of 192 route-months, and its trips swing 644 to 4,144 a month against 1,094 to 1,371 counted |
| 7 | Share as recorded (choice point) | Garrow 6.71 | BC | Prompt "when they see no inspector about"; RP-1 2.3; data effects of stops ridden and hours |
| 8 | Read at a uniformed team, stop 0, hour 0; raw first check of each sweep (your first literal reading of RP-1 2.2 and 2.3) | Garrow 8.90; raw 8.87 | BC (Garrow 195.5 against 198.5) | Prompt "see no inspector about" and data: plain clothes record 9.01 against 7.53 uniformed at the same stop and hour (dress effect +0.245 on the log scale). A uniformed team is seen |
| 9 | Read plain clothes at hour one (the earliest they work) | Garrow 9.98 | BCG | RP-1 2.3 "none has been seen on the corridor that day" with 2.2 (the sweep starts at the first boarding) |
| 10 | Dress by hours interaction; quadratic hours; stops as categories; corridor-specific dress effect; negative binomial (neighbours) | Garrow 11.04 to 11.40, Ashby 7.79 to 8.07 | ABCG | In band; none improves fit significantly (LR 1.7, 2.3, 10.6 on 7 df) |
| 11 | Hours as whole-hour categories | As 7.44, Br 19.50, Ca 20.24, Du 5.52, El 6.75, Ga 10.70 (6 of 8 below band) | ABCG (Ashby 207.8) | Fits 265 worse in deviance than linear hours, and reads the first hour's average, not hour zero; finer categories with minute 0 as its own level give Garrow 11.28, Ashby 7.84, all in band |
| 12 | Drop paper-keyed rows; first five hours; 2026 checks only | Garrow 11.37; 11.36; 11.86 | ABCG | Paper rows: same; 2026 only: RP-1 2.3 "the last three calendar years" |
| 13 | Corridor share weighted by riders checked (or equal bands) | As 8.66, Br 22.56, Du 6.49, El 7.80, Fe 3.28, Ga 11.87, Ho 5.27 (7 of 8 out); equal bands As 8.99, Ga 12.83 | ABCG (lost revenue is computed band by band) | Prompt "the share of its riders"; RP-1 2.4 combines band rates on boardings. Pinned, but absent from the box (F3) |
| 14 | One network factor on the recorded shares (box wrong 2), sized three ways | 1.702 to 1.707: BCG; 1.72 to 1.74: ABCG; 1.759 (fitted condition count over recorded count on the check rows): ABCGH, Holt 219.4 against 217.5 | varies | Data: the conditions lower the record by 34.6 (Holt) to 45.9 (Ashby) per cent by corridor, so no single factor applies |
| 15 | Step 3: every change for the full year; hours times months weights; unweighted; unrounded factor | Brook 1.080; 1.064; 1.048; same | ABCG | Planning basis: "counted for the months of 2027 it runs" and "The factor is planned 2027 boardings over 2026 boardings" (annual) |

Seeds and reproducibility: the blocks run "70 rebuilds" in steps 1 and 2 but never say what is varied or whether anything is random, and state no seed. My own cluster bootstrap (year groups for step 1, sweeps for step 2, 25 pairs each) under seeds 11 and 22 gives ABCG in 50 of 50 pairs, Ashby 5.7 to 10.0 per cent over its line, Ashby boardings 1,582 to 1,588. The call does not change across seeds. The missing statement is a must-fix (F4).

Prompt-instruction replay: "the share ... when they see no inspector about", "the factor by which the 2027 service plan changes its boardings", "one committed figure each and not a range" and "under the funding rule" are each followed literally (RP-1 3.1 with a line of cost over 0.60; the Planning basis). No departure.

Margin: Ashby 221.4 against 204.8 (+16.6). Defensible variants run 217.8 to 225.3 on step 2 and 211.9 to 221.5 on step 1 (fork 4 included); their worst joint pairing is about 208.5, still over. The refuted D-as-true rival lands at 205.2, 0.2% over. The gap is less than twice the defensible spread (about 13.4), so the margin is **thin, a note only**. Holt sits 12.3% under, with no defensible variant above 196.4.

Data anomalies (out-of-service rows, the exact second upload, renumbered routes, lower-case sensor types and dress codes, B / B+n stop labels on paper rows) each have a filed policy or a forced resolution. Giveaways: none (the network map, feedback log, fault log and on-time file state no figure or call).

determinism: **pinned**. unpinned_forks: none that moves the call.

## Findings and fixes (all FIX_NOW, in submission.md only)

- **F1, step 1 load definition (fork 4).** Step 1 sub-step 3 says "a curve of passages per door at the stop", which reads as either the side's own passages or passages in plus out. Only in plus out reproduces the figures; the own-side reading puts 6 of 8 below their bands (Ashby 1,516 against a band floor of 1,538) with the same call. Fix: write "a curve of passages in and out per door per trip at the stop". Then either add the own-side reading to the box as a tempting wrong approach, with the cross-type figure (types A to C 2.5 to 4.8 per 100 off D against 0.5 to 0.9) only if the author's own type-disagreement test refuses it, or widen step 1's lower bands to take it (Ashby 1,510, Brook 1,230, Calder 1,050, Dunmore 1,410, Elm 1,125, Garrow 1,200). The widened bands still exclude 1,465 (D as true) and 1,308 (textbook). Widening is the safe course.
- **F2, figures the blocks cannot rebuild.** The closing gap after the fit (0.50; I get 0.20 on year groups and 0.56 on trip groups), the type disagreement (21.5 and 3.0; my same-stop metric gives 18.0 and 0.5), and the condition profile (0.83, 18.70, 70.75) are defined only in "sheet 6". Fix: one sentence each in the Step-by-Step giving the formula, or drop the figures.
- **F3, step 2 band weighting (fork 13).** A corridor share weighted by riders checked puts 7 of 8 out of band (Ashby 8.66, Garrow 11.87). Fix: in step 2 sub-step 4, say the bands are weighted by riders because the prompt asks for "the share of its riders" and RP-1 2.4 combines band rates on boardings, and list it in the box as a tempting wrong approach with those figures. Optionally add fork 11 there too (whole-hour categories, Ashby 7.44, Garrow 10.70, ruled out by a fit 265 worse in deviance and by minute-0 categories landing in band).
- **F4, rebuilds and seed.** Say what the 70 rebuilds in steps 1 and 2 vary, and state the seed if any draw is random. Correct "971 pairs" (36 x 27 = 972) or say which pair is excluded.
- **F5, wrong approach 2's basis.** State how the 1.707 factor is formed (it is the passage-weighted ratio of fitted to recorded corridor shares, which I get as 1.702). Its call moves with the sizing: 1.72 to 1.74 gives the author's set, and 1.759 (fitted condition count over recorded count on the check rows) funds Holt as well (219.4 against 217.5). The pin (34.6 to 45.9 per cent by corridor) stands. The box's claim "funds Brook, Calder and Garrow" is true only below about 1.71.
- **Note (improve):** Ashby's margin is thin against the defensible spread (fork 4 included). No variant crosses.

Fix location: solution (submission.md answer blocks) only. Prompt and input files: none.
