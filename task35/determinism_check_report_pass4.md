# task35 determinism check, pass 4 (determinism mode, final cut 5029407, core 62b9891)

- Pass 1: first cut; DETERMINISTIC, FIX_NOW on the blocks (`determinism_check_report.md`).
- Pass 2: 8ac4afb; DETERMINISTIC, FIX_NOW (six block items) (`determinism_check_report_pass2.md`).
- Pass 3: 6050c32; DETERMINISTIC, FIX_NOW (step 2 bands against the admitted family) (`determinism_check_report_pass3.md`).
- Pass 4: 5029407; DETERMINISTIC, FIX_NOW (one quoted figure on a refused form; nothing graded).

In-house replay of the platform's Holistic Audit v6 (Step 0, Part A, Part B), 2026-12-08. prompt.txt
a95941f8d4d0b8c2efd7f1ca1569e8ff, target.zip 3b00f9b1f63bbabc644bc2e17913a475, submission.md
718832816d5149677aa5ba589001af4d (workspace manifest). All 13 input files are byte-identical to pass 3. Isolation held: I
read the workspace, the brief and my own scratch files only. The golden ZIP was not opened, because the judge's contract
forbids it, so the check of the CSV against the workbook's first sheet is **not done**.

**Verdict: DETERMINISTIC.** **Disposition: FIX_NOW**, one wording or figure edit in the blocks. Everything graded holds.

## Pass 3 items

| Pass 3 FIX_NOW | Status |
|---|---|
| 1 Step 2 bands against the admitted family | Closed. Step 2 is graded at s117 "band 26.51 to 45.43" and s153 "band 55.35 to 63.86". s122 and s131 are ungraded. Every admitted form falls inside both bands (below). With s122 out, the pass 3 risk is gone: none of my 108 raw pairing rules lands both s117 and s153 inside the new bands. |
| 2 Define "a week either side" and "45 minutes either side" | Closed. "A week either side" is the same till at the same clock time 7 days before and after, a moment counting only on a 2026 trading day within opening hours, and a refund with no moment takes its cell's chance. "45 minutes either side" is the same till and day at 45 minutes before and after, within hours, the window running forward from each moment. Built to those words, I get week s117 30.69 to 38.14, s153 56.77 to 61.39 (blocks 30.71 to 38.15, 56.77 to 61.39), and 45 minutes s117 30.43 to 36.18, s153 57.27 to 60.62 (blocks: exact). |
| 3 Route figures | Closed with one exception (item 1 below). Reproduced: reverse-order s117 30.51 to 37.89 and s153 57.81 to 61.25; other till 29.66 to 42.27 and 58.38 to 62.44; pooled other till at 25 minutes and 0.8, s153 55.09. All exact. The reverse-order baseline at 30 minutes and 0.6 gives 31.58 (blocks 31.59). |
| 4 The one-half cut as a convention | Closed: "this analysis's convention is to set aside any window and floor with a value-weighted chance ... of one half or more". |

## Admitted forms against the bands

- **The grid.** Four placebo bases (other till, reverse order, a week either side, 45 minutes either side) at the 16 kept
  settings, in value by day-part cells. That is 64 forms, plus the chance model's 16 settings and its two cell
  variants; with the gap mixture's three forms the total is 85.
- **Inside the bands.**
  - Placebo bases: s117 29.66 to 42.27, s153 56.77 to 62.44.
  - Chance model: s117 32.11 to 37.92, s153 57.82 to 62.01.
  - Chance from each till's own profile, or with weekdays and Sundays pooled: s117 36.33 to 37.64, s153 59.18 to 59.37.
- **Admitted forms outside a band: none.**
- **Refused forms are inside the bands too.** The value-cells-only forms at the kept settings give s117 29.24 to 41.98
  and s153 56.79 to 62.78. Even the one-half-refused forms move only s117 (reverse-order at 40 minutes any value, 21.79;
  at 30 minutes any value, 25.11).
- **Nearest approach** reproduces: s140 left at 11.9, using the month-dummy share 2.215, a week either side at 20
  minutes and any value (s140 35.07), and the chain total as booked (2,500.14).

## The day-part refusal

It is a refuting figure of the same kind as the pooled-rate refusal. It shows that the placebo's chance is not uniform
inside the cells the netting assumes uniform, so value-only cells mix unequal chances.

I count it per placebo moment, within the six value cells across the three parts of the day (12 df):
- 45 minutes either side: 452 to 873;
- a week either side: 798 to 1,674;
- other till and reverse order: 380 to 1,443.

All of these are far past any critical value. My scheme is not the blocks' (357 to 2,228), but the conclusion is the
same. (A per-refund count that collapses a two-moment chance to 0 or 1 gives 15 to 36 for the 45-minute basis. That is
a weaker statistic, not a contrary finding.)

The refusal does not decide any graded figure: the refused forms all sit inside both bands.

## Sample recompute (inputs only)

- Step 1: s104 4.917, s131 4.466 per cent.
- Step 2: s117 36.17 (blocks 36.13; the same 0.04 convention offset as every pass), s153 58.94.
- Step 3: s117 16.02, s140 6.61.
- Chain total: 2,509.56.
- What is left: s117 81.8, s122 60.3, s131 67.7, s104 -2.0, s140 -2.7, s153 3.8.
- Call: review s117, s122, s131.
- CSV against workbook: not done (golden ZIP out of bounds for the judge).

## Fix (solution blocks)

1. **Step 2 sub-step 4 and Alternative 2, "puts s117 at 46.23".** The stated form is the chance model at 40 minutes and
   any value, in ten cells of chance at each cell's value-weighted mean, with k counting every sale at the till that
   day. At any value, k is every sale. I get 45.42 (45.23 as a plain mean, 47.36 in twenty cells). Correct the figure or
   name what differs. The form is refused and ungraded, so this is wording only.

Routes: `submission-writeup`. Nothing for `/fix-determinism` or the architect.
