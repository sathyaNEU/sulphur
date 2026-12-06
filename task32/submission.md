# task32: Tullyvane Payment Services, the South hub's desks in 2027

## Tags

**Domain:** Human Factors & Ergonomics, Workload, vigilance & fatigue modeling.
**Analytical objective:** Comparative Analysis & Explanation.

## Final Recommendation

Put the release bench's spare cover on Cross-border and Tax and statutory, which will let the most wrong payments leave in 2027 (7.13 and 7.38 per 1,000 payments keyed, with Suppliers next at 5.93). This rejects Suppliers and Payroll, the pair with the most reversals per 1,000 today (5.54 and 4.91), because only some of the wrong payments that leave are ever reversed, about seven in ten keying slips against two in ten judgement errors, and because a payment's submit stamp is not the hour it was keyed, which is what the 2027 roster moves.

## Supplementary Questions

### south_desks_2027.xlsx

First sheet: the pair, the wrong payments that left South to date and Tax and statutory's slips in 2027, then the six desks ranked on 2027 leaving with bands; sheet Desks 2027 holds each desk's made and leaving, sheet By kind the four desks' leaving by kind (the cells that rest on few reversals marked as such), then the bridge, the working and each shortcut's result.

1. Each desk's 2027 wrong payments made and leaving, per 1,000 payments keyed at the desk:
   a. Suppliers, made: 9.23 (band 9.08 to 9.81).
   b. Suppliers, leaving: 5.93 (band 5.83 to 6.32).
   c. Payroll, made: 8.39 (band 8.04 to 8.66).
   d. Payroll, leaving: 5.50 (band 5.24 to 5.74).
   e. Cross-border, made: 9.21 (band 9.04 to 9.75).
   f. Cross-border, leaving: 7.13 (band 6.99 to 7.58).
   g. Tax and statutory, made: 11.29 (band 10.90 to 11.46).
   h. Tax and statutory, leaving: 7.38 (band 7.08 to 7.48).
   i. Same-day, made: 7.67 (band 6.99 to 7.85).
   j. Same-day, leaving: 5.79 (band 5.24 to 5.94).
   k. Treasury, made: 5.61 (band 5.09 to 5.80).
   l. Treasury, leaving: 4.26 (band 3.79 to 4.39).
2. What will leave in 2027 by kind of error, per 1,000 payments keyed, at the pair named and at the pair with the most reversals per 1,000 today (Suppliers and Payroll):
   a. Cross-border, keying slips: 2.14 (band 2.09 to 2.24).
   b. Cross-border, missed warnings: 0.84 (band 0.82 to 0.90).
   c. Cross-border, judgement errors: 4.15 (band 4.01 to 4.50).
   d. Tax and statutory, keying slips: 5.90 (band 5.68 to 6.06).
   e. Tax and statutory, missed warnings: 1.01 (band 0.97 to 1.06).
   f. Suppliers, keying slips: 5.25 (band 5.16 to 5.56).
   g. Suppliers, missed warnings: 0.53 (band 0.50 to 0.65).
   h. Payroll, keying slips: 4.28 (band 4.09 to 4.40).
   i. Payroll, missed warnings: 0.84 (band 0.73 to 0.94).
   The workbook's By kind sheet also carries judgement errors at Tax and statutory, Suppliers and Payroll.

### south_desks_2027.pptx

Four slides: the pair first, with each desk's 2027 made and leaving beside its reversals today; then what the bench stops and releases by desk, the four desks' leaving by kind, and the pair each shortcut files.

## Critical Components

1. The wrong payments that left South over 2024 to 2026 number **7.03 per 1,000 payments keyed** (band **6.95 to 7.13**).
2. The Tax and statutory desk's keying slips will run in 2027 at **1.30 times** their rate to date (band **1.27 to 1.34**).

## Step-by-Step

1. Conformed the records: `batch_ledger_2024_2026.csv` holds 226,699 batches and 52.9 million payments keyed from January 2024 to December 2026, 50.0 per cent of them sent to the second check (the hashed half, QS-4 section 5.1); desk codes through `desk_codes.csv`, TAX and TXS both Tax and statutory; `rejections_2024_2026.csv` holds 138,956 payments the bench stopped; `reversals_2024_2026.csv` holds 207,987 rows, 1,230 of them a payment reference already booked, so 206,757 reversals; kind codes read in either case, and every batch joined to its maker's watch (`maker_id`) and its approver's (`released_by`) in `watch_register_2024_2026.csv`, every time to the second.
2. Read the reversals as what leaves, the shallow route: reversals per 1,000 keyed over 2024 to 2026 are Suppliers 5.54, Payroll 4.91, Tax and statutory 3.92, Cross-border 3.55, Same-day 2.23 and Treasury 1.28, and 3.91 for South, which ranks Suppliers and Payroll first.
3. The bench's catch share by kind and release stint: the approver in `released_by` checks the routed half and then releases the batch at `released_at` (QS-4 section 5.1), so a batch's release stint is the two-hour stint of that approver's watch at the release time, counted from the approver's own `clocked_on`, the fifth holding any time past the tenth hour (section 4.1); in each kind and release stint, all desks together, one less the checked payments' reversal rate over the unchecked payments', then fitted by least squares as a level by kind times a factor by stint, each cell weighted by its unchecked reversals and the factor averaging one over the first two stints: a fresh approver stops about three in four keying slips on the checked half, a little over half the missed warnings and about a quarter of the judgement errors, and each falls stint by stint to about a third less in the fifth. Carried to each desk's release shares in the 2027 bench plan.
4. The share of leaving wrong payments ever reversed, by kind: the check's fall in reversals on the checked half (in each desk and release stint, the unchecked reversals times checked over unchecked payments, less the checked reversals) against the payments the bench rejected, summed over desks and stints. Rejections run 1.42, 2.17 and 4.60 times that fall, so the share is 0.70 for keying slips, 0.46 for missed warnings and 0.22 for judgement errors. Each kind's reversals over its share give 7.03 wrong payments per 1,000 keyed that left South over 2024 to 2026, where the reversals alone give 3.91 and one share for all kinds (0.63) gives 6.17.
5. The keying hours: every payment carries its batch's submit time, and at Suppliers, Payroll, Cross-border, Tax and statutory and Treasury a maker keys a morning batch and, after a break, an afternoon batch, each of up to six and a half hours, so no stamp there falls in the first stint of the watch; Same-day's batches close within the hour. Each batch's unchecked payments are spread evenly over its window (`opened_at` to `submitted_at`, in hours from its maker's `clocked_on`), giving its exposure in each stint; batch by batch, the unchecked reversals are fitted as Poisson counts whose mean is the unchecked payments times a level plus a strength times the window's exposure to one shape over the five stints for the whole hub (0 at its lowest stint, 1 at its highest), with a level and a strength, each zero or above, for every desk in each of two groups (keying slips with missed warnings; judgement errors), the levels, strengths and shape solved in turn until none moves, and each kind then takes its share of its group's unchecked reversals at its desk: the fifth stint of the watch runs highest at every desk, the third next and the first after it, with the second and fourth lowest, and Treasury's makers tire most over a watch and Same-day's least.
6. The 2027 rates: the fitted rate by stint carried to the roster plan's keying shares by stint, over each kind's share ever reversed, gives each desk's wrong payments made; less the half the bench checks times its catch at the bench plan's release stints, what will leave. The 2027 roster puts all of Tax and statutory's keying in the first, third and fifth stints of the watch, so its keying slips run at 1.30 times their rate to date, where the slips read cell by cell at the stint of their submit stamp give 0.90 (stint 1, which no submit stamp falls in, taken at stint 2's rate) and each batch keyed at the middle of its window gives 1.02 (rates by the stint of the window's midpoint cell by cell, the empty fifth stint taken at the fourth's). Judgement errors leaving at Suppliers, Payroll and Tax and statutory come to 0.15, 0.38 and 0.47 per 1,000 keyed, but each rests on few unchecked reversals over the three years (238, 510 and 443, against 2,231 or more in every other cell asked for) and the rebuilds run 0.14 to 0.18, 0.32 to 0.54 and 0.26 to 0.47, so the workbook reports them and they are not stated as answers.
7. Checked the fits against the bench's own rejections, which the keying and catch fits never read: in the afternoon batches at Suppliers, Payroll, Cross-border and Tax and statutory submitted within six and a half hours of clock-on, the bench rejected 6.88 keying slips per 1,000 checked payments; each batch's slips made, from its window's exposure to the fitted rate by stint over the share reversed, times the catch at its release stint, predict 6.77, against 7.26 with each desk's share reversed taken over all kinds and 7.50 with one share reversed for every kind (both with the bench's catch by kind and release stint read cell by cell), 5.95 with the keying course read on the submit stamps (each desk's rates by the stint of the stamp, each batch keyed in the stint of its stamp) and 4.75 with reversals read as what leaves (the bench's catch by kind and release stint read cell by cell).
8. Ranked the desks on 2027 leaving per 1,000 keyed: Tax and statutory 7.38 and Cross-border 7.13, then Suppliers at 5.93, 1.20 below the second desk; Suppliers and Payroll come third and fifth. Rebuilt under 50 variants (the share reversed by kind, by kind and desk additive on the log-odds, halfway between the two, by desk and kind cell, and by cells shrunk to the kind; the catch as a level by stint or cell by cell; the keying fit as above, with the kinds fitted apart, with keying leaning late in each window by a tenth, desk by desk with no common shape, and with the strengths partially pooled), and under five further rebuilds (keying leaning early, and late, in each window by 0.15; each desk's stint rates fitted on their own with the kinds apart; and the unchecked reversals, the bench's rejections and the checked half's reversals fitted together as counts on one curve, with the share reversed and the catch held, as one shape for the hub with the kinds apart or as stint rates desk by desk), every one files the same pair, its lowest figure for the pair 0.76 above its highest for any other desk.

No other conclusion survives. The two decisive steps stand apart: with reversals read as what leaves and the keying hours fitted, the wrong payments that left South are 3.91 per 1,000, Tax and statutory's slips 1.30 times, and the pair Suppliers and Tax and statutory; with the share reversed fitted and the submit stamp read as the keying hour (each desk's rates read cell by cell at the stint of the submit stamp, a stint no stamp falls in taken at the nearest stamped stint's rate: stint 1 at stint 2's, and at Cross-border stints 1 and 2 at stint 3's), 7.03, 0.90 times and Cross-border and Suppliers; with both, 3.91, 0.90 times and Payroll and Suppliers. One share reversed for every kind puts what left South at 6.17 and files Suppliers and Tax and statutory; each batch keyed at the middle of its window (rates by the stint of the window's midpoint cell by cell, the empty fifth stint taken at the fourth's and Cross-border's empty first at its second's) puts Tax and statutory's slips at 1.02 and files Cross-border and Suppliers; the reversals as they stand file Payroll and Suppliers.
