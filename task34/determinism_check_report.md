# task34 determinism check (determinism mode, pass 1 on the re-cut package)

In-house replay of the platform's Holistic Audit v6 (Step 0, Part A, Part B) plus Gates A to E, 2026-12-10.
manifest.json md5s: prompt.txt 941e6c60e7fd385ae0b0493526695512, target.zip d381d6b72d3e59bcddac8d21cb6dfd23,
submission.md 6c1fcc85325148016999d0ad2cd91f27. Workspace /tmp/holistic-task34-determinism-8dvg8i3_ (11 input files).
Everything below was computed in code from the workspace inputs only. Nothing random in the blocks' method (no seed
needed).

## Verdict

**NOT_DETERMINISTIC.** Disposition **SEND_BACK** (the pack must change).

The Agri services call is not forced. The blocks' borrower-level dollar sensitivity (8.69 per unit, Agri services 3.33
against its line of 2.82) reproduces only when the hazard is fitted from January 2020 (my fit: 8.68, Agri services
3.32, Trade business 3.84). Fitted on the whole record from January 2019, which the prompt asks for ("estimated from
the record to date") and which the blocks say they use (Step 1.1, "from January 2019"), the same model gives 3.85 per
unit and **Agri services 2.58, under its line: it stays**. Nothing in the prompt, CRP-07 or the data rules out 2019.

## Audit lines

- **correctness:** partly. The population, lines, the young books, the Northern district and the shortcut figures
  reproduce. The Agri services and Trade business figures reproduce only on an unstated January 2020 fit start. The
  Eastern district figure lands just under its band.
- **figures_checked:** performing loans 51,485, NZD 749.36m (agrees). At-risk loan-months 3,709,416 with 9,475
  defaults (agrees, counting each loan's first observed month as at risk; without it, 3,567,116 and 9,271). Lines: ED
  4.14, ND 3.68, TB 4.30, AS 2.82, GR 4.26 (4.255), OP 3.32 (all agree). Age ratio at 12 to 14 months 2.03 (agrees).
  Northern observed over expected, months 0 to 2: 1.81 (agrees). Months 0 to 10: 1.67 (agrees). Eastern months 0 to
  10: 1.67 (author 1.68). Level-shift route: ED 3.90, ND 5.23 (author 3.91, 5.24). Shares 0.156 and 0.004 (agree).
  Book-level dollar route: TB 3.25, AS 2.41 (author 3.26, 2.44). Young books' own 2026 rate: GR 2.82, OP 3.15
  (agree). Golden-method forecasts: ND 3.17, GR 3.13, OP 3.79 (author 3.16, 3.12, 3.78).
- **mismatches:**
  1. Dollar sensitivity, AS and TB: 3.85 per unit, AS 2.58, TB 3.34 on the stated window, against the author's 8.69,
     3.33, 3.85. These reproduce only on a January 2020 start.
  2. The likelihood-ratio window claim reverses on the full record. There the best windows are 24 to 3 and 22 to 3
     months back, and 18 to 6 trails the best by about 18 in log-likelihood. From 2020 it reproduces (18 to 6 and 19
     to 6 admitted, the others refused).
  3. The 2022 check: observed importer over exporter 2.783 (author 2.823). Predicted, book-level 1.003 (author
     1.056); borrower-level 2.838 on the 2020 fit (author 2.964), and 1.588 on the full-record fit.
  4. Northern profile: peak at months 18 to 20 is 2.96 (author 3.09). Months 11 to 22: 2.25 (author 2.34). Months 45
     to 47: 1.30 to 1.33 (author 1.34). Scale 0.966 (author 0.979). Half-life 7.9 (author 8.2).
  5. ED on the blocks' own steps 5.13, under the band's floor of 5.19. Of my 48 profile variants, 5.05 to 5.54.
- **decision_reproduces:** no. My reading moves ED and OP and keeps ND, TB, AS and GR. The golden moves ED, AS and OP.
- **determinism:** not_pinned.
- **unpinned_forks:** the dollar-sensitivity fit window, 2019 in or out. AS 2.58 (stays) against 3.32 (moves). TB
  3.34 against 3.84 (stays either way). NO PIN FOUND.
- **giveaways:** none. CRP-07 states the rule and definitions only, and no file ranks the books.

## Findings

1. **SEND_BACK, the dollar sensitivity rests on a fit window nothing pins (AS flips).**
   - Evidence:
     - The exporter-minus-importer log hazard ratio by quarter is -0.46, 0.04, -0.26 and 0.00 across 2019, while the
       18-to-6 move is +0.06 to +0.16. That move is the 2018 rise in the index, 59.39 in March 2018 to 71.43 in
       November 2018, the largest move in the window.
     - The model at 8.69 per unit predicts a log ratio of about +0.75 to +2.0 there. The 2019 business record shows
       no response to that rise, so it halves the pooled sensitivity.
     - Every window on the full record gives 3.7 to 3.9 per unit and AS 2.58 to 2.61, all under 2.82.
   - The prompt's "estimated from the record to date" read literally includes 2019, so this is also a prompt
     instruction the golden departs from.
   - Pinning the start date in words would name the step's method (the HOW), so the fix belongs in the pack. Either
     let the generator's FX channel run on the shipped index before 2019, so 2019 carries the 2018 rise, or make the
     shipped pre-2019 index consistent with what the generator applied. Then rebuild and re-derive the AS and TB
     figures, the window test and the 2022 check.
2. **FIX_NOW, figures that do not reproduce on the blocks' stated steps.** Mismatches 2 to 5 above. Restate the
   Northern profile figures (3.09, 2.34, 1.34, 0.979, 8.2) and the 2022 check figures (2.823, 1.056, 2.964) as the
   shipped files give them, or state the convention that yields them.
3. **FIX_NOW, bands.**
   - ED band 5.19 to 5.79 excludes the blocks' own method reproduced (5.13) and the least-squares scaling (5.05).
     Widen to about 5.0 to 5.8.
   - ND band 3.07 to 3.33 excludes a Poisson maximum-likelihood fit of the same exponential decay (3.32 to 3.35 for
     peaks at months 17 to 30) and a decay-to-floor form (3.53). Widen to about 2.95 to 3.55.
   - OP band 3.66 to 3.89 excludes a book-specific age-curve scale (3.58; OP scale 0.64, se 0.24). Widen to about
     3.55 to 3.89.
4. **Note, Northern district thin margin.**
   - Holding 2026's excess level (observed over expected 1.38) gives ND 3.90, over 3.68. Holding the last six months
     gives 3.71, holding the last three 3.75.
   - The record refutes a flat hold. Observed over expected is 2.03 in 2025 and 1.38 in 2026, and the 2026 quarters
     run 1.42, 1.47, 1.30 and 1.33. Read with CRP-07 4.4's "as close to what the year will bring as the record
     honestly supports", that is a real pin.
   - Every decay form stays on the golden's side, at 2.99 to 3.53. Those forms are exponential (least squares or
     Poisson), peaks at months 17 to 30, with or without a floor, or a linear 2026 trend (3.20).
   - The gap of 0.52 is under twice the spread of 0.54, so this is thin, a note.
5. **Note, the Eastern district rests on transporting the Northern profile.**
   - Eastern own-trend routes stay: an exponential decay fitted on its months 3 to 10 gives 2.55 (half-life 3.0),
     holding its last three months 3.06, and holding months 0 to 10 3.90.
   - The data accept a common shape: ED's and ND's months 0 to 10 in 3-month blocks give G² 3.79 on 3 df (p 0.28).
   - The Northern excess hits loans written after the flood as much as earlier ones (months 18 to 23: 2.78 after,
     2.63 before), so it is a district-wide timed effect.
   - Pinned by the bank's own prior event. Margin 1.21 against a spread of 0.49.
6. **Note, the restructure and population forks are empty.** All 1,321 restructured loans keep their book, grade,
   approval rate and customer under the new number. No performing loan at 31 December 2026 had defaulted before (no
   cures in the ledger). The 7,668 reversal duplicates never differ on default (CUR against ARR, same balance, under
   90 days).

## Fork list (each run in code unless marked)

| # | Fork | Values | Graded figure leaves band? | Call flips? |
|---|---|---|---|---|
| 1 | Reversal duplicates, keep CUR or ARR | no default status differs | no | no |
| 2 | Default definition (CRP-07 3.1, 90 days or write-off) | stated | no | no |
| 3 | Performing population: CUR+ARR at Dec 2026, or exclude previously defaulted | 51,485, no cured loans exist | no | no |
| 4 | Line weights: Dec 2026 balance, unweighted, original amount | ND 3.68/3.64/3.64, AS 2.82/2.78/2.80 | no | no |
| 5 | Restructures under the former number (3.5) | attributes identical. Age from the new number's date not run: 1,321 of 143,621 loans, margins wide | no | no |
| 6 | First observed month at risk or not | 3,709,416 against 3,567,116 loan-months | no | no |
| 7 | 2027 calendar setting: 2026 held, 2025-26 mean, 2025 held (a rate-driven proxy) | GR 3.13/3.08/3.03, OP 3.79/3.72/3.66 | no | no |
| 8 | Early repayment competing or not (3.4 pins it) | OP 3.79 against 4.02, GR 3.13 against 3.32 | OP yes, but pinned | no |
| 9 | Maturity stop, count against balance weighting (3.4) | OP 3.79/3.79/3.80 | no | no |
| 10 | Age bins of 2, 3, 4 or 6 months | GR 3.04 to 3.15, OP 3.74 to 3.80 | no | no |
| 11 | Age curve from consumer books only, or a book-specific scale | GR 3.17/3.46, OP 3.71/3.58 | OP 3.58 below 3.66 | no |
| 12 | **Dollar fit start: Jan 2019 or Jan 2020** | AS 2.58 against 3.32, TB 3.34 against 3.84 | yes | **yes (AS)** |
| 13 | Dollar window 18-6, 19-6, 24-3, 22-3 (full record) | AS 2.58 to 2.61 | yes | yes (AS) |
| 14 | Dollar window 18-6, 19-6, 2021 start (2020 record) | AS 3.27 to 3.32, TB 3.81 to 3.87 | no | no |
| 15 | Shares over 4 or 8 quarters, log or simple moves, bins of 2 or 6 months (2020 fit) | AS 3.31 to 3.46, TB 3.83 to 3.96 | no | no |
| 16 | Book-level dollar sensitivity (box wrong approach 2) | AS 2.37 to 2.41, TB 3.25 | yes | yes (refuted by the 2022 check) |
| 17 | ND tail: exponential least squares or Poisson, peaks at months 17 to 30, floor, linear 2026 trend | 2.99 to 3.53 | yes (Poisson 3.35, floor 3.53) | no |
| 18 | ND tail held at its 2026, last-six-month or last-three-month level | 3.90/3.71/3.75 | yes | yes (refuted by the record's trend) |
| 19 | ED profile smoothed over 1, 3 or 5 months, ratio or least-squares scaling, from month 0 or 3 | 5.05 to 5.54 | yes (below 5.19) | no |
| 20 | ED from its own months (decay, last three, level) | 2.55/3.06/3.90 | yes | yes (refuted by the analogue, finding 5) |
| 21 | Base hazard fitted from 2019 or 2020 | ED 5.13/5.16, ND 3.17/3.13, OP 3.79/3.78 | ED below band | no |

**Strongest rival:** fork 12/13. The same borrower-level hazard on the whole record is the standard design, and the
prompt's literal reading. Nothing in the files refutes it. It moves AS across its line.

**Population as named:** the six CRP-07 books priced on the performing population at 31 December 2026. This is the
golden's population, so the call is the same there.

## Fix

- **Where:** input_files (generator) for finding 1. Solution (blocks) for findings 2 and 3.
- **Exact change:**
  - Make the business default channel respond to the shipped index over the whole record, the 2018 move included.
    Alternatively, ship an index history before 2019 that matches what the generator applied. Rebuild, then
    re-derive Step 2 (the sensitivity, AS and TB, the window test, the 2022 check) and the ND/ED profile figures.
  - Do not close this with a prompt sentence naming the fit window: that names the step's work.
  - Then set the bands per finding 3, and restate the Step 1 profile figures as the files give them.
