# task34: which lending book takes the 2027 growth allowance

## Tags

**Domain:** Banking, Credit & Financial Risk (expected credit loss and allowance modeling).
**Task type:** which lending book takes a year's growth allowance under a filed return-on-capital rule. **Analysis type:** Forecasting.

## Final Recommendation

Give the 2027 growth allowance to Agriculture, not to Personal loans, Commercial real estate or Vehicle and equipment. Personal loans leads only when its 2027 default rate is read off the trigger history, Commercial real estate only when its collateral is valued on the appraisal index as booked, and Vehicle and equipment only when the small books' asset correlations are read off the raw spread of their default rates; with the 2026 trigger counts, the collateral at market value and the correlations net of counting noise, Agriculture earns the most in 2027 per dollar of credit capital.

## Supplementary Questions

### growth_allowance_2027.xlsx
Opens on the allocation (the book that takes the allowance and each book's return with its inputs), then the consumer books' 2027 default rates, the collateral at market value, the asset correlations, the routes set aside, and notes.

1. Share of the personal and vehicle books' loans performing at 31 December 2026 that default during 2027, per cent:
   a. Personal loans 6.41 per cent (band 6.22 to 6.61).
   b. Vehicle and equipment 1.46 per cent (band 1.41 to 1.56).
2. Commercial real estate at today's market value:
   a. Loss per dollar of balance on a default, 8.24 per cent of balance (band 7.91 to 8.48).
   b. Move in local office market value since the end of 2022, -32.8 per cent (band -33.7 to -31.8).
3. Asset correlation, per cent:
   a. Agriculture 2.52 per cent (band 1.95 to 2.61).
   b. Commercial real estate 4.04 per cent (band 3.68 to 4.20).

### book_raroc_2027.csv
One row per book for the planning system: net margin, 2027 default rate, loss given default, expected credit loss, long-run default rate, asset correlation, credit capital, the return on credit capital and the allowance flag.

## Step-by-Step

**Independent step 1: the share of the personal and vehicle books' performing loans that default during 2027**
1. `trigger_panel_2016_2026.csv` holds 159,893 rows; 70 rows a renewal re-keyed are marked superseded and come out, the snapshot dated 4 January 2021 is December 2020's, and Auto and Vehicle and equipment are one book. That leaves the December snapshots 2016 to 2025 with their twelve-month outcomes (81,486 personal and 61,337 vehicle loan-snapshots) and the December 2026 snapshot of 9,400 personal and 7,600 vehicle loans with their four triggers and no outcome yet.
2. The quick read carries the 2026 realized rate (Personal 0.50, Vehicle 2.40 per cent); a logit on the four triggers fitted on 2016 to 2025 and applied to the 2026 patterns files 3.14 and 1.71 per cent, and it passes its own out-of-time check (fitted to 2024, it expects 154.2 personal defaults in 2025 against 44). Both read the history's share of loans heading for default into 2026, when the 2026 trigger counts say the share moved.
3. Holding each class's trigger rates at the history's and fitting only the 2026 share by EM on the 2026 pattern counts gives 4.43 and 0.85 per cent, but the 2026 counts reject holding them: freeing one trigger's two class rates at a time raises the 2026 log-likelihood by a likelihood-ratio statistic of 204.2 (dishonoured payment), 7.6, 21.4 and 28.2 for Personal loans and 40.7, 9.8, 1.3 and 9.5 for Vehicle and equipment, against 5.99 at 5 per cent on two parameters.
4. Freed the triggers in turn, each the one whose freeing raises the likelihood most while the statistic clears 5.99 (Personal loans: dishonoured payment; Vehicle and equipment: dishonoured payment), and fitted the 2026 share by EM with those triggers' class rates estimated on the 2026 counts and the other triggers' rates held at the 2016 to 2025 history's, the triggers independent within each class.
5. Result: share of the performing loans that default during 2027, Personal loans 6.41 per cent (band 6.22 to 6.61) and Vehicle and equipment 1.46 per cent (band 1.41 to 1.56).

**Independent step 2: commercial real estate loss on default and the local office move at market value**
1. `collateral_tape_2026-12-31.csv` holds 1,500 loans (640 commercial, 860 agricultural), each with its security's last full appraisal date and value and its balance at 31 December 2026; 200 dates written before the 2019 system change are day/month/year, and the 82 desk reviews record no new value, so each loan's value dates from its last full appraisal. `regional_appraisal_indices_2006_2026.csv` gives the region's appraisal-based index by property type; `national_property_indices_2006_2026.csv` the national appraisal-based and transaction-based indices and the Prairie farmland appraisal and sale-price series (1 revised period, latest release kept).
2. Indexed on the regional appraisal index as booked, the commercial loss is 6.09 per cent and local office values moved -22.2 per cent since 2022Q4. Appraisal indices trail the market, but the repairs that come first do not fit: the national transaction-over-appraisal gap carried onto the local index gives 6.84 and -27.6, because the national office market fell far less than the local one; the textbook reverse filter, which reads the smoothing off the index's own first-order autocorrelation (0.068), gives 13.05 and -41.9, because true values here carry momentum of their own and the filter takes it for smoothing.
3. The national pair identifies the smoothing: each quarter the appraisal-based index moves a share of the way to the transaction-based one, fitted on the log levels 2006 to 2026 pooled over office, retail and industrial (0.128 of the gap a quarter; farmland 0.215 on the Prairie pair from 2012, when it turns quarterly). Unsmoothed the regional index at that share: each quarter's market level is the appraisal level less the carried part of the last quarter's, divided by the share.
4. Each loan's market value is its appraised value moved by the unsmoothed index from its appraisal quarter to 2026Q4; the loss is the balance less 94 per cent of that value where positive, plus 6 per cent of the balance for the workout, summed over the book and divided by the book's balance (Growth Framework 4.4 and 4.5).
5. Result: commercial real estate loss per dollar of balance on a default, 8.24 per cent (band 7.91 to 8.48); local office market value -32.8 per cent since the end of 2022 (band -33.7 to -31.8).

**Independent step 3: the agriculture and commercial real estate books' asset correlations**
1. `default_record_1990_2026.csv` holds 187 rows: an annual row per book and year 1990 to 2026 (Auto and Vehicle and equipment one book) and 2 transfer rows already counted inside the annual rows. Agriculture has 9,997 loan-years and 122 defaults, Commercial real estate 8,803 and 135; the long-run default rates are 1.22 and 1.53 per cent.
2. The field's fit reads each year's default rate as the book's conditional rate and takes the correlation from their spread on the probit scale: Agriculture 5.72 and Commercial real estate 7.29 per cent. In the early years these books held a few dozen loans, and most of that spread is counting noise: Agriculture has 7.0 years with no default, which the golden's model expects about 8.0 times and a model that reads the rates as the book's own expects none.
3. Fitted the one-factor model to the counts themselves: each year's defaults binomial on its loans at a rate set by the long-run threshold and the year's common factor, the factor standard normal, integrated by 20-node adaptive Gauss-Hermite quadrature and maximized over the threshold and the factor loading.
4. Result: asset correlation, Agriculture 2.52 per cent (band 1.95 to 2.61) and Commercial real estate 4.04 per cent (band 3.68 to 4.20).

**Combine**
1. Each book's return is its net margin less its 2027 default rate times its loss given default, over its loss given default times the 99.9th percentile one-factor rate less its long-run rate (Growth Framework 3.2, 4.9 to 4.11), the filed figures for the other books: Agriculture 0.602 (net margin 0.1671, expected loss 0.075, credit capital 0.153 per cent of balance); Vehicle and equipment 0.515 (net margin 1.8009, expected loss 0.670, credit capital 2.197 per cent of balance); Commercial real estate 0.512 (net margin 0.3031, expected loss 0.124, credit capital 0.351 per cent of balance); Personal loans 0.360 (net margin 6.0865, expected loss 4.618, credit capital 4.074 per cent of balance); Residential mortgages 0.339 (net margin 0.3088, expected loss 0.070, credit capital 0.703 per cent of balance).
2. Each step left out: the history's trigger rates held give Personal loans 0.711; the regional index's national gap gives Commercial real estate 0.689; the Vasicek fit to the rates gives Vehicle and equipment 0.481. Any two left out, or all three, hand the allowance to another book too.
3. Every variant in the Alternative Answers files Agriculture. The thinnest margin is Agriculture over Vehicle and equipment, 0.087; the nearest any variant comes is 0.062.

## Alternative Answers / Paths

Valid routes:
1. The consumer books' 2027 share from cell-level class patterns instead of independent triggers, a 2019 to 2025 or 2021 to 2025 history, or the moved trigger left out of the fit: Personal loans 6.37 to 6.60, Vehicle and equipment 1.43 to 1.56 per cent (the moved trigger left out: 6.42 and 1.54); same book.
2. The smoothing share per sector, from 2010, 2014 or 2018, or with the transaction index averaged over two quarters: commercial loss 7.91 to 8.27 per cent, office move -32.8 to -31.8 per cent; same book.
3. The correlation by 10 or 40 nodes, a Laplace or Monte Carlo integral, the mean held at the pooled rate, logit or complementary log-log links, beta-binomial, moments net of binomial variance, or a variational Bayes fit at a flat prior: Agriculture 1.95 to 2.61, Commercial real estate 3.68 to 4.20 per cent; same book.

Tempting wrong approaches:
1. The consumer books' 2027 rate read off the history: the logit on the triggers (Personal loans 3.14 per cent) or label shift with every class rate held (4.43 per cent). Personal loans then returns 0.905 or 0.711 and takes the allowance. The 2026 counts rule it out: holding the dishonoured-payment trigger's class rates fails the likelihood-ratio test at 204.2 against 5.99.
2. The collateral on the booked or gap-adjusted index (commercial loss 6.09 or 6.84 per cent, Commercial real estate takes the allowance at 0.689) or the correlations from the rates' spread (Agriculture 5.72 per cent, Vehicle and equipment takes it at 0.481). The data rule them out: the national office market fell far less than the local one, so its gap understates the local smoothing, and Agriculture's 7.0 years with no default cannot occur if its rates are read as its own.
