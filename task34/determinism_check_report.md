# task34 determinism check (determinism mode, pass 1, architecture 3)

This is an in-house replay of the platform's Holistic Audit v6 (Step 0, Part A and Part B) plus the house rules, run on 2026-12-11.
- Workspace: `/tmp/holistic-task34-determinism-wetgktmx`.
- md5: prompt.txt c1b6583cb972f5bf2969f0f6b1d47dc4, target.zip 709a562aa4bfd0cef35de18a6f54f463, submission.md b7c13a754fad23b6712972bf3f8aa03f.
- Every figure below was computed by scripts in `work/` with `python3 -I`, from `inputs/` only.

**Verdict: DETERMINISTIC.** The call (Agriculture) is forced. Every rival that would change the call is closed by a quoted line or by a figure computed from the shipped files. Nothing changes across seeds, because no step is random. There is no giveaway. Two rivals that keep the call fall outside the graded bands, and the blocks need a few repairs.

**Disposition: FIX_NOW.** Every fix is an edit to the answer blocks (bands and wording). The prompt and the pack do not change.

## The audit's lines

- **Step 0:** the answer is present. The inputs belong to this task: Larkspur Prairie Credit Union, BP-14 and every file name check out.
- **correctness:** correct. Every figure the blocks claim reproduces, apart from three wording points listed under the must-fix items.
- **figures_checked (mine against the blocks):**
  - Step 1 (consumer 2027 default rates):
    - Personal 6.751 against 6.75; Vehicle and equipment 1.529 against 1.53.
    - Shortcuts: realized 2025 rate 0.50 / 2.39; logit 3.251 / 1.713; label shift 4.604 / 0.756.
    - Likelihood gains from freeing each trigger (twice the log-likelihood): Personal 263.5 / 8.16 / 35.52 / 20.49; Vehicle 45.47 / 9.15 / 10.0 / 0.7.
    - Criterion 2 ln N: 18.30 and 17.87. At 5.99 a trigger is freed in 5 of 10 null years for Personal and 2 of 10 for Vehicle; the largest null gain is 12.32.
    - Out-of-time check: the logit expects 148.8 Personal defaults in 2025 against 44 realized.
    - Freeing at 5.99 gives 6.878 / 2.220.
    - Row counts: 81,509 / 61,319 history rows, 9,412 / 7,583 in December 2026, 71 superseded rows.
  - Step 2 (commercial real estate at market value):
    - Smoothing share 0.1276; farmland 0.2154.
    - Loss on default 8.205 against 8.21; office move -32.75 against -32.8.
    - Shortcuts: booked index 6.081 / -22.25; national gap 6.778 / -27.57; reverse filter 12.99 / -41.88 at 0.068.
    - Tape: 1,490 loans, 210 day/month dates, 80 desk reviews, 1 revised period.
  - Step 3 (asset correlations):
    - Agriculture 2.577 against 2.58; Commercial real estate 4.060 against 4.06 (10, 20 and 40 adaptive nodes agree).
    - Long-run rates 1.304 / 1.545.
    - Fit to the annual rates: 5.58 / 7.30.
    - Spread of the annual rates 0.78 / 1.41 against binomial noise of 0.80 / 1.30.
    - Zero-default years 1 / 8, against 2.65 / 6.98 expected by the fit.
  - Combine:
    - Returns: Agriculture 0.602, Vehicle and equipment 0.515, Commercial real estate 0.511, Personal loans 0.360, Residential mortgages 0.339.
    - Net margin, expected loss and credit capital agree for every book. The correlations behind the other books' capital are Personal 3.912, Residential 9.363 and Vehicle 2.942 per cent.
    - Each step left out: Personal 0.738, Commercial real estate 0.693, Vehicle 0.478.
    - The pairs left out: label shift with national gap gives Personal 0.738; label shift with the rates fit gives Personal 0.698; national gap with the rates fit gives Vehicle 0.469; all three give Personal 0.698.
- **mismatches:** none on the call or on any graded figure.
- **decision_reproduces:** yes.
- **determinism:** pinned on the call. Two graded figures have defensible rivals outside their bands: must-fix items 1 and 2.
- **unpinned_forks:** none that move the call. Rivals that move only a graded figure:
  - (a) Step 1, freeing the deferral trigger after the dishonoured one: Vehicle 2.16 to 2.31 per cent (2.22 on the golden window), against a band of 1.43 to 1.57. Personal goes to 6.88 to 7.46 per cent, against a band of 6.55 to 7.28. The call holds: Agriculture wins, Vehicle drops to 0.363.
  - (b) Step 2, each appraisal treated as sitting on the appraisal-based index at its date, so value times market level at 2026Q4 over appraisal level at the appraisal quarter: commercial loss 8.82 to 9.04 per cent (8.87 at the golden's share), against a band of 7.83 to 8.45. The call holds: Agriculture 0.612 over Vehicle 0.515.
- **giveaways:** none. No file names the pick or a deciding figure. The register's loss-given-default rows for Commercial real estate and Agriculture are blank, with "from the collateral tape".
- **margin:** Agriculture leads the runner-up by 0.087 (Agriculture 0.602, Vehicle 0.515).
  - I ran a grid of 336 variants, each consistent within itself: 6 correlation estimators applied to every book × 8 consumer history and model variants × 7 smoothing specifications applied to both collateral books. Agriculture wins every one.
  - The nearest approach is 0.035: moment correlations, the 2021 to 2025 history, and the smoothing share fitted with an intercept for both the commercial and the farmland pairs. Restricted to the box's own variants, the nearest approach is 0.045.
  - The gap of 0.087 is less than twice the spread of the variants. That is thin, a note only.
  - Mixing estimators across books (for example moments for Vehicle with a logit link for Agriculture) can reverse the order. I do not count that as defensible, because section 4.10 applies one convention to every book.
- **seeds:** nothing in the golden is random. Quadrature, EM and the likelihood fits are deterministic. The box's importance-sampling route was not run; it sits inside the correlation bands by the author's own claim, and it is not the golden's method.

## Fork list (each run in code)

| # | Fork | Reading tried | Figure | Call | Pin / class |
|---|---|---|---|---|---|
| 1 | Consumer rate: field's default | logit on the four triggers fitted 2016 to 2025, applied to the 2026 patterns | Personal 3.25, Vehicle 1.71 | Personal 0.976, **flips** | Refuting figure: out of time the logit expects 148.8 Personal defaults in 2025 against 44, and misses every held-out year (2021: 1.72 against 0.87). The label-shift family tracks them (0.33 against 0.50). Prompt and §6.1: "as tight as the records can honestly support". Pinned |
| 2 | Consumer rate: label shift, every trigger held (also logit posteriors recalibrated by EM) | EM on the 2026 patterns | 4.60 / 0.76 (recalibrated: 4.59 / 0.75) | Personal 0.738, **flips** | Refuting figure: freeing the dishonoured trigger gains 263.5 against 18.30, and the largest gain in any history year is 12.3. Pinned |
| 3 | Consumer rate: realized 2025, or the panel's long-run average | carried forward | 0.50 / 2.39; about 2.4 / 2.3 | Personal 1.46 / 1.12, **flips** | §4.3 defines the 2027 share of the December 2026 performing loans. The annual realized rate swings from 0.50 to 4.38 while the 2026 triggers carry the year's information. Field practice is a forward, point-in-time rate. Pinned |
| 4 | Consumer rate: how far to free the triggers | 5.99 chi-square; per-book empirical null (Vehicle second-stage gain 11.05 against null maxima of 8.1 at the first stage and 4.98 at the second); every class rate free | 6.88 / 2.22 (short windows 7.32 to 7.46 / 2.16 to 2.31); every rate free: 9.61 / 1.98 | Agriculture holds | The 5.99 rule is refuted for Personal (it frees a trigger in 5 of 10 null years). The per-book empirical null for Vehicle has **NO PIN FOUND**: a graded figure leaves its band (must-fix 1). Every rate free discards the labelled history; after freeing the dishonoured trigger the other gains (0.01 / 3.98 / 8.8 for Personal) fall below any criterion. Note only |
| 5 | Consumer rate: population and window | December 2026 snapshot (9,412 / 7,583, equal to the register); 2016-2024, 2018-2025, 2019-2025, 2020-2025 or 2021-2025 history; the 4 January 2021 snapshot dropped; pattern cells; moved trigger left out | Personal 6.64 to 7.29, Vehicle 1.43 to 1.56; the 2020 snapshot dropped gives 6.81 / 1.50 | Agriculture holds | In band. Count-based, not balance-weighted: §4.3 "each loan counted once" |
| 6 | Commercial real estate: market value from the last appraisal | booked index; national gap carried onto the local index; textbook reverse filter (0.068) | 6.08 / -22.2; 6.78 / -27.6; 13.00 / -41.9 | Commercial real estate 0.812 and 0.693, **flips**; reverse filter holds | §4.6 says market value is an arm's-length sale. The national pair identifies the smoothing: the fitted share is 0.128 in every sector (0.127 to 0.129), while one less the autocorrelation on the national appraisal series gives 0.050. Pinned |
| 7 | Commercial real estate: each appraisal on the appraisal basis (value × M(2026Q4) / A(q)) against the golden's market basis (M(2026Q4) / M(q)) | per-loan basis | 8.87 (8.82 to 9.04 across the shares); Agriculture loss 6.01 | Agriculture 0.612, holds | **NO PIN FOUND.** The glossary's "Appraisal" does not say whether a full appraisal is the market value at its date or carries the index's lag. A graded figure leaves its band (must-fix 2) |
| 8 | Smoothing share: years and sectors | 2006, 2010, 2014 or 2018 start; one, two or three sectors; each sector's own share; averaged transaction index; intercept; level gap | commercial loss 7.83 to 8.34; office -31.77 to -33.08 | holds | In band |
| 9 | Farmland share | 2012 / all years / semiannual-adjusted / 2014 / 2018 / intercept / averaged; pooled with the commercial pairs; the commercial share applied | Agriculture loss 6.03 to 6.12; pooled 6.46 (with the commercial loss falling to 7.46); commercial share 7.26 | pooled: Commercial real estate 0.598, **flips**; commercial share: Vehicle 0.515, **flips** | Refuting figure: from 2012 the farmland pair's share is 0.215 against 0.129 for the commercial pairs (F 476, p about 1e-58). Pinned, but missing from the blocks (must-fix 4) |
| 10 | Sale and workout costs | workout only on loans with a shortfall; no sale cost; no floor on the shortfall | 3.82; 6.98; -18.5 | 1.50 and 0.662, **flips**; no floor: holds | §4.5 "6 per cent of value for commercial property"; "6 per cent of the balance on every defaulted loan"; §4.4 "the amount by which ... exceeds". Pinned |
| 11 | Tape oddities | desk-review date taken as the value date; ambiguous day/month dates (84 of 210) read month-first; first release of the revised office quarter | 8.16; 8.21; 8.20 | holds | Glossary: a desk review "records no new value". No month field is above 12, while 126 day fields are, so the format is forced. In band |
| 12 | Correlation estimator | the field's fit to the annual rates (half a default in zero years, population variance) | Agriculture 5.58, Commercial real estate 7.30, Vehicle 3.26 | Vehicle 0.478, **flips** | Refuting figure: 8 zero-default years for Commercial real estate, which that model cannot produce, against 6.98 expected under the binomial fit; Agriculture's spread of 0.78 against 0.80 counting noise. Pinned |
| 13 | Correlation, neighbours of the golden | 10 / 20 / 40 nodes; mean held; logit and cloglog links; beta-binomial; moments net of binomial variance | Agriculture 2.39 to 2.65; Commercial real estate 3.70 to 4.18 | holds (grid above) | In band (the moments figure for Commercial real estate, 3.699, sits on the floor of 3.70) |
| 14 | Capital constants | 0.999 against 0.995 / 0.9995 / 0.99; long-run window 1990-2026; Auto merged into Vehicle; transfer rows | at 0.9995 Agriculture 0.543 against Vehicle 0.466 | holds at 0.9995 | §4.9 / §4.11 give N^-1(0.999) and no maturity adjustment; §4.8 sets 1990 to 2026; §2.1 "named Auto until 2022"; the transfer notes say "included in the annual row". Pinned |
| 15 | Net margin and balance basis (the coordinator's added convention) | tape interest rate (balance-weighted: Commercial real estate 5.75, Agriculture 5.23) put in place of the budget's gross yield (5.34 / 5.04) | margins: Commercial real estate 0.716, Agriculture 0.359 | both books rebuilt: Agriculture 1.743 against Commercial real estate 1.679, holds, but with in-band step-2 and step-3 variants Commercial real estate wins 1.908. Commercial real estate alone rebuilt: 1.679, **flips**. Risk charge added back: Agriculture holds | §4.12: "Net margin is Finance's budgeted 2027 net margin per dollar of balance ... as filed in the 2027 budget". Prompt: "Each term is as the growth framework defines it". §6.2 ("interest rates and margins are taken as they stood at 31 December 2026") fixes the date, not the source, and the budget was approved on 16 December 2026. Stated, pinned. The balance basis (register against Finance's forecast) cannot move a per-dollar figure. Must-fix 4 asks for the box to carry this reading |
| 16 | How the returns combine | highest return | | | §3.3 "The book with the highest return receives the whole allowance". Pinned |

**Strongest rivals, run (house rule 2):**
- Step 1: the logit, and the logit recalibrated to the 2026 share. Both are refuted by figures (rows 1 and 2).
- Step 2: the textbook reverse filter (row 6). It keeps the call and is refuted on the national pair.
- Step 3: the fit to the annual rates (row 12). It is refuted by the zero-default years.

**Population as named (house rule 4):**
- The 2027 rates are priced on the 9,412 Personal and 7,583 Vehicle loans in the December 2026 snapshot, which equals the register's performing count.
- The commercial loss is priced on the 637 commercial real estate loans on the tape, which equals the register.
- The golden prices the population the prompt names.

**Prompt-instruction replay:**
- "Each term is as the growth framework defines it": followed (§3.2, §4.3 to §4.12).
- "as tight as the records can honestly support": followed, through checks on the shipped data.
- "loans performing at 31 December 2026": followed.
- "at today's market value": followed (§4.4 to §4.6).
- "since the end of 2022": read as 2022Q4 to 2026Q4. That is the only quarterly reading.
- No departure was found.

## Must-fix (FIX_NOW, answer blocks only)

1. **`submission.md`, supplementary answer 1 and Alternative Answers valid route 1: the consumer 2027 rates.** Freeing the deferral trigger after the dishonoured one is defensible and I found no figure that refutes it. It follows the blocks' own null-year argument applied per book: Vehicle's second-stage gain is 11.05, above every Vehicle null gain (8.1 at the first stage, 4.98 at the second). It gives:
   - Vehicle 2.16 to 2.31 per cent across the history windows (2.22 on the golden window);
   - Personal 6.88 to 7.46 per cent.

   The smallest fix:
   - Widen the Personal band to 6.55 to 7.68.
   - Grade Vehicle as an accepted set, "1.43 to 1.57, or 2.10 to 2.36". That set still excludes the logit (1.71), label shift (0.76) and the realized 2025 rate (2.39).
   - List the route in valid route 1 with these figures.
   - Rewrite sub-step 4, which now presents 6.88 / 2.22 as rejected. The 5.99 false-positive argument refutes only the 5.99 rule, and only for Personal.
2. **`submission.md`, supplementary answer 2a and valid route 2: the commercial loss on default.** Reading each appraisal as sitting on the appraisal-based index at its date (value × M(2026Q4) / A(q)) gives 8.87 per cent (8.82 to 9.04 across the shares) and keeps the call. The fix: widen the band to 7.83 to 9.10, which still excludes 6.08, 6.78 and 13.00, and list the route in valid route 2. The office move is unaffected.
3. **`submission.md`, wording of three hurried figures** (each reproduces only under a rule the blocks leave out):
   - The rates fit (Agriculture 5.58, Commercial real estate 7.30, Vehicle 0.478) needs half a default in zero-default years and the population variance. Add that sentence to step 3, sub-step 2.
   - The reverse filter's 0.068 is one less the mean of the three sectors' own first-order autocorrelations. Pooled, it is 0.063, which gives 13.87 and -43.4. Say so in step 2, sub-step 2.
   - Combine sub-step 3, "the nearest any variant comes is 0.046": the box's variants give 0.045, and a share fitted with an intercept (in band at 8.34) brings it to 0.035. Restate it as 0.035, or name the variant set.
4. **`submission.md`, notes or Alternative Answers: call-changing readings the blocks do not mention.** Both are pinned, but the audit asks that the box or the notes carry them:
   - Farmland smoothing pooled with the commercial pairs (share 0.158): Commercial real estate 0.598 takes the allowance. Refuted by the farmland pair's 0.215 against 0.129 for the commercial pairs (F 476).
   - The tape's interest rates put in place of the budget's gross yield: Commercial real estate 1.679 when only that book is rebuilt. Closed by §4.12, "as filed in the 2027 budget".

   One sentence each in step 2, sub-step 3, and in Combine is enough.

## Fix

- **Where:** solution (`submission.md`) only. The prompt and `input_files` need no change.
- **What:** the two band repairs (Personal 6.55 to 7.68; Vehicle as an accepted set, "1.43 to 1.57, or 2.10 to 2.36"; commercial loss 7.83 to 9.10), the two valid routes added to the box with their figures, and the four wording sentences above.
- **Effect:** no graded figure of the golden moves and the call does not move. A re-judge is needed only if a fix touches a graded figure, the prompt or the pack.
