# task35: which stores on Pellbrook's year-end no-receipt refund exception list get a covert refund review in 2027

## Stump core

`generator/core.py` (seed 3535) prints, in thousands of pounds of fictitious no-receipt refunds a year against the
refund policy's 30 (30,000 pounds):

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| s104 | 30 | -1.625 | 5.33 | 19.37 | 50.73 | 36.56 | forced |
| s117 | 30 | 90.94 | 13.3 | 50.75 | 126.3 | 87.63 | forced |
| s122 | 30 | 60.32 | 6.48 | -6.645 | 9.904 | 6.666 | S1 |
| s131 | 30 | 67.65 | 10.8 | -20.33 | 11.68 | 9.568 | S2 |
| s140 | 30 | -1.898 | 8.92 | 8.189 | 43.8 | 15.31 | forced |
| s153 | 30 | 3.771 | 6.38 | -30.31 | 10.2 | -17.95 | forced |

| Run route | Call | s104 | s117 | s122 | s131 | s140 | s153 |
|---|---|---|---|---|---|---|---|
| calibrated | wrong | -10.42 | 23.22 | 9.932 | 15.85 | -13.18 | -18.04 |
| cutoff | wrong | 75.28 | 145.4 | 41.61 | 66.9 | 48.43 | 35.34 |
| generous | wrong | -6.032 | -12.28 | -6.21 | -11.92 | -18.3 | -29.56 |
| hedge | wrong | 7.789 | 21.36 | -5.504 | -14.14 | -4.532 | -29.29 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | Reflex route |
|---|---|---|---|---|---|---|
| q_s104 | step1 | 4.914 | 4.825 to 5.061 | moves | - | lost |
| q_s122 | step1 | 1.741 | 1.514 to 1.992 | moves | - | lost |
| q_s131 | step1 | 4.46 | 4.07 to 4.584 | moves | - | lost |
| x_s117 | step2 | 36.54 | 28.94 to 39.34 | - | moves | lost |
| x_s131 | step2 | 37.7 | 31.46 to 49.98 | - | moves | lost |
| x_s153 | step2 | 58.93 | 56.68 to 60.31 | - | moves | lost |
| d_s117 | step3 | 17.16 | 17.16 to 17.16 | - | - | earned |
| d_s140 | step3 | 7.581 | 7.581 to 7.581 | - | - | earned |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| step1 lost alone | wrong | 58 |
| step2 lost alone | wrong | 58 |
| step1 and step2 lost | wrong | 30 |
| reflex route (every stump lost) | wrong | 30 |
| rigorous standard route | wrong | 30 |
| calibrated run route | wrong | 30 |
| cutoff run route | wrong | 30 |
| generous run route | wrong | 30 |
| hedge run route | wrong | 30 |

The golden call: covert reviews at s117, s122 and s131; none at s104, s140 or s153 (truth: s117 86.0, s122 58.3, s131
78.5 against s104 5.9, s140 0.0, s153 0.0). The margin, from core.py's stacked table: every one of the 141 admitted
readings files the golden call; the nearest any admitted reading comes to the line is 19.85 (s153's highest, the 2026
fit crossed with the 15-minute gap mixture), against twice the largest step spread of 18.37 (step 2 at s131, 9.19, the
gap mixture); step 3 is an identity on the ledger (spread 0.00) and the chain total's readings move a remainder by 0.46
at most. Per member, the nearest admitted reading against twice its larger step spread: s104 28.8 against 5.38, s117
54.0 against 14.78, s122 25.5 against 8.58, s131 27.5 against 18.37, s140 23.0 against 16.28, s153 19.8 against 9.47.
The stacked pair nearest the line at each member (an S1 form crossed with an S2 netting) is printed by core.py.
CORE PASS level 4 task35.

Unobserved part: which no-receipt refunds are register disbursements. No record marks one. The till cannot read a web
order, so a web order handed back in a store posts as a no-receipt refund with nothing tying it to the order; the
distribution centre books the returned item in by order but not by store; an exchange posts as a refund and a separate
sale; a cancelled special order's deposit is paid back at the service desk as a no-receipt refund, and the special-order
ledger books deposits taken, deposits applied at collection and the open deposits at each month end, never the
cancellation. The decision's quantity, what is left of a store's 2026 no-receipt refunds once its web hand-backs,
exchange refunds and deposits paid back are taken out, is a remainder of three components no row carries.
Instruments: (1) the refund log sees every no-receipt refund line by store, till and minute, blind to why; read raw
against till sales it files the exception list itself (s117, s140 and s104 at 1.9, 1.7 and 1.5 per cent of sales look
worst). (2) The distribution centre's web returns log sees every web line handed back in a store by order and arrival
day, blind to the store; it fixes the chain's total (2,508.8 thousand pounds in 2026) and its weekly clock. (3) Store
weekly till sales see each store's own trade, blind to its web catchment; read as the allocation key they put s122's
web hand-backs at 3.40 per cent of the chain's against a fitted 1.74. (4) The till journal of the listed stores' refund
tills sees every sale by minute, blind to which sale was an exchange; read raw (any sale within ten minutes) it files
s131's exchange refunds at 96.4 against 37.7. (5) The special-order ledger sees deposits taken and applied by order and
the open deposits by store at each month end, blind to cancellations; read as taken less applied it files s117's
deposits paid back at 29.90 against 17.16 and s140's at -0.62 against 7.58.
Referee: a falsification check on step 2's routes, reverse-order pairs at s131 (a sale, then a no-receipt refund at
the same till within 20 minutes): no exchange makes one, so the true exchange value found there is zero. The golden's
netting run backwards finds -1.23; raw pairing finds 71.2 (ten minutes, any value), 40.0 (ten minutes, 0.8 of value)
and 60.5 (fifteen minutes, 0.7 of value). It never observes a store's fictitious refunds or its forward exchanges.
Strongest standard route: on s122 (open by S1) the regression of store refunds on own sales with week effects, which
allocates the chain's web hand-backs by till-sales share, files 6.7 (no review) against 60.3: the web returns log's
weekly clock against s122's own refunds refutes it (fitted share 1.74 per cent against 3.40). On s131 (open by S2) the
standard value-matched exchange rule (a purchase of at least 0.8 of the refund within ten minutes) files 9.6 against
67.7: the reverse-order pairs in the till journal refute it (40.0 thousand pounds of exchanges that cannot exist).
Said out loud: S1 "web orders handed back in a store follow the web channel's clock and the store's catchment, not the
store's own till sales": four dependent steps remain (build the chain's weekly hand-back series from the returns log
placed back on the hand-back day, fit each store's weekly refunds on it against its own trade, check the fitted shares
sum to the chain and reproduce from one year to the next, carry each share to the 2026 total). S2 "a busy refund till
rings unrelated sales minutes after any refund, so a pairing rule finds chance pairs": four remain (set a window and
value floor that capture the exchanges, model each refund's chance of a qualifying sale from the till's trade that day
and its clock profile, net within cells of chance, check the netting on reverse-order pairs).
Worth: S1 at s122 41.7 over a family spread of 6.48 (6.4 times), band on q_s122 1.514 to 1.992 per cent; S2 at s131
58.7 over 10.8 (5.4 times), band on x_s131 31.46 to 49.98.
Regimes: S1's assumption (a store's web hand-backs are its share of the chain's weekly series) is checked on all 36
stores by the shares summing to the chain (0.985 to 1.035 across the eight admitted fits; 1.501 without the own-trade
control, refused) and by each form reproducing its shares from 2025 alone to 2026 alone (median store change 6.9 to 9.6
per cent on the admitted fits; 16.5 to 27.0 for the calendar-month levels and the surge differences, refused); it
cannot be checked store by store. S2's assumption (a refund's chance pairs follow the till's trade that day and its
clock profile) is checked on reverse-order pairs at every listed store (residue at most 3.6 per cent of a store's
refunds on admitted variants). The gap mixture (a short exchange component over a flat floor read from the 30 to 45
minute tail) passes both tests but overshoots at s131 (46.9 at 25 minutes and 0.7 of value against 37.7): the chance
floor falls through the hour after a refund (non-exchange pairs at s131 from 3.35 to 3.02 thousand pounds a minute
between the first and the last five minutes of the 45), a mild mis-specification no check a third party would run
refuses, so it is banded and s131 sits at 67.7 to clear it.
Sharp: S1 (1) the till-sales allocation reproduces the chain total exactly and ranks the exception list as the list
itself does; (2) the right route commits to the web series as the driver and stands behind the shares summing to one;
(3) the evidence is the returns log at chain and week grain against the store refund log at store and line grain;
(4) the correction differs in sign (s104 and s140 up, s122 and s131 down); (5) step 1 owns three share figures.
S2 (1) raw pairing passes its own check (almost every exchange is matched) and gives a plausible exchange share;
(2) the right route commits to a chance model, the reverse-order pairs its evidence; (3) the evidence is the till
journal at minute grain against the refund log; (4) the correction grows with the till's trade (96.4 against 37.7 at
s131, 48.7 against 37.6 at s140); (5) step 2 owns three exchange figures.
Earns: each hard step lost alone 58; any two hard steps lost 30 (45 or under); the reflex route 30 (35 or under); the
rigorous standard route 30; the calibrated run route 30, cutoff 30, generous 30, hedge 30 (each 45 or under).

## Build brief

World: Pellbrook, a homeware and clothing chain of 36 stores in England with a web shop, calendar 2024 to 2026.
`generator/core.py`'s `build_world(seed=3535)` is the world: every store's daily till sales; the chain's daily web
sales (dispatch value, growing about 32 per cent a year, with web events at Black Friday, a Boxing Day web sale, a
March and a July sale, a mid-May and a mid-September event); web orders handed back in stores on a return lag of 3 to
40 days, with 55 per cent of returns from orders dispatched 15 November to 22 December held back as gifts until after
27 December; each store's catchment share of those hand-backs; exchange refunds at each store at a store rate on its
trailing week of trade, the replacement sale at the same till a median four minutes later, like for like or dearer
(85 per cent) or a little cheaper; fictitious refunds at a store rate on its own daily trade, keyed flat across opening
hours (the members moved to `F_FINAL` on their own streams); the distribution centre booking each handed-back line in
one to three days after the hand-back; the listed stores' refund tills ringing sales by the footfall profile; special
orders (sofas, made-to-measure curtains and blinds) at the twelve stores with a home studio, s117 and s140 among the
listed ones: a 30 per cent deposit on an order of about 1,400 pounds, collection about eight weeks later (five weeks
longer for orders from 1 September 2026, when the sofa maker moved factory), 16 per cent cancelled before collection
with the deposit paid back in full at the service desk as a no-receipt refund on the day; s140's studio took no orders
from 1 September 2026 (its home floor refit). 383,254 no-receipt refund lines (150,123 in 2026), 63,697 refund-till
sales, 6,409 deposits taken and 5,199 applied in the ledger, 969 deposits paid back (334 in 2026); deposit refunds keep
their own clock (5.1 per cent of 2026's in the post-Christmas hand-back weeks, against 7.7 per cent of the year).
Frozen: the seed, every parameter in `MEMBER_SET`, `F_FINAL`, the special-order constants and `build_world`, the six
members and the 30 thousand pound line; the golden estimators (step 1: per-store least squares of weekly no-receipt
refunds on the chain's weekly hand-back series, the distribution centre's arrivals placed back two days, and the
store's own weekly till sales, no constant, 2025 and 2026; step 2: refund-then-sale pairs at the same till within 20
minutes with a sale of at least 0.8 of the refund, each refund's chance of such a sale from the till's qualifying sales
that day and its trade by clock time (weekdays and Sundays apart), netted within tenths of the chance scale; step 3:
the store's open deposits at the end of 2025, plus deposits taken in 2026, less deposits applied in 2026, less open
deposits at the end of 2026; the chain total in the remainder: the returns log's store-route lines placed back two
days, summed for 2026); the admission tests (shares summing to the chain within 0.90 to 1.10 and reproducing from 2025
alone to 2026 alone within a median 10 per cent; the reverse-order residue within 4 per cent of a store's refunds and
the shortfall against the 30-minute 0.7 netting within 8 per cent; for the reverse-order baseline, the chance model's
chance before a refund over after within 0.95 to 1.05) and every route in core.py.
Files: (1) `no_receipt_refunds_2024_2026.csv`, the point-of-sale refund log, one row per refund line (store, till,
timestamp to the second, value, tender, operator, reason code as keyed), with with-receipt refunds, voids and their
re-keys, and training-mode lines as texture; (2) `refund_till_journal_2026.csv`, every transaction at the listed
stores' refund-enabled tills in 2026 (store, till, timestamp, value, type), the exchange replacement sales among them
unmarked; (3) `store_trading_weekly_2024_2026.csv`, each store's till sales by week; (4)
`web_returns_received_2024_2026.csv`, the distribution centre's returns log, one row per returned line (order, dispatch
date, return route store or post, booked-in date, refund value), no store; (5) `web_sales_daily_2023_2026.csv`, web
order value by dispatch day; (6) `special_order_deposits_2024_2026.csv`, the special-order ledger, one row per deposit
line (order, store, date, line type taken or applied at collection, deposit value), no cancellation line and no link to
any refund; (7) `special_order_open_deposits_month_end.xlsx`, each studio store's open deposits at every month end from
December 2023 to December 2026 (field definition: deposits on orders not yet collected or cancelled); (8)
`refund_policy_2026.pdf`, the governing document: a no-receipt refund is legitimate only for a web order handed back in
a store, as the refund half of an exchange (the refund and the replacement purchase in one visit at one till), or to
pay back in full the deposit on a special order cancelled before collection; the covert review threshold of 30,000
pounds of other no-receipt refunds in a year, measured on value; (9) `exception_list_2026.xlsx`, the six listed stores
in store order with no figure or rank; (10) `stores.csv`, store number, town, format, opening hours, refund-enabled
tills, home studio yes or no; (11) `trading_calendar_2024_2026.csv`, closures and bank holidays (s140's home floor refit
from 1 September 2026 as a store note); distractors (12) `gift_card_liability_2026.csv` and (13)
`stock_count_variances_2026.csv`.
Never filed: a store on any web return line or any catchment, footfall or postcode table; an exchange flag, basket or
link between a refund and a sale; a cancellation flag, date or count, or any link between a refund line and an order;
any sentence that web hand-backs follow the web calendar, that pairs arise by chance, how to match an exchange (window,
value), or how to derive deposits paid back (no roll-forward, no "balance" method sentence); the words chance,
coincidence, placebo, catchment, reverse order, roll-forward; any ranking or figure on the exception list.
Goldens: `store_refund_bridge_2026.csv` (one row per listed store: no-receipt refunds, share of the chain's in-store web
hand-backs, web hand-backs, exchange refunds, deposits paid back on cancelled special orders (zero at the four stores
without a studio), what is left, review yes or no) and `covert_review_plan_2027.xlsx` (sheet one the review list and
the three stores not reviewed; the chain's 2026 in-store web hand-backs 2,508.8 thousand pounds; the bridge; a routes
sheet with the admitted variants and the refused readings with their tests), every figure from `generator/figures.json`.
Free: the nouns beyond the people and Pellbrook, the reason codes, operator ids, tender mix, the texture and the two
distractors, the policy's genre and length.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: each listed store's share of the chain's 2026 web hand-backs | hard | S1 | q_s104 4.914, q_s122 1.741, q_s131 4.460 per cent | 27.5 |
| Independent step 2: the value of exchange refunds each listed store paid in 2026 | hard | S2 | x_s117 36.54, x_s131 37.70, x_s153 58.93 thousand pounds | 27.5 |
| Independent step 3: the deposits each listed studio store paid back on cancelled special orders in 2026 | demanding | none | d_s117 17.16, d_s140 7.58 thousand pounds | 20 |

Pair test: core.py's lattice moves step 1's figures only with S1 and step 2's only with S2; step 3's figures move with
neither (core.py: no figure moves with another step's stump). Step 1 lost alone files s122 at 18.7 (no review) and
earns 58; step 2 lost alone files s131 at 8.9 and earns 58; both lost earn 30.
Step 3 against step 1: step 3 reads the special-order ledger and its month-end balances only; step 1 reads the refund
log, the till sales and the returns log. A run that allocates the hand-backs by till-sales share (S1 lost) still files
d_s117 17.16 and d_s140 7.58; a run that takes deposits taken less applied (step 3 lost: 29.90 and -0.62) still fits
q_s122 1.741, because step 1's graded shares are identical with the deposit refunds in the world and without them
(core.py's independence lines: s104 4.914, s122 1.741, s131 4.460 both ways; the deposit refunds sit at s117 and s140
and keep their own clock, 5.1 per cent of them in the post-Christmas hand-back weeks).
Step 3 against step 2: step 2 reads the refund-till journal and the refund log; a deposit paid back has no replacement
sale, so it pairs with a sale only by chance and nets out (x_s117 36.54 with the deposit refunds, 36.60 without; x_s131
37.70 and x_s153 58.93 both ways). A run that nets exchanges right can leave the balances out, and a run that rolls the
deposits forward can count every refund followed by a sale.
Combine: what is left at a store = its 2026 no-receipt refunds less step 1's share times the chain's 2026 hand-backs
(2,508.8) less step 2's exchange refunds less step 3's deposits paid back; a store is reviewed above 30. The remainders
(s104 -1.6, s117 90.9, s122 60.3, s131 67.7, s140 -1.9, s153 3.8) need all three steps and are not graded; with step 3
lost alone (taken less applied) s117 files 78.2 and s140 6.3, the same call.
Points shape: step 1 27.5, step 2 27.5, step 3 20 (75 in all), largest item 10.0; one hard step lost 58, two lost 30,
the reflex route 30.

## Alternative paths

Valid routes: step 1, eight fits of the share (2025 and 2026 with and without a constant, with last week's own sales,
2024 to 2026 with and without a constant, 2026 alone, arrivals placed back one or three days) file s122 at 1.594 to
1.912 per cent and s104 at 4.864 to 5.022; step 2, seventeen nettings admitted by their tests (the chance model at 15 to
30 minutes and 0.6 to 0.8 of value, the other refund till at the same moment, the same clock time a week either side,
45 minutes either side, the reverse-order pairs as the baseline at 20 and 25 minutes, the gap mixture at 15 to 25
minutes) file s131 at 34.54 to 46.89 and s153 at 57.29 to 59.71; step 3, one answer: the roll-forward is an identity on
the ledger (taken less applied plus the fall in open deposits), so every correct route files d_s117 17.16 and d_s140
7.58; the chain total, arrivals placed back one to three days, spread, or taken by calendar, 2,499.5 to 2,508.8. Every
one of the 141 crossings files the golden review set.
Wrong approaches: (1) web hand-backs allocated by till-sales share with every refund followed by a sale within ten
minutes counted an exchange (the exception list's own reading made careful) files s104 19.4, s117 50.7, s122 -6.6,
s131 -20.3, so reviews s117 alone; the returns log's weekly clock against each store's refunds and the reverse-order
pairs rule it out. (2) A strict exchange rule (value within 5 per cent inside three minutes) files every store above 30;
it finds 9.2 of s131's 37.7 and 13.5 of s153's 58.9 because exchanges take a median four minutes and a fifth are dearer
replacements, which the till journal's refund-to-sale gaps show. (3) Deposits paid back read as taken less applied
(29.90 at s117, -0.62 at s140) or as 2026 deposits never collected (40.38, 6.05): the month-end open deposits rule both
out, since a store cannot pay back a negative sum and an order still open at the year end has paid nothing back.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | each listed store's 2026 no-receipt refunds, voids and with-receipt lines out | assembly-reconciliation | the refund log's receipt and void fields | exact | narrow look at broad data: void re-keys and training lines left in (a careful run files it right) | - | not graded (rebuilt by every run) |
| R2 | each store's share of the chain's 2026 web hand-backs (q_s104 4.914, q_s122 1.741, q_s131 4.460 per cent) | modeling | the policy's definition and the returns log | the eight admitted fits | method shortcut: the chain's hand-backs allocated by till-sales share (2.81, 3.40, 5.63) | - | Step 1 result |
| R3 | the value of exchange refunds at s117, s131, s153 (36.54, 37.70, 58.93) | decomposition-attribution | the policy's definition of an exchange | the seventeen admitted nettings | method shortcut: every refund followed by a sale within ten minutes counted (103.4, 96.4, 79.2) | - | Step 2 result |
| R4 | the deposits paid back on cancelled special orders at s117 and s140 (17.16, 7.58) | assembly-reconciliation | the policy's third kind and the ledger's field definitions | exact (3 per cent floor) | unfinished chain: deposits taken less applied, the change in open deposits left out (29.90, -0.62) | - | Step 3 result |
| R5 | reverse-order pairs at s131 hold no exchange value (-1.23 on the golden netting) | self-verification | the till journal | -2.0 to 2.0 | self-confirming check: the pairing judged by how many exchanges it finds, never run backwards | R3 | not graded (referee) |
| R6 | the review set: s117, s122, s131 | synthesis | the policy's 30,000 pound threshold | every admitted crossing | stopped at the first story: the exception list's ratio read as the answer | R1, R2, R3, R4 | Recommendation |

Carry-forward: R2's three figures belong to step 1 and move with S1 only; R3's three to step 2 and move with S2 only;
R4's two to step 3 and move with no stump; the chain's 2026 hand-backs (2,508.8) are a small ask under instruction
following; R6 is the call.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 no-receipt refunds by store | Missed | Right | Right |
| R2 web hand-back shares | Missed | Missed | Right |
| R3 exchange refunds | Missed | Missed | Right |
| R4 deposits paid back | Missed | Missed | Right |
| R5 reverse-order check | Missed | Missed | Right |
| R6 review set | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: "a busy refund till rings unrelated sales minutes after any refund"; rescues 1 of 6 results (the
coded fix, a three-minute value-matched rule, misses the call and keeps none of step 2)
Pair estimate: the careful but hurried pass earns 10 on the v6 rubric (instruction following), 30 if it finishes the
deposit roll-forward, 45 or under either way

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | a no-receipt refund | every refund line without a receipt; net of voids and their re-keys; with training-mode lines | net of voids, training lines out | the refund log's void and mode fields; same call |
| SF2 | a web return handed back in a store | store route only; store and post | store route only | the prompt and the policy ("handed back in a store"); post returns never reach a till |
| SF3 | 2026 for web hand-backs | handed back in 2026; booked in at the centre in 2026 | handed back, arrivals placed back two days | same call (2,499.5 to 2,508.8, every reading inside the band) |
| SF4 | the refund half of an exchange | refund and replacement at one till in one visit; any till that day | one till, one visit | the policy's definition of an exchange |
| SF5 | a store's share | of value; of lines | of value | the policy measures the threshold on value; same call |
| SF6 | what is left | refunds less web hand-backs, exchange refunds and deposits paid back; also less with-receipt refunds | refunds less the three legitimate kinds | the policy's three kinds; with-receipt refunds are not no-receipt refunds |
| SF7 | more than 30,000 pounds | strictly over; at or over | strictly over | same call (no admitted reading within 19 of the line) |
| SF8 | deposits paid back in 2026 | deposits leaving the open book other than by collection in 2026; cancellations of orders placed in 2026 | the 2026 movement of the open book | the prompt's "paid back ... in 2026" and the policy's third kind (paid back on cancellation, in full) |
| SF9 | a cancelled order's deposit | paid back in full; kept in part as a cancellation charge | in full | the policy's special-order clause (refundable in full before collection) |
| SF10 | open deposits at the year end | at 31 December; at the last trading day | at 31 December | the month-end file's field definition (calendar month ends); same call |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| review threshold | 30,000 pounds a year | refund_policy_2026.pdf, the covert review section |
| legitimate no-receipt refunds | web hand-backs, exchange refund halves and deposits paid back on cancelled special orders | refund_policy_2026.pdf, the no-receipt section |
| deposit paid back on cancellation | in full, before collection | refund_policy_2026.pdf, the special-order clause |
| open deposits | deposits on orders not yet collected or cancelled, at each month end | special_order_open_deposits_month_end.xlsx, its field definition |
| hand-back to booked-in lag | placed back two days | estimator family spread: one to three days and calendar arrivals, 2,499.5 to 2,508.8 |
| exchange window and value floor | 20 minutes, 0.8 of the refund | estimator family spread: 15 to 30 minutes and 0.6 to 0.8, admitted by the reverse-order and completeness tests |
| opening hours, refund-enabled tills, home studio | per store | stores.csv |
| fit window for the shares | 2025 and 2026 | estimator family spread: eight fits, shares summing to 0.985 to 1.035 |

Variant battery: 141 variants (8 admitted share fits crossed with 17 admitted exchange nettings, and 5 readings of the
web hand-back total), every variant filing one answer, the golden review set; step 3 is an identity on the ledger (one
answer). Refused with their printed tests: the fit without own trade (shares sum to 1.501), the calendar-month levels
beside the chain series (median store change from 2025 to 2026 of 16.9 and 16.5 per cent), the surge differences over
the chain's hand-backs (shares sum to 0.420) and over the chain's own surge excess (27.0 per cent from year to year;
it alone would move the set, s117 to 10.7 and s140 to 40.3, and its shares do not survive one surge to the next:
s117 5.30 per cent on the 2025 surge against 8.19 on 2026's, s140 2.52 against 0.97, the fitted shares 4.99 and 2.65),
the 40-minute chance model (reverse residue 5.0 per cent), the pooled other-till rate (14.8 per cent short), the
10-minute window (9.9 per cent short), full value or more (17.1 per cent short). The calendar-month levels, if
admitted, would file the same set (s140 at 11.1 at most).

## Tried and rejected

- Gift-return seasonal amplitude per store against a pooled seasonal factor, with exchanges netted from the till: dropped at draw because exchanges, gift returns and fraud all scaled with own trade and one regression absorbed them.
- Regression to the mean in the forward window from a case register: dropped at draw because its persistence factor needed the corrected excess, coupling it to the other steps.
- Placebo netting a week either side as the golden (first two runs of core.py): chance at refund moments sat above the week-apart chance in peak weeks, and a pooled rate mixed cheap exchange lines with dearer ones; replaced by a fitted chance model netted within tenths of the chance scale, the week-apart placebo kept as an admitted rival.
- The chain's 2026 web hand-backs and that per hundred pounds of web sales as step 3: refused at review because it is a filtered sum and a ratio every route earns and it shares the placed-back series with step 1's regressor; the total stays as a small ask under instruction following and step 3 became the deposit roll-forward.
- Third-step candidates screened in the repair: gift returns (they peak with the January web hand-backs and tangle with S1); a marketplace hand-back channel (S1's allocation again, two catches side by side); a product recall (a per-store before and after difference competes); price-promise claims (no plausible chain record without a store one); credit notes (the till records the refund tender, so a filter, and an exchange settled by credit note would double count S2); a forward run-rate (it needs steps 1 and 2).
- Warranty failures by age on each store's sales cohorts as step 3: deferred, because early-life failures after the Christmas electricals peak land beside S1's January surge, cohort completion is a saturated lesson, and the build would take about three and a half hours.

## Frontier check

Run routes: generous (refund-share allocation, raw pairing at 15 minutes and 0.7 of value) reviews none; calibrated
(January refund share, value-matched pairing at ten minutes) reviews none; hedge (half till-sales and half refund share,
the mean of ten- and fifteen-minute raw pairing) reviews none; cut-off (till-sales share, value within 5 per cent inside
three minutes) reviews all six; four further settings each file a wrong set (core.py run_routes). Every route is given
step 3 right, so the prices rest on the two hard steps alone.
Validation handles: none for either stump's quantity. The returns log carries no store; the till journal carries no
exchange link; the exception list carries no figure; the special-order ledger carries no cancellation. The
reverse-order pairs check the chance netting, never a store's exchanges forward; the shares summing to the chain and
reproducing from year to year check the fits in aggregate, never one store's share.
Forward window: the review is commissioned for 2027 against schemes running now, and each store's 2026 remainder is the
pace a review would stop (the world's schemes run through 2024 to 2026 at a steady rate on trade, so the 2026 pace is
the forward pace); the build files no leaver, suspension or case outcome that would end a scheme before 2027.

