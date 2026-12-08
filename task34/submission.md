# Home lending allowance review at 31 December 2026

## Tags

**Domain:** Banking, Credit & Financial Risk, Expected credit loss & allowance modeling.
**Analytical objective:** Forecasting & Predictive Modeling.

## Final Recommendation

Top up the allowance on First home and Construction and land, release it on Rural and lifestyle, and hold it on Variable owner-occupier, Investor and Eastlake legacy. Reading 2027 straight off the books' default and loss history is rejected: it would top up Variable owner-occupier and release Investor and Eastlake legacy, on a record written before today's instalments in advance, before the 2027 wave of interest-only conversions and on younger valuations than the books now rest on.

## Supplementary Questions

### allowance_review_2026-12-31.xlsx

First sheet: each book's action with its 2027 expected credit loss and the allowance carried, and a chart of the books against the amount carried with the 80 and 120 per cent lines; then one backup sheet for each estimate below.

1. The action on each book's allowance at 31 December 2026:
   a. Variable owner-occupier: hold.
   b. First home: top up.
   c. Construction and land: top up.
   d. Investor: hold.
   e. Rural and lifestyle: release.
   f. Eastlake legacy: hold.
2. The 2027 default rate of principal-and-interest loans by book, per cent of performing balance:
   a. Variable owner-occupier 1.470 (range 1.426 to 1.515); First home 2.396 (range 2.324 to 2.468); Construction and land 1.730 (range 1.677 to 1.782).
   b. Investor 1.647 (range 1.597 to 1.697); Rural and lifestyle 1.531 (range 1.485 to 1.580); Eastlake legacy 1.848 (range 1.792 to 1.958).
3. The 2027 default rate of interest-only loans by book, per cent of performing balance:
   a. First home 4.573 (range 4.435 to 4.869); Construction and land 2.192 (range 2.125 to 2.262).
   b. Investor 4.840 (range 4.694 to 5.338); Rural and lifestyle 4.264 (range 4.136 to 4.568).
4. The loss given default by book, per cent of balance:
   a. Variable owner-occupier 1.314 (range 1.274 to 1.375); First home 3.490 (range 3.385 to 3.595); Construction and land 2.574 (range 2.496 to 2.812).
   b. Investor 2.278 (range 2.187 to 2.352); Rural and lifestyle 2.854 (range 2.706 to 3.048); Eastlake legacy 3.147 (range 2.923 to 3.298).

### book_allowance_2026-12-31.csv

One row per book and repayment type, ten in all, in the policy's schedule layout: book code, book, repayment type, performing balance, twelve-month default rate and loss given default as above, expected credit loss, allowance carried and action.

## Step-by-Step

### Independent step 1: The 2027 default rate of principal-and-interest loans, by book

1. Rebuilt one row per loan and month from `servicing_tape_2022_2026.csv` (repeated rate-change rows dropped, legacy status codes mapped, Eastlake loans joined across their re-key on `loan_register.csv`) and replayed `payment_exceptions_ledger.csv` for each stop, resume and redraw: 17,603 principal-and-interest loans perform at 31 December 2026; 177 performing loans have stopped paying, 44 still shown current.
2. The hurried route, twelve-month default rates by book, grade and arrears status on the December 2021 to 2025 cohorts, back-tested on the latest year, files Variable owner-occupier at 2.488 per cent. That record predates today's advances: 83.2 per cent of 10,492 standard variable borrowers hold one or more instalments ahead (mean 1.82), drawn down before arrears start.
3. Fitted on the tape and ledger a monthly chance of stopping by book, with multipliers of 0.59 and 2.21 for grades 1 and 3, 1.68 for standing over-payers and 2.31 for borrowers already behind, and a resume rate by months stopped (926 of 5,037 resumed in the first month, 599 of 3,923 in the second).
4. Ran each loan through 2027 from its own advance, months stopped and arrears at balance-date settings (section 7.1), 400 replications, seed 3408. Check: of 148 borrowers in advance at a first miss in 2025 and 2026, 38 reached 90 days past due; the model fitted to December 2024 expects 35.9, the tape's roll 90.7.
5. Result: the 2027 default rate of principal-and-interest loans, per cent of performing balance: Variable owner-occupier 1.470 (range 1.426 to 1.515); First home 2.396 (range 2.324 to 2.468); Construction and land 1.730 (range 1.677 to 1.782); Investor 1.647 (range 1.597 to 1.697); Rural and lifestyle 1.531 (range 1.485 to 1.580); Eastlake legacy 1.848 (range 1.792 to 1.958).

### Independent step 2: The 2027 default rate of interest-only loans, by book

1. From `loan_register.csv` and the tape, 7,229 interest-only loans perform at 31 December 2026, staying in their line for life (CR-POL-14, section 5.1). Expiry dates put 1,864 conversions in 2027 against 803 in 2025; with `variable_rate_history.csv` the product terms give a mean step-up of 0.530 against 0.170 for 2023 to 2025.
2. The hurried route, the interest-only line's own twelve-month default history by conversion state carried to today's mix, files Investor at 2.503 per cent: the years it learns from converted fewer loans at a third of today's step-up, so the 2027 wave is seen and left as a sensitivity.
3. Fitted the chance of stopping after conversion jointly on step-up and months since conversion: 23.8 per unit of step-up (two standard errors 2.9), decaying over 11.5 months. One effect whatever the step-up fails the first-year stops after conversion, 133 against 35.8 expected under a 0.25 step-up, 109 against 9.2 at 0.50 and over; it files Investor 3.682.
4. Followed each performing interest-only loan month by month through 2027, its conversion at its expiry date with the instalment over 25 years at the rate held at its balance-date level, with the stop, resume and payout rates fitted on the same tape; 600 replications on seed 3408.
5. Result: the 2027 default rate of interest-only loans, per cent of performing balance: First home 4.573 (range 4.435 to 4.869); Construction and land 2.192 (range 2.125 to 2.262); Investor 4.840 (range 4.694 to 5.338); Rural and lifestyle 4.264 (range 4.136 to 4.568).

### Independent step 3: The loss given default, by book

1. Indexed each security's latest valuation in `valuation_register.csv` to 31 December 2026 on its region's series in `dwelling_price_index.csv` (CR-POL-14, section 6.3): weighted by balance, Eastlake legacy's securities were last valued 9.8 years ago, against 1.8 to 5.5 years on the other books.
2. The hurried route, the realised loss on the 1,945 resolved sales in `collections_recoveries.db` by region and loan-to-value band applied to today's loans, files Eastlake legacy at 1.941 per cent: it takes an indexed value as the price a sale fetches, whatever the valuation's age.
3. Measured the stray on 7,280 repeat valuations: the mean squared log gap to the indexed earlier value rises from 0.0182 under three years apart to 0.1202 at eleven and over, 0.0126 a year for regional dwellings against 0.0059 and 0.0061 metropolitan. One spread for every valuation age fails that table and files Eastlake legacy 2.118.
4. Priced each loan's expected shortfall: a sale at its class's ratio to the indexed value (0.862, 0.856, 0.786), spread by the valuer's error, the stray for its age and the sale noise; default interest at 8 per cent to a settlement month from the recoveries ledger; costs of AUD 9,098 plus 4.5 per cent; nil on the 0.507 reinstated.
5. Result: the loss given default, per cent of balance: Variable owner-occupier 1.314 (range 1.274 to 1.375); First home 3.490 (range 3.385 to 3.595); Construction and land 2.574 (range 2.496 to 2.812); Investor 2.278 (range 2.187 to 2.352); Rural and lifestyle 2.854 (range 2.706 to 3.048); Eastlake legacy 3.147 (range 2.923 to 3.298).

### Combine

1. Each book's 2027 expected credit loss is its principal-and-interest balance times that rate plus its interest-only balance times that rate, times its loss given default (CR-POL-14, section 5.3), set against `allowance_carried_2026-12-31.xlsx`: Variable owner-occupier AUD 0.613 million against 0.640 (95.8 per cent); First home AUD 1.948 million against 1.250 (155.8 per cent); Construction and land AUD 0.729 million against 0.470 (155.2 per cent); Investor AUD 4.050 million against 4.200 (96.4 per cent); Rural and lifestyle AUD 0.511 million against 1.070 (47.8 per cent); Eastlake legacy AUD 0.390 million against 0.380 (102.6 per cent).
2. Held between 80 and 120 per cent, released below and topped up above (section 8.2), that is Variable owner-occupier hold; First home top up; Construction and land top up; Investor hold; Rural and lifestyle release; Eastlake legacy hold. All 294 crossings of the three sets of rebuilds file the same six actions (Variable owner-occupier 93.2 to 103.1 per cent of carried, Investor 90.9 to 109.2, Eastlake legacy 95.3 to 113.9), and so does every fitted input moved two standard errors either way.
3. The three estimates are independent and each moves one book: the principal-and-interest rates read off the history alone top up Variable owner-occupier (162.3 per cent of carried), the interest-only rates alone release Investor (53.3), the loss given default alone releases Eastlake legacy (63.3). Any two together move two books, and all three file Variable owner-occupier top up; First home top up; Construction and land top up; Investor release; Rural and lifestyle release; Eastlake legacy release.
4. No other conclusion survives: the cohort and roll rates fail the first-miss check, the interest-only history and one conversion effect fail the stops by step-up, and the loss table and one spread fail the repeat valuations' stray by age. First home, Construction and land and Rural and lifestyle keep their action under every rebuild and every single shortcut; the closest margins are Variable owner-occupier, 15.8 points above the release line, Investor, 16.4 points above it, and Eastlake legacy, 17.4 points below the top-up line.

## Alternative Answers / Paths

Valid routes, each with the other two estimates as above; every one files the same six actions.

1. Principal-and-interest default rate with no split by repayment habit: Variable owner-occupier 1.513 per cent, inside its range of 1.426 to 1.515.
2. Principal-and-interest default rate with redraws left out: Variable owner-occupier 1.445 per cent, inside its range of 1.426 to 1.515.
3. Interest-only default rate with a table of step-up band by months since conversion: Investor 5.337 per cent, inside its range of 4.694 to 5.338.
4. Interest-only default rate with every rate fitted on 2023 to 2026: Investor 4.750 per cent, inside its range of 4.694 to 5.338.
5. Loss given default with the sale ratio by book: Eastlake legacy 2.924 per cent, inside its range of 2.923 to 3.298.
6. Loss given default with the spread read from a table by years since valuation: Eastlake legacy 3.298 per cent, inside its range of 2.923 to 3.298.

Tempting wrong approaches.

1. Each estimate read off its own history (cohort default rates by grade and arrears status, the interest-only line by conversion state, the loss record by region and loan-to-value band): Variable owner-occupier 2.488, Investor 2.503 and Eastlake legacy 1.941 per cent, filing a top up on Variable owner-occupier and releases on Investor and Eastlake legacy. Ruled out by three data checks: the roll expects 90.7 of 148 first misses in advance to reach 90 days past due, 38 did; 109 stops against 9.2 expected at step-ups of 0.50 and over; repeat valuations stray 0.0182 under three years apart, 0.1202 at eleven and over.
2. Conversions followed month by month with one effect whatever the step-up, or one sale spread for every valuation age: Investor 75.0 per cent of carried, a release, or Eastlake legacy 69.0 per cent of carried, a release. Ruled out by the same data checks: 133 stops against 35.8 expected under a 0.25 step-up and 109 against 9.2 at 0.50 and over, and the stray table above.
