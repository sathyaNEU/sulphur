# task31 determinism check (Holistic Audit v4, determinism mode), 2026-12-05

Scope: prompt.txt 2ece1f3fc57fa9de0c69e72db2b6d410, target.zip 12e8cf213f711c59ff4d2542e99f7a54, submission.md
17bd49e5cd9ef81528442728f3d24fe6; 19 input files; the four answer fields only (tags left out). Step 0, Part A, Part B
(step 3's reading of the runs and step 5 wait for the runs), house Gates A to E. Difficulty not priced.

**Verdict: DETERMINISTIC. Disposition: FIX_NOW** (answer blocks only: the arrival and load bands, one missing
sentence in step 3's transit rule, one refuting figure added to step 1, and how the ranges are graded).

## Step 0

Golden present (figures in every field). Inputs belong to the task: the eight gateways, four valleys, 22 controller ids,
the eight survey sites, the season and survey dates and every file named all appear in the pack.

## Part A: correctness

Assembly reproduces exactly: 807,041 controller rows; 578 re-sent marks (all with the same value); 76,041 rows outside
05:00 to 23:00; 730,422 rows = 22 car parks x 153 days x 217 marks, every day 0 at 05:00 and 23:00. The road logs hold
3,003,016 passages over 84 days; site 06 shifted +1 h (HTS-2611 3.2); direction codes from the HTS-2611 table.

| Figure | Mine (method) | Author | Agree |
|---|---|---|---|
| Arrivals C / T / W / S | 3,325.2 / 2,203.6 / 1,486.3 / 1,939.2 (squared 5-min change less centred 7-mark MA, /(6/7), /2, season mean, summed over register `scheme=yes`) | 3,325 / 2,204 / 1,486 / 1,939 | yes |
| West share C / T / W / S | 67.15 / 37.54 / 25.62 / 62.49 (lag-pair count, 5-s bins, bell + quadratic over 0.8 T) | 67.1 / 37.5 (T east 62.5) / 25.7 / 62.5 | yes; W differs in the last digit (fit detail), inside its band |
| Transits (s) T / W / C / S | 837 / 600 / 720 / 905 (both directions within 10 s) | not stated in blocks | n/a |
| Loads CW CE TW TE WW WE SW SE | 2,233 1,092 827 1,376 381 1,105 1,212 727 | 2,233 1,092 827 1,376 382 1,104 1,212 727 | yes |
| Modules | 3 2 1 2 0 2 2 1 = 13 | 13, same allocation | yes |
| Busiest hour CW CE TE WE SW | 332 162 271 185 258 (hour 10, Stanraw hour 09) | 332 162 271 184 258 | yes |
| Arrival range half-widths | 2.5 x alternate-quarter-hour SE = 63 / 21 / 32 / 20 | 64-65 / 22-23 / 33-34 / 20 | yes |

Shortcut claims checked: rises 1,273 / 1,352 / 678 / 1,294 reproduce; both records as read give 7 modules
(reproduced); 855 (CW on rises) and 406 (TW on raw split) reproduce; raw Thrangill east 81.6% reproduces; the naive busiest
hour 288, 71, 301, 161, 279 reproduces (hour 09, rises x raw split); the window match pairs as many at 1.8 T as at T
(Thrangill WE 884 vs 892, Corvendale WE 3,062 vs 3,044 a day at +-60 s); a +-60 s box leaves 628 pairs a day in the next
one-deviation strip on Thrangill EW (author: about 600). The poll check holds in kind (my expected rises 1,262 to 1,285 vs
1,273 in Corvendale), not to "within 5". Not computed: 1,310, 88.1 and 80.3 (the blocks do not define those shortcuts
enough to rebuild them; incidental figures).

**Internal consistency defects (FIX_NOW):**
1. **The arrival bands do not hold the blocks' own rebuilds.** Step 2 says the range is the widest reach of six drift
   removals widened by 2.5 SE; the stated bands are only the point +- 2.5 alternate-quarter-hour SE. My rebuilds: MA 15
   gives 3,389 / 2,221 / 1,505 / 1,948 (at or past each top); second differences on a ten-minute grid give 3,472 / 2,253 /
   1,543 / 1,962, above every top (3,390 / 2,226 / 1,520 / 1,959); MA 7 on the ten-minute grid 3,416 / 2,239 / 1,520 /
   1,941. Carried through, CW reaches 2,357 (top 2,309), WE 1,163 (top 1,140), TE 1,444 (top 1,438), TW 908 (top 888),
   CE 1,198 (top 1,159). No module moves.
2. **Step 3's transit rule, executed literally, can pick the wrong peak.** On Thrangill west-to-east the peak is about
   4.5 pairs a day per bin. A 30-s running mean on 5-s bins is an even-length (6-bin) window with no unique centring:
   one alignment (`np.convolve(..., 'same')`) puts the residual's maximum on a noise bump at 2,292.5 s (4.63 vs 4.45 at
   827.5 s) and the bell fit there returns nonsense; the window offset by one bin picks 827.5 s. The blocks need the
   sentence that settles it.

## Part B: determinism

1. **Call:** 13 modules, 3 2 1 2 0 2 2 1, resting on the arrivals (CC1, Corvendale 3,325) and the split (CC2, Thrangill
   east 62.5%). Closest lines: CE 1,092 and WE 1,105 over 1,000; TE 1,376 under 1,500.
2. **Deciding steps:** recovering arrivals from the polled occupancy (rises give 38 to 61% of the arrivals) and taking
   through traffic out of each end's entries (raw entries give 12 modules, both as read give 7).
3. **Fork list (run in code):**

| # | Fork | Rival | Its figures | Call | Ruling |
|---|---|---|---|---|---|
| 1 | Arrival estimator | rises of the count | 1,273 / 1,352 / 678 / 1,294 | 7 with raw split | refuted: a lower bound; poll check misses |
| 2 | Drift window / differencing | MA 7, 11, 15; first, second, third differences; 10-min grid | C 3,325 to 3,472; T 2,204 to 2,253; W 1,486 to 1,543; S 1,939 to 1,962 | 13, same allocation | same call; bands too narrow (Part A 1) |
| 3 | Poisson model behind the variance estimator | Skellam moment checks (zeros, rises) | real gaps (exp - obs rises): -10 to +12, +43, +12, +43; a smooth-Poisson null simulated from the data gives -7, +44, +13, +42 and recovers truth within 0.5% | same | holds: the data behave as the estimator assumes |
| 4 | Stay-based arrivals (Little's law, town ticket stay 1.91 h) | occupancy-hours / mean stay | 3,775 / 3,481 / 1,888 / 3,384 -> TE 3, SW 3, SE 2 (17 modules) | flips | refuted: VG-2 2.1-2.2 (arrivals at the register's scheme car parks; Kelderby Market Place and Askerdale Station Road are not in it); poll check at those arrivals expects 1,553 rises vs 1,352 observed (T) and 1,519 vs 1,294 (S), zeros 0.413 vs 0.452 and 0.418 vs 0.465, against null gaps of about 44 and 0.005 |
| 5 | Across-day variance at each mark | | 6,873 / 2,973 / 2,369 / 2,618 | flips | refuted: includes day-to-day rate variation; fails the poll check |
| 6 | Season window | survey days only (84) | 3,360 / 2,179 / 1,496 / 1,909 | same | pinned anyway: VG-2 2.3 |
| 7 | Overnight TL-86 rows; re-sent marks | keep overnight (2,339 nonzero rows, 7 controllers); keep repeats as rows | repeats kept: 3,334 / 2,206 / 1,490 / 1,940 | same | VG-2 2.3 "A day runs from 05:00 to 23:00" |
| 8 | Through estimator family | bell on linear / quadratic / cubic background, 5 or 10-s bins, span 0.5 to 0.9 T; lognormal peak; box at 2.5 to 4 deviations with flank lines; excess over the scaled shift predictor (3, 4, 6 deviations, +-0.3 T) | 42 variants: Thrangill east 59.7 to 64.1%, Corvendale west 65.5 to 67.9 | 13, same allocation, every variant | same call |
| 9 | Fixed box in seconds | +-45 s, +-60 s (flank line or shift predictor) | +-60: TE 1,558-1,562, 14 modules; +-45: TE 1,622, CE 957-962 | flips | refuted: pairs in the one-deviation strip just outside the box sit 22.4 SE (628 a day) over chance on Thrangill EW, 21.9 SE on Stanraw WE; at +-75 s TE 1,489-1,499 (13), at +-120 s every strip within 1.4 SE |
| 10 | Window match (one-to-one) | +-60 to +-180 s | pairs at 1.8 T >= pairs at T on 3 of 4 directions tested | flips | refuted by the 1.8 T control |
| 11 | Road-log same-second rows | drop exact duplicates (about 7% of entries at the busy ends) | read on the scaled shift predictor, through T EW 2,978 -> 2,083, C WE 2,307 -> 1,575; CE 955 (1), TE 1,561 (3), still 13 in all; a random thinning at the same rates gives T EW 2,565, CE 1,062, TE 1,447, call unchanged, so the move is the dedup's own (it strips the busy seconds, where through traffic runs) | flips allocation | refuted: HTS-2611 3.1 "Each row is one vehicle passing the site"; same-second pairs sit at the chance level of neighbouring seconds (site 05: 693 a day at lag 0 vs 690 at lags 1-10 s; site 03: 955 vs 950) and below the per-minute Poisson level, so they are distinct vehicles. Not in the blocks: FIX_NOW 3 |
| 12 | Site 06 clock | left in UTC | through on Stanraw shifts 3,600 s out of the window; split goes raw, SW 1,505 (3), SE 435 (0) | flips | pinned: HTS-2611 3.1-3.2; the file starts 04:22 |
| 13 | Direction codes | MC-5 compass or RX-2 chainage read the other way | inbound/outbound swapped | flips | pinned: HTS-2611 site table |
| 14 | Apportioning basis | raw entries | 80.3 / 18.4 / 14.9 / 77.6% west, 12 modules | flips | pinned: VG-2 2.4 (visiting vehicles, through excluded) |
| 15 | Transit search | literal centred running mean | Thrangill WE peak at 2,292.5 s, fit fails | breaks the split | FIX_NOW 2; using the other direction's 837 s or zero through gives TE 1,324 to 1,376, same call |
| 16 | Busiest hour | MA 7/11/15; interval assigned to start or end hour; ten-minute-grid arrivals x split extremes | CW 331-337, CE 162-165, TE 271-274, WE 184-188, SW 258-260 (Stanraw hour 09 or 10); ten-minute grid: CW 326-342, CE 160-174, TE 263-282, WE 191-200, SW 248-258 | WE leaves its band (top 194) | same call; FIX_NOW 1 |
| 17 | Range width | 2.5 x alternate-quarter-hour SE (a constant no file holds) vs rebuild reach vs day resample | half-widths 63 / 21 / 32 / 20 vs day-to-day SE 144 / 97 / 64 / 82 | modules unchanged (VG-2 3.3) | FIX_NOW 4: grade the range by criterion |
| 18 | Combined arrival x split rebuilds | every non-refuted pair | CW 2,178-2,357; CE 1,067-1,198; TW 791-908; TE 1,316-1,444; WW 366-406; WE 1,095-1,163; SW 1,179-1,234; SE 719-769 | 13, same allocation | forced; band corner CE 3,261 x 30.9% = 1,008 stays over 1,000 |

4. **Strongest rival run:** the most rigorous standard designs the pack affords are the Skellam/Poisson model of the
   polled increments (fork 3) and the coincidence count over a shift-predictor background (fork 8). Both land on the
   blocks' answer. Every rival across a module line (forks 1, 4, 5, 9, 10, 11, 12, 13, 14) is refuted by a quoted line or
   a figure computed from the shipped files.
5. **Convention check:** waits for the runs.
6. **Data anomalies:** re-sent marks (same value), overnight rows, two time formats, shortened site labels (TD-41 3.3: the
   controller id is the reference), site 06 UTC, same-second road rows, the 22:59:55 close-out stamps (up to 40 exits in a
   second; they sit at the day's end and do not touch the transit peak). Each has a pin or makes no difference.
7. **Giveaways:** none. The candidate-site workbook maps gateways to survey sites; the map, membership workbook, path
   survey and town tickets carry no deciding figure.
8. **Decision:** pinned.

## Audit output lines

- correctness: correct (every deciding figure reproduces; the arrival and load bands are narrower than the blocks' own
  rebuilds).
- figures_checked: the table under Part A.
- mismatches: Wythebeck west share 25.6 vs 25.7 (fit detail, inside band); bands vs step 2 and step 4's stated method.
- decision_reproduces: yes, 13 modules, 3 2 1 2 0 2 2 1.
- determinism: pinned.
- unpinned_forks: none. Review risks: the duplicate-drop rival (fork 11) is a reflex hygiene step that moves the
  allocation (CE to 1, TE to 3) with the total unchanged; its pin is one report sentence plus a computed figure the
  blocks do not yet give; the fixed-seconds box (fork 9) flips at +-60 s and rests on
  the strip check.
- giveaway file: none.

## Fix (solution only; nothing solvers see)

1. **Bands** (one fix; the minimum each band must reach, which is the rebuilds' own reach before any SE widening). Arrivals: Corvendale 3,261 to 3,472; Thrangill 2,181 to 2,253; Wythebeck 1,453 to 1,543; Stanraw 1,919 to
   1,962 (CC1 to 3,261 to 3,472). Loads: CW 2,157 to 2,357; CE 1,026 to 1,198; TW 767 to 908; TE 1,315 to 1,444; WE 1,068
   to 1,163; others hold. Busiest hour: WE 174 to 200; others hold. And rewrite step 2 and step 4 so the stated range
   method is the one that produces the bands (the rebuilds' reach, including both ten-minute-grid rebuilds; widened by
   2.5 alternate-quarter-hour SE if the author keeps that step, which takes the Corvendale top to about 3,535). Keeping the present bands is not an option: MA 7 on the ten-minute grid (3,416 /
   2,239) also sits outside them and nothing in the files refutes it.
2. **Step 3, transit:** add the sentence that settles the search, e.g. "each road's transit is taken from its stronger
   direction (Thrangill 837 s, Wythebeck 600 s, Corvendale 720 s, Stanraw 905 s), and the weaker direction's peak is
   searched within 0.5 to 1.5 of it".
3. **Step 1:** add "rows that share a second are separate vehicles (HTS-2611 3.1); same-second pairs at site 05 run at
   693 a day against 690 at lags of 1 to 10 s, the chance level, so no row is dropped."
4. **Ranges:** state in the supplementary answers that a reported range is graded on holding the point and being stated,
   not on its bounds.

Workspace: /var/folders/qv/38k71jrj1wv74w7mcj2_h6kr0000gn/T/holistic-task31-determinism-q5l_o3l_/ (scripts in work/).
