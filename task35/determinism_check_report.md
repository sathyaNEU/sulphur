# task35 determinism check (pass 1)

In-house replay of the platform's Holistic Audit v6, determinism mode (Step 0, Part A, Part B), 2026-12-08.
Workspace `/tmp/holistic-task35-determinism-zf77gr6z`; manifest md5s: prompt.txt a95941f8d4d0b8c2efd7f1ca1569e8ff,
target.zip 690fdf850d58bfb5a13947353f187062, submission.md 25e3f2eef0254d1ff1b30c7a3b99d5fe. Gates A to E read
beside it. All figures below come from code in the workspace's `work/` folder, run on the 13 shipped files. No step is
random.

**Verdict:** DETERMINISTIC. The blocks carry claims that do not rebuild (SOLUTION_WRONG in the blocks only: tempting
wrong approach 1's figures, the "141 readings" count, the nearest-approach claim).
**Disposition:** FIX_NOW. Only the answer blocks change: bands, the chance model's wording, the surge rival's
construction and its refuting figure, and the Combine counts.

## Audit lines

- **Step 0:** the answer is present. The inputs belong to the task: s104 to s153, LP-07, PB-117 and PB-140 and every
  named file are in the pack.
- **correctness:** the call reproduces: s117, s122 and s131 are reviewed; s104, s140 and s153 are not.
- **figures_checked:**
  - 2026 no-receipt refunds (receipt, void and training lines out): s104 153.48, s117 269.78, s122 134.19, s131 217.24,
    s140 109.83, s153 133.57.
  - Line counts: 453,309, 65,275, 4,182, 598 and 383,254. Web returns: 357,761 rows, 880 re-scans, 133,798 post lines.
  - Shares, weekly OLS with no constant on the chain's hand-backs (placed two days back) and own till sales, weeks
    30 Dec 2024 to 20 Dec 2026: s104 4.914, s122 1.741, s131 4.460 (s117 4.988, s140 2.652, s153 2.825). The shares
    sum to 1.029.
  - Till-sales shares: 2.81, 3.40, 5.63.
  - Chain total, handed back in 2026: 2,508.8. Lags 0, 1 and 3 give 2,499.5, 2,503.6 and 2,500.6.
  - Exchanges. Raw 10 minutes: 103.3, 96.4, 79.2. Reverse pairs at s131: 71.2, of which 39.9 at 0.8 of value or more.
    Strict match: s131 9.3, s153 13.6. Chance netting: s117 36.58, s131 37.72, s153 58.94; this needs the
    value-weighted cell chance and a count-based time profile.
  - Deposits by the open-book identity: s117 17.16 (11.09 + 108.59 - 78.69 - 23.83), s140 7.58. Taken less applied:
    29.90 and -0.62. Taken with no collection: 40.38 and 6.05.
  - Combine: what is left at s117 90.9, s122 60.3, s131 67.7, s104 -1.6, s140 -1.9, s153 3.8. Till-share s122 18.7 and
    s104 51.2. Raw pairing s131 9.0. Wrong approach 2: 19.4, 50.8, -6.6, -20.3.
- **mismatches** (none moves the call):
  1. s131 exchange: I get 37.72 against the blocks' 37.69. Averaging the cell chance as a plain mean instead of
     value-weighted gives s117 35.02, s131 37.24, s153 58.68. The rule reads two ways.
  2. Tempting wrong approach 1 (surge shares) does not rebuild from its description. Neither do its s117 5.30 and
     8.19 or its s140 2.52 and 0.97. My constructions give s117 2.98 to 6.94 and s140 0.71 to 3.07 on the 2026 surge.
  3. The s131 share low of 4.156 is not produced by any of the listed admitted fits (their lowest is 4.354), and
     "8 fits" names seven.
  4. Combine: "8 share fits crossed with 17 nettings and 5 chain-total readings make 141 readings". Crossed, that is
     680; 141 is 8 x 17 + 5.
  5. The nearest approach is understated: my wider variant set reaches 16.8 at s140, against the blocks' 19.8 at s153.
- **decision_reproduces:** yes.
- **determinism:** pinned. Every call-moving rival I ran is refuted by a figure from the shipped files or by a quoted
  line (the table below). The defensible variants move only graded figures, and several leave their bands.
- **unpinned_forks:** none that move the call. Defensible variants outside a graded band:
  - s122 share: first differences 1.191, calendar-month levels 1.474, 2025-only fit 2.060 (band 1.514 to 1.992).
  - s104 share: daily OLS lagged 1 day 4.752, month levels 5.088 (band 4.767 to 5.062).
  - s131 share: daily OLS lagged 3 days 4.596 (band top 4.593).
  - s117 exchange: netted with no value floor 44.97 (chance model) and 42.5 (reverse baseline); reverse baseline at
    30 minutes 28.3 (band 29.00 to 39.42).
  - s153 exchange: chance model at 10 minutes 55.23; reverse baseline at 0.6 to 0.8 of value 53.8 to 55.7; no value
    floor 62.00 to 63.8 (band 56.60 to 60.70).
  - s131 exchange: reverse baseline at 30 minutes and 0.7, 30.1 (band low 31.44).
  - In every one of these the call is the same.
- **giveaways:** none. No file ranks the stores, states a share, an exchange value or a residual, or holds a script.

## Part B

**Committed answer:** review s117, s122 and s131. Left (thousands of pounds) against "more than £30,000": 90.9, 60.3,
67.7; and -1.6, -1.9, 3.8.

**Deciding steps:** the store's share of the chain's web hand-backs (the web returns file carries no store), the
netting of exchange refunds, and the deposit paybacks (forced).

**Margin:** this is the worst case across steps, taking every defensible share, netting and total range at once
(`margin.py`):

| Store | Left, low to high | Side |
|---|---|---|
| s117 | 67.9 to 123.9 | review |
| s122 | 54.9 to 79.7 | review |
| s131 | 55.1 to 83.3 | review |
| s104 | -12.4 to 6.2 | not |
| s140 | -4.0 to 16.8 | not |
| s153 | -4.8 to 13.9 | not |

No variant crosses. The nearest approach is s140 at 16.8, 13.2 under the line: the month-levels share 2.099, the
lowest netting 33.0 and the total 2,499.5. Twice s140's share spread is 31.7, so the margin is thin: a note only.

**Prompt-instruction replay:** the policy sentence and "more than £30,000" are followed literally: a strict
comparison, by value, over the calendar year (LP-07 8.2). The deliverables match the asks. No departure.

**Seeds:** nothing in the method is random.

## Fork list (each row run in code)

| # | Fork | Variants run | Graded figure out of band? | Call flips? | Pin |
|---|---|---|---|---|---|
| 1 | Who counts: receipt, void and training lines | Voids and training kept add 2.2 to 3.4 per store (s104 156.09, s153 136.06) | not graded | no | LP-07 3.1, 7.1, 7.2 |
| 2 | Re-scanned web returns (534 store-route duplicate rows) | Kept: total 2,515.0 | no (band 2,433.5 to 2,584.0) | no | identical return_id lines |
| 3 | Hand-back to booking-in lag (a constant no file holds) | Lags 0, 1, 3, a 1-and-3 mix; daily lag 1 and 3. Lag correlation peaks at 3 days (0.866 against 0.821 at 2) | s131 at daily lag 3 is 4.596 (top 4.593) | no | none needed, same call |
| 4 | Year boundary of weeks (Thursday rule, last whole week) | Last week kept: s122 1.706; total 2,499.5 to 2,508.8 | no | no | same call |
| 5 | Fit window | 2024 to 2026; 2026 only; 2025 only; Christmas to New Year weeks out (s117 4.94, s140 2.84) | 2025 only: s122 2.060 | no | same call |
| 6 | Estimator family for the share | Constant, last week's sales, Huber, daily with weekday by weekly sales, value against count basis (count: s104 4.826, s122 1.856, s131 4.271); first differences; month levels | first differences s122 1.191; month levels s122 1.474, s104 5.088 | no | refused only by the blocks' own 10 per cent test (a house constant): widen bands |
| 7 | Allocation by till-sales share (the hurried route) | s104 2.81, s122 3.40 | yes | yes: s104 in, s122 out | refuted: after till-share allocation, s104's residual still loads 2.10 pp of the chain's weekly hand-backs (se 0.16, t 13.4), and s122's loads -1.66 pp (t -11.2), a negative web component (`no_receipt_refunds_2024_2026.csv` against the STORE route of `web_returns_received_2024_2026.csv`) |
| 8 | Post-Christmas surge shares | 2026 surge, 1 to 6 weeks, calm as the rest of the year or February to November: s117 2.98 to 5.26, s140 1.48 to 3.07 (no flip). With Christmas week: s140 0.71 (flips s140 in), shares sum 0.839. 2025 surge: s122 2.97 to 3.37 (flips s122 out) | yes | only in forms the files refute | shares of a chain total must sum to 1 (this form gives 0.839); the estimand is 2026 and every 2026 form without Christmas week keeps the call; the share recovered with the Christmas weeks left out agrees with the full fit (s117 4.94, s140 2.84) |
| 9 | Exchange value relation | Floor 0.6, 0.7, 0.8, 1.0, none (LP-07 5.2 allows a cheaper replacement) | none: s117 44.97, s153 62.00 | no | widen bands |
| 10 | Exchange window | 10, 15, 20, 25, 30, 40 minutes (netted) | 10 minutes: s153 55.23 | no | widen band |
| 11 | Netting baseline | Chance model; reverse-order pairs; cell width 0.05; count against value time profile; plain against weighted cell chance | s153 53.8 to 55.7; s117 28.3; s131 30.1 | no | widen bands; state the cell chance |
| 12 | No netting (raw pairing) | 10 minutes, any value: s131 96.4. 15 and 20 minutes at 0.8: s131 80.6 and 91.9 | yes | yes: s131 out | refuted: backward (sale then refund) pairs at s131 come to 71.2, and the backward first-gap density is flat (1,330, 1,328, 1,215 a minute over the first three minutes, six stores) while forward peaks (1,520, 2,679, 3,370) |
| 13 | Strict match | 3 minutes within 5 per cent: s153 13.6, left 49.1. 5 minutes within 5 per cent: s153 27.2, left 35.5 | yes | yes: s153 in | LP-07 5.2 "The replacement need not be the same item. Where it costs more the customer pays the difference". The forward excess runs past 3 minutes (3 to 7 minutes: 8,909 forward against 4,470 backward) and outside 5 per cent (1.05 to 1.5 of value: 2,554 against 1,432) |
| 14 | Same till | One till only | n/a | n/a | LP-07 5.1 "in one visit at one till" |
| 15 | Deposits paid back | Identity 17.16 and 7.58; refund-log lines equal to an unapplied deposit 17,161 and 7,581; taken less applied 29.90 and -0.62; taken with no collection 40.38 and 6.05 | no (the last two are refuted) | no | open-deposits sheet: "not yet collected or cancelled, at close of business on the last day of the month"; the implied monthly paybacks are never negative |
| 16 | Threshold and basis | More than 30,000, value, calendar year | n/a | n/a | prompt; LP-07 8.2 |
| 17 | Chain total basis | Handed back (lags 0 to 3), as booked | no (2,499.5 to 2,508.8) | no | same call |

The strongest rivals were all run and keep the call:
- **Shares:** a daily distributed fit, robust regression, and fits with the Christmas weeks left out.
- **Exchanges:** reverse-order background subtraction.
- **Deposits:** order-level matching in the refund log, which gives the identity's figures to the pound.

## Fix

Where: solution (the answer blocks) only. The prompt and pack stay as they are.

1. **Bands** (each still excludes the hurried figure):

   | Figure | Current band | New band | Hurried figure excluded |
   |---|---|---|---|
   | s104 share | 4.767 to 5.062 | 4.70 to 5.15 | 2.81 |
   | s122 share | 1.514 to 1.992 | 1.15 to 2.00 | 3.40 |
   | s131 share | 4.070 to 4.593 | 4.07 to 4.65 | 5.63 |
   | s117 exchange | 29.00 to 39.42 | 27.5 to 46.0 | 103.3 |
   | s131 exchange | 31.44 to 49.95 | 29.5 to 49.95 | 96.4 |
   | s153 exchange | 56.60 to 60.70 | 52.5 to 65.5 | 79.2 and 13.6 |

   Alternatively, keep a band and quote a refuting figure from the files for each excluded variant. The blocks'
   admission thresholds (0.90 to 1.10; 10, 4 and 8 per cent) are house constants and do not count as refuting
   figures.
2. **Step 2, sub-step 3:** add the missing sentence: "the cell's chance is the refund-value-weighted mean of its
   refunds' chances; f counts transactions". State s131 as reproduced under that reading (37.72), or give the rule
   that yields 37.69.
3. **Tempting wrong approach 1:** state the exact surge weeks, the calm rate and the chain excess, so that 5.30 and
   8.19 and 0.97 rebuild. Replace the year-on-year stability reason, which the audit can read as "validates better",
   with refuting figures:
   - the shares of a chain total sum to 1, and the Christmas-week form sums to 0.839;
   - the share fitted with the Christmas and New Year weeks left out agrees with the full fit (s117 4.94, s140 2.84,
     against the surge's 8.19 and 0.97).
4. **Step 1, sub-step 4:** name the eight admitted fits and correct the s131 low (4.156 is not produced by the listed
   fits).
5. **Combine 3:** correct "141 readings" (the cross is 680, or say what the 141 are). Restate the nearest approach and
   the spread over the full defensible set (s140 at 16.8 under the worst combination).
6. **Note (not a fix):** the two-day placement is a house constant, not a filed fact (the daily correlation peaks at
   three days). Lags 0 to 3 keep the call and every figure in the widened bands.
