# task34: which lending books move to lifetime expected-loss measurement at 31 December 2026

## Tags

**Domain:** Banking, Credit & Financial Risk (expected credit loss and allowance modeling).
**Task type:** which books move to lifetime measurement under a filed staging test. **Analysis type:** Forecasting.

## Final Recommendation

Move the Eastern district, Agri services and Online personal books to lifetime measurement at 31 December 2026, and keep the Northern district, Trade business and Green books on twelve months. Reading each flood as a level shift and the dollar through one sensitivity per book would move the Northern district and Online personal books instead, but the Northern district's own 2023 flood shows the excess building for a year and a half and then fading, so the Eastern district's February 2026 flood is still rising into 2027 while the Northern excess is nearly spent, and the 2026 rise in the dollar reaches Agri services through its exporters' own foreign-currency trade, which one book-wide sensitivity averages away against the importers. In 2027 the Eastern district defaults at 5.42 per cent of its performing balance against its line of 4.14, the Northern district at 3.35 against 3.98, and Agri services at 3.32 against 2.82.

## Supplementary Questions

### book_staging_2026-12-31.csv
One row per book: the 2027 default rate with its range, the approval rate, the line at one and a half times it, and the decision.

1. Each book's default rate for calendar 2027, per cent of the balance its loans performing at 31 December 2026 owe:
   a. Eastern district 5.42 per cent (band 5.10 to 5.66).
   b. Northern district 3.35 per cent (band 3.07 to 3.55).
   c. Trade business 3.86 per cent (band 3.74 to 4.01).
   d. Agri services 3.32 per cent (band 3.17 to 3.52).
   e. Green 3.22 per cent (band 3.06 to 3.88).
   f. Online personal 3.65 per cent (band 3.52 to 3.76).

### lifetime_staging_review_2026-12-31.xlsx
Opens on the books that move, with a chart of each book's 2027 rate and range against its line; then the district books, the business books, the young books, the routes set aside and the definitions.

## Step-by-Step

**Independent step 1: the 2027 default rate of the two district books**
1. From `loan_month_ledger_2019_2026.csv` (6,855,817 rows; dates in day-month-year and one-letter statuses before the April 2021 migration; the first row of each loan-month kept and the 14,223 reversal re-run rows that repeat it set aside, the two never differing on default) joined to `loan_register.csv` (the 2,403 loans moved to a new number followed under their first number, CRP-07 section 3.5): 96,420 loans performing at 31 December 2026, NZD 1383.6 million, and 6,743,613 loan-months at risk from January 2019 with 19,782 defaults (90 days past due or written off, CRP-07 section 3.1).
2. `civil_defence_declarations_2019_2026.csv` with `branch_network.csv` places the Northern district's flood in January 2023 (Whangarei, Far North and Kaipara declared on 10 and 11 January) and the Eastern district's in February 2026 (all five of its areas declared on 5 and 6 February). A Poisson hazard on book, grade, three-month age bins and calendar year, fitted on every loan-month outside both floods (the bank-wide model, which also carries the business borrowers' dollar term), gives each month's expected defaults; observed over expected by months since the Northern flood runs 1.82 in months 0 to 2, peaks at 3.32 in months 18 to 20 and is back to 1.33 by months 45 to 47, while the Eastern flood's months 0 to 10 run 1.69.
3. The quick read takes each flood as a level shift from its month, held through 2027: Eastern district 3.93 per cent, under its line of 4.14, and Northern district 5.90, over its 3.98. The Northern flood's own months refute it: observed over expected in months 11 to 22 (2.69) stands well above months 0 to 10 (1.84) and then fades, so a level read on the Eastern flood's first eleven months understates the months 11 to 22 that 2027 holds, and a level over all of the Northern flood's months overstates its months 48 to 59. Holding the Northern excess at its 2026 level instead gives 4.10, over its line, and 2026's own quarters refute that too, falling from 1.55 to 1.33 (the slope's p 0.003).
4. Took the Northern profile by months since its flood, smoothed over three months, scaled on the Eastern flood's months 0 to 10 by the ratio of excess defaults to the profile's (0.804), and carried it through each Eastern loan's months in 2027 (hazard 1.63 to 3.06 times the base). The Northern excess, smoothed over three months, was fitted as an exponential decay from month 18 by least squares on its log, each month weighted by its expected defaults (half-life 8.5 months; a floor of 0.30 under it is refused from the peak, likelihood ratio 12.7), and carried a year, with early repayment competing and maturity ending each loan's exposure.
5. Result: 2027 default rate, Eastern district 5.42 per cent (band 5.10 to 5.66); Northern district 3.35 per cent (band 3.07 to 3.55).

**Independent step 2: the 2027 default rate of the two business books**
1. From `business_relationship_summary_quarterly.csv` (1,306,937 rows, 72,624 customers, 2016-Q4 to 2026-Q4), each business borrower's net foreign-currency share over the last four quarters of its summary: foreign-currency receipts over all receipts less foreign-currency payments over all payments, joined to `loan_register.csv` by customer_no. Weighted by performing balance, Agri services' borrowers lean to foreign-currency earnings (0.158) and Trade business's are balanced (0.008); the register's ANZSIC class follows the share's sign only loosely.
2. `trade_weighted_index_2000_2026.csv` falls about a tenth through 2021, recovers part of it in 2023 and rises 15.9 per cent between February and September 2026, to 80.33 in December, where the policy holds it (CRP-07 section 4.4).
3. The quick read fits one sensitivity to the index's move per book: Trade business 3.30 per cent and Agri services 2.25, both under their lines. The 2022 record refutes it: in the year after the 2021 fall, importers (net share under minus 0.4) defaulted at 2.924 times the rate of exporters (over 0.4) per loan-month at risk in 2022; one book-wide sensitivity predicts 1.046, a fit on each borrower's share 2.987.
4. Fitted the hazard on book, grade, three-month age bins and calendar year with each borrower's share times the index's log move from 18 to 6 months back (8.72 per unit; loan-month cells by book, grade, age bin, month and share to the nearest tenth, each cell at its loans' mean share); a likelihood-ratio test over 22 windows admits the moves from 18 to 6 and 18 to 5 months back and refuses the other 20 by 2.3 to 59.8 in log-likelihood. Each borrower carried through its months in 2027 with the index held at December 2026, early repayment competing, maturity ending exposure.
5. Result: 2027 default rate, Trade business 3.86 per cent (band 3.74 to 4.01); Agri services 3.32 per cent (band 3.17 to 3.52).

**Independent step 3: the 2027 default rate of the two young books**
1. `loan_register.csv` shows Green first written in September 2025 and Online personal in January 2025, so the loans performing at 31 December 2026 reach 27 months of age in 2027 in Green and 35 in Online personal, while their own record stops at 15 and 23 months (the ledger and the register read as the policy defines default and performing, CRP-07 sections 3.1 and 3.2).
2. The quick read takes each book's own 2026 default rate on its December 2025 balance: Green 2.82 per cent, Online personal 3.37, under its line of 3.20. In 2026 these loans were mostly under a year old, and the bank's other books show the hazard rising with age to 2.22 times its first three months at 15 to 17 months before it settles.
3. Took the age curve from a Poisson hazard on book, grade, three-month age bins and calendar year over every loan-month outside the two district floods (the bank-wide model, the business borrowers' dollar term included), and carried each young loan through its own 2027 ages with 2026's calendar conditions held, early repayment competing; Online personal's own months sit on that curve (an age tilt of its own adds nothing, likelihood-ratio p 0.66).
4. Result: 2027 default rate, Green 3.22 per cent (band 3.06 to 3.88); Online personal 3.65 per cent (band 3.52 to 3.76).

**Combine**
1. Each book against one and a half times its balance-weighted approval rate (CRP-07 section 4.2): Eastern district 5.42 against 4.14 (moves); Northern district 3.35 against 3.98 (stays); Trade business 3.86 against 4.32 (stays); Agri services 3.32 against 2.82 (moves); Green 3.22 against 4.26 (stays); Online personal 3.65 against 3.20 (moves).
2. With the district books read as level shifts the set is Northern district, Agri services and Online personal; with one sensitivity to the dollar per book, Eastern district and Online personal; with both, Northern district and Online personal; with each book's own 2026 rate, Northern district and Online personal.
3. All 114 defensible forms of the three estimates, each with the other two at the review's figures, move the same three books; the nearest any comes to its line is Trade business at 4.01 against 4.32.

## Alternative Answers / Paths

Valid routes:
1. The district books with the Northern profile smoothed over one, three or five months, scaled on the Eastern months by ratio of sums or least squares, from month 0 or 3, the Northern excess fitted from month 18 or 24 (half-lives 7.1 to 9.0 months), on the bank-wide base with or without the business borrowers' dollar term: Eastern district 5.10 to 5.66, Northern district 3.23 to 3.43 per cent; the same books move.
2. The Northern excess as an exponential decay fitted by likelihood or weighted least squares from any peak month from 17 to 30, decaying to a floor, or carried on 2026's straight-line trend in observed over expected: Northern district 3.07 to 3.55 per cent; the Northern district stays.
3. The business books at any window the likelihood test admits, shares over four or eight quarters, log or simple moves, age bins of two, three or six months, the fit from 2019, 2020 or 2021: Trade business 3.74 to 4.01, Agri services 3.17 to 3.52 per cent; the same books move.
4. The young books with age bins of two to six months, 2026 or the mean of 2025 and 2026 held, the curve from every book or from the consumer books alone, or each young book's own age tilt, age bands or power on the curve fitted on its own months: Green 3.06 to 3.88, Online personal 3.52 to 3.67 per cent; the same books move.
Tempting wrong approaches:
1. Each flood as a level shift from its month, held through 2027: Eastern district 3.93 per cent (stays) and Northern district 5.90 (moves); the set becomes Northern district, Agri services and Online personal; holding only the Northern excess at its 2026 level gives 4.10 (moves). Ruled out by the Northern flood's own months in the ledger: observed over expected in months 11 to 22 (2.69) stands well above months 0 to 10 (1.84) and falls to 1.33 by months 45 to 47, and 2026's quarters fall from 1.55 to 1.33 (the slope's p 0.003).
2. One sensitivity to the dollar per book: Agri services 2.25 per cent (stays), Trade business 3.30; the set becomes Eastern district and Online personal. Ruled out by the 2022 data check: importers defaulted at 2.924 times exporters after the 2021 fall, where the book-level fit predicts 1.046 and the borrower-level fit 2.987.
