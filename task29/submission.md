# task29: Northmere Financial, channel credit default under Lending Standard 2027

## Tags

**Domain:** Banking, Credit & Financial Risk, Credit scoring & underwriting.
**Analytical objective:** Forecasting & Predictive Modeling.

## Final Recommendation

Under Lending Standard 2027, branch (6.6 per cent against a 6.00 trigger), online (3.6 against 3.25) and broker (3.7 against 3.25) go over their triggers and motor dealer goes over its limit (4.4 against 3.75), while comparison site (4.0) and retail partner (4.6) stay within appetite. This rejects the reference book read on its recorded fields, which puts branch within appetite at 4.0 and the other five channels over their limits, because it prices the 560 to 619 band at the approved referrals' rate, counts unconfirmed application fraud as credit default and tests affordability on income as introducers submitted it.

## Supplementary Questions

### ls27_channel_default_forecast.xlsx

First sheet: six rows, one per channel, with the 2027 credit default rate in per cent, its band, the trigger, the limit and the appetite call, and a bar chart of rate against trigger and limit; the backup sheets carry the 2027 book, the refer band by underwriter, the fraud share by cell, the introducers' income conventions, the checks and the other readings.

1. Each channel's 2027 credit default rate, per cent, beside its appetite call:
   a. Branch 6.619 per cent (band 6.202 to 6.837), over its 6.00 trigger, under its 7.25 limit.
   b. Online 3.598 per cent (band 3.520 to 3.679), over its 3.25 trigger, under its 4.00 limit.
   c. Broker 3.701 per cent (band 3.433 to 3.795), over its 3.25 trigger, under its 4.00 limit.
   d. Comparison site 3.960 per cent (band 3.689 to 4.103), within appetite, under its 4.50 trigger.
   e. Motor dealer 4.372 per cent (band 4.156 to 4.555), over its 3.75 limit.
   f. Retail partner 4.572 per cent (band 4.346 to 4.752), within appetite, under its 5.00 trigger.

### ls27_credit_risk_committee.pptx

Five slides; the first leads with the four channels over trigger or limit (motor dealer 4.4 over its 3.75 limit; branch 6.6, online 3.6 and broker 3.7 over their triggers) and the two within appetite (comparison site 4.0, retail partner 4.6); one slide each on the refer band, application fraud, introducers' income and the checks.

## Critical Components

1. Branch's 2027 credit default rate is **6.619 per cent** (band **6.202 to 6.837**), over its 6.00 trigger.
2. Online's 2027 credit default rate is **3.598 per cent** (band **3.520 to 3.679**), over its 3.25 trigger.
3. Broker's 2027 credit default rate is **3.701 per cent** (band **3.433 to 3.795**), over its 3.25 trigger.

## Step-by-Step

1. Assembled the reference book: `applications_2024_2025.csv` holds 895,300 rows, of which 15,300 are repeats inside 120 days (Credit Policy 2024, section 2.4), leaving 880,000 first applications, their ids carrying a channel prefix from the March 2025 release while the other records cite the bare number; `loan_accounts.csv` holds 726,464 rows, the June 2025 bookings delivered twice, leaving 695,439 standard loans and 50,678 credit-or-fraud defaults on the Statement's 90-day flag; `hub_decisions.csv` holds 104,115 referrals (56,832 approved, 47,283 declined) across 64 underwriters, two reissued ids told apart by `underwriter_rota.csv`; `starter_loans.csv` holds 36,613 Starter Loans; `fraud_investigations.csv` holds 11,096 cases, 7,777 confirmed.
2. Re-decided every first application as the Standard does (score 620 and over; 560 to 619 in branch, comparison site, motor dealer and retail partner; 45 per cent of income on both bases) and read the book on its recorded fields, the hurried route: the refer band at the approved referrals' rate, confirmed fraud removed, income as submitted files branch 3.991 within appetite and online 6.210, broker 7.272, comparison site 7.622, motor dealer 7.502 and retail partner 7.678 over their limits, and a hold-out of the same book reproduces it, so that check cannot tell it from the truth.
3. Income against the verification basis (broker): 15,300 customers applied twice inside 120 days through two sources, the Credit Hub second on 2,940; solving every source's convention jointly over that web of pairs with the Northmere basis at zero, thin introducers drawn to their type, puts 72 of 130 brokers 20 log points or more above the basis (customer scatter 0.028), and each introducer loan then carries its chance of passing 45 per cent on the basis: broker's 2027 rate is 3.701, where income as submitted files 7.272, one haircut from the Credit Hub pairs 4.748, the Hub pairs alone 5.608, and each introducer's recorded ratios read against the direct channels' 5.352, since an introducer's customers do not carry the direct channels' commitments.
4. Application fraud among recorded defaults (online): the register opens cases only on defaults with fewer than two instalments paid on loans of CAD 10,000 or more and on applications linked to four or more others, so a two-profile mixture of instalments paid before default (credit from branch and broker single applications by score band, fraud from the linked rings), fitted by channel, linked class and score band, puts fraud at 4.94 per cent of the online book against 2.30 confirmed: online's 2027 rate is 3.598, where confirmed fraud only files 6.210, a cut at fewer than two instalments 4.820 and the investigations' confirmation rate carried 4.999.
5. The 560 to 619 band with every referral approved (branch): no declined referral holds a standard loan and the Starter Loan is a fifth of the amount on weekly instalments, but the Hubs allocate by rota, so per referral the standard-loan defaults plus a ratio times Starter accounts two or more behind (grossed up for take-up of 0.852, 0.703, 0.550 and 0.646) must be the same for every underwriter; fitted across 64 underwriters with approval shares of 0.220 to 0.802 it is 0.494 (jackknife standard error 0.0213), and the band defaults at 13.93 per cent in branch against the 6.78 its approved referrals show (comparison site 17.17, motor dealer 18.50, retail partner 18.67): branch's 2027 rate is 6.619, where the approved referrals' rate files 3.991, the declines at their Starter default rate 4.995, at their Starter arrears rate 10.474 and the six most lenient underwriters' approvals 4.605.
6. Carried the three estimates together into the partner channels: comparison site 3.960, motor dealer 4.372 and retail partner 4.572; the refer band with everyone approved alone leaves them at 8.347, 8.176 and 8.473, over their limits.
7. Checked each fit on the random half of the book it did not use, in standard errors: the two books' total per referral, lenient less strict underwriters, 0.49; the share of online defaults with four or more instalments paid, 0.21; the same customer's income gap between the brokers ranked highest and lowest, 0.80; the sum 0.92 sits under 7.81 (chi-square, three degrees of freedom, 95 per cent), against 18.4 for the declines at their Starter default rate, 51.8 at their arrears rate, 35.1 for the approved referrals' rate, 284.0 for a cut at fewer than two instalments, 405.2 for confirmed fraud only and 4,103.8 for income as submitted.
8. Rebuilt the three estimates under 196 defensible variants of their conventions: every one files the same call, the nearest figure 0.24 from a line (broker against its 3.25 trigger), and the ratio moved two standard errors either way puts branch at 6.29 and 6.94.
9. Placed each rate against the Risk Appetite Statement 2027, section 4: branch, online and broker over trigger, motor dealer over limit, comparison site and retail partner within appetite.

No other conclusion survives. Each reading that keeps one record as it stands scores 18.4 or more on the same check and files a different wrong call: with the refer band at the approved referrals' rate and the other two steps made, branch is 3.991 (within appetite) and motor dealer 3.640 (under its limit); with confirmed fraud only, online is 6.210 and comparison site 5.530 (over their limits); with income as submitted, broker is 7.272 and retail partner 6.834 (over their limits). Each critical component stays in its band when either other step is lost: branch 6.629 and 6.831, online 3.598 and 3.576, broker 3.701 and 3.701. With both other steps lost, online 3.576 and broker 3.701 stay inside their bands, and branch moves to 6.858, past its band's top of 6.837 but over trigger as the golden is.
