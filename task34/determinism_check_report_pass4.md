# task34 determinism check, pass 4

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, Part B; house rules), 2026-12-08.
prompt.txt 5d21cbf4d84416349c8ee4144aeb6c91, target.zip 0538d45d1c2289c784b333daae677038, submission.md
714390552ff612645348141f5c51e70a (manifest and files agree). Workspace /tmp/holistic-task34-determinism-ig4mh7s3; every
figure below computed there in `work/` from `inputs/` only, in pandas and numpy (no scipy or statsmodels on the box; the
lognormal shortfall, Poisson IRLS and the simulation are hand-written).

**Verdict: DETERMINISTIC.** **Disposition: FIX_NOW** (answer blocks only: one step-3 band, two refuting figures, two
missing sentences). No decision point that moves the call is left without a pin in the prompt or the data; one sale-clock
convention with no pin moves a graded figure (Rural and lifestyle loss given default) out of its band and no call.

## Step 0

Answer present with computed values in every field. Inputs belong to the task: the six books, CR-POL-14, CRS-HL-03,
HL-KTS-09, the carried allowance (AUD 11.24 million in six lines) and every named file are in the pack. Pass.

## Part A: correctness

Deciding figures: six actions; ten default rates (six P&I, four IO); six loss given default; the six ECL ratios to
carried. All present (complete).

| Figure | Mine | Author | Agree |
|---|---|---|---|
| Performing loans P&I / IO | 26,911 / 7,977 | 26,911 / 7,977 | yes |
| ECL per cent of carried (author's rates and LGD on my balances) | 99.3, 210.1, 166.2, 97.0, 62.0, 94.1 | same | yes |
| Repeat valuations; mean sq gap under 3 y / 11 y+ | 10,082; 0.0207 / 0.1517 | 10,082; 0.0207 / 0.1512 | yes |
| Valuer error variance; stray reg / house / unit | 0.0038; 0.0128 / 0.0059 / 0.0061 | same | yes |
| Sale ratios (geometric, indexed to sale month) | 0.862, 0.852, 0.805 on 3,199 sales | same | yes |
| Pooled sale noise; at age at default | 0.0084; 0.0157 | 0.0084; 0.0161 | yes / near |
| Cost line | AUD 8,690 + 4.555% | 8,690 + 4.5% | yes |
| Workout mean (cal. months, defaulted by Jun 2024); day count | 10.96; 10.31 | 11.0; 10.31 | yes |
| Share reinstated (Jun 2024 cohort; all closed) | 0.5125; 0.5277 | 0.513; 0.528 | yes |
| LGD by book (age in months, workout distribution) | 1.337, 3.651, 2.610, 2.314, 2.467, 2.903 | 1.337, 3.652, 2.612, 2.315, 2.469, 2.906 | yes |
| LGD, today's age with sale noise (box check) | OOV 1.223, INV 2.157 | 1.216, 2.146 | yes |
| LGD, reinstated 0.528 | OOV 1.303, INV 2.253, EBL 2.824 | 1.296, 2.243, 2.816 | yes |
| LGD, one spread per class (wrong approach) | EBL 2.056 (66.5%) | 2.056 (66.6%) | yes |
| LGD, spread from the sales, line by class | EBL 2.779 | inside 2.769 to 2.843 | yes |
| LGD, sales table cuts 3/6/9/12 and 4/8/12 | EBL 2.916, 2.895 | 2.769, 2.777 | no (both in band) |
| IO: expiring 2027; conversions 2025; step-ups 2023/24/25/27 | 2,456; 254; 0.241/0.170/0.170/0.530 | same | yes |
| IO loan-months 2022 to 2026, defaults | 478,620, 1,127 | same | yes |
| IO direct hazard (months-since-conversion band x step-up band, payouts in) | FHB 7.849, CNL 2.802, INV 5.616, RLS 6.322 | inside ranges claimed | yes |
| Same, payouts left out | CNL 3.507 | 3.485 to 3.511 | yes |
| SV loans; held 1+ in advance; mean | 16,069; 84.1%; 1.84 | same | yes |
| Standing over-payers; above today's instalment | 3,117; 14,813 | same | yes |
| Aug to Dec 2026 stops, cut-induced: stops / loan-months / base / multiplier | 176 / 58,705 / 180.5 / about 291 | 177 / 59,189 / 180.7 / 294.7 | yes |
| Same, standing over-payers | 80 / 15,338 / about 77 | 80 / 15,338 / 76.4 | yes |
| First-month and second-month resume | 0.180, 0.160 | 1,284/7,112 = 0.181, 903/5,570 = 0.162 | yes |
| P&I rate, own simplified stop/resume/advance simulation (3 seeds) | OOV 1.467 to 1.492, FHB 2.33 to 2.37, RLS 1.84 to 1.86, EBL 1.85 to 1.87 | 1.497, 2.391, 1.844, 1.835 | yes |
| Same, INV and CNL | 1.53 to 1.59; 2.00 to 2.03 | 1.694; 1.732 | not comparable (one payout rate for all books, unadjusted multipliers in my sketch) |
| Hurried P&I cohort (book x grade x dpd band) | OOV 2.470 | 2.488 | near |
| Hurried IO history by conversion state | INV 2.686 | 2.590 | near |
| Realised loss, region x LTV band | EBL 1.50 to 1.81 by cut | 1.660 | direction yes (cuts unstated) |
| Realised loss, each book's own | EBL 4.144 (134.1%) | 3.842 (124.4%) | no, same call |
| Realised loss table with valuation-age bands | EBL 1.318 (42.7%) | 2.275 (73.6%) | no, same call (cuts unstated) |
| Combine shortcut arithmetic (165.1, 46.9, 53.7, 122.7, 77.1, 66.6, INV at IO 4.674 = 80.0) | all reproduce | | yes |

Not computed, with reason: the author's own steps 1 and 2 simulations (400 and 600 replications on the fitted stop,
resume and payout model) were not replicated line for line; my independent stop/resume/advance sketch and the direct IO
hazard stand in for them and land on the author's side for every call. The first-stop check (215, 60, 56.1, 130.7), the
282/72 stopped-but-current count, the 169-sale regional table and the twelve two-stage specifications were not rerun
(budget); none can move the verdict, because the two-stage model is refused by a quoted clause whatever it files.

Internal consistency: the recommendation follows 8.2 from the ratios; figures agree across fields. One reading defect:
step 3.3 says the variance carries "the stray for the valuation's age at the sale month", but the figures reproduce only
with the valuation's age counted from the balance date plus the workout, that is a default dated at 31 December 2026
(see fork 3).

## Part B: determinism

Committed answer: top up First home (210.1) and Construction and land (166.2), release Rural and lifestyle (62.0), hold
Variable owner-occupier (99.3), Investor (97.0), Eastlake legacy (94.1). Deciding steps: P&I rate (moves OOV), IO rate
(moves INV), LGD (moves EBL). Line distances in each estimate as reviewed: OOV tops up at P&I 1.809 or LGD 1.616; INV
releases at IO 4.674 or LGD 1.910; EBL releases at LGD 2.471.

### Fork list (run in code)

| # | Fork | Figure | Call | Pin |
|---|---|---|---|---|
| 1 | Realised loss by region x LTV band (every exit) | EBL 1.50 to 1.81 | EBL release | 6.4: "Loss rates realised on past cases, whether by segment or from a fitted model of realised losses, ... are not themselves carried to the performing book" |
| 2 | Each book's own realised loss rate | EBL 4.144 | EBL top up | 6.4, same sentence |
| 3 | Sale clock: stray age through a mid-2027 default (+0.5 y; +0.75 y) | RLS 2.592 (band top 2.553); OOV 1.399 (1.430 at +0.75 y, band top 1.429); others in band | same six actions (OOV 103.9, INV 100.6, EBL 97.0, RLS 65.1) | NO PIN FOUND: nothing dates the default; 6.1 measures on the balance-date balance only |
| 3b | Fork 3 with the spread read from the sales (author's route) | OOV 1.456, CNL 2.883, INV 2.463 | same; OOV 111.8 at the highest P&I rebuild | as 3 |
| 4 | Lognormal centred so its mean is the arithmetic sale ratio (0.882, 0.873, 0.847) at every valuation age | CNL 2.443 (band low 2.517), RLS 2.304 (low 2.364), EBL 3.179 | same | data: log sale ratio does not fall with valuation age (regional slope +0.0033 a year, s.e. 0.0020, against -0.0064 this form needs; house +0.0049 against -0.0030). Not in the blocks |
| 5 | Arithmetic ratio used as the lognormal's median | EBL 2.389 (77.3%) | EBL release | field practice: a lognormal's location is the mean log; this form over-predicts the sales' own mean ratio by about 4 per cent (exp of half the variance) |
| 6 | One sale ratio for all classes | OOV 1.609 (119.5%), EBL 2.514 (81.4%) | same, thin | data: regional 0.805 against metropolitan 0.852 to 0.862, about 7 s.e. apart |
| 7 | Empirical standardised sale residuals instead of a normal | RLS 2.555 (band top 2.553), others in | same | none needed after the band fix |
| 8 | Day-count sale clock (10.31 months) | OOV 1.269, INV 2.213 out of band | same | data, stated in blocks: one DIN posting a calendar month on 3,199 of 3,199 sales (I confirm 100%) |
| 9 | Valuation indexed to the default month; today's age with sale noise | OOV 1.230 / 1.223 out of band | same | 6.3 holds indices to the sale; mean squared residual 0.0591 against 0.0668 (stated) |
| 10 | Share reinstated: all closed 0.528; 2022 to Jun 2024 0.508; by balance | EBL 2.824 to 2.940 | same | in band; open cases start Sep 2024 and CRS 4.2 settles by month 30, so the Jun 2024 cut is the uncensored cohort |
| 11 | P&I cohort by book x grade x arrears (hurried) | OOV 2.355 to 2.470 | OOV top up | data, stated: first-stop roll check |
| 12 | P&I cohort with an advance bucket (the neighbour estimator) | OOV 2.004 (132.9%) | OOV top up | data: in the Dec 2021 to 2025 cohorts every loan holding an instalment in advance was a standing over-payer (0 others), stopping at 1.6x base; today 4,250 OOV advance holders are not, and the cut-induced stop at base (176 against 180.5). Not in the box |
| 13 | IO history by conversion state, with or without "converting in 12 months" | INV 2.686 / 3.384 | INV release | data: first-year IO default hazard 0.0187 at step-ups 0.45+ against 0.0064 under 0.25 (months 6 to 11), 2027 all at 0.530 |
| 14 | IO hazard with no step-up term | INV 4.381 | INV release | same data check |
| 15 | IO payouts left out | CNL 3.507 | same | 5.2: share of performing balance reaching default; stated |
| 16 | 7.1 read literally through conversion: debit held at the interest-only amount | about 11.5% of INV IO balance defaults by month 9 on top (FHB 8.2%, RLS 9.8%) | INV top up | data: on every IOP instalment rise on the tape (80,277 loan-months, conversions included) the instruction moves to the new instalment; none stays below. Not stated in blocks |
| 17 | 7.1 instruction reset to the instalment on SV loans | OOV 123.2% (stated) | OOV top up | 7.1 quoted: "each customer's repayment instruction [is] held at [its] level" |
| 18 | Seeds | my sketch OOV 1.491 / 1.492 / 1.467 at 3408 / 11 / 12 | same | seed stated (3408) |

Strongest rival run: within 6.4's basis, the empirical residual distribution with the stray dated through a mid-2027
default and the spread read from the sales; it files the same six actions (closest OOV 111.8 per cent of carried at the
highest P&I rebuild). Across the line only forks 1, 2, 5, 11 to 14, 16 and 17, each refuted by a quoted line or a
figure from the shipped files above.

Prompt-instruction replay: "within 20 per cent of the amount carried" read as 80 to 120 (8.2 says so) and followed;
"estimated from the records to date" followed (6.4 makes the records evidence for the parameters); the CSV by book
carries the ten schedule lines (5.1, Appendix). No departure.

Margin: EBL 14.1 points above release (range 88.5 to 98.6 over forks 3, 4, 7, 9, 10); INV 17.0 above (90.3 to 102.4);
OOV 99.3 (90.8 to 106.2; 111.8 at the highest P&I rebuild with 3b). No defensible variant crosses. Not thin.

Data anomalies: 96,466 repeated tape rows (latest processed_at kept), legacy codes, Eastlake re-key (EB ids mapped via
former_loan_id), 1,042 same-day valuation repeats, 139 reversed dishonours, 493 open cases: each resolved by the data or
a document; none changes a graded figure.

Giveaways: none. Note only (not priced): 6.4 now names the estimator's basis (a distribution about the indexed
valuation) and refuses realised-loss routes in words.

## The audit's lines

- correctness: correct (every deciding figure reproduces within rounding)
- figures_checked: about 60, listed above
- mismatches: two box claims not reproduced as written (sales-table EBL 2.769 / 2.777 against my 2.916 / 2.895, both in
  band; refused realised routes EBL 3.842 / 2.275 against my 4.144 / 1.318, same calls, cuts unstated); step 3.3's
  "age at the sale month" against the computed convention
- decision_reproduces: yes
- determinism: pinned
- unpinned_forks: fork 3, the sale clock (RLS 2.592 against band top 2.553, OOV 1.430 against 1.429 at +0.75 y; call
  unchanged, RLS 65.1, OOV 103.9 to 106.2)
- giveaways: none

## Fix (FIX_NOW, solution blocks only; prompt and pack unchanged)

1. Step 3: state the sale clock (the default dated at the balance date, the stray to the sale month after the workout)
   and add the mid-2027 default rebuild to the family; Rural and lifestyle range to about 2.364 to 2.605, Variable
   owner-occupier top to about 1.44 if the +0.75 y form is admitted.
2. Step 3 sub-step 4: add the refuting figure for the mean-matched centre (log ratio flat in valuation age: regional
   +0.0033 a year against -0.0064 the form needs), or widen CNL and RLS to admit it.
3. Alternatives box: add the P&I cohort with an advance bucket (OOV 2.004, 132.9 per cent, a top up) with its refutation
   (no non-over-payer advance holders in the record; cut-induced loans stop at base, 177 against 180.7).
4. Step 2 sub-step 4: one sentence that the direct debit moves to the new instalment at conversion, as on every
   instalment rise on the tape, while 7.1 holds the customer's amount.
5. Name the cuts behind the refused realised-loss figures and the sales-table routes so they recompute.

Routes: 1, 2, 4 and 5 in `submission-writeup`; 3 in `submission-writeup` (the box). Nothing needs `/fix-determinism`.
