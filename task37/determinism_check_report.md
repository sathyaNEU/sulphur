# task37 determinism check (Holistic Audit v6, determinism mode: Step 0, Part A, Part B)

In-house replay, 2026-12-09; prompt.txt aacc8c800c22e65050f0489fc70ba662, target.zip 69205f927472c38f86889abed537f159,
submission.md d46d9bfcf1901b61dcd34eb07e7e4b8a (manifest.json of the workspace). No runs yet. All figures below computed
in code from the 13 shipped files (scripts in the judge's scratch area, Python run isolated).

**Verdict: DETERMINISTIC.** The call (units at Ashby, Brennock, Fallowfield, Greyhaven; none at Calloway, Dunmore,
Easterby) reproduces and every route that crosses the line is refuted by a figure from the shipped files. Several graded
figures leave their bands under defensible routes, and the blocks carry claims that do not rebuild.

**Disposition: FIX_NOW** (answer-block edits only: bands, one refuting figure, wording; no prompt or pack change).

## Audit lines

- **Step 0:** answer present with values; inputs belong to the task (courts, files, dates all present).
- **correctness:** the call reproduces. Step 1 reproduces exactly (pool 3,135; 86.63 per cent above cap; logit control
  function 0.844; Ashby 38.50, Dunmore 34.77, Brennock 60.81, Greyhaven 50.32; model judge slope 0.140 against 0.139
  observed). Step 3 reproduces exactly (1,121 / 532 / 910 / 368). Step 2's results reproduce within 0.3 days
  (defendant-weighted fit on start-of-month pending over fitted capacity: Calloway 19.15, Brennock 50.40, Ashby 19.49,
  Dunmore 18.90; 2027 backlog Calloway 0.71, Brennock 3.25), but the stated fit 10.54 + 12.27 does not rebuild (below).
  Combine beds reproduce (23.25, 30.90, 14.70, 16.53, 11.02, 39.05, 45.00).
- **figures_checked:** every block figure in steps 1 to 3, the Combine, both wrong approaches and the valid routes.
- **mismatches:** (a) 10.54 + 12.27 days: nearest rebuilds 10.13 + 12.28 (cohort means), 10.40 + 12.31
  (defendant-weighted), 10.62 + 12.28 (mid-month pending, weighted); the blocks never say which pending or weight.
  (b) capacity "59.75 to 63.75 a judge-month": Easterby fits at 57.04 (floor 0.845). (c) Calloway's 2025 days 74.95:
  the Kaplan-Meier restricted mean gives 74.59 (Ashby 18.86, Brennock 19.81, Dunmore 19.62 match exactly), so 57.58
  beds becomes 57.30. (d) Step 3.2 "July to December carries more than half a year's arraignments in every year from
  2019": false at Easterby (48.6 per cent 2019, 49.3 per cent 2022) and Greyhaven (49.95 per cent 2024); true at the
  four graded courts (lowest 50.3, Brennock 2022). (e) Combine 3 "nearest any variant comes ... Dunmore at 17.64":
  routes outside the 49 reach 19.35 unrefuted and 20.11 to 20.30 refuted (fork rows 10 and 15).
- **decision_reproduces:** yes.
- **determinism:** pinned. Population as named (July to December 2025 money-bail pool) is the population priced; no
  prompt instruction is set aside; constants filed (caps, 72 hours, 365, 20 beds, extract date) or fitted from the data;
  no random step anywhere (no seed needed; GLM fits are deterministic).
- **unpinned_forks:** none that move the call. Band forks listed in the table (rows 4, 5, 9, 10).
- **giveaways:** none (no file states a unit list, a share, days or beds; staffing and FTA files are distractors).
- **margin:** thinnest Ashby 23.25 beds (nearest unrefuted route 20.63: log-backlog days 17.74 x class-slope share
  38.15 x 1,112.8 arraignments) and Dunmore 16.53 (nearest unrefuted 19.35: direct-prediction share 39.18 x court-effect
  days 19.73 x 913.7). Dunmore's gap 3.47 beds is under twice the variants' spread: thin, a note.

## Fork list (run in code)

| # | Fork | Figures | Band | Call |
|---|---|---|---|---|
| 1 | Population: pool as the prompt names it | 3,135 = golden | in | same |
| 2 | Held at 72 h: status field vs release clock | agree 100 per cent (21,784 / 12,922) | in | same |
| 3 | Step 1 family: probit, straight-line 2SLS, judge dummies, level net of court-year, class slopes, quadratic, amount x residual | Dun 34.28 to 37.01, Ash 38.15 to 40.55, Bre 59.74 to 62.52, Gry 49.50 to 52.12 | in | same |
| 4 | Step 1 straight-line 2SLS fitted from 2023 (two listed options combined) | Dun 37.80, Ash 41.25, Bre 63.24, Gry 52.78 | out by 0.08 to 0.19 | same (Dun 17.97 beds) |
| 5 | Step 1 counterfactual read: model's held probability at the cap (not anchored on recorded outcome) | Dun 39.18, Bre 54.25, Gry 53.17, Ash 40.05 | Dun, Bre, Gry out | same (Dun 18.63) |
| 6 | Missing risk kept at class mean; ties score as covariate; income fifths/linear; risk by level; LOO or not | Dun 34.68 to 35.03 | in | same |
| 7 | Step 2 pending timing and weighting (start, end, mid-month; cohort or defendant) | Ash 19.20 to 19.68, Dun 18.60 to 19.09, Cal 18.76 to 19.15, Bre 50.01 to 51.46 | in | same |
| 8 | Step 2 log days; court effects; cohorts 2022/2023; capacity windows; floor per court; filings variants; open stays dropped | Cal 17.99 to 21.26, Bre 44.21 to 51.42, Dun 18.58 to 19.78 | in | same |
| 9 | Step 2 days on log backlog | Ash 17.74, Dun 16.25, Cal 16.89, Bre 50.42 | Ash, Dun, Cal out | same (Ash 20.98) |
| 10 | Step 2 backlog as pending over the month's dispositions | start-of-month OLS/WLS: Ash 20.78/21.79, Dun 20.78/21.79, Cal 21.17/22.18; end-of-month WLS Dun 23.24, Cal 23.24 | Ash, Dun (Cal) out | **end-of-month WLS: Dunmore 20.15 beds, a unit**. Refuted: that fit puts Dunmore's Jan to Jun 2025 cohorts at 23.73 days against 19.70 recorded, while Dunmore's backlog is the same in 2025 and 2027 (0.70 and 0.69 months of capacity; 7 judges both years) |
| 11 | Composition of 2027 held population (class reweighting of days) | within 0.15 day | in | same |
| 12 | Step 3 seasonal method: base years, pooled, centred MA, felony-only index, Poisson, 2024 scaled | Ash 1,112.8 to 1,158.2, Cal 527.3 to 540.2, Dun 892.6 to 913.7, Bre 356.4 to 371.1 | in | same |
| 13 | Step 3 straight doubling of July to December | 1,212 / 556 / 938 / 382 | out by 36 / 8 / 1 / 3 | same; refuted by H2 above half every year 2019 to 2024 at the four graded courts |
| 14 | Step 1 quick reads (cross-section, with ties, within judge) | Dun 49.91 / 47.95 / 57.32, 23.72 beds | out | flips, refuted by the rotation check (0.139 observed vs 0.040 / 0.052) and the wrong within-judge sign |
| 15 | Cross-step: 2SLS share 37.01 x pending/dispositions WLS 21.79; direct 39.18 x pending/dispositions OLS 20.78 | Dunmore 20.11 and 20.30 beds | n/a | flip, both rest on row 10's refuted measure; without it max Dunmore 19.35 |
| 16 | Constants and rounding: caps, 72 h, 365, "20 or more", extract 9 Jan 2026 | all filed; no court within 0.6 bed of 20 | n/a | same |

Strongest rival run: judge-leniency 2SLS with judge dummies (step 1) and the court's own pending-over-dispositions backlog
index (step 2). The first lands in band; the second is the only crossing and is refuted as in row 10.

## Fix (where: solution only)

1. **Combine 3 and the alternatives box:** add the pending-over-dispositions backlog route with its figures (Dunmore
   23.24 days, 20.15 beds, a unit) and the refuting figure (it fits Dunmore's Jan to Jun 2025 cohorts at 23.73 days
   against 19.70 recorded, at the same backlog Dunmore carries into 2027); restate the nearest approach (Dunmore 19.35
   unrefuted).
2. **Step 1 bands:** either add to step 1.3 why the change is taken off the recorded outcome (the fitted model at
   recorded amounts gives Dunmore 60.49 against 56.08 recorded and Brennock 73.54 against 80.10), or widen Dunmore to
   33.73 to 39.5, Brennock 53.5 to 63.3, Greyhaven 48.81 to 53.5. Either way lift the tops to admit row 4 (Dunmore 37.9,
   Ashby 41.3, Brennock 63.3, Greyhaven 52.8). The quick reads stay outside.
3. **Step 2 bands:** Ashby 19.03 to 20.25 and Dunmore 18.09 to 20.01 exclude rows 9 and 10 (17.74 to 21.79; 16.25 to
   21.79), and Calloway's lower edge excludes 16.89. Widen them, or quote a refuting figure for each. Dunmore's 2025
   carried figure, 19.62, already sits inside its band.
4. **Step 2.1 to 2.3 rebuild:** say which pending (start of month, end of month or mid-month) and which weighting gives
   10.54 + 12.27; correct the capacity range (Easterby 57.04).
5. **Step 2.2, wrong approach 2, Combine 2:** name the censored estimator so Calloway 74.95 rebuilds, or use 74.59 and
   57.30 beds (restricted Kaplan-Meier).
6. **Step 3.2 wording:** "in every year from 2019 at Ashby, Brennock, Calloway and Dunmore (lowest 50.3 per cent)" in
   place of the blanket claim. Step 3 bands admit every valid route. Doubling sits outside them by one arraignment at
   Dunmore and three at Brennock, so a rubric centred on another valid route (for example 913.7) would admit it.
