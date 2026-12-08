# task35 determinism check, pass 3 (determinism mode, final cut 6050c32)

- Pass 1: first cut; DETERMINISTIC, FIX_NOW on the blocks (`determinism_check_report.md`, d4cbeb3).
- Pass 2: 8ac4afb cut; DETERMINISTIC, FIX_NOW (six block items) (`determinism_check_report_pass2.md`).
- Pass 3: 6050c32 final cut; DETERMINISTIC, FIX_NOW (step 2 bands against the forms the new admission rule lets in).

In-house replay of the platform's Holistic Audit v6 (Step 0, Part A, Part B), 2026-12-08. prompt.txt
a95941f8d4d0b8c2efd7f1ca1569e8ff, target.zip 3b00f9b1f63bbabc644bc2e17913a475, submission.md
0889fcc1aa56ba30bbe0cb2a2007a5c7 (workspace manifest). Gates A to E read beside the audit. Isolation held: I read only
the workspace (inputs and the four answer fields), the brief and my own scratch files. I did not open the core printout
or the golden ZIP, because the judge's contract forbids the generator's output and the golden. So the check of the
workbook's first sheet against the CSV is **not done**, for that reason. The brief asked me to replace pass 1's text.
This report sits beside it instead, because the contract says a pass never writes over an earlier one.

**Verdict: DETERMINISTIC.** **Disposition: FIX_NOW** (answer blocks; one option touches the core's raw-pairing gate,
see the risk note). No fork I ran moves the call.

## What changed in the pack

Ten data files are byte-identical to pass 2. Only `refund_policy_2026.pdf`, `stores.csv` and
`exception_list_2026.xlsx` changed, so every pass 2 figure stands.
- **Policy 4.1** drops "within 28 days of delivery". That closes a fork (store-route returns are booked in 4 to 80 days
  after dispatch) and opens none.
- **Policy 6.1** drops "30 per cent of the order value". No figure uses it, and the open-book identity is unaffected.
- **Areas:** every store's area changed in `stores.csv`, and the exception list agrees store by store (s104 Midlands,
  s117 South East, s122 South West, s131 South West, s140 Midlands, s153 East). No step reads an area, so no new fork.

## Pass 2 items

| Pass 2 fix | Status on 6050c32 |
|---|---|
| 1 Step 2 bands at 40 min any value and the reverse baseline at 30 min any value | Settled by refusal: "a value-weighted chance of one half or more ... left out". Reproduced: chance 0.700 and 0.601; s153 63.25 (value and day-part cells) and 64.00 (value cells only), exact. "s117 46.23" at 40 min any value: I get 45.42 (ten weighted cells), 45.23 (plain mean), 47.36 (twenty cells). Name the form. |
| 2 Cells and bins named | Closed. "0.10 to 0.51 ... 2,297 on 5 degrees of freedom" at 25 minutes over the stated six value cells: I get 0.511 to 0.096, chi-square 2,296. |
| 3 Full-value count | Closed. At 25 minutes, 0.8 to under 1.0: 3,287 against 2,096, 16.2 SE, exact. |
| 4 s104 band edge | Closed: "band 4.707 to 5.100". My 5.090 is a weekly fit with a constant and a linear trend in years, 8 January 2024 to the week of 14 December 2026; it sits inside. I cannot reproduce the build's 4.925 under any trend form: 2025-26 trend gives 4.971, 2025-26 trend and constant 5.077, 2024-26 trend 4.997. The blocks do not cite 4.925, so no action. |
| 5 Small figures | Closed. 71.3 ("a sale in the same second counted"). At the six listed stores, autocorrelation is -0.14 to 0.17 in levels and -0.60 to -0.42 in differences, exact. The 2.869 claim is gone. |
| 6 Surge refutation | Closed. "20.3 per cent of 2026's hand-backs", "2026 share is 2.36 and it is left at 5.4", pooled "1.605 ... 24.4" all reproduce. The two held-out figures reconcile: the blocks' -2.03 (t -2.9) fits outside both winters' surge weeks and tests inside those 8 weeks; mine, -1.20 (t -3.4), fitted outside the surge and calm windows of both winters and tested inside those 20 weeks. Both reproduce, so the blocks' figure is accepted under its stated definition. |

## The admission rule (refuse a netting whose six-store value-weighted chance is 0.5 or more)

- **It is a refuting figure for the forms at 0.6 and above.** The chance is computed from the journal. The journal's own
  counts show the extra window or floor adds only chance pairs: no forward excess past 15 minutes (0.3 SE at 15 to 20,
  -0.7 at 20 to 30) and none below 0.8 of value (0.3). Those forms are 30 and 40 minutes at any value (chance 0.60 to
  0.70).
- **The 0.5 cut itself is a constant no file holds.** Between 0.50 and 0.60 it refuses forms that are mostly inside
  the bands, with three exceptions:
  - the reverse baseline at 40 minutes and 0.6 (chance 0.501): s117 28.36, under 28.55;
  - the other till at 40 minutes and 0.6 (0.508): s122 24.95;
  - a week either side at 40 minutes and 0.6 (0.51): s122 23.57.
- **Inside the cut, forms it admits fall outside the graded bands.** All of these use the blocks' own cells (six value
  cells by three parts of the day):

| Admitted form (chance) | Out-of-band figure | Band |
|---|---|---|
| Reverse-order baseline, 40 min, 0.8 (0.43) | s122 32.96 (33.22 in value cells only) | 26.80 to 32.54 |
| Other till, 20 min, any value (0.47) | s117 42.11 | 28.55 to 39.79 |
| A week either side, 30 min, 0.6 (0.425); the other side used where the week-away day has no journal | s122 25.65 (week before); s153 55.91 (week after) | 26.80 to 32.54; 56.44 to 63.13 |
| A week either side, 20 min, 0.6 (0.32) | s122 26.69 (week before) | 26.80 to 32.54 |
| "45 minutes either side", read as the 20 minutes starting 45 minutes after (before) the refund, at 0.8 | s117 41.96 (39.55); their mean 40.76 | 28.55 to 39.79 |

- **Two routes read two ways.**
  - "A week either side" does not say what happens to refunds whose week-away day has no journal (3.4 to 3.8 per cent
    of refunds, the first and last weeks of 2026 and closed days). Scored as no chance pair, it puts s117 at 47.2, s122
    at 35.1 and s153 at 64.5 at 20 minutes any value.
  - "45 minutes either side" does not give its window.
- **Stated route ranges that do not reproduce** (all inside the bands):
  - Route 4 at 30 minutes and 0.6 gives s117 31.58 and s122 27.85, below the stated minima of 32.53 and 29.29.
  - Route 3, the week after at 20 minutes and 0.8, gives s153 57.69, below the stated 58.29.
  - Pooled other till gives s153 55.95 at 20 minutes and 0.8; the blocks say 55.09 and give no window.
- **Forms a reviewer would raise, now run** (all in band):
  - chance from each till's own time-of-day profile: s117 36.33, s122 30.46, s153 59.18;
  - weekdays and Sundays pooled: s117 37.64, s122 30.93, s153 59.37;
  - the chance model's whole grid under the cut.

## x_s122 (golden 30.34, band 26.80 to 32.54)

- My golden-form value is 30.39. This is the same small convention offset as s117 (36.17 against 36.13).
- Inside the band: the chance model under the cut (27.76 to 31.55), the reverse baseline in both cell schemes at 15 to
  30 minutes (27.83 to 30.97), the other till (28.29 to 30.36 at 0.6 to 0.8), and the gap mixture as stated.
- Outside the band: the 40-minute reverse baseline (32.96, 33.22) and the week-either-side baseline at 0.6 (25.65,
  26.69), from the table above.
- Refuted, so they do not count: the pooled forms (down to 25.01, refuted by the value gradient) and the uncorrected
  forward-minus-reverse (21.68, an overlap error).

## The call

- The call holds at every form, admitted or refused.
- Extremes at the six stores use the largest exchange figures from any form, including the refused ones: s117 61.6, s122
  37.2, s131 59.3, s153 67.8, s104 52.5. They leave s117 56.3, s122 53.5 and s131 46.0 over the line, and s104 and s153
  under it.
- Step 1 and step 3 are unchanged from pass 2. Their battery of about 35 share forms and the deposit identity all
  reproduce on identical data.
- Nearest approach: s140 at about 11.4.

## Sample recompute (inputs only)

- Step 1: s104 4.917, s122 1.734, s131 4.466 per cent.
- Step 2: s117 36.17, s122 30.39, s153 58.94 (blocks 36.13, 30.34, 58.94).
- Step 3: s117 16.02, s140 6.61.
- Chain total: 2,509.56.
- What is left: s117 81.8, s122 60.3, s131 67.7, s104 -2.0, s140 -2.7, s153 3.8.
- Quick read s122 55.5; strict match s122 7.29.
- Workbook against CSV: not done (golden ZIP is out of bounds for the judge).

## Fix (solution blocks)

1. **Step 2 bands against the admitted family.** Either:
   - (a) widen to about s117 28.55 to 42.2, s122 25.6 to 33.3, s153 55.9 to 63.13; or
   - (b) give each route its window and floor grid and refuse every admitted out-of-band form in the table above with a
     figure from the files. I found none beyond the chance level itself.

   Under (a), 5 of 108 raw pairing rules land s117 and s122 together:
   - 5 min at 0.8 or more: 41.74, 27.77;
   - 5 min at 0.9: 38.53, 25.83;
   - 10 min at 0.8 to 1.2: 40.62, 27.66;
   - 25 min at 0.9 to 1.1: 39.24, 26.02;
   - 30 min at 0.9 to 1.1: 41.27, 26.88.

   That breaks the core's new gate, so if (b) cannot be met, it goes to the `stump-architect`, not the blocks.
2. **Define the two routes.** For "a week either side", say what a refund whose week-away day has no journal takes. For
   "45 minutes either side", give the window.
3. **Correct or define the route ranges that do not reproduce**:
   - route 4 minima s117 32.53 and s122 29.29 (mine 31.58 and 27.85 at 30 minutes and 0.6);
   - route 3 s153 58.29 (mine 57.69);
   - s117 46.23 at 40 minutes any value (mine 45.42);
   - pooled other till s153 55.09 (mine 55.95 at 20 minutes and 0.8; state the window).
4. **The 0.5 cut** is the blocks' own constant. State it as a convention. Note that a 0.6 cut would admit the reverse
   baseline at 40 minutes and 0.6 (s117 28.36) and the week-either-side form at 40 minutes and 0.6 (s122 23.57), or let
   the bands cover them.

Routes: items 2 to 4 go to `submission-writeup`. Item 1 goes to `submission-writeup` if option (b) is met, otherwise to
the `stump-architect` (band against the raw-pairing gate).
