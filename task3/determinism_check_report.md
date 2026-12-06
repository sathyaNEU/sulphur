# task3 determinism check (Holistic Audit v4, determinism mode), pass 1

In-house replay of the platform's Holistic Audit v4 (Step 0, Part A, Part B), 2026-12-06; prompt.txt
30977d7161c12fb0869f8545e11b0314, target.zip 10b298ce8169d47310a7e8fccc976492, submission.md
54ee17e6466396ef866872a229e5ea29; no runs yet. All figures below were computed in code on the 14 shipped files.

- **Verdict:** DETERMINISTIC
- **Disposition:** FIX_NOW. Only the answer blocks change: state the miss curve's form, widen one band, and correct four
  sentences. Nothing the solver sees needs to change.

## Step 0

The golden is present: every field carries figures. The inputs belong to this task. The corridors, route numbers,
the 3 May 2026 renumbering, PCS-2, RP-1, the cost schedule and the service plan all match what the blocks name.

## Part A: correctness

**correctness:** the call reproduces. Fund Ashby, Brook, Garrow and Holt. Do not fund Calder, Dunmore, Elm or Fenner.

Method I derived before comparing:
- Conform the records: drop runs out of service; drop the second upload; map the May renumbering through
  `route_register.csv`; read sensor types in either case.
- Restore boardings by fitting, for each side and sensor type, a miss curve in load per door at stop grain that is
  zero at single-file loads. The curve is fitted so every trip group closes. I compared curve forms on two of the
  record's own tests: the closure residual, and whether sensor types on the same route, direction, band and month
  agree.
- Fit a log-link GLM of riders without a valid fare: a level per corridor and band, plus dress, stops ridden, dress
  by stops, and hours since the sweep began. Read it at plain clothes, stop 0, hour 0, and weight bands by 2026
  boardings.
- Then apply RP-1 2.4 and section 3, using the factor, fare and cost from the two workbooks.

**figures_checked** (mine against the author's):

| Figure | Mine: best-fitting curve (log, break at 3 per door) | Mine: author's curve as I inferred it (square root, break at 1) | Author | Agree |
|---|---|---|---|---|
| Holt boardings 2026 (thousand) | 1,974 | 1,982 | 1,982 | yes (in band) |
| Garrow no-fare share (%) | 11.12 | 11.12 | 11.12 | yes |
| Ashby lost 2027 | 527.9 | 535.7 | 525.0 | in band, not to rounding |
| Brook | 436.4 | 436.7 | 443.4 | in band, not to rounding |
| Calder | 167.3 | 167.9 | 168.5 | in band |
| Dunmore | 177.1 | 177.7 | 181.9 | in band, not to rounding |
| Elm | 148.8 | 150.2 | 149.6 | in band |
| Fenner | 115.2 | 114.2 | 117.8 | in band, not to rounding |
| Garrow | 250.4 | 251.2 | 254.8 | in band, not to rounding |
| Holt | 230.9 | 231.7 | 231.7 | yes |
| Lines (cost / 0.60) | 198.5, 195.3, 189.0, 204.8, 198.5, 211.2, 204.8, 217.5 | same | same | yes |
| Funded set | ABGH | ABGH | ABGH | yes |

Control figures that reproduce exactly:
- Conforming: 117,574 rows; 683 out of service; 272 duplicate rows (exact copies, routes 64 and 66); 113,462 stop
  rows; 5,651 trip groups.
- Checks: 226,409 checks; 32,656 plain-clothes checks, the earliest at 60 minutes into its sweep.
- Recorded and shortcut readings: Holt 1,620 recorded; the mean of each trip's two sides gives 1,573; the larger side
  gives 1,746.
- Recorded readings carried to 2027: Ashby 279.4, Brook 203.8, Garrow 130.8, Holt 101.8.
- Share step with boardings as recorded: Garrow 222.0, Holt 188.4. Boardings step with the share as recorded: Holt
  124.7.
- Cleanest checks: 8.96 per cent.

**mismatches** (Part A step 5). These are claims in the blocks that are false or that I could not rebuild:
1. Step 3 says "In every trip group the counters record fewer passages out than in". This is false. Out is below in
   for only 57.1 per cent of the 5,651 trip groups. It holds only in aggregate by sensor type: A 6.9, B 4.6, C 3.4 and
   D 1.7 per cent of passages in.
2. Step 4 says "shares run 30.5 to 46.2 per cent above the recorded". The fitted shares are in fact 43.8 to 85.9 per
   cent above the recorded. The 30.5 to 46.2 range is the recorded share's shortfall as a fraction of the fitted share.
3. Step 1 says "6,518 sweeps, 5,295 of them keyed from paper", which reads as sweeps. In fact 5,295 checks in 140
   sweeps were keyed from paper.
4. Several Step 4 and Step 3 figures do not reproduce, and the blocks do not define the metric or construction
   behind them:
   - "regression left at each corridor's own conditions 6.40": I get 6.54.
   - "network-wide factor ... 11.59, which also lifts Calder to 207.8": with the fitted share over the recorded share
     network-wide (boardings-weighted, 1.697), I get Garrow 11.09 and Calder 198.1. The call flips the same way.
   - Gap figures 16.26 / 12.37 / 5.41 per 100: my stop-symmetry and cross-type gaps do not separate the methods by
     anything like that. The test that does refute balancing is the cross-type agreement in the evidence table below.

**decision_reproduces:** yes.

**Rule 5 (the blocks rebuild on their own): FIX_NOW.** Step 3 gives no form for the miss curve and no break point.
I reproduced Holt 1,982 only after guessing a square-root hinge at 1 passage per door. The other corridors under that
guess land 0.4 to 2.0 per cent off the author's values, so the author's fit differs in some unwritten detail.

## Part B: determinism

**Committed call:** ABGH. It rests on two figures: Holt's restored boardings, where Holt clears its line of 217.5 at
about 1,861 thousand or more, and the condition-adjusted shares.

**The deciding step:** restoring the counters' miss. Every reading that leaves boardings below about 1,860 for Holt
drops Holt.

**unpinned_forks:** none that moves the call survives a figure computed from the files. The thinnest edge is the
last row of the fork table: Calder at 190.0 against 189.0, from two choices the data disfavour.

**giveaway file:** none. I read both PDFs, both workbooks and the map; the CSVs are records only.

**determinism:** pinned. Each call-moving rival is refuted by a shipped figure. Every rival the data support lands on
ABGH.

## Evidence: forks run

Lost revenue is CAD thousand for 2027. HB is Holt's 2026 boardings in thousand. SSR is the sum of squared trip-group
closure residuals over the 5,651 groups; lower is better. A/D is the corrected boardings per trip on type A sensors
over type D, on the same route, direction, band and month (1.00 means the types agree).

| # | Fork | Figure | Call | Ruling |
|---|---|---|---|---|
| 1 | Runs out of service kept | zero passages | ABGH | no effect |
| 2 | Duplicate upload kept | +14.9k passages on route 64, +13.6k on route 66 | ABGH | forced: exact copies |
| 3 | Renumbered routes unmapped; lowercase sensor rows dropped | not run | n/a | refuted by `route_register.csv` and `fleet_sensor_register.csv` (types A to D only) |
| 4 | Counters as recorded | HB 1,620; Holt 188.4 | ABG | refuted: A/D 0.79 to 0.97 by band |
| 5 | Each trip balanced to the mean of its two sides | HB 1,573; Holt 185.1 | ABG | refuted: A/D 0.80 to 0.96 |
| 6 | Each trip balanced to its larger side | HB 1,746; Holt 204.8 | ABG | refuted: A/D 0.86 to 0.98 |
| 7 | Every sensor type scaled to D, the newest | HB 1,715; Holt 200.0 | ABG | refuted: D's own trips do not close (out/in AM 0.920, PM 1.038) |
| 8 | Linear miss, break at 0, 1, 2 or 3 per door | Holt 212.0, 212.3, 209.6, 208.6 | ABG | refuted: SSR 65.9k to 70.1k against 8.7k; A/D still 0.86 to 0.88 in AM and midday |
| 9 | Power 0.8, break at 1 | Holt 216.5 | ABG | refuted: SSR 49.1k |
| 10 | Power 0.65, break at 1 | Holt 221.4 | ABGH | SSR 39.4k |
| 11 | Square root, break at 1 (author, inferred) | HB 1,982; Holt 231.7 | ABGH | SSR 26.4k |
| 12 | Log, break at 2, 3, 4 or 5 (best fits) | HB 2,018 / 1,974 / 1,952 / 1,935; Holt 236.1 / 230.9 / 228.4 / 226.3; Dunmore 180.3 / 177.1 / 175.2 / 173.3 | ABGH | SSR 9.4k / 8.7k / 8.9k / 9.4k; Dunmore leaves its band at breaks 4 and 5 |
| 13 | Log, break at 1 | HB 2,096; Ashby 556.5, Brook 455.0, Garrow 261.5, Holt 245.1 | ABGH | out of the upper edges; SSR 10.8k, so worse than the best fit |
| 14 | Power 0.25, break at 3 or 5 | HB 2,022 / 1,964; Holt 236.6 / 229.8 | ABGH | SSR 10.8k / 10.7k |
| 15 | Power 0.2, break at 1; power 0.25, break at 0 | Calder 192.1 / 201.4; Dunmore 206.1 / 215.8 | ABCDGH | refuted: SSR 21.6k / 20.0k; a break at 0 contradicts PCS-2 Annex A (within 1 per cent at single file) |
| 16 | Sensor types pooled; fit by half year | HB 1,967 / 1,974; Holt 230.0 / 230.8 | ABGH | in band |
| 17 | Boardings grossed up to operated trips | ratio of counted to operated trips 0.20 to 1.83 | n/a | refuted: ratio above 1 in many route-months, so it is not a coverage measure |
| 18 | Share as recorded (Garrow 6.54) | Garrow 147.7, Holt 124.7 | AB | refuted: hours slope -0.128 per hour (SE 0.002); dress and stop terms |
| 19 | Cleanest checks (8.96) / first-stop checks (7.33) / regression at own conditions (6.54) | Garrow 202.4 / 165.6; Holt 193.5 / 148.2 | AB | refuted: no plain-clothes check sits at hour 0; the condition terms are significant |
| 20 | Network-wide factor (x1.697) on recorded shares | Calder 198.1, Holt 211.5 | ABCG | refuted: corridor fitted/recorded ratios run 1.44 to 1.86, so one factor misstates every corridor |
| 21 | Logit link; stops ridden as categories | Garrow 11.02 / 11.12 | ABGH | in band |
| 22 | No dress-by-stops term | Garrow 11.53 (out of band) | ABGH | refuted: deviance +97 on 1 df |
| 23 | Hours capped at 3; hours quadratic; dress by hours | Garrow 11.49 / 11.07 / 11.05 | ABGH | capped refuted: deviance +575 |
| 24 | Corridor and band as separate main effects | Garrow 11.05 | ABGH | refuted: deviance +204 on 21 df |
| 25 | Condition effects free by corridor | Garrow 10.64; Calder 182.8 (SE 12.0, clustered by sweep) | ABGH | not rejected (LR p 0.44) but AIC +28; Calder rests on 262 plain-clothes checks |
| 26 | Handheld checks only; 2026 only; 2025 to 2026; short sweeps | Garrow 11.12 / 11.19 / 11.19 / 11.14; Holt 231.1 / 227.8 / 232.0 / 230.1 | ABGH | three years pinned by RP-1 2.3 |
| 27 | Weights for a corridor's share: restored boardings / recorded boardings / riders checked / plain mean of bands | Garrow 11.12 / 11.10 / 11.40 / 12.31 | n/a (reported share only) | pinned by the prompt's "share of its riders" (boardings) |
| 28 | Factor, fare and order of operations | multiplicative | ABGH | pinned by RP-1 2.4 |
| 29 | Line: 60 per cent, team cost, cost per stop, stop count | stops 36 to 45 = unique register stops | ABGH | pinned by RP-1 3.1 and the cost schedule |
| 30 | Sampling error at the defended specification | Holt share SE 0.076 pp; Calder SE 0.159 pp | ABGH | margins: Holt +4 to +9 per cent, Calder -11 per cent |
| 31 | Free by corridor (25) combined with log break at 1 (13) | Calder 190.0 against 189.0 | ABCGH | ruled out only by the two fit figures (AIC +28; SSR 10.8k against 8.7k). This is the thinnest edge |

**Strongest standard rival** (house rule 2). The textbook APC treatment is to balance each trip's boardings and
alightings, either to the mean of its two sides or to its larger side. It lands on ABG. It is refuted because after
balancing, the sensor types still disagree on the same trips: type A reads 0.80 to 0.96 of type D by band. Of the
model-based rivals, the most rigorous I can build from the pack is a curve selected by the record's own closure test:
log, break at about 3. It lands on ABGH with every graded figure in band.

Risks for the platform's audit:
- The Calder edge in row 31.
- The author's own curve is not the best fit, so an auditor who selects the curve by fit will land near row 12 rather
  than on the blocks' exact figures.

## Fix

Where: solution only.

1. **Step 3, state the curve.** Give the form, the break point and how it was chosen. For example: the miss is fitted
   as a concave curve in passages per door per opening, above a break at single-file loads. Among the forms tried,
   the record's own closure and sensor-agreement tests favour a log curve with its break at about three passages per
   door. A linear miss leaves type A reading 0.86 to 0.88 of type D on the same trips and is rejected.
2. **Dunmore band.** Widen the lower edge from 176.8 to 173.0. The well-fitting log curves give 173.3 to 177.1.
   Every other graded band takes rows 12, 14 and 16.
3. **Correct the sentences in mismatches 1 to 3:**
   - Step 3: "In aggregate each sensor type records fewer passages out than in (A 6.9, B 4.6, C 3.4, D 1.7 per cent),
     and more so where many riders use each door."
   - Step 4: "the recorded shares sit 30.5 to 46.2 per cent below the fitted (the fitted run 43.8 to 85.9 per cent
     above the recorded)."
   - Step 1: "5,295 checks in 140 sweeps keyed from paper."
4. **Define or remove the unreproduced figures in mismatch 4.** Either define the network factor and the own-conditions
   read, or replace their figures with what the definition gives. Either define the gap metric behind 16.26 / 12.37 /
   5.41, or state the cross-type figures instead: A/D 0.80 to 0.96 when balanced to the mean, and 0.94 to 1.04 under
   the fitted curve.
