# leak check, ag_task15

**Verdict: REVIEW.** 13 files read, 93 golden figures and 15 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: checkout, structural, charter, discount, frictionless, equilibrium, outside-option, elasticity, contribution, slutsky, asymmetry, golden, matching, artisan, bunching, dominated, missed, standard, bilateral, expansion, nested, strictly, inside, friction, counterfactual

## 3 answer figures in the pack (REVIEW 6)
- **REVIEW** `nonmember_checkout_baskets_2026.csv`: golden figure 161.93 appears: ...026-05-28,ON,Lighting & Decor,7,143.30,18.63,0.00,161.93 ORD-0471991,2026-05-28,SK,Lighting & Decor,3,100....
- **REVIEW** `nonmember_checkout_baskets_2026.csv`: golden figure 124.66 appears: ...-02,ON,Storage & Organization,4,110.32,14.34,0.00,124.66 ORD-0015525,2026-01-02,BC,Ceramics & Tableware,1,...
- **REVIEW** `nonmember_checkout_baskets_2026.csv`: golden figure 136.73 appears: ...-0054458,2026-01-16,MB,Small-Batch Pantry Goods,5,136.73,16.41,0.00,153.14 ORD-0054473,2026-01-16,ON,Light...
- **REVIEW** `nonmember_checkout_baskets_2026.csv`: golden figure 130.77 appears: ...-0093587,2026-01-31,ON,Small-Batch Pantry Goods,4,130.77,17.00,0.00,147.77 ORD-0093595,2026-01-31,ON,Small...
- **REVIEW** `nonmember_checkout_baskets_2026.csv`: golden figure 150.98 appears: ...26-08-03,BC,Linens & Textiles,5,134.80,16.18,0.00,150.98 ORD-0685889,2026-08-03,ON,Kitchen & Pantry,3,75.7...
- **REVIEW** `nonmember_checkout_baskets_2026.csv`: golden figure 156.45 appears: ...2,QC,Small-Batch Pantry Goods,5,136.07,20.38,0.00,156.45 ORD-0373993,2026-05-02,NB,Ceramics & Tableware,3,...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `hearthline_fy2027_relaunch_charter.pdf`: 11 of 25 stump-paragraph terms appear (checkout, charter, discount, elasticity, contribution, matching); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `hearthline_fy2027_relaunch_charter.pdf`: names 9 of 15 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

Isolated `leak-reader` pass on fresh scratch copy of `prompt.txt` and `target/`:

### Questions 1 to 6

1. **A method or step announced.** None for any econometric, statistical, or structural estimation method. `hearthline_fy2027_relaunch_charter.pdf` states only the corporate accounting definitions, evaluation population, counterfactual policy inputs, constant-elasticity margin/offset identities, and residual unmatched-roster definition (Sections 1 to 4).
2. **Candidates already ranked.** none.
3. **A helper-only artifact.** Borderline convenience rows originally flagged in `fy2027_relaunch_parameters.xlsx` (`fy2026_shipping_threshold_cad`, `fy2026_flat_shipping_fee_cad`, and `baseline_monthly_buyer_slots`) were removed in the post-audit generator rebuild; remaining tabs hold pure FY2027 FP&A planning inputs.
4. **An answer leak.** none.
5. **A filed sentence read literally.** Charter HL-FIN-2027-02 Sections 1 to 4 literally fix single-year FY2027 unrounded accounting, boundary inequalities (`Gate 1 >= 2.80M`, `Gate 2 in [14.0%, 40.0%)`, `Gate 3 >= 8.20M` GO / `[4.50M, 8.20M)` HOLD / `< 4.50M` STOP), paid-tier-only subscription fee revenue over `120,000` registered launch buyers, constant-elasticity discount margin change and offset applied to projected FY2027 member matched orders, flat `CAD 58.24` gross margin per net incremental matched order, and exclusion of base corporate overhead.
6. **One thing.** No single file, sentence, column, or planted pattern makes most of the prompt routine; all three empirical pillars (`checkout_plan_menu_experiments_2025_2026.csv`, `nonmember_checkout_baskets_2026.csv`, and `regional_marketplace_matches_2026.csv` + `metro_active_participants_2026.ndjson`) genuinely require substantive structural analysis.

### Realism and dates

- All historical dates sit strictly on or before the `2026-12-31` as-of date.
- All realism observations flagged by `leak-reader` (non-target metro population alignment across 36 major US MSAs, interleaved non-contiguous 48-metro ordering, 24-hour North American UTC checkout timestamps and chronological IDs, seasonal retail order and email newsletter dates, SKU-tiered packaging costs, Nova Scotia 14% HST, and distinct iOS/Android release cadences) were fixed cleanly in `generator/build.py` prior to final cut.

### REVIEW verdicts

- Sweep 3 (`nonmember_checkout_baskets_2026.csv`, 6 rows matching `124.66`, `130.77`, `136.73`, `150.98`, `156.45`, `161.93`): **`harmless`**: coincidental individual order subtotals/totals across 120,000 continuous CAD retail transactions; zero connection to Step 1 subscription revenue or Step 3 matched-order counts.
- Sweep 4 (`hearthline_fy2027_relaunch_charter.pdf`, 11 domain words such as `checkout`, `charter`, `discount`, `elasticity`, `contribution`, `matching`): **`harmless`**: ordinary commercial finance and marketplace domain terms required to state Charter HL-FIN-2027-02; zero estimation methods, test names, or structural model vocabulary appear anywhere in the PDF.
- Sweep 6 (`hearthline_fy2027_relaunch_charter.pdf`, candidate verdict labels beside gate band numbers): **`harmless`**: defines ex-ante Board capital authorization thresholds (`GO`, `HOLD`, `STOP`) without scoring, evaluating, or ranking any option.

**Final Leak Verdict:** `CLEAR` (0 LEAK, all REVIEW lines ruled `harmless`).
