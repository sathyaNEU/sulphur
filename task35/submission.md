# task35: covert refund reviews from the year-end no-receipt refund exception list

## Tags

**Domain:** Accounting, Audit & Compliance, forensic investigation (retail refund fraud).
**Task type:** which stores on an exception list get a covert review. **Analysis type:** Anomaly Detection.

## Final Recommendation

Commission covert refund reviews in 2027 at s117, s122 and s131, and not at s104, s140 or s153. Read as no-receipt refunds against till sales, the list puts s117, s140 and s104 on top and s122 and s131 at the bottom; but once each store's web hand-backs are fitted to the web channel's return clock rather than its till sales, its exchange refunds are netted of the sales a busy refund till rings anyway, and cancelled special-order deposits are taken out, s104, s140 and s153 are explained and s117, s122 and s131 are left with refunds no permitted kind accounts for.

## Supplementary Questions

### store_refund_bridge_2026.csv
One row per listed store: 2026 no-receipt refunds, share of the chain's web hand-backs, web hand-backs, exchange refunds, deposits paid back, what is left (thousands of pounds) and the review flag.

1. Share of the web returns handed back across all stores in 2026, per cent:
   a. s104 4.914 per cent (band 4.767 to 5.062).
   b. s122 1.741 per cent (band 1.514 to 1.992).
   c. s131 4.460 per cent (band 4.070 to 4.593).
2. Value of the exchange refunds paid in 2026, thousands of pounds:
   a. s117 36.58 (band 29.00 to 39.42).
   b. s131 37.69 (band 31.44 to 49.95).
   c. s153 58.93 (band 56.60 to 60.70).
3. Deposits paid back on cancelled special orders in 2026, thousands of pounds:
   a. s117 17.16 (band 16.65 to 17.68).
   b. s140 7.58 (band 7.35 to 7.81).

### covert_review_plan_2027.xlsx
Opens on the review list (the call, the three stores reviewed and the three not), then the bridge, the 2026 web hand-back total, the rebuilds and refused readings, and notes.

4. Web returns handed back in stores across the chain in 2026: 2,508.8 thousand pounds (band 2,433.5 to 2,584.0).

## Step-by-Step

**Independent step 1: each listed store's share of the web returns handed back across all stores in 2026**
1. Read `no_receipt_refunds_2024_2026.csv` (453,309 lines): 65,275 with a receipt number, 4,182 voided and 598 training-mode lines out leaves 383,254 no-receipt refund lines. From `web_returns_received_2024_2026.csv` (357,761 rows) each return id once (880 re-scans) and the store route only (133,798 post lines out); each line placed two days before its booked-in date gives the chain's weekly hand-back series. `store_trading_weekly_2024_2026.csv` gives each store's weekly till sales.
2. The quick read gives each store the chain's hand-backs in proportion to its till sales: s104 2.81, s122 3.40, s131 5.63 per cent. The returns log refutes it: hand-backs run on the web shop's clock (a surge in the weeks after Christmas and after each web sale) that till sales do not follow, and a store's refunds track that clock by its own web custom, not by its trade.
3. For every one of the 36 stores, least squares of its weekly no-receipt refunds on the chain's weekly hand-backs and its own weekly till sales, no constant, Monday-to-Sunday weeks from 30 December 2024 to 20 December 2026 (a week belongs to its Thursday's year; the last whole week of 2026 is left out, and kept in it moves s122 to 1.706 per cent). The coefficient on the chain's series is the store's share.
4. Two admission tests, since a store's share belongs to its customers and not to the fit: the 36 shares must sum to the chain within 0.90 to 1.10, and refitted on 2025 alone and on 2026 alone the median store must move under 10 per cent. This fit gives 1.029 and 7.3 per cent. 8 fits pass both (with a constant, with last week's sales, 2024 to 2026, 2026 alone, arrivals one or three days back): s104 4.864 to 5.022, s122 1.594 to 1.912, s131 4.156 to 4.498 per cent. Refused: no own-sales term (shares sum to 1.501); calendar-month levels beside the series (median move 16.9 and 16.5 per cent); the post-Christmas surge difference over the chain's hand-backs (sum 0.420); the surge difference over the chain's own surge excess, which sums to 0.993 but moves 27.0 per cent (s117 5.30 on the 2025 surge against 8.19 on 2026's).
5. Result: share of the chain's 2026 web hand-backs, s104 4.914 per cent (band 4.767 to 5.062), s122 1.741 per cent (band 1.514 to 1.992), s131 4.460 per cent (band 4.070 to 4.593).

**Independent step 2: the value of the exchange refunds each listed store paid in 2026**
1. From `refund_till_journal_2026.csv`, the 63,697 SALE lines at the six stores' refund tills; from the refund log, their 40,149 no-receipt refund lines of 2026 (receipt, void and training lines out).
2. The quick read counts every refund followed by a sale at the same till within 10 minutes: s117 103.3, s131 96.4, s153 79.2. Run backwards, the same rule finds 71.2 thousand pounds of sale-then-refund pairs at s131 (39.9 with a sale of 0.8 of the refund), which no exchange makes: a busy refund till rings unrelated sales minutes after any refund.
3. Counted refund-then-sale pairs at one till within 20 minutes with a sale of at least 0.8 of the refund (LP-07 5.1: one visit, one till). Each refund's chance of such a sale anyway is 1 less (1 less f) to the power k, k the till's sales that day of at least 0.8 of the refund and f the share of the store's refund-till trade (weekdays and Sundays apart) falling in the 20 minutes after it. Within tenths of that chance, exchange value is the matched value less the cell's chance times its refund value, over 1 less the cell's chance.
4. Checks: run backwards the netting finds -1.25 at s131 (zero is right); its backward residue is 1.9 per cent of refunds at most and it falls 1.7 per cent short of the 30-minute 0.7 netting. Admitted when the residue is within 4 per cent and the shortfall within 8 per cent (the reverse-order baseline by its chance before over after, 0.993 to 1.001 against 0.95 to 1.05): 17 nettings, including the gap mixture, give s117 30.74 to 37.68, s131 34.52 to 46.86, s153 57.24 to 59.77. Refused: the 40-minute model (residue 5.0 per cent), one pooled other-till rate (14.7 per cent short), a 10-minute window (9.8 short), full value or more (17.0 short); a strict match (3 minutes, value within 5 per cent) finds s131 9.3 and s153 13.6, since a quarter of replacements are dearer and most come several minutes after the refund.
5. Result: exchange refunds paid in 2026, s117 36.58 thousand pounds (band 29.00 to 39.42), s131 37.69 (band 31.44 to 49.95), s153 58.93 (band 56.60 to 60.70). No step draws at random.

**Independent step 3: the deposits each listed studio store paid back on cancelled special orders in 2026**
1. `stores.csv` gives s117 and s140 a home studio; the other four pay back no deposits. Nothing in `special_order_deposits_2024_2026.csv` records a cancellation, and LP-07 6.2 pays a cancelled order's deposit back in full.
2. The quick read takes deposits taken less deposits applied in 2026: s117 29.90, s140 -0.62; or 2026 deposits with no collection line: 40.38 and 6.05. `special_order_open_deposits_month_end.xlsx` rules both out: a store cannot pay back a negative sum, and an order still open at the year end has paid nothing back.
3. Every deposit leaves the open book by collection or by cancellation, so the 2026 paybacks are the open deposits at 31 December 2025 plus deposits taken in 2026 less deposits applied in 2026 less the open deposits at 31 December 2026: s117 11.09 + 108.59 - 78.69 - 23.83; s140 8.20 + 41.56 - 42.18 - 0.00.
4. Result: deposits paid back on cancelled special orders in 2026, s117 17.16 thousand pounds (band 16.65 to 17.68), s140 7.58 (band 7.35 to 7.81).

**Combine**
1. The chain's 2026 hand-backs are the returns log's store-route lines placed two days back, 2,508.8 thousand pounds. What is left at a store is its 2026 no-receipt refunds less its share times that total, its exchange refunds and its deposits paid back: s117 90.9, s122 60.3, s131 67.7 against the 30.0 line; s104 -1.6, s140 -1.9, s153 3.8.
2. Each step left out: till-sales shares put s122 at 18.7 and s104 at 51.2 (reviews s104, s117, s131); raw 10-minute pairing puts s131 at 9.0 (reviews s122 alone); deposits as taken less applied leave the set unchanged (s117 78.2, s140 6.3). Both hard steps left out review s117 alone.
3. The 8 share fits crossed with the 17 nettings and the 5 chain-total readings make 141 readings; every one reviews s117, s122 and s131. The nearest any comes to the line is 19.8 (s153 at its highest, 10.2), against twice the largest step spread of 18.34.

## Alternative Answers / Paths

Valid routes:
1. Any share fit that passes both admission tests (a constant, last week's sales, 2024 to 2026, 2026 alone, arrivals one or three days back): s122 1.594 to 1.912 per cent, s104 4.864 to 5.022; same review set.
2. The chance model at 15 to 30 minutes and 0.6 to 0.8 of value: s131 36.15 to 37.72, s153 57.85 to 59.77; or the other refund till at the same moment as the chance: s131 37.47 to 38.71.
3. The same clock time a week either side, or 45 minutes either side, as the chance: s131 34.52 to 36.13, s117 33.37 to 33.79.
4. The reverse-order pairs as the baseline at 20 or 25 minutes: s131 35.70 to 36.46, s117 35.48 to 37.24.
5. The gap mixture (a short exchange component over a flat floor read from the 30 to 45 minute tail): s131 42.54 to 46.86, s153 57.24 to 59.34; inside the band, and s131 stays far over the line.
6. The chain total placed back one or three days, spread over both, or taken as booked: 2,499.5 to 2,508.8 thousand pounds. The deposits are forced: the open-book identity on the ledger has one answer.

Tempting wrong approaches:
1. Shares from the post-Christmas surge: each store's surge-week refunds above its calm-week rate on trade, over the chain's own surge excess. The shares sum to 0.993, but refitted on the 2025 surge the median store moves 27.0 per cent (s117 5.30 against 8.19, s140 2.52 against 0.97; the weekly fit gives 4.988 and 2.652). It puts s117 at 10.6 and s140 at 40.3, so it reviews s122, s131 and s140 and drops s117. The year-on-year data check rules it out: a store's share of web custom does not halve or nearly double from one Christmas to the next.
2. Hand-backs by till-sales share with every refund followed by a sale within 10 minutes an exchange: s104 19.4, s117 50.8, s122 -6.6, s131 -20.3, so s117 alone is reviewed. The data check rules it out: s122's weekly refunds against the returns log's weekly series give a share of 1.741 per cent, not 3.40, and the reverse-order pairs at s131 hold 71.2 thousand pounds of exchanges that cannot exist.
