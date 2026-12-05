# task31 determinism check, pass 2 (Holistic Audit v4, determinism mode), 2026-12-05

Scope: prompt.txt 2ece1f3fc57fa9de0c69e72db2b6d410 (unchanged), target.zip 41b7ffa28aec64914126203d7191491d, submission.md
cdd3d5167c86ba0ec4a89be6360cff44; workspace rebuilt from the shipped files. The eight road logs changed; the bay counts and
the other ten files are byte-identical to pass 1. Re-run: Step 0, Part A, forks 2, 8, 11, 16, 18, the two box checks, and
new rows for the excluded box and a one-second debounce. Difficulty not priced.

**Verdict: DETERMINISTIC. Disposition: FIX_NOW** (three band floors and one sentence in step 2, all answer-block only; no
re-judge needed, as no figure, prompt or pack would move).

## Step 0
Golden present; inputs belong to the task.

## Part A
- **Assembly:** controller export as before (807,041; 578 repeats; 76,041 overnight; 730,422). Road logs: 3,003,016 passages,
  per-site and per-direction counts identical to pass 1, **zero exact duplicate rows** at every site.
- **Arrivals** (unchanged pack): 3,325.2 / 2,203.6 / 1,486.3 / 1,939.2. Agree.
- **Transit rule as now written** (6-bin mean of the bin, three before and two after; quadratic from 240 s to the last 30 s;
  lower bin edge): 825 / 835 (T), 610 / 600 (W), 715 / 715 (C), 905 / 900 (S). The Thrangill west-to-east pick is now the
  real peak. Bell centres 837.7 / 839.5, 597.7 / 599.6, 719.0 / 715.5, 900.1 / 907.4, matching step 3's check (author 838 /
  839, 597 / 599, 719 / 715, 900 / 907).
- **Split** (bell + quadratic, 0.8 T): west 67.25 / 37.44 / 25.58 / 62.55; author 67.22 / 37.56 (T east 62.44) / 25.7 / 62.5.
  Agree inside every band; Thrangill east reads 62.6 here against 62.4 (fit detail).
- **Loads:** CW 2,236, CE 1,089, TW 825, TE 1,379, WW 380, WE 1,106, SW 1,213, SE 726 (author 2,235, 1,090, 828, 1,376, 382,
  1,104, 1,212, 727). **13 modules, 3 2 1 2 0 2 2 1.** Agree.
- **Busiest hour:** 332, 162, 271, 185, 258. Agree.
- **Shortcuts, now defined, all reproduce:** 1,310 (2 x 1,273 less 1,236 ten-minute rises from 05:05); 88.1 (east share of
  the mean daily peaks of entries less exits); 80.3 (east car-hours term in a regression of daily entries on a weekend flag
  and the valley's car-hours); 856 (1,273 x 67.22%); 406; 7 modules; 288 / 71 / 301 / 161 / 279.

**One remaining defect (FIX_NOW).** Step 2's rebuild "on the ten-minute grid, the third difference from 05:05" has two lost
terms (107 ten-minute changes from 05:05 give 105 third differences), and the blocks do not say how they are handled:
- Left out (sum the terms there are): **3,286 / 2,178 / 1,468 / 1,947.** Thrangill **2,178 sits under the band floor 2,181**;
  crossed with the split rebuilds, **Thrangill East reaches 1,301 (floor 1,314)** and **Corvendale West 2,159 (floor
  2,160)**.
- Scaled up for them (x 107/105): 3,347 / 2,218 / 1,496 / **1,983**, with Stanraw over its top (1,962) and Stanraw East to 779
  (top 772).
The author's own figure for this rebuild evidently sits at or above the point in Thrangill (the floors 2,181 and 1,314 are
the 2.5 SE side), so their implementation differs from both literal readings. No module moves under either.

## Part B (re-run forks)

| # | Fork | Result on the new pack | Call | Ruling |
|---|---|---|---|---|
| 2 | Arrival rebuilds, the eight of step 2 | MA 7/11/15 3,325-3,389 C; second diff 3,366 / 2,216 / 1,495 / 1,946; third diff 3,353 / 2,214 / 1,489 / 1,942; ten-minute second diff from 05:00 3,472 / 2,254 / 1,543 / 1,962; ten-minute MA 7 from 05:00 3,416 / 2,239 / 1,520 / 1,941; ten-minute third diff from 05:05 as above | 13, same | inside the new bands except the ten-minute third difference (FIX_NOW) |
| 8 | Through estimator battery (39 non-refuted variants: bells of order 1-3, 5/10-s bins, spans 0.5-0.9, lognormal; boxes 2.5-4 deviations over flank lines; scaled shift predictor 3/4/6 deviations and 0.3 T) | west C 65.7-68.1, T 35.9-40.3 (east 59.7-64.1), W 24.6-26.3, S 60.7-63.0 | 13, same allocation, every variant | inside C2 59.6-65.0 and every split band |
| 9 | Fixed boxes in seconds | +-60 s: TE 1,558-1,561, 14 modules; +-45 s: TE 1,622, CE 955-958 | flips | still refuted: one-deviation strip outside the box at z 22.4 (629 a day) on Thrangill EW, 21.9 on Stanraw WE |
| 11 | Same-second duplicate rows | none exist (0 at every site) | no-op | closed by construction |
| 11b | One-second debounce (drop a passage 1 s after the previous in its lane; 15.5% of passages) | through T EW 2,981 -> 1,010; CE 924 (1), TE 1,666 (3), total 13 | flips allocation | only a note: not a cleaning reflex once no row repeats, and contradicted by HTS-2611 3.1 ("Each row is one vehicle") and 3.3 (every site within two vehicles of an hour's manual count, which a 15% cut breaks). On this cut lag 0 is empty, the excess over chance is confined to lags 1-4 s (site 05: 882, 781, 724, 707 a day against 690) and the count is back at chance from 5 s: a minimum-headway signature, not platoons |
| 16 | Busiest hour, four arrival rebuilds x 39 splits | CW 325-343, CE 158-173, TE 259-282, WE 180-200, SW 248-260 | same | all inside the new bands |
| 18 | Loads, eight arrival rebuilds x 39 splits (312) | CW 2,159-2,365, CE 1,048-1,191, TW 784-908, TE 1,301-1,442, WW 361-406, WE 1,082-1,163, SW 1,177-1,236, SE 718-771 | one allocation only, 3 2 1 2 0 2 2 1 | inside except CW and TE floors (the ten-minute third difference) |
| new | The excluded box (3 deviations, flanks at 0.5 T and 1.5 T) | CE 1,146 on MA 7 arrivals, about 1,198 on the ten-minute second difference | same call | refused by check 2, agreed: the shift predictor bends 134 pairs a day (z 3.1) at Corvendale WE and 183 (z 3.8) at Thrangill EW against the straight level; the author's z of 2.6-2.7 uses a different SE, past 2 either way |

**The two box checks across the box family** (both on every road and direction): admitted are 2.5 and 3 deviations with
flanks 4-8 or 4-6 deviations out, and 2.5 with 4-6; refused are 4 deviations with any flank (strip z -2.4 on Corvendale EW)
and any box with flanks 5-10 deviations out (bend z 2.9 to 3.5 on Thrangill EW). Every admitted and every refused box files
13 in the same allocation.

**Step 3's shift-predictor claim** (Thrangill east 62.4 to 64.2) holds: the four shift-predictor rows give 63.1 to 64.0.

**Strongest rivals:** unchanged from pass 1 and still on the blocks' answer: the Poisson model of the polled increments
(arrivals) and the scaled shift predictor (split). Every rival across a module line (rises, Little's law on the town tickets,
across-day variance, the fixed 45 or 60 s box, the window match, site 06 in UTC, swapped codes, raw entries, the debounce)
is refuted by a quoted line or a figure from the files. The Little's law, rises and across-day rows rest on the bay counts,
which did not change.

## Audit output lines
- correctness: correct; every deciding figure reproduces.
- mismatches: last-digit fit differences inside bands (T east 62.6 vs 62.4; TW 825 vs 828; TE 1,379 vs 1,376); the ten-minute
  third difference's edge handling (above).
- decision_reproduces: yes, 13 modules, 3 2 1 2 0 2 2 1, under every rebuild.
- determinism: pinned. unpinned_forks: none. Review risk: the debounce note (11b) moves the allocation, but no file
  invites it.
- giveaway file: none.

## Fix (solution only)
1. **Step 2:** state that the ten-minute third difference from 05:05 sums the 105 terms it has, and let the bands hold
   that rebuild: Thrangill arrivals floor 2,177 (was 2,181), Thrangill East 1,300 (was 1,314), Corvendale West 2,159 (was
   2,160). If the author's own implementation follows another convention, step 2 names it and the bands hold its figures.
   Three floors move by 4, 14 and 1 on one rebuild; no module moves.
Nothing else is owed; the pass 1 findings (bands, transit rule, duplicate rows, range grading) are closed.

Workspace: /var/folders/qv/38k71jrj1wv74w7mcj2_h6kr0000gn/T/holistic-task31-determinism-7dt09mfp/ (scripts in work/).
