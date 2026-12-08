# Determinism check, task34 (Holistic Audit v6, determinism mode)

In-house replay of the audit's Step 0, Part A and Part B, 2026-12-08, before the platform's runs. Workspace
/tmp/holistic-task34-determinism-aorvfobr. prompt.txt 5d21cbf4d84416349c8ee4144aeb6c91, target.zip
fc337934182c65d0931f9b2914fdca35, submission.md ec940b010c866e42fcb5e019814674d6; 14 input files.

**Verdict:** DETERMINISTIC. **Disposition:** FIX_NOW (answer-block edits only: three missing sentences, three
unrebuildable check counts, and bands on graded figures that defensible rivals leave). No fork moves a call on its
own with no pin; the closest margins are thin once rivals are combined (below).

## Step 0

Answer present (recommendation, four asks with figures, three labelled steps and Combine, a filled alternatives box).
Inputs belong to the task: books, products, statuses, CR-POL-14, HL-KTS-09, CRS-HL-03 and every file the blocks name
are in the pack.

## Part A: figures_checked (mine against the author's)

Counts and inputs: 17,603 P&I and 7,229 IO performing at 31 December 2026 (agree); 10,492 standard variable, 83.2 per
cent at one or more ahead, mean 1.82 (agree); 1,864 IO conversions in 2027 among performing loans (agree); step-up
0.530 now, 0.170 in 2023 to 2025 (agree); cure 0.507 on the 2019 to 2024 default cohorts (agree; 0.508 on 2019 to
2023); costs AUD 9,098 plus 4.48 per cent of the sale (agree); sale ratios 0.862, 0.856, 0.786 (geometric, indexed
to the sale month: agree); 7,280 repeat valuations after same-date duplicates dropped, stray 0.0183 under three years
and 0.1204 at eleven and over (agree); slopes 0.0135 regional, 0.0058 and 0.0057 metropolitan by OLS on the squared
gap (author 0.0126, 0.0059, 0.0061: close, method unstated); 44 stopped loans still shown current (agree; I count
169 stopped P&I loans, author 177); EBL valuation age 9.89 years (author 9.8), others 1.84 to 5.55 (author 1.8 to
5.5); resume 665 of 3,683 in month one (author 926 of 5,037), 411 of 2,885 in month two (author 599 of 3,923);
stop multipliers grade 1 0.61, grade 3 2.17, standing over-payer 1.52 (author 0.59, 2.21, 1.68).

Step 1, P&I 2027 default rate (my own stop, resume, advance and payout simulation, 400 reps, seed 3408, over-payer
multiplier on borrowers over-paying before the July 2026 cut): OOV 1.463 vs 1.470 agree; FHB 2.371 vs 2.396 agree;
CNL 1.791 vs 1.730 (outside band 1.677 to 1.782); INV 1.632 vs 1.647 agree; RLS 1.581 vs 1.531 (band edge 1.580);
EBL 1.885 vs 1.848 agree.

Step 2, IO 2027 default rate (my rival: discrete-time default hazard on step-up and months since conversion, all
performing IO loan-months 2022 to 2026, log-linear, step-up coefficient 1.53, SE 0.20): INV 4.623 vs 4.840 (band
4.694 to 5.338, outside); with book and grade 4.490; FHB 3.651 to 3.936 vs 4.573 (band 4.435 to 4.869, outside); RLS
3.683 to 3.999 vs 4.264 (band 4.136 to 4.568, outside); CNL 2.511 to 2.675 vs 2.192 (band 2.125 to 2.262, outside).
Not the author's method; both defensible, calls unchanged.

Step 3, LGD (lognormal expected shortfall per loan, cure 0.507, default interest 8 per cent to the mean settlement
month 10.7, costs 9,098 plus 4.5 per cent): rebuilt from repeat-valuation slopes plus a sales-calibrated level, age at
the reporting date: OOV 1.337, FHB 3.514, CNL 2.634, INV 2.306, EBL 2.986, all inside the bands; RLS 2.517 vs 2.854
(band 2.706 to 3.048, outside). With the author's own slopes: EBL 2.843 (outside), RLS 2.439. Measuring the stray at
the expected sale date: EBL 3.124, RLS 2.830 (match the author) but OOV 1.520, INV 2.571, FHB 3.782, CNL 2.951 (all
above their bands). The six LGDs cannot be rebuilt together from what the Step-by-Step writes (rule 5 below).

Combine: the author's figures reproduce exactly against the balances and the carried amounts (OOV 0.613 / 95.8;
FHB 1.948 / 155.8; CNL 0.729 / 155.2; INV 4.050 / 96.4; RLS 0.511 / 47.8; EBL 0.390 / 102.6). My own figures give
OOV 97.0, FHB 150.5, CNL 169.0, INV 93.5, RLS 41.6, EBL 99.3: the same six actions. decision_reproduces: yes.
Shortcut claims: OOV 2.488 alone 162.2 (agree; my book by grade by dpd cohort 2.470), INV IO 2.503 alone 53.3 (agree),
EBL 1.941 alone 63.3 (agree); one spread per class EBL 2.083 (author 2.118, agree in call). Not reproduced: one
step-up effect for every conversion files INV 3.682 and a release (author); my hazard version gives 4.119, 83.1 per
cent, a hold.

mismatches: no author error on a deciding figure. Not rebuildable from the blocks: the first-miss check (148, 38;
I get 193 and 49 at one or more ahead, 366 and 116 at any advance), 803 conversions in 2025 (register 1,137;
performing beforehand 286), 1,945 resolved sales (the database holds 2,447 sales).

## Part B: fork list (each run in code)

| # | Fork | Figure | Call | Pin |
|---|---|---|---|---|
| 1 | Default on raw misses, advance not applied | OOV P&I 2.662 | top up | CR-POL-14 3.1, HL-KTS-09 4.2 |
| 2 | Static cohort, book x grade x dpd, Dec 2021-25 | OOV 2.470 | top up | 7.1 holds the instruction; advance builds 1.82 to 3.96 by June and 6.10 by Dec 2027; 5 of 53,127 cohort SVP loans over-paid above 0.3 against 84 per cent today |
| 3 | Same, plus advance bucket (strongest standard rival) | OOV 2.446 (2.318 coarse) | top up, 159.4 | as row 2: the reporting-date bucket is not the advance a 2027 stop meets |
| 4 | Over-payer multiplier on every instruction above instalment (92 per cent of SVP) | OOV 1.766 (115.1); 1.860 with resume k>=4 pooled (121.2) | hold; top up | Aug-Dec 2026: rate-cut over-payers stop 0.312 per 100 loan-months (121 in 38,764) vs 0.290 none, 0.493 standing; 1.52 would expect about 171 |
| 5 | Resume hazard after month 3 pooled 0.155 vs 0.134 | OOV 1.463 to 1.538 (100.2) | hold | band only |
| 6 | Seeds 3408, 11, 99 | OOV 1.463, 1.455, 1.472 | hold | seed stated |
| 7 | Payouts left out | OOV +0.04 | hold | none needed |
| 8 | IO: log-linear default hazard on step-up | INV 4.623 (4.490 with book, grade) | hold | band only |
| 9 | IO: one effect whatever the step-up | INV 4.119, 83.1 | hold | author's stops-by-step-up check |
| 10 | LGD: spread from sales by age, by class | EBL 2.770 | hold | band only |
| 11 | LGD: pooled sales age table | EBL 2.206, 71.9 | release | regional sales at 10+ years stray 0.148 vs 0.088 metro; repeat slopes 0.0135 vs 0.0058 |
| 12 | LGD: one spread per class | EBL 2.083, 67.9 | release | stray 0.0183 to 0.1204 by gap |
| 13 | LGD: sale at the 30-month deadline | EBL 5.000, 163.0 | top up | 2,447 sales settle at mean 10.7, median 10 months |
| 14 | LGD: cure on closed cases 0.527 | EBL 2.865 | hold | standard practice; 318 cases of 2025-26 open |
| 15 | LGD: sale ratio indexed to default month | EBL 2.860, OOV 1.236, INV 2.144 | hold | 7.1 holds prices; band only |
| 16 | LGD: stray to the expected sale date | EBL 3.12-3.38, OOV 1.50-1.58, INV 2.53-2.65 | hold alone | unstated in the blocks |
| 17 | Valuation same-date duplicates, first vs last | no change | hold | none needed |
| 18 | Tolerance reading, boundary at 80 and 120 | n/a | n/a | CR-POL-14 8.2 |

Margin (step 7): alone, no defensible variant crosses. Combined at the high ends: INV with the author's own valid IO
route 5.337 and the LGD of row 16 files 119.2 (122.9 at its extreme); OOV with rows 5 and 16 files 116.0 to 120.5;
the low ends stay above 84.7 (INV) and 87.6 (EBL). Row 16 adds a sale-period stray on top of a sales-calibrated
level, which I judge a double count, so these are a thin-margin note, not a crossing. Prompt replay: every
instruction sentence is followed; "a CSV by book" is met by one CSV with ten rows (the policy appendix layout).
Reproducibility: seed 3408 and 400 and 600 replications stated; calls stable across seeds. Giveaway: none found.
determinism: pinned. unpinned_forks: none.

## Fix (solution only)

1. Step 1.3: define a standing over-payer, for example "a borrower whose instruction exceeded the instalment before
   the July 2026 cut; borrowers over-paying only because of the cuts stop at the base rate (Aug to Dec 2026: 121 stops
   in 38,764 months against 11 in 3,788 for non-over-payers)". Add this as the pin for row 4 in the box.
2. Step 3.4: state the valuer's error and sale-noise variances by class and whether the stray is taken at the
   reporting date, the default or the sale; state how the slopes 0.0126, 0.0059, 0.0061 were fitted.
3. Step 1.4, 2.1, 3.2: give the population of the first-miss check (148, 38), of the 803 conversions in 2025 and of
   the 1,945 resolved sales so each rebuilds.
4. Bands (each call unchanged): P&I CNL to 1.83, RLS to 1.62, OOV to 1.54; IO INV down to 4.49, FHB to 3.65, RLS to
   3.68, CNL up to 2.68 (or name a figure from the files that refutes a default-hazard model); LGD EBL down to 2.77,
   RLS to 2.44, and either widen OOV, INV, FHB, CNL for rows 15 and 16 or rule them out in the box with the sentence
   from fix 2.
5. Alternatives box, wrong approach 2: the one-effect route gives INV 4.119 and a hold under a default-hazard
   build; state the specification behind 3.682, or drop the release claim.
