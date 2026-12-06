# task32 determinism check (determinism mode, pass 1)

In-house replay of the Holistic Audit v4, Step 0, Part A and Part B, with Gates A to E of the house supplement, 2026-12-06.
Cut seen: prompt.txt 51da1294241355ff22ccf4eb411af227, target.zip c21e3333fa4822c0e61e2077ef9a8cbd, submission.md
707425e7602225253021089642b79021 (12 input files; prompt not yet rewritten). No runs exist yet, so Part B step 3's reading
of the runs and step 5's convention check are not run.

**Verdict: DETERMINISTIC.** **Disposition: FIX_NOW** (band widenings and two wording lines in the blocks; nothing solvers see).

## Step 0

The golden is present: the recommendation, both critical components, 21 graded figures and an 8-step path all carry values.
The inputs belong to the task: Tullyvane South hub, its six desks, QS-4, the 2027 roster and bench plans, and every file the
blocks name. No NO GOLDEN finding and no INPUT MISMATCH.

## The audit's own lines

- **correctness:** correct. I derived every graded figure from the shipped files and every one reproduces to the reported
  precision. Every claim the blocks make about a shortcut or an alternative also reproduces.
- **figures_checked** (mine / the author's):
  - Call, the pair with the most 2027 leaving: Tax and statutory with Cross-border / same. Agree.
  - CC1, wrong payments that left South per 1,000 keyed, 2024 to 2026: 7.032 / 7.03. Agree.
  - CC2, Tax and statutory's keying slips, 2027 against the rate to date: 1.298 / 1.30. Agree.
  - 2027 made and leaving per 1,000 keyed, by desk. All 12 agree:

    | Desk | Made (mine / author) | Leaving (mine / author) |
    |---|---|---|
    | Suppliers | 9.23 / 9.23 | 5.93 / 5.93 |
    | Payroll | 8.39 / 8.39 | 5.50 / 5.50 |
    | Cross-border | 9.21 / 9.21 | 7.13 / 7.13 |
    | Tax and statutory | 11.29 / 11.29 | 7.38 / 7.38 |
    | Same-day | 7.67 / 7.67 | 5.79 / 5.79 |
    | Treasury | 5.61 / 5.61 | 4.26 / 4.26 |

  - 2027 leaving by kind at the four desks. All agree: Cross-border S 2.14, W 0.84, J 4.15; Tax S 5.90, W 1.01;
    Suppliers S 5.25, W 0.53; Payroll S 4.28, W 0.84. The withheld judgement-error cells also agree: Suppliers 0.15,
    Payroll 0.38, Tax 0.47.
  - Pair with the most reversals per 1,000 today: Suppliers 5.54 and Payroll 4.91. South 3.91. Agree.
  - Counts in the path. All agree:
    - 226,699 batches and 52,875,964 payments, with 50.009% sent to the second check.
    - 207,987 reversal rows, of which 1,230 repeat a payment reference (all exact repeats: same kind, flag and batch),
      leaving 206,757.
    - 138,956 rejections.
    - The catch levels: about 0.75 for slips, 0.54 for missed warnings and 0.27 for judgement errors in stints 1 and 2,
      falling to about 0.69 of that in stint 5.
    - Rejections over the fall in reversals: 1.422, 2.170 and 4.595, so q = 0.703, 0.461 and 0.218.
    - One share for every kind: 0.634, which gives 6.17.
    - The fitted shape [0.18, 0, 0.45, 0.05, 1]. Treasury's strength over its level is the largest, Same-day's the smallest.
    - Unchecked judgement-error reversals: Suppliers 238, Payroll 510, Tax 443.
- **mismatches:** none on a graded figure.
- **decision_reproduces:** yes. The ranking on 2027 leaving is Tax 7.38, Cross-border 7.13, Suppliers 5.93. The margin
  between the second and third desks is 1.20.
- **Shortcut claims, all true when computed:**
  - Step 2 and the recommendation, reversals as leaving: Suppliers and Payroll.
  - Step 6, Tax slips by the stint of the submit stamp: 0.899. This needs stint 1, which holds no stamps, filled at
    stint 2's rate.
  - Step 6, Tax slips with each batch keyed at the middle of its window: 1.017. This needs the empty stint 5 filled at
    stint 4's rate.
  - Step 7 referee:
    - observed 6.88 (3,564 slips on 518,369 checked payments, Poisson SE 0.12)
    - golden 6.77
    - q by desk over all kinds 7.26
    - one share 7.51 (7.50 with the catch read cell by cell)
    - submit stamp 5.93 to 5.97
    - reversals as leaving 4.75
- **determinism:** pinned.
- **unpinned_forks:** none that moves the call. Every rival that moves the call is refuted by a figure computed from the
  shipped files (table below).
- **giveaway file:** none. No file states the pair, a desk's 2027 rate, the share ever reversed or the bench's catch.
  The client service report, headcount and leave workbook, training register and outage log rank nothing on the question.

## Pins for the rivals that move the call

Each rival that files a different pair, and what rules it out:

1. **Reversals read as what leaves** files Payroll and Suppliers.
   - QS-4 section 2.1: a wrong payment counts "whether or not it is later reversed or recovered".
   - The checked half's fall in reversals runs at 0.70, 0.46 and 0.22 of the bench's rejections by kind, so reversals
     miss part of what leaves.
   - Referee: 4.75 against an observed 6.88 ± 0.12.
2. **One share reversed for every kind (0.634)** gives CC1 6.17 and files Suppliers and Tax. Within every desk the share
   splits by kind, 0.68 to 0.74 for slips, 0.43 to 0.52 for missed warnings and 0.16 to 0.25 for judgement errors:

   | Desk | S | W | J |
   |---|---|---|---|
   | Suppliers | 0.681 | 0.437 | 0.197 |
   | Payroll | 0.724 | 0.433 | 0.161 |
   | Cross-border | 0.697 | 0.452 | 0.219 |
   | Tax | 0.717 | 0.461 | 0.247 |
   | Same-day | 0.735 | 0.521 | 0.226 |
   | Treasury | 0.733 | 0.495 | 0.209 |

   Referee: 7.51 against 6.88 ± 0.12.
3. **Share reversed by desk over all kinds** gives CC1 6.22 and files Suppliers and Tax (margin 0.73). It is refuted by the
   same desk-by-kind table and by the referee, 7.26 against 6.88.
4. **Each batch keyed at the middle of its window** files Cross-border and Suppliers (margin 0.57; CC2 1.18 in the shape
   model, 1.02 in raw cells).
   - The reversals' own Poisson log-likelihood is 604 lower than under the even spread.
   - Referee: 6.32 against 6.88 ± 0.12.
   - Late afternoon batches (submitted after hour 8): 4.63 against 4.82 ± 0.03, where the even spread gives 4.89.
5. **Keying read in the stint of the submit stamp** files Cross-border and Suppliers (shape model) or Payroll and Suppliers
   (free per desk). The log-likelihood is 369 lower, and the referee gives 5.93 against 6.88.
6. **Keying read in the stint of the open stamp** is absurd: Tax made 276 per 1,000.

The even spread inside a batch's window is a constant no file states (house rule 3), so I fitted it. The Poisson
likelihood is the lead pin here, and the referee supports it. The golden fit shows no overdispersion: Pearson chi-square
over degrees of freedom is 0.96 to 1.08 per desk and group at batch level, 0.93 to 1.05 by maker and month, and 0.94 to
1.04 by day. So the intervals below need no rescaling. A lean of keying toward
either end of the window, profiled on the reversals, is best at about zero. Its 95% interval is roughly -0.12 to +0.15:

| Lean | Change in log-likelihood |
|---|---|
| -0.15 | -2.75 |
| -0.10 | -1.32 |
| +0.10 | -0.74 |
| +0.15 | -1.86 |

Every lean from -1.0 to +1.0 files the same pair (lowest margin 0.27 at +1.0). Inside the interval every graded figure
stays in its band. The data pin the spread. No file has to.

Strongest rival (house rule 2): a joint fit of all three streams, the unchecked reversals, the checked reversals and the
rejections, through one keying rate by stint. It files Tax and Cross-border, with margins of 1.11 to 1.16 and CC2 of 1.29
to 1.32. It moves graded figures a little outside their bands (see Fix). In this fit q and the catch are held at the
golden's estimates, and the keying rates are fitted jointly on the three streams. It is not a full joint estimation.

## Evidence: fork list run (32 rows, all run in code; the golden in all but the rows marked)

Each row gives the pair, the margin between the second and third desks, CC1, CC2, and any graded figure that leaves its band.

| # | Fork | Variant | Pair | Margin | CC1 | CC2 | Leaves its band |
|---|---|---|---|---|---|---|---|
| 1 | Share reversed | by kind (golden) | Tax+XBR | 1.20 | 7.03 | 1.30 | none |
| 2 | | by desk and kind | Tax+XBR | 1.00 | 7.05 | 1.30 | none |
| 3 | | with the referee batches left out | Tax+XBR | 1.17 | 7.01 | 1.30 | none |
| 4 | | one share | **SUP+Tax** | 0.77 | **6.17** | 1.30 | refuted, pin 2 |
| 5 | | by desk over all kinds | **SUP+Tax** | 0.73 | **6.22** | | refuted, pin 3 |
| 6 | | reversals as leaving | **PAY+SUP** | | **3.91** | | refuted, pin 1 |
| 7 | Keying spread | even (golden) | | | | | |
| 8 | | leans of ±0.1 and ±0.15 | Tax+XBR | 1.13 to 1.28 | | 1.29 to 1.31 | none, except Suppliers made 9.09 at -0.15 |
| 9 | | leans of ±0.3, ±0.5 and ±1.0 | Tax+XBR | 0.27 to 1.50 | | 1.24 to 1.55 | several; refuted by the likelihood |
| 10 | | middle of the window | **SUP+XBR** | 0.57 | | 1.18 | refuted, pin 4 |
| 11 | | submit stamp | **SUP+XBR** | | | 0.96 | refuted, pin 5 |
| 12 | | open stamp | absurd | | | | |
| 13 | Keying model | one hub shape, SW and J groups (golden) | | | | | |
| 14 | | free rates by stint per desk | Tax+XBR | 1.36 | | 1.32 | none |
| 15 | | one shape, kinds apart | Tax+XBR | 1.18 | | 1.30 | none |
| 16 | | free per desk, kinds apart | Tax+XBR | 1.36 | | 1.32 | Payroll W 0.74 (band 0.80 to 0.94) |
| 17 | | kinds together | Tax+XBR | 0.93 | | 1.29 | Cross-border and Treasury figures; refuted, 26 lower log-likelihood with 6 fewer parameters |
| 18 | | joint three-stream fit, SW and J each with its own shape (not the blocks' one shared shape) | Tax+XBR | 1.16 | | 1.29 | none |
| 19 | | joint three-stream fit, kinds apart | Tax+XBR | 1.11 | | 1.29 | see Fix |
| 20 | | joint three-stream fit, free | Tax+XBR | 1.13 | | 1.32 | see Fix |
| 21 | Bench's catch | level by kind times factor by stint (golden) | | | | | |
| 22 | | raw cells | Tax+XBR | 1.19 | | | none |
| 23 | | level by desk and kind times factor by stint | Tax+XBR | 1.14 | | | none |
| 24 | Release stint clock | approver at release (golden) | | | | | |
| 25 | | approver at submit | Tax+XBR | 1.19 | | | none |
| 26 | | maker at release | Tax+XBR | 1.20 | | | none |
| 27 | | maker at submit | Tax+XBR | 1.19 | | | none |
| 28 | Span | 2026 only | Tax+XBR | 1.14 | 6.97 | 1.27 | none; pinned by QS-4 3.2 |
| 29 | | 2025 to 2026 | Tax+XBR | 1.34 | 7.10 | 1.30 | Treasury 5.86 and 4.48; pinned by QS-4 3.2 |
| 30 | Rate to date | against the 2026 rate | | | | 1.28 | none |
| 31 | CC2 basis | leaving rather than made | | | | 1.20 | pinned by QS-4 2.2 |
| 32 | Hygiene | repeated reversal references kept | | | 7.04 | 1.30 | none |

Rows 28 and 29 are pinned by QS-4 3.2: a coming-year figure is stated "on the desk's record over the three calendar years
before it". A blank cell under the call means the row moves a figure, not the pair. Every variant that
is not refuted files Tax and Cross-border, with a lowest margin of 0.84 at a lean of +0.5.

Other pins:

- **Per 1,000:**
  - Denominator: payments keyed at the desk (QS-4 3.1). The ledger's payments include the payments the bench stopped:
    `sent_to_second_check` is 50.009% of `payments`, and the repaired payments are kept out (QS-4 5.2).
  - With the released payments as the denominator, CC1 is 7.05.
- **The pair with the most reversals today:** Suppliers and Payroll under every reading (all years or 2026; per payment
  keyed or released; on the unchecked half alone).
- **Censoring:** reversals run to 2027-02-26. December 2026 releases reverse at 3.98 per 1,000 against a mean of 3.85, so
  there is no censoring.
- **The bench's catch in stint 1:** at the long-window desks, stint 1's catch is borrowed from Same-day, the only desk that
  releases in stint 1. Setting it equal to stint 2 at those desks leaves the pair, with a margin of 1.18 (Tax 7.42,
  Cross-border 7.15, Suppliers 5.97).
- **The referee is not perfect for the golden either.** Rejected slips per 1,000 checked payments:

  | Slice | Golden | Observed |
  |---|---|---|
  | morning batches at the long-window desks | 4.25 | 4.31 ± 0.02 |
  | Tax afternoon batches | 4.70 | 4.55 ± 0.05 |
  | all afternoon batches | 4.96 | 4.91 ± 0.02 |

  These misses are about 3 SE, so the referee supports the pins and does not lead them. The midpoint and submit-stamp
  readings miss the blocks' slice and the late-afternoon slice by 5 to 8 SE.
- **Clock and boundary hygiene:**
  - 4,917 releases past hour 10 fall in stint 5 (QS-4 4.1).
  - 26 stamps on a stint's edge and 22 submits before the approver clocks on move nothing.
  - TAX and TXS map to Tax and statutory (`desk_codes.csv`).
  - Kind codes in lower case are the same list (QS-4 2.3).
  - The 2027 plans apply from 1 January 2027, desk by desk.
- **Gate B:** every term of the recommendation is in the files: the release bench (bench plan), keying slip and judgement
  error (QS-4 2.3), the roster (roster plan), and spare cover (the prompt).
- **Gate E:**
  - CC2's "keying slips will run" is the made rate by QS-4 2.2: "A count or rate of a desk's errors is of all of them, the
    desk's wrong payments made, unless it is stated as leaving". The leaving reading, 1.20, would fall outside the band,
    but it is pinned.

## Fix (where: solution; answer-block edits only)

1. **Widen the bands that well-supported rivals leave by a hair:**

   | Figure | Current band | New band | The rival it takes |
   |---|---|---|---|
   | 1e, Cross-border made | 9.10 to 9.75 | 9.03 to 9.75 | joint fit, kinds apart: 9.05 |
   | 1f, Cross-border leaving | 7.03 to 7.58 | 6.98 to 7.58 | joint fit, kinds apart: 7.00 |
   | 2c, Cross-border judgement errors | 4.04 to 4.50 | 4.00 to 4.50 | joint fits: 4.02 and 4.03 |
   | 1g, Tax made | 10.90 to 11.41 | 10.90 to 11.47 | joint fit, free: 11.45 |
   | 1k, Treasury made | 5.09 to 5.72 | 5.09 to 5.81 | joint fits: 5.76 and 5.79 |
   | 1l, Treasury leaving | 3.79 to 4.35 | 3.79 to 4.40 | joint fits: 4.36 and 4.38 |
   | 2i, Payroll missed warnings | 0.80 to 0.94 | 0.73 to 0.94 | free per desk with kinds apart: 0.74 |
   | 1a, Suppliers made (optional) | 9.10 to 9.81 | 9.05 to 9.81 | a lean of -0.15: 9.09 |

   With these, Cross-border's leaving band still sits 0.66 above Suppliers' top, so the call is not touched.
2. **Write down the fill rule behind the two shortcut figures in step 6 and the closing paragraph:**
   - 0.90 needs "stint 1, which no submit stamp falls in, taken at stint 2's rate".
   - 1.02 needs "rates by the stint of the window's midpoint cell by cell, the empty fifth stint taken at the fourth's".
   - Without them, a mid-window rebuild reads two ways: 1.18 with the hub shape, 0.86 free per desk. Both are below the
     band, so the claim's substance stands.
3. **Optional, prompt untouched:** state the judgement-error leaving at Suppliers, Payroll and Tax in Supplementary 2 with
   wide bands. The prompt asks for leaving by kind at all four desks, so the audit will list these cells. My rebuilds run:

   | Desk | My rebuilds | Golden | Band |
   |---|---|---|---|
   | Suppliers | 0.12 to 0.16 | 0.15 | 0.12 to 0.18 |
   | Payroll | 0.33 to 0.51 | 0.38 | 0.32 to 0.54 |
   | Tax | 0.29 to 0.51 | 0.47 | 0.26 to 0.51 |

   One band holds every rebuild of each cell, so stating them is safe. Leaving them in step 6 only is also defensible,
   since the values are in the blocks and agree.

No prompt or pack change is needed.
