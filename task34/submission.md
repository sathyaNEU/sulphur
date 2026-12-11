# task34: which lending book takes the 2027 growth allowance

## Tags

**Domain:** Banking, Credit & Financial Risk (expected credit loss and allowance modeling).
**Task type:** which lending book takes a year's growth allowance under a filed return-on-capital rule. **Analysis type:** Forecasting.

## Final Recommendation

Give the 2027 growth allowance to Agriculture, not to Personal loans, Commercial real estate or Vehicle and equipment. Personal loans leads only when its 2027 default rate is read off the trigger history, Commercial real estate only when its collateral is valued on the appraisal index as booked or with the national gap carried onto it, and Vehicle and equipment only when the asset correlations are read off the spread of the books' annual default rates; with the 2026 trigger counts, the collateral at market value and the correlations net of counting noise, Agriculture earns the most in 2027 per dollar of credit capital.

## Supplementary Questions

### growth_allowance_2027.xlsx
Opens on the allocation (the book that takes the allowance and each book's return with its inputs), then the consumer books' 2027 default rates, the collateral at market value, the asset correlations, the routes set aside, and notes.

1. Share of the personal and vehicle books' loans performing at 31 December 2026 that default during 2027, per cent:
   a. Personal loans 6.75 per cent (band 6.55 to 7.28).
   b. Vehicle and equipment 1.53 per cent (band 1.43 to 1.57).
2. Commercial real estate at today's market value:
   a. Loss per dollar of balance on a default, 8.21 per cent of balance (band 7.83 to 8.45).
   b. Move in local office market value since the end of 2022, -32.8 per cent (band -33.7 to -31.8).
3. Asset correlation, per cent:
   a. Agriculture 2.58 per cent (band 2.35 to 2.65).
   b. Commercial real estate 4.06 per cent (band 3.70 to 4.23).

### book_raroc_2027.csv
One row per book for the planning system: net margin, 2027 default rate, loss given default, expected credit loss, long-run default rate, asset correlation, credit capital, the return on credit capital and the allowance flag.

## Step-by-Step

**Independent step 1: the share of the personal and vehicle books' performing loans that default during 2027**
1. `trigger_panel_2016_2026.csv` holds 159,894 rows; 71 rows a renewal re-keyed are marked superseded and come out, and the snapshot dated 4 January 2021 is December 2020's. That leaves the December snapshots 2016 to 2025 with their twelve-month outcomes (81,509 personal and 61,319 vehicle loan-snapshots) and the December 2026 snapshot of 9,412 personal and 7,583 vehicle loans with their four triggers and no outcome yet.
2. The quick read carries the latest realized rate, the December 2025 snapshot's (Personal 0.50, Vehicle 2.39 per cent); a logit on the four triggers fitted on the 2016 to 2025 snapshots and applied to the 2026 patterns files 3.25 and 1.71 per cent, and its own out-of-time check already shows the trouble: fitted to the 2016 to 2024 snapshots, it expects 148.8 personal defaults from the December 2025 snapshot against 44, because it carries the history's share of loans heading for default into a year whose share was different. Both carry the history's share of loans heading for default into 2026, when the 2026 trigger counts say the share moved.
3. Holding each class's trigger rates at the history's and fitting only the 2026 share by EM on the 2026 pattern counts gives 4.60 and 0.76 per cent, but the 2026 counts reject holding them: freeing one trigger's two class rates at a time raises twice the 2026 log-likelihood by 263.5 (dishonoured payment), 8.2 (over limit), 35.5 (delinquent elsewhere) and 20.5 (deferral request) for Personal loans and by 45.5, 9.2, 10.0 and 0.7 for Vehicle and equipment.
4. Freed the triggers in turn, each the one whose freeing raises the likelihood most, while the gain clears the information criterion on the loans in the December 2026 snapshot (2 ln N: 18.30 for Personal loans, 17.87 for Vehicle and equipment), not the 5 per cent chi-square (5.99), because the history's class rates are themselves estimates: tested against the other nine years, each December 2016 to 2025 would have a trigger freed in 5 of 10 personal and 2 of 10 vehicle years at 5.99, years in which nothing moved, and in none at the criterion (the largest single-trigger gain in any of them 12.3). The criterion frees dishonoured payment in both books and nothing after it; the 5 per cent chi-square would go on to free payment deferral request in both books, filing Personal loans at 6.88 and Vehicle and equipment at 2.22 per cent. Fitted the 2026 share by EM with the freed triggers' class rates estimated on the 2026 counts and the other triggers' rates held at the 2016 to 2025 history's, the triggers independent within each class.
5. Result: share of the performing loans that default during 2027, Personal loans 6.75 per cent (band 6.55 to 7.28) and Vehicle and equipment 1.53 per cent (band 1.43 to 1.57).

**Independent step 2: commercial real estate loss on default and the local office move at market value**
1. `collateral_tape_2026-12-31.csv` holds 1,490 loans (637 commercial, 853 agricultural), each with its security's last full appraisal date and value and its balance at 31 December 2026; 210 dates written before the 2019 system change are day/month/year, and the 80 desk reviews record no new value, so each loan's value dates from its last full appraisal. `regional_appraisal_indices_2006_2026.csv` gives the region's appraisal-based index by property type; `national_property_indices_2006_2026.csv` the national appraisal-based and transaction-based indices and the Prairie farmland appraisal and sale-price series (1 revised period, latest release kept).
2. Indexed on the regional appraisal index as booked, the commercial loss is 6.08 per cent and local office values moved -22.2 per cent since 2022Q4. Appraisal indices trail the market, but the repairs that come first do not fit: the national transaction-over-appraisal gap carried onto the local index gives 6.78 and -27.6, because the national office market fell far less than the local one; the textbook reverse filter, which takes the smoothing share as one less the index's own first-order autocorrelation (a share of 0.068 a quarter), gives 13.00 and -41.9, because true values here carry momentum of their own and the filter takes it for smoothing.
3. The national pair identifies the smoothing: each quarter the appraisal-based index moves a share of the way to the transaction-based one, fitted on the log levels 2006 to 2026 pooled over office, retail and industrial (0.128 of the gap a quarter; farmland 0.215 on the Prairie pair from 2012, when it turns quarterly). Unsmoothed the regional index at that share: each quarter's market level is the appraisal level less the carried part of the last quarter's, divided by the share.
4. Each loan's market value is its appraised value moved by the unsmoothed index from its appraisal quarter to 2026Q4; the loss is the balance less 94 per cent of that value where positive (the 6 per cent sale cost taken off), plus 6 per cent of the balance for the workout, summed over the book and divided by the book's balance (Growth Framework sections 4.4 and 4.5).
5. Result: commercial real estate loss per dollar of balance on a default, 8.21 per cent (band 7.83 to 8.45); local office market value -32.8 per cent since the end of 2022 (band -33.7 to -31.8).

**Independent step 3: the agriculture and commercial real estate books' asset correlations**
1. `default_record_1990_2026.csv` holds 187 rows: an annual row per book and year 1990 to 2026 (Auto and Vehicle and equipment one book) and 2 transfer rows already counted inside the annual rows. Agriculture has 14,113 loan-years and 184 defaults, Commercial real estate 8,736 and 135; the long-run default rates are 1.30 and 1.55 per cent.
2. The field's fit reads each year's default rate as the book's conditional rate and takes the correlation from their spread on the probit scale: Agriculture 5.58 and Commercial real estate 7.30 per cent. Most of that spread is counting noise: from 1990 to 2007 Agriculture held 204 loans a year on average and its annual rates spread 0.78 points, where binomial counting alone at that size gives 0.80; Commercial real estate held 90 and spread 1.41 points against 1.30. Commercial real estate also has 8 years with no default and Agriculture 1, which a model that reads each year's rate as the book's own cannot produce; the binomial model fitted below expects 6.98 and 2.65.
3. Fitted the one-factor model to the counts themselves: each year's defaults binomial on its loans at a rate set by the long-run threshold and the year's common factor, the factor standard normal, integrated by 20-node adaptive Gauss-Hermite quadrature and maximized over the threshold and the factor loading.
4. Result: asset correlation, Agriculture 2.58 per cent (band 2.35 to 2.65) and Commercial real estate 4.06 per cent (band 3.70 to 4.23).

**Combine**
1. Each book's return is its net margin less its 2027 default rate times its loss given default, over its loss given default times the one-factor default rate of the book's worst year in a thousand less its long-run rate (Growth Framework section 3.2 and the capital clauses of section 4), the filed figures for the other books: Agriculture 0.602 (net margin 0.1733, expected loss 0.075, credit capital 0.163 per cent of balance); Vehicle and equipment 0.515 (net margin 1.7852, expected loss 0.703, credit capital 2.102 per cent of balance); Commercial real estate 0.511 (net margin 0.3036, expected loss 0.123, credit capital 0.353 per cent of balance); Personal loans 0.360 (net margin 6.3355, expected loss 4.861, credit capital 4.092 per cent of balance); Residential mortgages 0.339 (net margin 0.3002, expected loss 0.070, credit capital 0.678 per cent of balance).
2. Each step left out: the history's trigger rates held give Personal loans 0.738; the regional index's national gap gives Commercial real estate 0.693; the Vasicek fit to the rates gives Vehicle and equipment 0.478. Any two left out, or all three, hand the allowance to another book too.
3. Every variant in the Alternative Answers files Agriculture. The thinnest margin is Agriculture over Vehicle and equipment, 0.087; the nearest any variant comes is 0.046.

## Alternative Answers / Paths

Valid routes:
1. The consumer books' 2027 share from the class pattern cells instead of independent triggers (with or without light smoothing of the cells), a 2016 to 2024, 2019 to 2025 or 2021 to 2025 history, the moved trigger left out of the fit, or the trigger logit's posteriors re-weighted to the 2026 share with the moved trigger left out (with or without interactions): Personal loans 6.63 to 7.28, Vehicle and equipment 1.43 to 1.56 per cent (the moved trigger left out: 6.68 and 1.53); same book.
2. The smoothing share fitted on one or two of the three sectors, from 2010, 2014 or 2018, with the transaction index averaged over two quarters, or each sector's own national pair applied to its own regional index: commercial loss 7.83 to 8.24 per cent, office move -32.8 to -31.8 per cent; same book.
3. The correlation by 10 or 40 nodes, a Laplace approximation or importance sampling, the mean held at the pooled rate, logit or complementary log-log links, beta-binomial, loan-weighted moments net of binomial variance (at the pooled or the fitted mean), or a variational Bayes fit at a flat prior: Agriculture 2.35 to 2.65, Commercial real estate 3.70 to 4.23 per cent; same book.

Tempting wrong approaches:
1. The consumer books' 2027 rate read off the history, the other steps as above: the logit on the triggers (Personal loans 3.25 per cent, a return of 0.976) or label shift with every class rate held (4.60 per cent, 0.738). Personal loans then takes the allowance. A data check on the 2026 counts rules it out: freeing the dishonoured-payment trigger's class rates raises twice the log-likelihood by 263.5, against a criterion of 18.30 and a largest gain of 12.3 in any history year where nothing moved.
2. The commercial collateral on the booked index (loss 6.08 per cent, Commercial real estate returns 0.812 and takes the allowance) or with the national gap carried onto it (6.78 per cent, 0.693); or the asset correlations read off the spread of the annual rates (Agriculture 5.58 per cent, Vehicle and equipment takes the allowance at 0.478). A data check rules them out: the national office market fell far less than the local one, so its gap understates the local smoothing, and Commercial real estate's 8 years with no default cannot occur if each year's rate is read as the book's own.
