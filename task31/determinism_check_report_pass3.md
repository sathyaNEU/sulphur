# task31 determinism check, pass 3 (Holistic Audit v4, determinism mode), 2026-12-05

Scope: prompt.txt 2ece1f3fc57fa9de0c69e72db2b6d410 (unchanged), target.zip 94b908291f95d6d757e4bc4efd2be3e2, submission.md
f0d6857c57a6e0a6a5d30477a27cf360; workspace rebuilt from the shipped files. Changed against pass 2: the eight road logs and
the bay counts; every document and the other eight files are byte-identical. Re-run: Step 0, Part A, the full fork list
(arrival rebuilds, the poll check and its Poisson null, the arrival rivals, the through battery, the fixed boxes, the two
box checks, the busiest hour, the 8 x 39 load cross), plus the day's-end readings this cut opens. Difficulty not priced.

**Verdict: DETERMINISTIC. Disposition: APPROVE.** Nothing owed in the blocks.

## Step 0
Golden present; inputs belong to the task.

## Part A
- **Assembly:** controller export 807,041 rows, 578 repeats with the same value, 76,041 overnight rows, 730,422 kept, zero at
  05:00 and 23:00 every day. Road logs 2,996,744 passages, no repeated row, nothing at or after 23:00 (last stamps 21:56 to
  22:59 by site). Both reproduce step 1.
- **Arrivals:** 3,324.7 / 2,204.0 / 1,486.5 / 1,939.5; author 3,325 / 2,204 / 1,487 / 1,939. Agree.
- **Transits** (the pinned rule): 825 / 835, 610 / 600, 715 / 715, 905 / 900. Bell centres 837.7 / 839.5, 597.7 / 599.6,
  719.0 / 715.5, 900.2 / 907.4, matching step 3's check.
- **Split:** west 67.24 / 37.45 / 25.58 / 62.53 (Thrangill east 62.55); author 67.2 / 25.7 / 62.5, Thrangill east 62.4.
  Agree inside every band (the same fit-detail spread as pass 2).
- **Loads:** CW 2,236, CE 1,089, TW 825, TE 1,378, WW 380, WE 1,106, SW 1,213, SE 727 (author 2,235, 1,090, 828, 1,376, 382,
  1,105, 1,212, 727). **13 modules, 3 2 1 2 0 2 2 1.** Agree.
- **Busiest hour:** 332, 162, 271, 185, 258 (hour 10; Stanraw 09). Agree.
- **Shortcuts:** rises 1,273 / 1,352 / 678 / 1,294; raw Thrangill east 81.6; Thrangill West on the raw split 406.5 (407);
  7 modules with both as read. Agree.
- **Step 2's third difference** now has its edge pinned (first and last terms repeated) and the ten-minute rebuilds all run
  from 05:00; my eight rebuilds land 3,325-3,472 / 2,204-2,254 / 1,487-1,543 / 1,934-1,963, every one inside the stated
  arrival bands (the pass-2 defect is closed).

## Part B

| Fork | Result on this cut | Call | Ruling |
|---|---|---|---|
| Arrival rebuilds (eight of step 2) | above; tops 3,472.2 / 2,254.0 / 1,543.2 / 1,962.7 against bands 3,472 / 2,254 / 1,543 / 1,963 | 13, same | inside at the stated rounding |
| Poisson model behind the estimator | real gaps (expected less observed rises) -11, +43, +12, +42; a smooth Poisson null built from the data gives -4 to -10, +43 to +44, +13, +42 and recovers its truth within 1.5% | same | holds |
| Rises / across-day variance / Little's law on the town tickets | 1,273...; 6,873 / 2,974 / 2,369 / 2,618; 3,771 / 3,478 / 1,886 / 3,381 | flip | refuted as in pass 1 (lower bound; poll check; VG-2 2.1-2.2) |
| Bay counts' evening | mean change falls smoothly to zero by about 22:45; no last-poll drop on any car-park-day (largest fall in the last interval 0) | same | no new reading |
| Through battery (39 non-refuted variants) | west C 65.7-68.1, T 36.0-40.3 (east 59.7-64.0), W 24.6-26.3, S 60.7-63.0 | 13, same allocation, every variant | inside every split band |
| Fixed boxes in seconds | +-60 s: TE 1,561, 14 modules; +-45 s: TE 1,622, CE 955 | flip | refuted: strip z 22.4 (629 a day) Thrangill EW, 21.9 Stanraw WE; +-120 s strips within 1.4 SE |
| Two box checks | admitted: 2.5 and 3 deviations with flanks 4-8 or 4-6 out; refused: 4 deviations (strip z -2.4 Corvendale EW), flanks 5-10 out (bend z 2.9-3.5 Thrangill EW), and the excluded 0.5 T / 1.5 T box (bend 134 a day, z 3.1, Corvendale WE; 183, z 3.8, Thrangill EW) | every box 13, same allocation | as pass 2 |
| Loads, 8 x 39 = 312 crosses | CW 2,184-2,365; CE 1,061-1,191; TW 793-908; TE 1,316-1,443; WW 366-406; WE 1,096-1,164; SW 1,174-1,236; SE 715-771 | one allocation only | all inside the stated bands |
| Busiest hour, 4 x 39 | CW 325-343, CE 158-173, TE 259-282, WE 180-200, SW 248-260 | same | all inside |
| **Day's end: inbound over outbound** | inbound exceeds outbound by 16.2 / 18.4 / 18.6 / 9.3 a day (T / W / C / S); strictly more on 334 of 336 valley-days (two days level or one under) | n/a | the vehicles still in the valley at 23:00; VG-2 2.4 counts a visiting vehicle "at the gateway where it enters", residents included, so entries less through stands |
| **Day's end: censoring of the pair count at 23:00** | entries later than one transit before 23:00 are 0.0 to 0.3 a day per end; adding back their expected through, or trimming them, moves no load by more than 1 | same | no effect |
| Day's end: visiting counted at the exit end | west C 62.1, T 35.8, W 30.3, S 56.4; CE 1,259, WW 450, SE 846 | 13, same allocation; loads leave bands | pinned by VG-2 2.4 ("A visiting vehicle counts at the gateway where it enters") |
| Same-second rows | none | no-op | closed by construction |
| One-second debounce (note) | drops 15.4%; CE 924 (1), TE 1,666 (3), total 13 | flips allocation | only a note, as pass 2: HTS-2611 3.1 and 3.3; lag 0 empty, excess only at 1-4 s (site 05: 881, 781, 724, 707 against 690), chance from 5 s: a minimum headway, not platoons |
| Site 06 clock, direction codes, raw entries, window match | as pass 1 | flip | pinned by HTS-2611 3.1-3.2 and its table, VG-2 2.4, the 1.8 T control |

**Strongest rivals:** the Poisson model of the polled increments and the excess over the scaled shift predictor (Thrangill
east 63.1 to 64.0 on the four shift-predictor rows, inside step 3's 62.3 to 64.2) both land on the blocks' answer. Every
rival across a module line is refuted by a quoted line or a figure from the files. No giveaway file.

## Audit output lines
- correctness: correct. figures_checked: above, all agree. mismatches: last-digit fit differences inside bands only.
- decision_reproduces: yes, 13 modules, 3 2 1 2 0 2 2 1, under every rebuild and every day's-end reading.
- determinism: pinned. unpinned_forks: none. giveaway file: none.
- Review notes, not fixes: the arrival bands' tops sit on the ten-minute second difference at the stated rounding (3,472.2
  against 3,472, 1,543.2 against 1,543), so a run with a slightly different edge on that rebuild could land a unit outside;
  a few units of room on those tops would cost nothing. The debounce note stands as in pass 2. The coordinator's 335 of 336
  valley-days reads 334 here (one Thrangill day one under, one Stanraw day level); the blocks do not state it.

## Fix
None required.

Workspace: /var/folders/qv/38k71jrj1wv74w7mcj2_h6kr0000gn/T/holistic-task31-determinism-u9vxlk_u/ (scripts in work/).
