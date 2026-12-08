# task34 determinism check, pass 3 (determinism mode)

In-house replay of the platform's Holistic Audit v6 (Step 0, Part A, Part B) plus the house rules, 2026-12-08.
Workspace `/tmp/holistic-task34-determinism-0d49kswt`; manifest md5: prompt.txt 5d21cbf4d84416349c8ee4144aeb6c91,
target.zip 411a72a141cd064c6bcba266bc446639, submission.md 110d589728b2edcc5b7a2da4a02946a8. No runs yet. Everything
below was computed in code from `inputs/` (scripts under the workspace's `work/`); nothing outside the workspace was read.

## Verdict: NOT_DETERMINISTIC

## Disposition: SEND_BACK

Variable owner-occupier's hold is not forced. The standard realised-loss model for loss given default puts it at or
over the 120 per cent top-up line. That model is two-stage: the chance of a shortfall times its severity, fitted on
log indexed LVR, valuation age and region over the resolved sales, with the index held flat as section 6.3 requires.
Combined with the blocks' own valid principal-and-interest routes, it lands above 120. I found no figure in the pack
that rules it out. The other five calls are forced.

## Audit lines

- **correctness:** the blocks reproduce. Every count, check figure and fitted parameter I rebuilt matches; the
  table is under Part A. The Combine arithmetic and the three single-shortcut figures (165.1, 46.9, 53.7) recompute.
  Two minor misses: my sale noise is 0.0080 against the blocks' 0.0084, and the noise at age at default is 0.0157
  against 0.0161.
- **figures_checked:** 41 (see Part A).
- **mismatches:** none that move a call. Four are notes for the blocks, each from my own rebuild:
  - Investor principal-and-interest: 1.618 from my simplified simulation (it leaves out redraws), 1.1 per cent under
    the band's 1.636.
  - Construction and land interest-only under the direct-default check: 2.18 to 2.23 with payouts as a competing
    exit, against the band of 2.743 to 2.993. Without payouts I get 3.43 to 3.51, which matches the blocks' "left out"
    figure of 3.485 to 3.511. So the blocks' claim that the direct check "lands inside the ranges" did not reproduce
    for this book.
  - Investor interest-only under the same check: 5.17 to 5.38, against the blocks' 5.456 to 5.681. My hazard drops the
    arrears state.
  - "738 loans on the tape whose interest-only period ended in 2025": I count 254 conversions performing at their
    conversion month in 2025. I did not trace the 738.
- **decision_reproduces:** yes on the author's method. My independent principal-and-interest simulation at seed 3408,
  with the blocks' other two estimates, files OOV 98.8, FHB 210.0, CNL 172.4, INV 96.7, RLS 62.0 and EBL 94.8 per
  cent of carried: the same six actions.
- **determinism:** not_pinned (OOV, loss given default estimator family).
- **unpinned_forks:**
  - What changes: the two-stage realised-loss estimator for loss given default (flat index, cases defaulted by June
    2024).
  - Variable owner-occupier's loss given default: 1.493 to 1.661 across seven specifications, against the band of
    1.297 to 1.429.
  - OOV per cent of carried with P&I 1.497: 110.8 to 123.3. The log-LVR-squared specification files a top up.
  - With the blocks' valid P&I route 1 (1.548): the main specification goes from 119.7 to 123.8, region-only from
    119.5 to 123.3, and all sales from 119.0 to 123.0. All three file a top up.
  - The flat-index cell table (region by LVR by valuation age) gives OOV 1.562, which is 116.0 per cent of carried, or
    120.0 with route 1.
  - All other books keep their action under the same estimator: INV 104.9 to 115.3, EBL 91.0 to 104.4, RLS 64.2 to
    71.3, FHB 227.6 to 247.0, CNL 189.6 to 207.1.
- **giveaways:** none. The allowance workbook carries only the amounts carried. No file states an expected credit
  loss, a rate, a loss given default or an action, and no script is shipped.

## Step 0

The answer is present (call, figures, step-by-step and box all filled). The inputs belong to the task: Murray Plains
Bank, the six books in `reference_codes.csv` and CR-POL-14 §1.2, and every file the blocks name is shipped.

## Part A: figures derived, then compared

| Figure | Mine | Blocks | Agree |
|---|---|---|---|
| Performing P&I / IO loans at 31 Dec 2026 | 26,911 / 7,977 | 26,911 / 7,977 | yes |
| Performing stopped / still current | 282 / 72 | 282 / 72 | yes |
| SVP performing, ≥1 instalment ahead, mean advance | 16,069, 84.1%, 1.84 | same | yes |
| Standing over-payers / above today's instalment | 3,117 (3,116 at 2 dollars) / 14,813 | same | yes |
| Stop multipliers: grade 1, grade 3, over-payer, behind | 0.59, 2.19, 1.64, 1.96 | 0.59, 2.14, 1.63, 2.22 | yes (behind differs, no effect on call) |
| Resumed in month 1 / month 2 | 1,284 of 7,112 / 903 of 5,570 | same | yes |
| Passive above-instalment stops, Aug to Dec 2026 | 176 in 58,705; 178.3 base, 291.9 multiplier | 177 in 59,189; 180.7, 294.7 | yes |
| Standing over-payer stops, same window | 80 in 15,338; 76.3 | 80 in 15,338; 76.4 | yes |
| IO loan-months, defaults 2022 to 2026 | 478,620, 1,127 | same | yes |
| IO converting in 2027; 2027 step-up | 2,456; 0.530 (0.241, 0.170, 0.170 for 2023 to 2025) | same | yes |
| First-year stops by step-up band | 113, 44, 198 | 113, 44, 198 | yes |
| Repeat valuations, gap under 3 years apart / 11 and over | 10,082; 0.0207 / 0.1517 | 10,082; 0.0207 / 0.1512 | yes |
| Valuer error, stray metro house, metro unit, regional | 0.0038, 0.0059, 0.0061, 0.0128 | same | yes |
| Sale ratios house, unit, regional | 0.862, 0.852, 0.805 | same | yes |
| Sale noise (at sale) / at age at default | 0.0080 / 0.0157 | 0.0084 / 0.0161 | rounding of the age basis |
| Cost line; DIN posting count = calendar months | 8,690 + 4.56%; 3,199 of 3,199 | 8,690 + 4.5%; 3,199 of 3,199 | yes |
| Cure share, defaults by June 2024; months to sale | 0.5125; 10.96 (day count 10.31) | 0.513; 11.0 (10.31) | yes |
| Balance-weighted valuation age, EBL / others | 9.9 / 1.9 to 5.7 | 9.8 / 1.8 to 5.6 | yes |
| LGD CNL, EBL, FHB, INV, OOV, RLS | 2.611, 2.909, 3.651, 2.313, 1.336, 2.476 | 2.612, 2.906, 3.652, 2.315, 1.337, 2.469 | yes |
| P&I rate (my simulation, seed 3408) CNL, EBL, FHB, INV, OOV, RLS | 1.813, 1.849, 2.388, 1.618, 1.490, 1.846 | 1.732, 1.835, 2.391, 1.694, 1.497, 1.844 | yes, inside bands except INV (1.1% under; simplified route) |
| IO hurried route by conversion state, INV | 2.686 | 2.590 | yes (binning) |
| Combine ECL and per cent of carried | 0.635 / 2.627 / 0.781 / 5.140 / 1.983 / 0.357 | same | yes |
| Shortcut claims 165.1 / 46.9 / 53.7 | 165.0 / 46.9 / 53.7 | same | yes |

Internal consistency: the same figures appear in the Final Recommendation, the supplementary answers and the
step-by-step. The schedule-line arithmetic follows CR-POL-14 §5.3, and the actions follow §8.2.

## Part B

1. **Committed answer:** top up FHB and CNL, release RLS, hold OOV, INV and EBL. The decisive figures are the
   per-cent-of-carried values: 99.3, 210.1, 166.2, 97.0, 62.0 and 94.1.
2. **Deciding steps:**
   - OOV turns on the P&I rate and on LGD (the latter is the new finding).
   - INV turns on the IO rate.
   - EBL turns on LGD.
3. **Fork list (run in code).** The tables below use the blocks' other two estimates. "Pin" quotes the line or
   figure that rules a rival out.

Principal-and-interest default rate (each row changes only this step):

| # | Fork | Figure | Call | Pin |
|---|---|---|---|---|
| 1 | Instruction reset to the instalment due in 2027 | OOV 1.847 → 122.5% | OOV top up | CR-POL-14 §7.1 "each customer's repayment instruction [is] held at [its level] at the reporting date" |
| 2 | Every instruction above today's instalment counted as a standing over-payer | OOV 1.848 → 122.5% | OOV top up | Aug to Dec 2026 passive stops: 176 vs 178.3 base and 291.9 under the multiplier (data check only the author's reading passes) |
| 3 | No split by repayment habit | OOV 1.528 → 101.3% | same | none needed, inside band |
| 4 | All rates fitted on the last 36 months | OOV 1.482, EBL 1.949 | same | inside bands |
| 5 | No cap on advances (§4.4 off) | identical | same | cap never binds before 2028 (max 24.0 on tape) |
| 6 | Arrangement at one third of an instalment instead of half | OOV 1.494 | same | CRS-HL-03 §2.2 "plus half an instalment" |
| 7 | Redraw 0.4% a month empties the advance | OOV 1.498, INV 1.571 | same | inside or near bands |
| 8 | Payouts ignored (no competing exit) | CNL 2.097 (band to 1.835) | same | §5.2 counts loans "reaching default"; a repaid loan cannot reach default |
| 9 | Hurried: cohort default by book, grade and arrears | OOV 2.355 → ~156% | OOV top up | first-miss check (60 of 215 vs roll 130.7), and rows 1 and 2 |
| 10 | **Strongest standard rival:** 12-month PD regression with book, grade, arrears and advance bands (± standing flag) | OOV 2.208 to 2.251 → ~147 to 150% | OOV top up | No history to fit it on: 0 of 64,864 non-standing SVP cohort rows ever held an advance, against 10,721 today. Its advance effect is therefore fitted only on over-payers, which the Aug to Dec 2026 stop check refutes for passive loans. It also freezes the advance against §7.1. Counted as refuted. |
| 11 | Default definition before advances (tape days past due) | same counts | same | §3.1 and the servicing system "computes days past due on the same basis" |
| 12 | Seeds 3408, 1, 2 | OOV 1.490, 1.509, 1.502 | same | seed stated (3408); call holds |

Interest-only default rate (direct-default hazard, my rebuild; INV per cent of carried in brackets):

| # | Form | INV | Call | Pin |
|---|---|---|---|---|
| 13 | Step-up effect band by band | 5.383 (91.2) | hold | inside or near band |
| 14 | Step-up effect over the first 24 months only | 5.171 (87.9) | hold | near band (my hazard has no arrears state) |
| 15 | Step-up effect decaying, 39 months | 5.188 (88.2) | hold | as above |
| 16 | One step-up effect for every month since conversion | 4.932 (84.1); blocks 5.202 | hold | months 24 to 59 fit check in the blocks; graded figure only |
| 17 | No step-up effect (one conversion effect) | 4.161 (71.9) | INV release | first-year stops by step band 113, 44, 198, reproduced |
| 18 | Hurried: IO history by conversion state | 2.686 (≈47) | INV release | as row 17 |
| 19 | Payouts left out | CNL 3.43 to 3.51, INV 5.44 to 5.94 | same | §5.2 as row 8 |

Loss given default (author form reproduced first):

| # | Fork | EBL | OOV | Call | Pin |
|---|---|---|---|---|---|
| 20 | One sale spread by class for every valuation age | 2.057 | 1.495 | EBL release (66.6%) | stray by years apart 0.0207 vs 0.1517; sale residual² by valuation age 0.031, 0.050, 0.076, 0.105, 0.156 (SE ≤ 0.014) |
| 21 | Today's age with the at-sale noise | 2.727 (out) | 1.215 (out) | same | sale residual check in the blocks; graded figures only |
| 22 | Valuation indexed to the default month | 2.784 | 1.229 (out) | same | §6.3 "indices held at their levels at the reporting date up to the sale" |
| 23 | Default interest by day count (10.31 months) | 2.841 | 1.285 (out) | same | DIN postings: one a calendar month to the sale month on 3,199 of 3,199 |
| 24 | Cure share on all closed cases (0.528) | 2.819 | 1.295 (out by 0.2%) | same | CRS-HL-03 §4.2 30-month horizon makes June 2024 the last resolved cohort; standard resolution-bias practice. Band edge is thin. |
| 25 | Valuer error by valuation type (refit consistently) / separate intercepts by class | 2.908 / 2.939 | 1.335 / 1.332 | same | inside bands |
| 26 | Spread read from the sales, line by class | 2.781 | 1.404 | same | inside (the box's route 5 or 6 family) |
| 27 | Hurried loss table, region by LVR | 1.737 | 1.472 | EBL release | stray table (row 20) |
| 28 | Loss table, region by LVR by valuation age, flat index | 2.045 (bootstrap SD 0.50) | 1.562 → 116.0% | EBL release | EBL's heaviest cell (regional, LVR 0.5 to 0.6, age 12 and over: 23.5% of EBL's balance) holds 6 historical cases, so the table cannot price EBL. For EBL it counts as refuted by sparsity; **for OOV no pin** |
| 29 | **Strongest standard rival:** two-stage realised loss (P(shortfall) times severity on log LVR, valuation age and region), flat index, defaults to June 2024 | 2.816 to 3.231 | 1.493 to 1.661 | **OOV 110.8 to 123.3%, crosses 120 with 1 of 7 specifications, and with 3 more under the blocks' own P&I route 1** | **NO PIN FOUND.** Both models fit the history equally. Metro sales by LVR band, actual / structural / two-stage: 1.073/1.115/1.000, 3.125/2.993/3.203, 7.602/7.098/7.945, 15.484/14.346/15.950. By valuation age the structural model also matches. No document says how the LGD method is chosen. |

Convention rows from the brief: the tolerance is inclusive 80 to 120 (§8.2, "exactly 80 or 120 per cent is held").
Exposure is the scheduled balance with advances not deducted (§4.1). The interest-only line is kept for life (§5.1).
The interest-only term is five years, reverting to principal and interest over 25 years at the rate then applying
(product terms §3.1, which gives the 0.530 step). All of these are stated and none is contested.

4. **Pins:** shown in the tables above. The only answer-changing rival without a pin is row 29, together with row 28
   for OOV.
5. **Convention check:** waits for the runs.
6. **Prompt-instruction replay:** "within 20 per cent of the amount carried" matches §8.2 and the blocks.
   "Estimated from the records to date" is followed. "Default rates by repayment type and the loss given default in
   per cent" is followed. No departures.
7. **Margin:**
   - OOV: the line is 120. The author reports 99.3, inside the author's own spread of 96.0 to 109.2. Under row 29 it
     sits at 110.8 to 124.3, across the line, so this **fails**.
   - INV: the line is 80. The author reports 97.0. My direct-hazard rebuild of the defensible interest-only forms gives
     84.1 to 91.2, and with a cure share of 0.528 the lowest is about 85. It stays on the author's side, but the margin
     is thinner than the blocks' 91.6. This is a note.
   - EBL: the line is 80. The defensible values run 91.0 to 104.4. It passes.
8. **Computed, then declined:** waits for the runs.
9. **Reproducibility:** seed 3408 is stated. My simulation at seeds 3408, 1 and 2 keeps every rate inside its band
   (except INV P&I, which sits under its band at all three seeds) and keeps all six calls. The bootstrap in row 28
   used seed 1.
10. **Data anomalies:** these are all resolved by the data and do not change a graded figure:
    - 96,466 repeated rate-change rows: the last one processed is kept.
    - The legacy status codes A, B, R and X are mapped.
    - The Eastlake re-key: 21,186 rows under the old ids run to June 2022, and every row maps.
    - 1,042 same-day repeat valuations are taken once.
    - 139 duplicated dishonours, each reversed once: the count of stop months is unchanged either way (18,893).
11. **Giveaways:** none.
12. **Decide:** not pinned, on OOV (row 29).

## Fix

- **Where:** the pack (or the core), not the blocks: route to `/fix-determinism`, and to the `stump-architect` if the
  margin needs a redesign. The blocks cannot pin it, because the pin has to be a figure from the files that the
  two-stage model fails, or a margin designed in. Options:
  - (a) Move OOV's carried amount, or the data behind it, so that OOV's nearest approach clears 120 under the
    two-stage family plus the P&I valid routes (currently up to 124.3). Then re-check that rows 1 and 2 still cross
    the line.
  - (b) Show a data check that the two-stage realised-loss form fails at OOV's covariates, if one exists. I found
    none.
- **Then FIX_NOW, in the blocks:**
  - Widen the LGD bands to admit row 29 and rows 24 to 26. The two-stage gives CNL 2.98 to 3.26, FHB 3.96 to 4.29,
    INV 2.50 to 2.75 and RLS 2.56 to 2.84; the cure share on all closed cases gives OOV 1.295, INV 2.241 and CNL 2.529.
  - Then confirm that EBL's band still excludes 2.057 and 1.737.
  - Fix the CNL interest-only band, or the step 2 sub-step 5 claim ("lands inside the ranges"): the direct-default
    check with payouts gives 2.18 to 2.23.
  - Recheck the INV P&I band's lower edge (1.636) against a route without redraws (1.618).
  - Restate or trace the "738" conversions of 2025.
