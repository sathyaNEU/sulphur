# task34: which lending books move to lifetime expected-loss measurement at 31 December 2026

## Tags

**Domain:** Banking, Credit & Financial Risk (expected credit loss and allowance modeling).
**Task type:** which books move to lifetime measurement under a filed staging test. **Analysis type:** Forecasting.

## Final Recommendation

Move the Eastern district, Agri services and Online personal books to lifetime measurement at 31 December 2026, and keep the Northern district, Trade business and Green books on twelve months. Reading each flood as a level shift and the dollar through one sensitivity per book would move the Northern district and Online personal books instead, but the Northern district's own 2023 flood shows the excess building for a year and a half and then fading, so the Eastern district's February 2026 flood is still rising into 2027 while the Northern excess is nearly spent, and the 2026 rise in the dollar reaches Agri services through its exporters' own foreign-currency trade, which one book-wide sensitivity averages away against the importers. In 2027 the Eastern district defaults at 5.34 per cent of its performing balance against its line of 4.14, the Northern district at 3.16 against 3.68, and Agri services at 3.31 against 2.82.

## Supplementary Questions

### book_staging_2026-12-31.csv
One row per book: the 2027 default rate with its range, the approval rate, the line at one and a half times it, and the decision.

1. Each book's default rate for calendar 2027, per cent of the balance its loans performing at 31 December 2026 owe:
   a. Eastern district 5.34 per cent (band 5.05 to 5.78).
   b. Northern district 3.16 per cent (band 3.07 to 3.55).
   c. Trade business 3.83 per cent (band 3.72 to 3.99).
   d. Agri services 3.31 per cent (band 3.21 to 3.51).
   e. Green 3.12 per cent (band 2.98 to 3.43).
   f. Online personal 3.78 per cent (band 3.60 to 3.89).

### lifetime_staging_review_2026-12-31.xlsx
Opens on the books that move, with a chart of each book's 2027 rate and range against its line; then the district books, the business books, the young books, the routes set aside and the definitions.

## Step-by-Step

**Independent step 1: the 2027 default rate of the two district books**
1. From `loan_month_ledger_2019_2026.csv` (3,763,868 rows; dates in day-month-year and one-letter statuses before the April 2021 migration; the 7,668 reversal re-run rows set aside, the month-end row kept) joined to `loan_register.csv` (the 1,321 loans moved to a new number followed under their first number, CRP-07 section 3.5): 51,485 loans performing at 31 December 2026, NZD 749.4 million, and 3,709,416 loan-months at risk from January 2019 with 9,475 defaults (90 days past due or written off, CRP-07 section 3.1).
2. `civil_defence_declarations_2019_2026.csv` with `branch_network.csv` places the Northern district's flood in January 2023 (Whangarei, Far North and Kaipara declared on 10 and 11 January) and the Eastern district's in February 2026 (all five of its areas declared on 5 and 6 February). A Poisson hazard on book, grade, three-month age bins and calendar year, fitted on every loan-month outside both floods (the bank-wide model, which also carries the business borrowers' dollar term), gives each month's expected defaults; observed over expected by months since the Northern flood runs 1.81 in months 0 to 2, peaks at 3.08 in months 18 to 20 and is back to 1.34 by months 45 to 47, while the Eastern flood's months 0 to 10 run 1.68.
3. The quick read takes each flood as a level shift from its month, held through 2027: Eastern district 3.91 per cent, under its line of 4.14, and Northern district 5.24, over its 3.68. The Northern flood's own months refute it: observed over expected in months 11 to 22 (2.34) stands well above months 0 to 10 (1.67) and then fades, so a level read on the Eastern flood's first eleven months understates the months 11 to 22 that 2027 holds, and a level over all of the Northern flood's months overstates its months 48 to 59.
4. Took the Northern profile by months since its flood, smoothed over three months, scaled on the Eastern flood's months 0 to 10 by the ratio of excess defaults to the profile's (0.979), and carried it through each Eastern loan's months in 2027 (hazard 1.61 to 3.07 times the base); the Northern excess was fitted log-linearly from its peak (half-life 8.2 months) and carried a year, with early repayment competing and maturity ending each loan's exposure.
5. Result: 2027 default rate, Eastern district 5.34 per cent (band 5.05 to 5.78); Northern district 3.16 per cent (band 3.07 to 3.55).

**Independent step 2: the 2027 default rate of the two business books**
1. From `business_relationship_summary_quarterly.csv` (875,842 rows, 48,666 customers, 2016-Q4 to 2026-Q4), each business borrower's net foreign-currency share over the last four quarters of its summary: foreign-currency receipts over all receipts less foreign-currency payments over all payments, joined to `loan_register.csv` by customer_no. Weighted by performing balance, Agri services' borrowers lean to foreign-currency earnings (0.156) and Trade business's are balanced (0.004); the register's ANZSIC class follows the share's sign only loosely.
2. `trade_weighted_index_2000_2026.csv` falls about a tenth through 2021, recovers part of it in 2023 and rises 15.9 per cent between February and September 2026, to 80.33 in December, where the policy holds it (CRP-07 section 4.4).
3. The quick read fits one sensitivity to the index's move per book: Trade business 3.26 per cent and Agri services 2.43, both under their lines. The 2022 record refutes it: in the year after the 2021 fall, importers (net share under minus 0.4) defaulted at 2.783 times the rate of exporters (over 0.4) per loan-month at risk in 2022; one book-wide sensitivity predicts 1.054, a fit on each borrower's share 2.930.
4. Fitted the hazard on book, grade, three-month age bins and calendar year with each borrower's share times the index's log move from 18 to 6 months back (8.60 per unit); a likelihood-ratio test admits the moves from 18 to 6 and 19 to 6 months back and refuses the other windows tried by 2.0 to 15.5 in log-likelihood. Each borrower carried through its months in 2027 with the index held at December 2026, early repayment competing, maturity ending exposure.
5. Result: 2027 default rate, Trade business 3.83 per cent (band 3.72 to 3.99); Agri services 3.31 per cent (band 3.21 to 3.51).

**Independent step 3: the 2027 default rate of the two young books**
1. `loan_register.csv` shows Green first written in September 2025 and Online personal in January 2025, so the loans performing at 31 December 2026 reach 27 months of age in 2027 in Green and 35 in Online personal, while their own record stops at 15 and 23 months (the ledger and the register read as the policy defines default and performing, CRP-07 sections 3.1 and 3.2).
2. The quick read takes each book's own 2026 default rate on its December 2025 balance: Green 2.82 per cent, Online personal 3.15, under its line of 3.32. In 2026 these loans were mostly under a year old, and the bank's other books show the hazard rising with age to 2.03 times its first three months at 12 to 14 months before it settles.
3. Took the age curve from a Poisson hazard on book, grade, three-month age bins and calendar year over every loan-month outside the two district floods (the bank-wide model, the business borrowers' dollar term included), and carried each young loan through its own 2027 ages with 2026's calendar conditions held, early repayment competing.
4. Result: 2027 default rate, Green 3.12 per cent (band 2.98 to 3.43); Online personal 3.78 per cent (band 3.60 to 3.89).

**Combine**
1. Each book against one and a half times its balance-weighted approval rate (CRP-07 section 4.2): Eastern district 5.34 against 4.14 (moves); Northern district 3.16 against 3.68 (stays); Trade business 3.83 against 4.30 (stays); Agri services 3.31 against 2.82 (moves); Green 3.12 against 4.26 (stays); Online personal 3.78 against 3.32 (moves).
2. With the district books read as level shifts the set is Northern district, Agri services and Online personal; with one sensitivity to the dollar per book, Eastern district and Online personal; with both, Northern district and Online personal; with each book's own 2026 rate, Northern district.
3. All 83 defensible forms of the three estimates, each with the other two at the review's figures, move the same three books; the nearest any comes to its line is Northern district at 3.55 against 3.68.

## Alternative Answers / Paths

Valid routes:
1. The district books with the Northern profile smoothed over one, three or five months, scaled on the Eastern months by ratio of sums or least squares, from month 0 or 3, the Northern excess fitted from month 18 or 24 (half-lives 7.4 to 10.0 months), on the bank-wide base with or without the business borrowers' dollar term: Eastern district 5.05 to 5.78, Northern district 3.12 to 3.36 per cent; the same books move.
2. The Northern excess as an exponential decay fitted by likelihood or weighted least squares from any peak month from 17 to 30, decaying to a floor, or carried on 2026's straight-line trend in observed over expected: Northern district 3.11 to 3.55 per cent; the Northern district stays.
3. The business books at any window the likelihood test admits, shares over four or eight quarters, log or simple moves, age bins of two, three or six months, the fit from 2019, 2020 or 2021: Trade business 3.80 to 3.99, Agri services 3.28 to 3.51 per cent; the same books move.
4. The young books with age bins of two to six months, 2026 or the mean of 2025 and 2026 held, the curve from every book or from the consumer books alone, or each young book's own slope on the age curve fitted on its own months: Green 2.98 to 3.43, Online personal 3.60 to 3.83 per cent; the same books move.
Tempting wrong approaches:
1. Each flood as a level shift from its month, held through 2027: Eastern district 3.91 per cent (stays) and Northern district 5.24 (moves); the set becomes Northern district, Agri services and Online personal. Ruled out by the Northern flood's own months in the ledger: observed over expected in months 11 to 22 (2.34) stands well above months 0 to 10 (1.67) and falls to 1.34 by months 45 to 47.
2. One sensitivity to the dollar per book: Agri services 2.43 per cent (stays), Trade business 3.26; the set becomes Eastern district and Online personal. Ruled out by the 2022 data check: importers defaulted at 2.783 times exporters after the 2021 fall, where the book-level fit predicts 1.054 and the borrower-level fit 2.930.
