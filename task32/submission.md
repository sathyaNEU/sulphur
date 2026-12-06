# task32: Tullyvane Payment Services, the South hub's desks in 2027

## Tags

**Domain:** Human Factors & Ergonomics, Workload, vigilance & fatigue modeling.
**Analytical objective:** Comparative Analysis & Explanation.

## Final Recommendation

Put the release bench's spare cover on Cross-border and Tax and statutory, which will let the most wrong payments leave in 2027 (7.34 and 7.45 per 1,000 payments keyed, with Same-day next at 6.10). This rejects Suppliers and Payroll, the pair with the most reversals per 1,000 today (5.65 and 4.86), because only some of the wrong payments that leave are ever reversed, about seven in ten keying slips against two in ten judgement errors, and because a payment's submit stamp is not the hour it was keyed, which is what the 2027 roster moves.

## Supplementary Questions

### south_desks_2027.xlsx

First sheet: the pair, the wrong payments that left South to date and Tax and statutory's slips in 2027, then the six desks ranked on 2027 leaving with bands; sheet Desks 2027 holds each desk's made and leaving, sheet By kind the four desks' leaving by kind, then the bridge, the working and each shortcut's result.

1. Each desk's 2027 wrong payments made and leaving, per 1,000 payments keyed at the desk:
   a. Suppliers, made: 9.20 (band 9.10 to 9.62).
   b. Suppliers, leaving: 5.91 (band 5.81 to 6.22).
   c. Payroll, made: 8.37 (band 8.25 to 8.95).
   d. Payroll, leaving: 5.51 (band 5.41 to 5.98).
   e. Cross-border, made: 9.39 (band 8.91 to 10.13).
   f. Cross-border, leaving: 7.34 (band 6.94 to 7.94).
   g. Tax and statutory, made: 11.38 (band 10.86 to 11.50).
   h. Tax and statutory, leaving: 7.45 (band 7.08 to 7.54).
   i. Same-day, made: 8.00 (band 7.11 to 8.33).
   j. Same-day, leaving: 6.10 (band 5.33 to 6.39).
   k. Treasury, made: 6.53 (band 6.18 to 6.94).
   l. Treasury, leaving: 5.05 (band 4.74 to 5.42).
2. What will leave in 2027 by kind of error, per 1,000 payments keyed, at the pair named and at the pair with the most reversals per 1,000 today (Suppliers and Payroll):
   a. Cross-border, keying slips: 2.12 (band 2.06 to 2.24).
   b. Cross-border, missed warnings: 0.86 (band 0.82 to 0.96).
   c. Cross-border, judgement errors: 4.36 (band 4.05 to 4.79).
   d. Tax and statutory, keying slips: 5.87 (band 5.62 to 5.96).
   e. Tax and statutory, missed warnings: 1.03 (band 0.95 to 1.08).
   f. Tax and statutory, judgement errors: 0.55 (band 0.37 to 0.59).
   g. Suppliers, keying slips: 5.18 (band 5.11 to 5.38).
   h. Suppliers, missed warnings: 0.53 (band 0.52 to 0.59).
   i. Suppliers, judgement errors: 0.19 (band 0.10 to 0.33).
   j. Payroll, keying slips: 4.17 (band 4.11 to 4.36).
   k. Payroll, missed warnings: 0.89 (band 0.83 to 0.94).
   l. Payroll, judgement errors: 0.45 (band 0.38 to 0.80).

### south_desks_2027.pptx

Four slides: the pair first, with each desk's 2027 made and leaving beside its reversals today; then what the bench stops and releases by desk, the four desks' leaving by kind, and the pair each shortcut files.

## Critical Components

1. The wrong payments that left South over 2024 to 2026 number **7.37 per 1,000 payments keyed** (band **7.28 to 7.49**).
2. The Tax and statutory desk's keying slips will run in 2027 at **1.26 times** their rate to date (band **1.23 to 1.29**).

## Step-by-Step

1. Conformed the records: `batch_ledger_2024_2026.csv` holds 213,927 batches and 52.7 million payments keyed from January 2024 to December 2026, 50.0 per cent of them sent to the second check (the hashed half, QS-4 section 5.1); desk codes through `desk_codes.csv`, TAX and TXS both Tax and statutory; `rejections_2024_2026.csv` holds 144,516 payments the bench stopped; `reversals_2024_2026.csv` holds 210,592 rows, 1,240 of them a payment reference already booked, so 209,352 reversals; kind codes read in either case, and every batch joined to its maker's and its approver's watch in `watch_register_2024_2026.csv`.
2. Read the reversals as what leaves, the shallow route: reversals per 1,000 keyed over 2024 to 2026 are Suppliers 5.65, Payroll 4.86, Tax and statutory 3.99, Cross-border 3.67, Same-day 2.22 and Treasury 1.34, and 3.97 for South, which ranks Suppliers and Payroll first.
3. The bench's catch share by kind and release stint: each batch is released when it is submitted (QS-4 section 5.1) by the approver in `released_by`, so its release stint is the two-hour stint of that approver's watch counted from the approver's `clocked_on` (section 4.1); in each kind and release stint, all desks together, one less the checked payments' reversal rate over the unchecked payments', then fitted by least squares as a level by kind times a factor by stint, each cell weighted by its unchecked reversals and the factor averaging one over the first two stints: a fresh approver stops about three in four keying slips on the checked half, a little over half the missed warnings and about a quarter of the judgement errors, and each falls stint by stint to about a third less in the fifth. Carried to each desk's release shares in the 2027 bench plan.
4. The share of leaving wrong payments ever reversed, by kind: the check's fall in reversals on the checked half (in each desk and release stint, the unchecked reversals times checked over unchecked payments, less the checked reversals) against the payments the bench rejected, summed over desks and stints. Rejections run 1.42, 2.26 and 5.06 times that fall, so the share is 0.70 for keying slips, 0.44 for missed warnings and 0.20 for judgement errors. Each kind's reversals over its share give 7.37 wrong payments per 1,000 keyed that left South over 2024 to 2026, where the reversals alone give 3.97 and one share for all kinds (0.63) gives 6.31.
5. The keying hours: every payment carries its batch's submit time, and at Suppliers, Payroll, Cross-border, Tax and statutory and Treasury a maker keys a morning batch and an afternoon batch of up to seven hours each, so no stamp there falls in the first stint of the watch; Same-day's batches close within the hour. Each batch's unchecked payments are spread evenly over its window (`opened_at` to `submitted_at`, in hours from its maker's `clocked_on`), giving its exposure in each stint; gathered by desk and window, the unchecked reversals are fitted as Poisson counts whose mean is the unchecked payments times a level plus a strength times the window's exposure to one shape over the five stints for the whole hub (0 at its lowest stint, 1 at its highest), with a level and a strength, each zero or above, for every desk in each of two groups (keying slips with missed warnings; judgement errors), the levels, strengths and shape solved in turn until none moves, and each kind then takes its share of its group's unchecked reversals at its desk: the fifth stint of the watch runs highest at every desk, the third next and the first after it, with the second and fourth lowest, and Treasury's makers tire most over a watch and Same-day's least.
6. The 2027 rates: the fitted rate by stint carried to the roster plan's keying shares by stint, over each kind's share ever reversed, gives each desk's wrong payments made; less the half the bench checks times its catch at the bench plan's release stints, what will leave. The 2027 roster puts all of Tax and statutory's keying in the first, third and fifth stints of the watch, so its keying slips run at 1.26 times their rate to date, where the slips by the stint of their submit stamp give 0.93 and each batch keyed at the middle of its window gives 1.00.
7. Checked the fits against the bench's own rejections, which the keying and catch fits never read: in the afternoon batches at Suppliers, Payroll, Cross-border and Tax and statutory submitted no later than six hours after clock-on, the bench rejected 7.42 keying slips per 1,000 checked payments; each batch's slips made, from its window's exposure to the fitted rate by stint over the share reversed, times the catch at its release stint, predict 7.60, against 5.54 with reversals read as what leaves (the bench's catch then its rejections over its rejections and checked reversals in each release stint, all kinds together) and 5.56 with the keying course read on the submit stamps and each batch keyed in the stint of its stamp.
8. Ranked the desks on 2027 leaving per 1,000 keyed: Tax and statutory 7.45 and Cross-border 7.34, then Same-day at 6.10, 1.24 below the second desk; Suppliers and Payroll come fourth and fifth. Rebuilt under 50 variants (the share reversed by kind, by kind and desk additive on the log-odds, halfway between the two, by desk and kind cell, and by cells shrunk to the kind; the catch as a level by stint or cell by cell; the keying fit as above, with the kinds fitted apart, with keying leaning late in each window by a tenth, desk by desk with no common shape, and with the strengths partially pooled), every one files the same pair, its lowest figure for the pair 0.89 above its highest for any other desk.

No other conclusion survives. The two decisive steps stand apart: with reversals read as what leaves and the keying hours fitted, the wrong payments that left South are 3.97 per 1,000, Tax and statutory's slips 1.26 times, and the pair Suppliers and Tax and statutory; with the share reversed fitted and the submit stamp read as the keying hour, 7.37, 0.93 times and Cross-border and Suppliers; with both, 3.97, 0.93 times and Payroll and Suppliers. One share reversed for every kind puts what left South at 6.31 and files Suppliers and Tax and statutory; each batch keyed at the middle of its window puts Tax and statutory's slips at 1.00 and files Cross-border and Suppliers; the reversals as they stand file Payroll and Suppliers.
