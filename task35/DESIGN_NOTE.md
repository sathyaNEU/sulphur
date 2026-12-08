# task35: which stores on Pellbrook's year-end no-receipt refund exception list get a covert refund review in 2027

## Stump core

`generator/core.py` (seed 3535) prints, in thousands of pounds of fictitious no-receipt refunds a year against the
refund policy's 30 (30,000 pounds):

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| s104 | 30 | -1.625 | 3.57 | 19.37 | 56.11 | 36.56 | forced |
| s117 | 30 | 87.72 | 9.76 | 56.88 | 116.7 | 87.63 | forced |
| s122 | 30 | 50.65 | 7.23 | -13.77 | 6.955 | -1.609 | S1 |
| s131 | 30 | 57.81 | 9.05 | -27.44 | 12.72 | 1.118 | S2 |
| s140 | 30 | 0.9953 | 4.04 | 8.984 | 39.68 | 15.31 | forced |
| s153 | 30 | 9.135 | 5.37 | -26.36 | 22.27 | -13 | forced |

| Run route | Call | s104 | s117 | s122 | s131 | s140 | s153 |
|---|---|---|---|---|---|---|---|
| calibrated | wrong | -12.65 | 27.51 | 5.135 | 8.719 | -9.685 | -17.1 |
| cutoff | wrong | 75.28 | 145.4 | 32.16 | 57.17 | 48.43 | 40.95 |
| generous | wrong | -10.88 | -8.846 | -11.64 | -19.42 | -16.49 | -33.12 |
| hedge | wrong | 5.364 | 26.14 | -11.85 | -21.47 | -3.228 | -28.99 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | Reflex route |
|---|---|---|---|---|---|---|
| q_s104 | step1 | 4.914 | 4.825 to 5.061 | moves | - | lost |
| q_s122 | step1 | 1.741 | 1.476 to 1.976 | moves | - | lost |
| q_s131 | step1 | 4.472 | 4.146 to 4.572 | moves | - | lost |
| x_s117 | step2 | 36.6 | 29.03 to 38.24 | - | moves | lost |
| x_s131 | step2 | 37.5 | 33.84 to 39.93 | - | moves | lost |
| x_s153 | step2 | 58.88 | 57.09 to 60.39 | - | moves | lost |
| w_chain | step3 | 2509 | 2499 to 2511 | - | - | earned |
| w_rate | step3 | 6.566 | 6.54 to 6.572 | - | - | earned |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| step1 lost alone | wrong | 58 |
| step2 lost alone | wrong | 58 |
| step1 and step2 lost | wrong | 30 |
| reflex route (every stump lost) | wrong | 30 |
| rigorous standard route | wrong | 30 |
| calibrated run route | wrong | 39 |
| cutoff run route | wrong | 30 |
| generous run route | wrong | 30 |
| hedge run route | wrong | 30 |

The golden call: covert reviews at s117, s122 and s131; none at s104, s140 or s153 (truth: s117 86.0, s122 48.8, s131
68.8 against s104 5.9, s140 0.0, s153 5.6). The margin, from core.py's stacked table: every one of the 101 admitted
readings files the golden call; the nearest any admitted reading comes to the line is 15.50 (s153's highest), against
twice the largest step spread of 13.31 (step 1 at s117, 6.65). Per member, the nearest admitted reading against twice
its larger step spread: s104 28.8 against 5.38, s117 51.0 against 13.31, s122 16.3 against 9.10, s131 25.7 against
12.81, s140 25.0 against 6.45, s153 15.5 against 8.25. CORE PASS level 4 task35.

Unobserved part: which no-receipt refunds are register disbursements. No record marks one. The till cannot read a web
order, so a web order handed back in a store posts as a no-receipt refund with nothing tying it to the order; the
distribution centre books the returned item in by order but not by store; an exchange posts as a refund and a separate
sale. The decision's quantity, what is left of a store's 2026 no-receipt refunds once its web hand-backs and exchange
refunds are taken out, is a remainder of two components no row carries.
Instruments: (1) the refund log sees every no-receipt refund line by store, till and minute, blind to why; read raw
against till sales it files the exception list itself (s104 and s140 at 1.5 to 1.6 per cent of sales look worst).
(2) The distribution centre's web returns log sees every web line handed back in a store by order and arrival day,
blind to the store; it fixes the chain's total (2,508.8 thousand pounds in 2026) and its weekly clock. (3) Store
weekly till sales see each store's own trade, blind to its web catchment; read as the allocation key they put s122's
web hand-backs at 3.40 per cent of the chain's against a fitted 1.74. (4) The till journal of the listed stores' refund
tills sees every sale by minute, blind to which sale was an exchange; read raw (any sale within ten minutes) it files
s131's exchange refunds at 93.8 against 37.5.
Referee: a falsification check on step 2's routes, reverse-order pairs at s131 (a sale, then a no-receipt refund at
the same till within 20 minutes): no exchange makes one, so the true exchange value found there is zero. The golden's
netting run backwards finds -2.04; raw pairing finds 68.2 (ten minutes, any value), 38.1 (ten minutes, 0.8 of value)
and 57.4 (fifteen minutes, 0.7 of value). It never observes a store's fictitious refunds or its forward exchanges.
Strongest standard route: on s122 (open by S1) the regression of store refunds on own sales with week effects, which
allocates the chain's web hand-backs by till-sales share, files -1.6 (no review) against 50.7: the web returns log's
weekly clock against s122's own refunds refutes it (fitted share 1.74 per cent against 3.40). On s131 (open by S2) the
standard value-matched exchange rule (a purchase of at least 0.8 of the refund within ten minutes) files 1.1 against
57.8: the reverse-order pairs in the till journal refute it (38.1 thousand pounds of exchanges that cannot exist).
Said out loud: S1 "web orders handed back in a store follow the web channel's clock and the store's catchment, not the
store's own till sales": four dependent steps remain (build the chain's weekly hand-back series from the returns log
placed back on the hand-back day, fit each store's weekly refunds on it against its own trade, check the fitted shares
sum to the chain, carry each share to the 2026 total). S2 "a busy refund till rings unrelated sales minutes after any
refund, so a pairing rule finds chance pairs": four remain (set a window and value floor that capture the exchanges,
model each refund's chance of a qualifying sale from the till's trade that day and its clock profile, net within
cells of chance, check the netting on reverse-order pairs).
Worth: S1 at s122 41.7 over a family spread of 7.23 (5.8 times), band on q_s122 1.476 to 1.976 per cent; S2 at s131
56.3 over 9.05 (6.2 times), band on x_s131 33.84 to 39.93.
Regimes: S1's assumption (a store's web hand-backs are its share of the chain's weekly series) is checked on all 36
stores by the shares summing to the chain (1.002 to 1.025 across the eight admitted fits; 1.437 without the own-trade
control, refused); it cannot be checked store by store. S2's assumption (a refund's chance pairs follow the till's trade
that day and its clock profile) is checked on reverse-order pairs at every listed store (residue at most 3.7 per cent of
a store's refunds on admitted variants) and fails for the week-apart placebo at wide windows.
Sharp: S1 (1) the till-sales allocation reproduces the chain total exactly and ranks the exception list as the list
itself does; (2) the right route commits to the web series as the driver and stands behind the shares summing to one;
(3) the evidence is the returns log at chain and week grain against the store refund log at store and line grain;
(4) the correction differs in sign (s104 and s140 up, s122 and s131 down); (5) step 1 owns three share figures.
S2 (1) raw pairing passes its own check (almost every exchange is matched) and gives a plausible exchange share;
(2) the right route commits to a chance model, the reverse-order pairs its evidence; (3) the evidence is the till
journal at minute grain against the refund log; (4) the correction grows with the till's trade (93.8 against 37.5 at
s131, 47.9 against 37.7 at s140); (5) step 2 owns three exchange figures.
Earns: each hard step lost alone 58; any two hard steps lost 30 (45 or under); the reflex route 30 (35 or under); the
rigorous standard route 30; the calibrated run route 39, cutoff 30, generous 30, hedge 30 (each 45 or under).

## Build brief

World: Pellbrook, a homeware and clothing chain of 36 stores in England with a web shop, calendar 2024 to 2026.
`generator/core.py`'s `build_world(seed=3535)` is the world: every store's daily till sales; the chain's daily web
sales (dispatch value, growing about 32 per cent a year, with web events at Black Friday, a Boxing Day web sale, a
March and a July sale, a mid-May and a mid-September event); web orders handed back in stores on a return lag of 3 to
40 days, with 55 per cent of returns from orders dispatched 15 November to 22 December held back as gifts until after
27 December; each store's catchment share of those hand-backs; exchange refunds at each store at a store rate on its
trailing week of trade, the replacement sale at the same till a median four minutes later, like for like or dearer
(85 per cent) or a little cheaper; fictitious refunds at a store rate on its own daily trade, keyed flat across opening
hours; the distribution centre booking each handed-back line in one to three days after the hand-back; the listed
stores' refund tills ringing sales by the footfall profile. 380,868 no-receipt refund lines, 63,697 refund-till sales.
Frozen: the seed, every parameter in `MEMBER_SET` and `build_world`, the six members and the 30 thousand pound line;
the golden estimators (step 1: per-store least squares of weekly no-receipt refunds on the chain's weekly hand-back
series, the distribution centre's arrivals placed back two days, and the store's own weekly till sales, no constant,
2025 and 2026; step 2: refund-then-sale pairs at the same till within 20 minutes with a sale of at least 0.8 of the
refund, each refund's chance of such a sale from the till's qualifying sales that day and its trade by clock time
(weekdays and Sundays apart), netted within tenths of the chance scale; step 3: the returns log's store-channel lines
placed back two days, summed for 2026); the admission tests and every route in core.py.
Files: (1) `no_receipt_refunds_2024_2026.csv`, the point-of-sale refund log, one row per refund line (store, till,
timestamp to the second, value, tender, operator, reason code as keyed), with with-receipt refunds, voids and their
re-keys, and training-mode lines as texture; (2) `refund_till_journal_2026.csv`, every transaction at the listed
stores' refund-enabled tills in 2026 (store, till, timestamp, value, type), the exchange replacement sales among them
unmarked; (3) `store_trading_weekly_2024_2026.csv`, each store's till sales by week; (4)
`web_returns_received_2024_2026.csv`, the distribution centre's returns log, one row per returned line (order, dispatch
date, return route store or post, booked-in date, refund value), no store; (5) `web_sales_daily_2023_2026.csv`, web
order value by dispatch day; (6) `refund_policy_2026.pdf`, the governing document: a no-receipt refund is legitimate
only for a web order handed back in a store or as the refund half of an exchange (the refund and the replacement
purchase in one visit at one till), the covert review threshold of 30,000 pounds of other no-receipt refunds in a
year, measured on value; (7) `exception_list_2026.xlsx`, the six listed stores in store order with no figure or rank;
(8) `stores.csv`, store number, town, format, opening hours, refund-enabled tills; (9) `trading_calendar_2024_2026.csv`,
closures and bank holidays; distractors (10) `gift_card_liability_2026.csv` and (11) `stock_count_variances_2026.csv`.
Never filed: a store on any web return line or any catchment, footfall or postcode table; an exchange flag, basket or
link between a refund and a sale; any sentence that web hand-backs follow the web calendar, that pairs arise by chance,
or how to match an exchange (window, value); the words chance, coincidence, placebo, catchment, reverse order; any
ranking or figure on the exception list.
Goldens: `store_refund_bridge_2026.csv` (one row per listed store: no-receipt refunds, share of the chain's in-store web
hand-backs, web hand-backs, exchange refunds, what is left, review yes or no) and `covert_review_plan_2027.xlsx` (sheet
one the review list and the three stores not reviewed; the chain's 2026 in-store web hand-backs 2,508.8 thousand pounds
and 6.57 per hundred pounds of web sales; the bridge; a routes sheet with the admitted variants and the refused
readings with their tests), every figure from `generator/figures.json`.
Free: the nouns beyond the people and Pellbrook, the reason codes, operator ids, tender mix, the texture and the two
distractors, the policy's genre and length.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: each listed store's share of the chain's 2026 web hand-backs | hard | S1 | q_s104 4.914, q_s122 1.741, q_s131 4.472 per cent | 27.5 |
| Independent step 2: the value of exchange refunds each listed store paid in 2026 | hard | S2 | x_s117 36.6, x_s131 37.5, x_s153 58.88 thousand pounds | 27.5 |
| Independent step 3: the chain's 2026 web returns handed back in stores | demanding | none | w_chain 2,509 thousand pounds; w_rate 6.566 per hundred pounds of web sales | 20 |

Pair test: core.py's lattice moves step 1's figures only with S1 and step 2's only with S2; step 3's figures move with
neither (core.py: no figure moves with another step's stump). Step 1 lost alone files s122 at 9.0 (no review) and earns
58; step 2 lost alone files s131 at 1.5 and earns 58; both lost earn 30.
Combine: what is left at a store = its 2026 no-receipt refunds less step 1's share times step 3's total less step 2's
exchange refunds; a store is reviewed above 30. The remainders (s104 -1.6, s117 87.7, s122 50.6, s131 57.8, s140 1.0,
s153 9.1) need all three steps and are not graded.
Points shape: step 1 27.5, step 2 27.5, step 3 20 (75 in all), largest item 10.0; one hard step lost 58, two lost 30,
the reflex route 30.

## Alternative paths

Valid routes: step 1, eight fits of the share (2025 and 2026 with and without a constant, with last week's own sales,
2024 to 2026 with and without a constant, 2026 alone, arrivals placed back one or three days) file s122 at 1.56 to 1.89
per cent and s104 at 4.86 to 5.02; step 2, twelve nettings admitted by the reverse-order and completeness tests (chance
model at 15 to 30 minutes and 0.6 to 0.8 of value, the other refund till at the same moment, the same clock time a week
either side, 45 minutes either side) file s131 at 34.9 to 38.9 and s153 at 57.6 to 59.8; step 3, arrivals placed back
one to three days, spread, or taken by calendar file 2,499.5 to 2,508.8. Every one of the 101 crossings files the
golden review set.
Wrong approaches: (1) web hand-backs allocated by till-sales share with every refund followed by a sale within ten
minutes counted an exchange (the exception list's own reading made careful) files s104 19.4, s117 56.9, s122 -13.8,
s131 -27.4, so reviews s117 alone; the returns log's weekly clock against each store's refunds and the reverse-order
pairs rule it out. (2) A strict exchange rule (value within 5 per cent inside three minutes) files every store above 30;
it finds 9.2 of s131's 37.5 and 13.5 of s153's 58.9 because exchanges take a median four minutes and a fifth are dearer
replacements, which the till journal's refund-to-sale gaps show.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | each listed store's 2026 no-receipt refunds, voids and with-receipt lines out | assembly-reconciliation | the refund log's receipt and void fields | exact | narrow look at broad data only if with-receipt lines are kept; a careful run files it right | - | not graded (rebuilt by every run) |
| R2 | each store's share of the chain's 2026 web hand-backs (q_s104 4.914, q_s122 1.741, q_s131 4.472 per cent) | modeling | the policy's definition and the returns log | the eight admitted fits | method shortcut: the chain's hand-backs allocated by till-sales share (2.81, 3.40, 5.63) | - | Step 1 result |
| R3 | the value of exchange refunds at s117, s131, s153 (36.6, 37.5, 58.88) | decomposition-attribution | the policy's definition of an exchange | the twelve admitted nettings | method shortcut: every refund followed by a sale within ten minutes counted (97.2, 93.8, 80.8) | - | Step 2 result |
| R4 | the chain's 2026 web hand-backs in stores, 2,509 thousand pounds, 6.566 per hundred pounds of web sales | assembly-reconciliation | the returns log's route field and the web sales file | 2,499.5 to 2,508.8 | unfinished chain: post returns left in (a careful run files it right) | - | Step 3 result |
| R5 | reverse-order pairs at s131 hold no exchange value (-2.04 on the golden netting) | self-verification | the till journal | -2.0 to 2.0 | self-confirming check: the pairing judged by how many exchanges it finds, never run backwards | R3 | not graded (referee) |
| R6 | the review set: s117, s122, s131 | synthesis | the policy's 30,000 pound threshold | every admitted crossing | stopped at the first story: the exception list's ratio read as the answer | R1, R2, R3, R4 | Recommendation |

Carry-forward: R2's three figures belong to step 1 and move with S1 only; R3's three to step 2 and move with S2 only;
R4's two to step 3 and move with no stump; R6 is the call.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 no-receipt refunds by store | Right | Right | Right |
| R2 web hand-back shares | Missed | Missed | Right |
| R3 exchange refunds | Missed | Missed | Right |
| R4 chain web hand-backs | Missed | Right | Right |
| R5 reverse-order check | Missed | Missed | Right |
| R6 review set | Missed | Missed | Right |
| Roughly | 1 of 6 | 2 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: "a busy refund till rings unrelated sales minutes after any refund"; rescues 1 of 6 results (the
coded fix, a three-minute value-matched rule, misses the call and keeps none of step 2)
Pair estimate: the careful but hurried pass earns 30 on the v6 rubric (step 3 and instruction following), 45 or under

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | a no-receipt refund | every refund line without a receipt; net of voids and their re-keys; with training-mode lines | net of voids, training lines out | the refund log's void and mode fields; same call |
| SF2 | a web return handed back in a store | store route only; store and post | store route only | the prompt and the policy ("handed back in a store"); post returns never reach a till |
| SF3 | 2026 for web hand-backs | handed back in 2026; booked in at the centre in 2026 | handed back, arrivals placed back two days | same call (2,499.5 to 2,508.8, every reading inside the band) |
| SF4 | the refund half of an exchange | refund and replacement at one till in one visit; any till that day | one till, one visit | the policy's definition of an exchange |
| SF5 | a store's share | of value; of lines | of value | the policy measures the threshold on value; same call |
| SF6 | what is left | refunds less web hand-backs less exchange refunds; also less with-receipt refunds | refunds less the two legitimate kinds | the policy's two kinds; with-receipt refunds are not no-receipt refunds |
| SF7 | more than 30,000 pounds | strictly over; at or over | strictly over | same call (no store within 15 of the line) |
| SF8 | web sales | order value at dispatch; net of returns | order value at dispatch | the web sales file's field definition |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| review threshold | 30,000 pounds a year | refund_policy_2026.pdf, the covert review section |
| legitimate no-receipt refunds | web hand-backs and exchange refund halves | refund_policy_2026.pdf, the no-receipt section |
| hand-back to booked-in lag | placed back two days | estimator family spread: one to three days and calendar arrivals, 2,499.5 to 2,508.8 |
| exchange window and value floor | 20 minutes, 0.8 of the refund | estimator family spread: 15 to 30 minutes and 0.6 to 0.8, admitted by the reverse-order and completeness tests |
| opening hours and refund-enabled tills | per store | stores.csv |
| fit window for the shares | 2025 and 2026 | estimator family spread: eight fits, shares summing to 1.002 to 1.025 |

Variant battery: 101 variants (8 admitted share fits crossed with 12 admitted exchange nettings, and 5 readings of the
web hand-back total), every variant filing one answer, the golden review set; refused with their printed tests: the fit without own trade
(shares sum to 1.437), the 40-minute chance model (reverse residue 5.1 per cent), the pooled other-till rate (14.8 per
cent short), the 10-minute window (9.9 per cent short), full value or more (17.4 per cent short).

## Tried and rejected

- Gift-return seasonal amplitude per store against a pooled seasonal factor, with exchanges netted from the till: dropped at draw because exchanges, gift returns and fraud all scaled with own trade and one regression absorbed them.
- Regression to the mean in the forward window from a case register: dropped at draw because its persistence factor needed the corrected excess, coupling it to the other steps.
- Placebo netting a week either side as the golden (first two runs of core.py): chance at refund moments sat above the week-apart chance in peak weeks, and a pooled rate mixed cheap exchange lines with dearer ones; replaced by a fitted chance model netted within tenths of the chance scale, the week-apart placebo kept as an admitted rival.

## Frontier check

Run routes: generous (refund-share allocation, raw pairing at 15 minutes and 0.7 of value) reviews none; calibrated
(January refund share, value-matched pairing at ten minutes) reviews none; hedge (half till-sales and half refund share,
the mean of ten- and fifteen-minute raw pairing) reviews none; cut-off (till-sales share, value within 5 per cent inside
three minutes) reviews all six; four further settings each file a wrong set (core.py run_routes).
Validation handles: none for either stump's quantity. The returns log carries no store; the till journal carries no
exchange link; the exception list carries no figure. The reverse-order pairs check the chance netting, never a store's
exchanges forward; the shares summing to the chain check the fits in aggregate, never one store's share.
Forward window: the review is commissioned for 2027 against schemes running now, and each store's 2026 remainder is the
pace a review would stop (the world's schemes run through 2024 to 2026 at a steady rate on trade, so the 2026 pace is
the forward pace); the build files no leaver, suspension or case outcome that would end a scheme before 2027.
