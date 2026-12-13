## Tags
Domain: Banking, Credit & Financial Risk (banking-credit-financial-risk)
Subdomain: Expected Credit Loss Provisioning (expected-credit-loss-provisioning)
Analysis Type: Opportunity Sizing & Decision Support (opportunity-sizing-decision)

## Final Recommendation
Bid for Lot 2, Lot 4, Lot 5 and Lot 6; do not bid for Lot 1 and Lot 3. Lots 1 and 3 fail the term sheet's bid rule because their FY2028 expected credit loss runs above their Schedule A contribution; the other four lots stay below theirs. FY2028 figures by lot: Lot 1 (Pilbara and Goldfields Trade Services): probability of default 3.70%, loss given default 10.8%, exposure at default AUD 656.5M, against a Schedule A contribution of AUD 2.17M; Lot 2 (Port Botany Import Distributors): probability of default 1.58%, loss given default 9.5%, exposure at default AUD 681.2M, against a Schedule A contribution of AUD 1.15M; Lot 3 (Southbank and Docklands Professional Firms): probability of default 1.73%, loss given default 33.4%, exposure at default AUD 675.1M, against a Schedule A contribution of AUD 3.45M; Lot 4 (Darling Downs Agribusiness Processors): probability of default 3.39%, loss given default 10.2%, exposure at default AUD 633.1M, against a Schedule A contribution of AUD 2.75M; Lot 5 (Adelaide and Hunter Manufacturers): probability of default 2.72%, loss given default 13.6%, exposure at default AUD 642.5M, against a Schedule A contribution of AUD 2.85M; Lot 6 (Moreton Bay Retail Wholesalers): probability of default 1.74%, loss given default 19.2%, exposure at default AUD 693.5M, against a Schedule A contribution of AUD 2.55M.

## Supplementary Questions

### Coralhaven_Nordbrandt_SME_Bid_FY2028.xlsx
Workbook opening on the Bid Call tab (call, six-lot table, headroom against Schedule A), then PD FY2028, LGD FY2028, EAD FY2028, Held-out Checks, Specification Range, Record Reconciliation and Notes.

1. FY2028 probability of default by lot (percent):
a. Lot 1 (Pilbara and Goldfields Trade Services): 3.70% (band 3.57% to 3.98%).
b. Lot 2 (Port Botany Import Distributors): 1.58% (band 1.53% to 1.63%).
c. Lot 3 (Southbank and Docklands Professional Firms): 1.73% (band 1.68% to 1.83%).
d. Lot 4 (Darling Downs Agribusiness Processors): 3.39% (band 3.29% to 3.70%).
e. Lot 5 (Adelaide and Hunter Manufacturers): 2.72% (band 2.64% to 2.91%).
f. Lot 6 (Moreton Bay Retail Wholesalers): 1.74% (band 1.67% to 1.79%).

2. FY2028 loss given default by lot (percent):
a. Lot 1 (Pilbara and Goldfields Trade Services): 10.8% (band 10.5% to 11.2%).
b. Lot 2 (Port Botany Import Distributors): 9.5% (band 9.2% to 9.9%).
c. Lot 3 (Southbank and Docklands Professional Firms): 33.4% (band 32.4% to 34.4%).
d. Lot 4 (Darling Downs Agribusiness Processors): 10.2% (band 9.9% to 10.7%).
e. Lot 5 (Adelaide and Hunter Manufacturers): 13.6% (band 13.2% to 14.1%).
f. Lot 6 (Moreton Bay Retail Wholesalers): 19.2% (band 18.7% to 19.9%).

3. FY2028 exposure at default by lot (AUD millions):
a. Lot 1 (Pilbara and Goldfields Trade Services): AUD 656.5M (band AUD 636.8M to AUD 676.2M).
b. Lot 2 (Port Botany Import Distributors): AUD 681.2M (band AUD 660.7M to AUD 701.6M).
c. Lot 3 (Southbank and Docklands Professional Firms): AUD 675.1M (band AUD 654.8M to AUD 695.4M).
d. Lot 4 (Darling Downs Agribusiness Processors): AUD 633.1M (band AUD 614.1M to AUD 652.1M).
e. Lot 5 (Adelaide and Hunter Manufacturers): AUD 642.5M (band AUD 623.3M to AUD 661.8M).
f. Lot 6 (Moreton Bay Retail Wholesalers): AUD 693.5M (band AUD 672.7M to AUD 714.3M).

## Step-by-Step

Independent step 1: FY2028 probability of default by lot
1. Load credit_review_panel_fy2014_fy2026.csv (239,280 rows; 2,835 repeated ids and 2,344 voided, superseded, withdrawn or cancelled rows out; 234,101 used), trade_settlement_statistics_fy2014_fy2027.csv (457,609 rows; 5,372 repeated ids and 4,409 voided, superseded, withdrawn or cancelled rows out; 447,828 used), forward_contract_register_20270331.csv (17,437 rows; 290 repeated ids and 331 voided, superseded, withdrawn or cancelled rows out; 16,816 used), macro_financial_year_series.csv and cutoff_loan_tape_20270331.csv (16,620 rows; 97 repeated ids and 0 voided, superseded, withdrawn or cancelled rows out; 16,523 used); FY2027 settlement statistics cover 1 July 2026 to the cut-off and the tape revenue is the FY2026 review (term sheet clause 4.2).
2. For each borrower-year build the signed net FX share (export receipts less import payments over settled turnover, from the settlement statistics) and its forward cover ratio from the panel. A logit on lot, division, log revenue, GDP growth, cash rate change and the TWI log change, without any FX exposure term, gives Lot 1 2.08, Lot 2 2.27, Lot 3 1.65, Lot 4 2.21, Lot 5 2.22, Lot 6 2.39 (percent).
3. Add the interaction net FX share x (1 - cover) x TWI log change. Its coefficient is 31.389; holding out FY2016 and FY2021 (the largest TWI moves of each sign), the predicted exporter less importer default-rate gap misses by 0.39 pp against 1.41 pp with no FX term, 1.22 pp with division-level TWI terms and 1.41 pp with unsigned FX turnover.
4. Score FY2028 with Schedule B (TWI log change 0.0990), the tape revenue, FY2027 net FX shares and only the forward cover maturing after 30 June 2027, since Nordbrandt wrote no forwards after 30 September 2026 and Coralhaven offers none (clause 3.2): limit-weighted cover falls from Lot 1 35%, Lot 2 36%, Lot 3 8%, Lot 4 32%, Lot 5 30%, Lot 6 32% in FY2026 to Lot 1 15%, Lot 2 7%, Lot 3 2%, Lot 4 18%, Lot 5 11%, Lot 6 5% over FY2028. Lot PD is the facility-limit-weighted mean.
Result: FY2028 probability of default Lot 1 3.70% (band 3.57% to 3.98%), Lot 2 1.58% (band 1.53% to 1.63%), Lot 3 1.73% (band 1.68% to 1.83%), Lot 4 3.39% (band 3.29% to 3.70%), Lot 5 2.72% (band 2.64% to 2.91%), Lot 6 1.74% (band 1.67% to 1.79%).

Independent step 2: FY2028 loss given default by lot
1. Load collateral_valuation_history.csv (202,508 rows; 2,419 repeated ids and 1,551 voided, superseded, withdrawn or cancelled rows out; 198,538 used), workout_realisations.csv (5,511 rows; 78 repeated ids and 0 voided, superseded, withdrawn or cancelled rows out; 5,433 used), cre_capital_value_index_quarterly.csv, cre_index_projection_2027q2_2029q2.csv and the tape; costs are 3.5% of price plus AUD 15,000 and each FY2028 default is sold twelve months after its default month, so sale months run July 2028 to June 2029 (clause 3.3).
2. Join 5,031 receiver sales to the valuation trail before default. Realised LGD on limit by property type, carried to each lot's mix, gives Lot 1 3.5, Lot 2 3.5, Lot 3 10.0, Lot 4 3.8, Lot 5 4.7, Lot 6 8.0 (percent); one haircut on the indexed latest valuation gives Lot 1 6.5, Lot 2 5.7, Lot 3 23.2, Lot 4 6.2, Lot 5 8.6, Lot 6 12.4.
3. Regress the indexed sale price on the latest and the previous valuation with an ageing term for the months since the last valuation: sale over fresh value 0.8451, weight on the fresh view 0.407, ageing 0.0240 a year. Fitted on sales before July 2022 and tested on sales from July 2023, the absolute mean log error is 0.0013 against 0.0258 for one haircut on the indexed latest valuation and 0.0430 for the indexed origination valuation.
4. Unwind each current latest valuation to its fresh view where an earlier valuation exists (77% of current facilities), index it to each sale month on the CRE projection, apply the ageing, sale ratio and costs, and take the shortfall below limit. Lot LGD is the facility-limit-weighted mean.
Result: FY2028 loss given default Lot 1 10.8% (band 10.5% to 11.2%), Lot 2 9.5% (band 9.2% to 9.9%), Lot 3 33.4% (band 32.4% to 34.4%), Lot 4 10.2% (band 9.9% to 10.7%), Lot 5 13.6% (band 13.2% to 14.1%), Lot 6 19.2% (band 18.7% to 19.9%).

Independent step 3: FY2028 exposure at default by lot
1. Load defaulted_revolving_facilities.csv (4,844 rows; 77 repeated ids and 53 voided, superseded, withdrawn or cancelled rows out; 4,714 used), ledgerlink_consent_register.csv (11,848 rows; 132 repeated ids and 0 voided, superseded, withdrawn or cancelled rows out; 11,716 used), ledgerlink_feed_delivery_log_monthly.csv (by platform and consuming system), collections_alert_pilot_2024_assignment.csv, the pilot readout memo and the tape.
2. Drawdown share to default is (drawn at default less drawn twelve months before) over (limit less drawn twelve months before). Each lot's own drawdown share over the last five years of defaults gives Lot 1 611.6, Lot 2 550.7, Lot 3 493.1, Lot 4 607.8, Lot 5 583.8, Lot 6 551.7 (AUD M); history by connection plus the 2024 pilot effect (withheld less control 0.0421) gives Lot 1 588.3, Lot 2 482.8, Lot 3 416.3, Lot 4 595.1, Lot 5 549.4, Lot 6 487.1.
3. Regress drawdown share on LedgerLink connection, the share of the six months before default with the feed delivered to every system, the share with collections alerts withheld and division. The Tallyo outage stopped the feed to every system; connected defaults whose whole window sat in it (31) draw 0.5167 more than feed-on connected defaults. Coefficients: connected 0.1442, feed delivered -0.4954, alerts withheld 0.0381. Held out, the outage defaults' drawdown is missed by 0.0246 against 0.4679 for history plus pilot and 0.2512 for lot history.
4. Consents lapse at completion and no LedgerLink data reaches Coralhaven in FY2028 (clause 3.5), so score every current facility with feed share and alert share at nil, keeping the connection term; EAD is drawn at cut-off plus the predicted share of undrawn limit, capped at limit, summed by lot.
Result: FY2028 exposure at default Lot 1 AUD 656.5M (band AUD 636.8M to AUD 676.2M), Lot 2 AUD 681.2M (band AUD 660.7M to AUD 701.6M), Lot 3 AUD 675.1M (band AUD 654.8M to AUD 695.4M), Lot 4 AUD 633.1M (band AUD 614.1M to AUD 652.1M), Lot 5 AUD 642.5M (band AUD 623.3M to AUD 661.8M), Lot 6 AUD 693.5M (band AUD 672.7M to AUD 714.3M).

Combine
1. Expected credit loss is PD x LGD x EAD at full precision (clause 2.2): Lot 1 AUD 2.625M, Lot 2 AUD 1.020M, Lot 3 AUD 3.897M, Lot 4 AUD 2.201M, Lot 5 AUD 2.384M, Lot 6 AUD 2.318M, against Schedule A Lot 1 AUD 2.17M, Lot 2 AUD 1.15M, Lot 3 AUD 3.45M, Lot 4 AUD 2.75M, Lot 5 AUD 2.85M, Lot 6 AUD 2.55M.
2. Bid where expected credit loss is below contribution: Lot 2, Lot 4, Lot 5 and Lot 6; decline Lot 1 and Lot 3. The thinnest margin is Lot 2, AUD 0.130M from its line.
3. Dropping step 1 alone bids Lot 1, Lot 4 and Lot 5; step 2 alone bids Lot 1, Lot 2, Lot 3, Lot 4, Lot 5 and Lot 6; step 3 alone bids Lot 2, Lot 3, Lot 4, Lot 5 and Lot 6. Across 2,688 combinations of the defensible specifications (PD 14, LGD 16, EAD 12) the call changes in 0.

## Alternative Answers / Paths

Valid routes:
1. PD with the panel window started later, a probit or complementary log-log link, FY2026 or FY2027 settlement shares, no cash rate term or no lot effects: PD Lot 1 3.57 to 3.98, Lot 2 1.54 to 1.60, Lot 3 1.72 to 1.83, Lot 4 3.30 to 3.70, Lot 5 2.67 to 2.91, Lot 6 1.67 to 1.75 (percent); the call holds.
2. LGD with the ratio or log form of the two-valuation regression, trimmed, post-2014 or anchored-only disposals, and defaults sold at the window's middle month instead of spread across it: LGD Lot 1 10.7 to 11.2, Lot 2 9.4 to 9.9, Lot 3 33.2 to 34.1, Lot 4 10.2 to 10.7, Lot 5 13.5 to 14.1, Lot 6 19.2 to 19.9 (percent); the call holds.
3. EAD with five or seven month feed windows, later or earlier default samples, lot effects, no division effects, interior records only, a Huber refit, the outage difference read directly, or pilot-window defaults dropped: EAD Lot 1 650.4 to 659.3, Lot 2 673.1 to 689.7, Lot 3 664.5 to 691.6, Lot 4 631.4 to 636.0, Lot 5 638.6 to 647.8, Lot 6 685.2 to 702.0 (AUD M); the call holds.
4. Any combination of the above: 2,688 combinations, 0 change the call.

Tempting wrong approaches:
1. Lot history throughout (each lot's default rate drift with no FX exposure term, realised LGD by property type, each lot's own recent drawdown share): every lot looks well inside its contribution and the run bids Lot 1, Lot 2, Lot 3, Lot 4, Lot 5 and Lot 6. It reads the past book, not FY2028: the falling TWI hits unhedged net exporters once the forwards run off, revaluations trail a falling market, and drawdown rises when the feed stops.
2. Careful standard methods (division-level TWI sensitivity, one indexed haircut on the latest valuation, the 2024 pilot read as the feed's effect): bids Lot 1, Lot 2, Lot 3, Lot 4, Lot 5 and Lot 6. The pilot withheld only collections alerts while the limit engine and covenant watch still read the feed, so it understates what losing the feed does; the held-out checks reject all three.
