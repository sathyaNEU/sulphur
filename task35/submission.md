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
   a. s104 4.917 per cent (band 4.707 to 5.080).
   b. s122 1.734 per cent (band 1.253 to 2.208).
   c. s131 4.466 per cent (band 3.845 to 4.929).
2. Value of the exchange refunds paid in 2026, thousands of pounds:
   a. s117 36.13 (band 28.55 to 39.79).
   b. s131 37.59 (band 31.35 to 49.77).
   c. s153 58.94 (band 56.44 to 63.13).
3. Deposits paid back on cancelled special orders in 2026, thousands of pounds:
   a. s117 16.02 (band 15.54 to 16.50).
   b. s140 6.61 (band 6.41 to 6.81).

### covert_review_plan_2027.xlsx
Opens on the review list (the call, the three stores reviewed and the three not), then the bridge, the 2026 web hand-back total, the rebuilds and refused readings, and notes.

4. Web returns handed back in stores across the chain in 2026: 2,509.6 thousand pounds (band 2,434.3 to 2,584.8).

## Step-by-Step

**Independent step 1: each listed store's share of the web returns handed back across all stores in 2026**
1. Read `no_receipt_refunds_2024_2026.csv` (458,091 lines): 65,439 with a receipt number, 4,247 voided and 646 training-mode lines out leaves 387,759 no-receipt refund lines. From `web_returns_received_2024_2026.csv` (357,761 rows) each return id once (880 re-scans) and the store route only (133,798 post lines out); each line placed two days before its booked-in date gives the chain's weekly hand-back series. `store_trading_weekly_2024_2026.csv` gives each store's weekly till sales.
2. The quick read gives each store the chain's hand-backs in proportion to its till sales: s104 2.81, s122 3.40, s131 5.62 per cent. The returns log refutes it: hand-backs run on the web shop's clock (a surge in the weeks after Christmas and after each web sale) that till sales do not follow, and a store's refunds track that clock by its own web custom, not by its trade.
3. For every one of the 36 stores, least squares of its weekly no-receipt refunds on the chain's weekly hand-backs and its own weekly till sales, no constant, Monday-to-Sunday weeks from 30 December 2024 to 20 December 2026 (a week belongs to its Thursday's year; the last whole week of 2026 is left out, and kept in it moves s122 to 1.699 per cent). The coefficient on the chain's series is the store's share; the 36 shares sum to 1.035 of the chain.
4. Other fits: 18 forms, this one among them, give the same picture: with a constant, with last week's sales, 2024 to 2026 with and without a constant, 2026 alone, 2025 alone, arrivals placed back 0, 1 or 3 days, the Christmas and hand-back weeks left out, Huber weights, lines rather than value, a daily fit with arrivals placed back 1, 2 or 3 days, and calendar-month levels on 2025-26 and on 2024-26. They give s104 4.770 to 5.018, s122 1.412 to 2.049, s131 4.026 to 4.748 per cent, and their shares sum to 0.986 to 1.061 of the chain. Each form below fails on a figure from the files. Without the own-sales term the shares sum to 1.504, half as much again as the chain handed back. The post-Christmas surge difference over the chain's hand-backs sums to 0.416 on the 2025-26 winter and 0.440 on 2024-25. The surge difference over the chain's own surge excess fails in the weeks it did not fit on: s140's refunds less its 2025-26 share still load +1.70 share points of the chain series (t 9.1), and s131's less its 2024-25 share -1.69 (t -7.8). The fit with the surge weeks left out agrees with the full fit within 0.18 points at every store. First differences leave residuals with lag-one autocorrelation of -0.60 to -0.42, which is what white level errors give once differenced; the levels fit's own residuals sit at -0.14 to 0.17.
5. Result: share of the chain's 2026 web hand-backs, s104 4.917 per cent (band 4.707 to 5.080), s122 1.734 per cent (band 1.253 to 2.208), s131 4.466 per cent (band 3.845 to 4.929).

**Independent step 2: the value of the exchange refunds each listed store paid in 2026**
1. From `refund_till_journal_2026.csv`, the 63,697 SALE lines at the six stores' refund tills; from the refund log, their 40,361 no-receipt refund lines of 2026 (receipt, void and training lines out).
2. The quick read counts every refund followed by a sale at the same till within 10 minutes: s117 102.2, s131 96.6, s153 79.3. Run backwards, the same rule finds 71.2 thousand pounds of sale-then-refund pairs at s131 (39.4 with a sale of 0.8 of the refund), which no exchange makes: a busy refund till rings unrelated sales minutes after any refund.
3. Counted refund-then-sale pairs at one till within 20 minutes with a sale of at least 0.8 of the refund (LP-07 5.1: one visit, one till). Each refund's chance of such a sale anyway is 1 - (1 - f)^k. Here k is the number of SALE lines at that till that whole day worth at least 0.8 of the refund, and f is the share of the store's 2026 refund-till SALE lines, counted as transactions over all its refund tills with weekdays and Sundays apart, whose time of day falls in the 20 minutes after the refund's. The refunds go into ten cells by chance (0 to 0.1 up to 0.9 to 1). A cell's chance is the refund-value-weighted mean of its refunds' chances, and its exchange value is its matched refund value less the cell's chance times its refund value, over 1 less the cell's chance. The cells are then summed. Taking the cell chance as a plain mean instead gives s117 35.21, s131 37.07, s153 58.68.
4. Checks: run backwards, the netting finds -2.07 at s131, where zero is right. A chance pair is as likely before a refund as after it, so the journal shows what a window leaves out. The 10 minutes past 20 hold 8,920 forward against 9,019 reverse pairs (-0.7 standard errors), and the fifth of value under 0.8 holds 2,520 against 2,497 (0.3). 28 nettings give s117 30.42 to 37.92, s131 34.42 to 46.70, s153 57.55 to 62.01: the chance model at 15 to 40 minutes and 0.6 of value up to any value, with the cell chance as a plain mean or in twenty cells; the other refund till at the same moment; the same clock time a week either side; 45 minutes either side; the reverse-order pairs as the baseline at 15 to 30 minutes; and the gap mixture at 15 to 25 minutes. Four forms fail on the journal. A 10-minute window leaves out 9,821 forward against 9,151 reverse pairs in the next 10 minutes (4.9 standard errors), all of it from 10 to 15 minutes (5,209 against 4,568). Full value or more leaves out 3,287 against 2,096 between 0.8 and full value (16.2). One pooled other-till rate fails because the other till's chance of a qualifying sale runs from 0.10 to 0.51 across refund values (chi-square of equal chance 2,297 on 5 degrees of freedom). A strict match, 3 minutes and within 5 per cent, finds s131 9.4 and s153 13.7. LP-07 5.2 lets the replacement cost more or less, and the journal holds 6,593 forward against 1,035 reverse pairs within 5 per cent from 3 to 20 minutes, and 8,629 against 5,961 at 1.05 to 2 times the refund within 20 minutes.
5. Result: exchange refunds paid in 2026, s117 36.13 thousand pounds (band 28.55 to 39.79), s131 37.59 (band 31.35 to 49.77), s153 58.94 (band 56.44 to 63.13). No step draws at random.

**Independent step 3: the deposits each listed studio store paid back on cancelled special orders in 2026**
1. `stores.csv` gives s117 and s140 a home studio; the other four pay back no deposits. Nothing in `special_order_deposits_2024_2026.csv` records a cancellation, and LP-07 6.2 pays a cancelled order's deposit back in full.
2. The quick read takes deposits taken less deposits applied in 2026: s117 27.38, s140 -0.12; or 2026 deposits with no collection line: 40.77 and 6.07. `special_order_open_deposits_month_end.xlsx` rules both out: a store cannot pay back a negative sum, and an order still open at the year end has paid nothing back.
3. Every deposit leaves the open book by collection or by cancellation, so the 2026 paybacks are the open deposits at 31 December 2025 plus deposits taken in 2026 less deposits applied in 2026 less the open deposits at 31 December 2026: s117 14.19 + 112.86 - 85.48 - 25.55; s140 6.73 + 34.03 - 34.15 - 0.00.
4. Result: deposits paid back on cancelled special orders in 2026, s117 16.02 thousand pounds (band 15.54 to 16.50), s140 6.61 (band 6.41 to 6.81).

**Combine**
1. The chain's 2026 hand-backs are the returns log's store-route lines placed two days back, 2,509.6 thousand pounds. What is left at a store is its 2026 no-receipt refunds less its share times that total, its exchange refunds and its deposits paid back: s117 81.8, s122 60.3, s131 67.7 against the 30.0 line; s104 -2.0, s140 -2.7, s153 3.8.
2. Each step left out: till-sales shares put s122 at 18.5 and s104 at 50.9 (reviews s104, s117, s131); raw 10-minute pairing puts s131 at 8.7 (reviews s122 alone); deposits as taken less applied leave the set unchanged (s117 70.4, s140 4.0). Both hard steps left out review s117 alone.
3. Every combination of the 18 share forms in step 1, the 28 nettings in step 2 and the 5 readings of the chain total gives 2,520 readings a store (step 3 has one answer), and every one reviews s117, s122 and s131. The nearest any comes to the line is 18.74, at s140: it is left at 11.3 under the 2025-26 calendar-month levels, the reverse-order baseline at 20 minutes and any value, and the chain total as booked in.

## Alternative Answers / Paths

Valid routes:
1. Any of the 18 share fits in step 1, sub-step 4: s122 1.412 to 2.049 per cent, s104 4.770 to 5.018, s131 4.026 to 4.748; same review set.
2. The chance model at other windows and value floors, with a plain-mean cell chance or twenty cells: s131 36.39 to 41.32, s153 57.93 to 62.01, s117 32.11 to 37.92.
3. The other refund till at the same moment, the same clock time a week either side, or 45 minutes either side as the chance: s131 34.76 to 38.33, s117 30.42 to 37.19.
4. The reverse-order pairs as the baseline at 15 to 30 minutes, 0.6 of value up to any value: s131 34.42 to 44.18, s117 32.53 to 37.89.
5. The gap mixture (a short exchange component over a flat floor read from the 30 to 45 minute tail): s131 42.07 to 46.70, s153 57.55 to 59.66; s131 stays far over the line.
6. The chain total placed back one or three days, spread over both, or taken as booked: 2,500.1 to 2,509.6 thousand pounds. The deposits are forced: the open-book identity on the ledger has one answer.

Tempting wrong approaches:
1. Shares from the post-Christmas surge over the chain's own surge excess. Surge weeks run from 29 December 2025 to 25 January 2026 and calm weeks from 26 January 2026 to 8 March 2026. A store's surge excess is its no-receipt refunds in the surge weeks less its calm-week refunds per pound of till sales times its surge-week till sales. The chain's is its hand-backs in the surge weeks (322.3 thousand pounds, arrivals placed back two days) less its calm-week hand-backs per pound of all stores' till sales (0.674 per cent) times those till sales in the surge weeks (27,593.6), which gives 136.4. The share is the store's excess over the chain's. It files s117 6.48 and s140 1.08 per cent, puts s140 at 37.5 and reviews s117, s122, s131 and s140. On the 2024-25 winter (30 December 2024 to 26 January 2025 against 27 January 2025 to 9 March 2025) s131 takes 6.05 per cent and is left at 27.8, so only s117 and s122 are reviewed. A data check on the files rules it out: in the weeks each form did not fit on, s140's refunds less the 2025-26 share still load +1.70 share points of the chain series (t 9.1), and s131's less the 2024-25 share -1.69 (t -7.8). The weekly fit with the surge weeks left out agrees with the full fit within 0.18 points (s140 2.869 against 2.685).
2. Matching on value: each 2026 store-route web return to the no-receipt refund lines of its value at any store one to three days before it was booked in, each exchange to a sale of the same value within 10 minutes, each unapplied deposit to a refund line of its value at its store after it. Every value sits on the chain's price points, so a return has a median of 37 candidate lines in its window (exactly one for 0.04 per cent of returns), and 906 of s117's 916 unapplied deposits have more than one. Splitting each return equally over its candidates gives s104 4.184 and s122 3.506 per cent and leaves s104 27.7, s117 26.4, s122 27.4, s131 47.3, s140 7.6, s153 8.7, so s131 alone is reviewed. Unique matches give s122 1.246 and s140 0.000 per cent and leave 36.8, 54.6, 84.1, 66.1, 85.7, 33.6 in the same order, so all six are reviewed. The price ladder rules it out: with dozens of candidates a line, the match cannot attribute a return or a deposit to a store.
