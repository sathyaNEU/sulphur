# task35: which stores on Pellbrook's year-end no-receipt refund exception list get a covert refund review in 2027

## Stump core

`generator/core.py` (seed 3535) prints, in thousands of pounds of fictitious no-receipt refunds a year against the
refund policy's 30 (30,000 pounds):

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| s104 | 30 | -1.963 | 10.7 | 19.25 | 54.18 | 36.53 | forced |
| s117 | 30 | 81.78 | 14.8 | 52.03 | 130.3 | 87.53 | forced |
| s122 | 30 | 60.35 | 10.8 | -6.668 | 14.23 | 6.681 | S1 |
| s131 | 30 | 67.65 | 16.2 | -20.43 | 18.96 | 9.682 | S2 |
| s140 | 30 | -2.735 | 14 | 7.717 | 45.27 | 15.26 | forced |
| s153 | 30 | 3.77 | 15.8 | -30.24 | 14.68 | -17.76 | forced |

| Run route | Call | s104 | s117 | s122 | s131 | s140 | s153 |
|---|---|---|---|---|---|---|---|
| calibrated | wrong | -9.491 | 25.95 | 10.35 | 16.38 | -11.5 | -17.66 |
| cutoff | wrong | 74.98 | 145.1 | 41.56 | 66.85 | 48.38 | 35.33 |
| generous | wrong | -6.541 | -13.27 | -6.612 | -12.41 | -18.11 | -29.92 |
| hedge | wrong | 7.511 | 21.79 | -5.686 | -14.34 | -4.646 | -29.35 |
| value match, equal split | wrong | 27.7 | 26.4 | 27.4 | 47.3 | 7.6 | 8.7 |
| value match, unique matches | wrong | 36.8 | 54.6 | 84.1 | 66.1 | 85.8 | 33.6 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | Reflex route |
|---|---|---|---|---|---|---|
| q_s104 | step1 | 4.917 | 4.697 to 5.165 | moves | - | lost |
| q_s122 | step1 | 1.734 | 1.253 to 2.208 | moves | - | lost |
| q_s131 | step1 | 4.466 | 3.845 to 4.929 | moves | - | lost |
| x_s117 | step2 | 36.14 | 26.45 to 45.22 | - | moves | lost |
| x_s153 | step2 | 58.95 | 55.34 to 63.96 | - | moves | lost |
| d_s117 | step3 | 16.02 | 15.54 to 16.50 (3 per cent) | - | - | earned |
| d_s140 | step3 | 6.61 | 6.41 to 6.81 (3 per cent) | - | - | earned |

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
| value match, equal split (shares, exchanges and deposits each matched on value) | wrong | 19 |
| value match, unique matches only | wrong | 38 |

The golden call: covert reviews at s117, s122 and s131; none at s104, s140 or s153 (truth: s117 85.9, s122 58.2, s131
78.6 against s104 5.9, s140 0.0, s153 0.0). The margin, measured as the judge measures it: every admitted reading of
the three steps stacked at once, 7,650 readings a store (18 share forms, 85 nettings, 5 readings of the chain total;
step 3 is an identity on the ledger, one answer), and every one files the golden call. Worst case per store (core.py's
stacked table): s104 -11.6 to 4.2, s117 65.0 to 97.4, s122 49.8 to 73.9, s131 51.5 to 87.2, s140 -14.4 to 12.0, s153
-12.6 to 10.8. The nearest approach is 18.04 at s140 (the 2025-26 calendar-month levels, a week either side at 20
minutes and any value, the chain total as booked in). Twice the largest step range is 41.98 (step 1 at s140, 20.99),
so the rule "nearest approach beyond twice the largest step spread" is NOT MET; per store the nearest approach against
twice its own largest range: s104 25.8 against 15.65 (held), s117 35.0 against 38.68, s122 19.8 against 31.95, s131
21.5 against 36.26, s140 18.0 against 41.98, s153 19.2 against 34.82. No store and no step can meet it here: a
clean store's remainder sits near zero, 30 from the line, and the defensible share forms alone span 21 at s140. First
differences, refused on their residuals, file the golden set too if admitted (s122 71.2 to 79.3, s140 -2.0 to 3.4).
CORE PASS level 4 task35.

Unobserved part: which no-receipt refunds are register disbursements. No record marks one. The till cannot read a web
order, so a web order handed back in a store posts as a no-receipt refund with nothing tying it to the order; the
distribution centre books the returned item in by order but not by store; an exchange posts as a refund and a separate
sale; a cancelled special order's deposit is paid back at the service desk as a no-receipt refund, and the special-order
ledger books deposits taken, deposits applied at collection and the open deposits at each month end, never the
cancellation. Every line sits on the chain's price points, so a value names no line: a 2026 store-route web return
has a median of 37 refund lines of its value at the stores in the one to three days before it was booked in (exactly
one for 0.04 per cent), and 906 of s117's 916 unapplied deposits have more than one refund line of their value after
them. The decision's quantity, what is left of a store's 2026 no-receipt refunds once its web hand-backs, exchange
refunds and deposits paid back are taken out, is a remainder of three components no row carries.
Instruments: (1) the refund log sees every no-receipt refund line by store, till and minute, blind to why; read raw
against till sales it files the exception list itself (s117, s140 and s104 at 1.9, 1.7 and 1.5 per cent of sales look
worst). (2) The distribution centre's web returns log sees every web line handed back in a store by order and arrival
day, blind to the store; it fixes the chain's total (2,509.6 thousand pounds in 2026, 2,500.1 to 2,509.6 across the
booking-in lags no file states) and its weekly clock. (3) Store weekly till sales see each store's own trade, blind to
its web catchment; read as the allocation key they put s122's web hand-backs at 3.40 per cent of the chain's against a
fitted 1.73. (4) The till journal of the listed stores' refund tills sees every sale by minute, blind to which sale was
an exchange; read raw (any sale within ten minutes) it files s131's exchange refunds at 96.6 against 37.6. (5) The
special-order ledger sees deposits taken and applied by order and the open deposits by store at each month end, blind
to cancellations; read as taken less applied it files s117's deposits paid back at 27.38 against 16.02 and s140's at
-0.12 against 6.61.
Referee: a falsification check on step 2's routes, reverse-order pairs at s131 (a sale, then a no-receipt refund at
the same till within 20 minutes): no exchange makes one, so the true exchange value found there is zero. The golden's
netting run backwards finds -2.02; raw pairing finds 71.3 (ten minutes, any value), 39.5 (ten minutes, 0.8 of value)
and 60.6 (fifteen minutes, 0.7 of value). It never observes a store's fictitious refunds or its forward exchanges.
Strongest standard route: on s122 (open by S1) the regression of store refunds on own sales with week effects, which
allocates the chain's web hand-backs by till-sales share, files 6.7 (no review) against 60.3: the web returns log's
weekly clock against s122's own refunds refutes it (fitted share 1.73 per cent against 3.40). On s131 (open by S2) the
standard value-matched exchange rule (a purchase of at least 0.8 of the refund within ten minutes) files 9.7 against
67.7: the reverse-order pairs in the till journal refute it (39.5 thousand pounds of exchanges that cannot exist).
Matching on value, the route the pack's values invite, fails on the price points: an equal split of each return over
its candidate lines files s122 at 3.506 per cent and s104 at 4.184, unique matches file s122 at 1.246, s104 3.821 and
s131 4.983 (one return in 2,500 has a unique candidate), and both file a wrong call.
Said out loud: S1 "web orders handed back in a store follow the web channel's clock and the store's catchment, not the
store's own till sales": four dependent steps remain (build the chain's weekly hand-back series from the returns log
placed back on the hand-back day, fit each store's weekly refunds on it against its own trade, check the fitted shares
sum to the chain and hold in weeks the fit left out, carry each share to the 2026 total). S2 "a busy refund till rings
unrelated sales minutes after any refund, so a pairing rule finds chance pairs": four remain (set a window and value
floor that capture the exchanges, model each refund's chance of a qualifying sale from the till's trade that day and
its clock profile, net within cells of chance, check the netting on reverse-order pairs).
Worth: S1 at s122 41.9 over a family spread of 10.8 (3.9 times), band on q_s122 1.253 to 2.208 per cent; S2 at s131
59 over 19.6 (3.0 times); step 2 is graded at x_s117 and x_s153 (bands 26.45 to 45.22 and 55.34 to 63.96), and of
130 raw pairing rules (windows 2 to 30 minutes, any value to full value or more, value within 0 to 20 per cent) none
lands two graded exchange figures (core.py's `raw pairing grid`).
Regimes: every refusal rests on a figure from the files, never a house cut. S1's assumption (a store's web hand-backs
are its share of the chain's weekly series) is checked on all 36 stores: the 18 admitted forms' shares sum to 0.986 to
1.113 of the chain, and every admitted form that leaves weeks out holds in them (the largest outside loading is the 2025
fit's at s122, -0.42 share points, t -2.2). Refused: the fit without own trade (shares sum to 1.504: half as much again as the chain handed
back); the surge differences over the chain's hand-backs (shares sum to 0.416 and 0.440); the surge differences over
the chain's own surge excess (in the weeks they did not fit on, s140's refunds less the 2025-26 surge share still load
1.70 share points of the chain series, t 9.1; s131's less the 2024-25 surge share load -1.69, t -7.8); first
differences (their residuals' lag-one autocorrelation is -0.60 to -0.42 at the listed stores, the mark of white level
errors differenced, and the levels fit's own residuals sit at -0.14 to 0.17). The surge forms against the fits (share
per cent: full fit, surge weeks left out, 2024-25 surge, 2025-26 surge): s117 5.37, 5.50, 5.62, 6.48; s140 2.68, 2.87,
2.28, 1.08; s122 1.73, 1.66, 2.64, 1.69; s131 4.47, 4.46, 6.05, 4.26. The fit without the surge weeks agrees with the
full fit at every store (0.19 points at most); the surge-only share disagrees with both and with itself from one
winter to the next. Placed where it is, s140 cannot keep the set under the 2025-26 surge form (it files 37.5): a clean
store's remainder sits at its truth, zero, and that form moves it by 40.2. S2's assumption (a chance pair is as likely
before a refund as after it) is checked in the till journal: the ten minutes past the golden's 20-minute window hold
8,916 forward against 9,015 reverse pairs (-0.7 standard errors) and the fifth of value under its 0.8 floor 2,522
against 2,496 (0.4), so the golden window is complete; the 10-minute window leaves out 9,826 forward against 9,150
reverse (4.9 standard errors, all of it from 10 to 15 minutes) and full value or more leaves out 3,288 against 2,096
(16.2), both refused; the pooled other-till rate is refused because the other till's chance of a qualifying sale runs
from 0.10 to 0.51 across refund values (chi-square of equal chance 2,300 on 5 degrees of freedom); and where chance alone would pair most of the refund
value, a value-weighted chance of one half or more (any value at 25, 30 and 40 minutes and 0.6 at 40 minutes, 0.51
to 0.70 for every basis; the kept settings sit at 0.48 at most), the excess a netting reads is the small difference of
two large counts, so those forms are refused; and a netting in value cells only assumes a refund's chance is the same
at opening as at lunchtime, which its own placebo moments refute (within the six value cells, chance across the three
parts of the day: chi-square 360 to 1,816 on 12 degrees of freedom, against a cut of 3 df + 6 sqrt(2 df) = 65), so all
64 such forms not already refused on chance are refused. The gap mixture
passes and overshoots at s131 (46.7 at 25 minutes and 0.7 of value against 37.6): the chance floor falls through the
hour after a refund (non-exchange pairs at s131 from 3.47 to 3.23 thousand pounds a minute between the first and the
last five minutes of the 45), so it is banded.
Sharp: S1 (1) the till-sales allocation reproduces the chain total exactly and ranks the exception list as the list
itself does; (2) the right route commits to the web series as the driver and stands behind the shares summing to one;
(3) the evidence is the returns log at chain and week grain against the store refund log at store and line grain;
(4) the correction differs in sign (s104 and s140 up, s122 and s131 down); (5) step 1 owns three share figures.
S2 (1) raw pairing passes its own check (almost every exchange is matched) and gives a plausible exchange share;
(2) the right route commits to a chance model, the reverse-order pairs its evidence; (3) the evidence is the till
journal at minute grain against the refund log; (4) the correction grows with the till's trade (96.6 against 37.6 at
s131, 49.3 against 37.7 at s140); (5) step 2 owns three exchange figures.
Earns: each hard step lost alone 58; any two hard steps lost 30 (45 or under); the reflex route 30 (35 or under); the
rigorous standard route 30; the calibrated run route 39, cutoff 30, generous 30, hedge 30; value matching with an
equal split 19, with unique matches 38 (each 45 or under).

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
orders at the twelve stores with a home studio, s117 and s140 among the listed ones, the deposit taken as a
special-order desk takes it: made-to-measure curtains and blinds (orders about 320 pounds) a quarter of the order to the
nearest ten pounds, 30 to 100 pounds, and sofas (three orders in ten) a flat 100 pounds; collection about eight weeks
later (five weeks longer for orders from 1 September 2026, when the sofa maker moved factory), 16 per cent cancelled
before collection with the deposit paid back in full at the service desk as a no-receipt refund on the day; s140's
studio took no orders from 1 September 2026 (its home floor refit). 387,759 no-receipt refund lines (151,508 in 2026),
63,697 refund-till sales, 35,079 deposits taken and 28,476 applied in the ledger, 5,474 deposits paid back (1,719 in
2026); deposit refunds keep their own clock (6.9 per cent of 2026's by value in the post-Christmas hand-back weeks,
which hold 9.0 per cent of the year's days).
Price architecture (`TIERS`, `price_point`): every value in the world sits on one of the chain's price points, a ladder
of 30 tiers from 2 to 150 pounds; a value takes its nearest tier on a log scale and is priced round or a penny under
(for example 25.00 or 24.99), the choice read off the value's own trailing digits with no draw, round prices commoner
up the ladder and every tier from 60 pounds round. It holds for web lines and their in-store refunds (a hand-back's
till refund keeps its line's value), till sales, exchange refunds and their replacements, fictitious refunds, and the
deposits. So every refund value is shared by many lines of every kind: 41 distinct values among 2026's refund lines; a
2026 store-route web return has a median of 37 refund lines of its value at the stores in the one to three days before
it was booked in; at 100 pounds the 2026 refund lines are 951 deposit paybacks, 506 web hand-backs, 43 fictitious and 8
exchange refunds; 906 of s117's 916 unapplied deposits have more than one refund line of their value after them.
Store numbering (`store_numbers`): the thirty unlisted stores are drawn and computed under working labels and numbered
across s101 to s160 with gaps, on their own stream, the six listed numbers kept (the thirty: s103, s106, s108, s109, s111, s112,
s113, s115, s118, s120, s121, s123, s126, s127, s129, s130, s132, s133, s134, s137, s141, s142, s143, s144, s146, s147,
s152, s154, s155, s156; the studios s103, s109, s115, s117, s120, s127, s132, s137, s140, s146, s154, s155). Labels
only: core.py's output is byte-identical with the numbering switched off.
Frozen: the seed, every parameter in `MEMBER_SET`, `F_FINAL`, the special-order constants, `TIERS` and `price_point`,
`store_numbers` and `build_world`, the six members and the 30 thousand pound line; the golden estimators (step 1: per-store least squares of weekly no-receipt
refunds on the chain's weekly hand-back series, the distribution centre's arrivals placed back two days, and the
store's own weekly till sales, no constant, 2025 and 2026; step 2: refund-then-sale pairs at the same till within 20
minutes with a sale of at least 0.8 of the refund, each refund's chance of such a sale from the till's qualifying sales
that day and its trade by clock time (weekdays and Sundays apart), netted within tenths of the chance scale; step 3:
the store's open deposits at the end of 2025, plus deposits taken in 2026, less deposits applied in 2026, less open
deposits at the end of 2026; the chain total in the remainder: the returns log's store-route lines placed back two
days, summed for 2026, a reading no file states: every lag from 0 to 3 days is in the battery); the refusals, each on
a figure from the files (S1: shares that miss the chain's hand-backs by a quarter or more, a loading of three standard
errors or more on the chain series in the weeks a form did not fit on, first-difference residuals at -0.5; S2: a
forward excess of three standard errors or more in the stretch a netting leaves out, ten minutes past its window or a
fifth of value under its floor; a pooled rate against the other till's chance by refund value; a value-weighted
chance of a qualifying sale of one half or more over the listed stores in a netting's window at its floor; a netting in
value cells only whose own placebo's chance differs across the parts of the day within the value cells, by the test the
pooled rate fails; the battery runs each of five chance bases, the chance model, the other till, the reverse-order
baseline, a week either side and 45 minutes either side, at windows of 15, 20, 25, 30 and 40 minutes and floors of any
value, 0.6, 0.7 and 0.8, the placebo bases also in value cells only) and every route in
core.py. The cell chance is the refund-value-weighted mean of its refunds' chances; the chance model's clock profile
counts transactions.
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
value), the booking-in lag in days, a price list or any table of price points, or how to derive deposits paid back (no roll-forward, no "balance" method sentence); the words chance,
coincidence, placebo, catchment, reverse order, roll-forward; any ranking or figure on the exception list.
Goldens: `store_refund_bridge_2026.csv` (one row per listed store: no-receipt refunds, share of the chain's in-store web
hand-backs, web hand-backs, exchange refunds, deposits paid back on cancelled special orders (zero at the four stores
without a studio), what is left, review yes or no) and `covert_review_plan_2027.xlsx` (sheet one the review list and
the three stores not reviewed; the chain's 2026 in-store web hand-backs 2,509.6 thousand pounds; the bridge; a routes
sheet with the admitted variants and the refused readings with their tests), every figure from `generator/figures.json`.
Free: the nouns beyond the people and Pellbrook, the reason codes, operator ids, tender mix, the texture and the two
distractors, the policy's genre and length.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: each listed store's share of the chain's 2026 web hand-backs | hard | S1 | q_s104 4.917, q_s122 1.734, q_s131 4.466 per cent | 27.5 |
| Independent step 2: the value of exchange refunds each listed store paid in 2026 | hard | S2 | x_s117 36.14, x_s153 58.95 thousand pounds | 27.5 |
| Independent step 3: the deposits each listed studio store paid back on cancelled special orders in 2026 | demanding | none | d_s117 16.02, d_s140 6.61 thousand pounds | 20 |

Pair test: core.py's lattice moves step 1's figures only with S1 and step 2's only with S2; step 3's figures move with
neither (core.py: no figure moves with another step's stump). Step 1 lost alone files s122 at 18.5 (no review) and
earns 58; step 2 lost alone files s131 at 8.7 and earns 58; both lost earn 30.
Step 3 against step 1: step 3 reads the special-order ledger and its month-end balances only; step 1 reads the refund
log, the till sales and the returns log. A run that allocates the hand-backs by till-sales share (S1 lost) still files
d_s117 16.02 and d_s140 6.61; a run that takes deposits taken less applied (step 3 lost: 27.38 and -0.12) still fits
q_s122 1.734, because step 1's graded shares are identical with the deposit refunds in the world and without them
(core.py's independence lines: s104 4.917, s122 1.734, s131 4.466 both ways; the deposit refunds sit at the studio
stores and keep their own clock, 6.9 per cent of 2026's by value in the post-Christmas hand-back weeks). Matching a
deposit to a refund line of its value does not carry step 3 either: the first match files s117 at 40.87 and s140 at
6.24, unique matches 0.91 and 0.00.
Step 3 against step 2: step 2 reads the refund-till journal and the refund log; a deposit paid back has no replacement
sale, so it pairs with a sale only by chance and nets out (x_s117 36.14 with the deposit refunds, 36.16 without; x_s153
58.95 both ways). A run that nets exchanges right can leave the balances out, and a run that rolls the
deposits forward can count every refund followed by a sale.
Combine: what is left at a store = its 2026 no-receipt refunds less step 1's share times the chain's 2026 hand-backs
(2,509.6) less step 2's exchange refunds less step 3's deposits paid back; a store is reviewed above 30. The remainders
(s104 -2.0, s117 81.8, s122 60.3, s131 67.6, s140 -2.7, s153 3.8) need all three steps and are not graded; with step 3
lost alone (taken less applied) s117 files 70.4 and s140 4.0, the same call.
Points shape: step 1 27.5, step 2 27.5, step 3 20 (75 in all), largest item 13.75 (step 2's two items); one hard step lost 58, two lost 30,
the reflex route 30.

## Alternative paths

Valid routes: step 1, eighteen forms of the share admitted (2025 and 2026 with and without a constant, with last week's
own sales, 2024 to 2026 with and without a constant, 2026 alone, 2025 alone, arrivals placed back 0, 1 or 3 days,
the Christmas and hand-back weeks left out, Huber weights, lines rather than value, a daily fit with arrivals placed
back 1, 2 or 3 days, calendar-month levels on 2025-26 and on 2024-26) file s122 at 1.41 to 2.05 per cent, s104 at 4.78
to 5.09 and s131 at 4.03 to 4.75; step 2, eighty-five nettings admitted (each of five chance bases, the chance model, the
other refund till at the same moment, the reverse-order pairs, the same clock time a week either side and 45 minutes
either side, at sixteen settings: 15 and 20 minutes at any value to 0.8, 25 and 30 minutes at 0.6 to 0.8, 40 minutes at
0.7 and 0.8, the placebo bases in value and day-part cells; the chance model's cell chance as a plain mean or in twenty
cells; the gap mixture at 15 to 25 minutes) file s117 at 29.58 to 42.10 and s153 at 56.78 to 62.52; step 3, one answer: the roll-forward is an identity on the ledger (taken less applied plus the
fall in open deposits), so every correct route files d_s117 16.02 and d_s140 6.61; the chain total, arrivals placed
back 0 to 3 days or spread over 1 to 3, 2,500.1 to 2,509.6. Every one of the 7,650 stacked readings files the golden
review set.
Wrong approaches: (1) web hand-backs allocated by till-sales share with every refund followed by a sale within ten
minutes counted an exchange (the exception list's own reading made careful) files s104 19.2, s117 52.0, s122 -6.7,
s131 -20.4, so reviews s117 alone; the returns log's weekly clock against each store's refunds and the reverse-order
pairs rule it out. (2) A strict exchange rule (value within 5 per cent inside three minutes) files every store above 30
(s104 75.0, s117 145.1, s122 41.6, s131 66.8, s140 48.4, s153 35.3); it finds 9.3 of s131's 37.6 and 13.7 of s153's
58.9 because exchanges take a median four minutes and a fifth are dearer replacements, which the till journal's
forward pairs past three minutes and above 1.05 of value show. (3) Deposits paid back read as taken less applied
(27.38 at s117, -0.12 at s140) or as 2026 deposits never collected (40.77, 6.07): the month-end open deposits rule both
out, since a store cannot pay back a negative sum and an order still open at the year end has paid nothing back.
(4) Matching on value, each web return to the refund lines of its value one to three days before it was booked in,
each exchange to a sale of the same value within ten minutes, each unapplied deposit to a refund line of its value:
an equal split files s104 27.7, s117 26.4, s122 27.4, s131 47.3, s140 7.6, s153 8.7 (reviews s131 alone); unique
matches only file 36.8, 54.6, 84.1, 66.1, 85.8, 33.6 (reviews all six). The price points rule it out: a return has a
median of 37 candidate lines and one in 2,500 has a single one.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | each listed store's 2026 no-receipt refunds, voids and with-receipt lines out | assembly-reconciliation | the refund log's receipt and void fields | exact | narrow look at broad data: void re-keys and training lines left in (a careful run files it right) | - | not graded (rebuilt by every run) |
| R2 | each store's share of the chain's 2026 web hand-backs (q_s104 4.917, q_s122 1.734, q_s131 4.466 per cent) | modeling | the policy's definition and the returns log | the eighteen admitted forms | method shortcut: the chain's hand-backs allocated by till-sales share (2.81, 3.40, 5.63) | - | Step 1 result |
| R3 | the value of exchange refunds at s117 and s153 (36.14, 58.95) | decomposition-attribution | the policy's definition of an exchange | the eighty-five admitted nettings | method shortcut: every refund followed by a sale within ten minutes counted (102.2, 79.3) | - | Step 2 result |
| R4 | the deposits paid back on cancelled special orders at s117 and s140 (16.02, 6.61) | assembly-reconciliation | the policy's third kind and the ledger's field definitions | exact (3 per cent floor) | unfinished chain: deposits taken less applied, the change in open deposits left out (27.38, -0.12) | - | Step 3 result |
| R5 | reverse-order pairs at s131 hold no exchange value (-2.02 on the golden netting) | self-verification | the till journal | -2.5 to 2.5 | self-confirming check: the pairing judged by how many exchanges it finds, never run backwards | R3 | not graded (referee) |
| R6 | the review set: s117, s122, s131 | synthesis | the policy's 30,000 pound threshold | every admitted crossing | stopped at the first story: the exception list's ratio read as the answer | R1, R2, R3, R4 | Recommendation |

Carry-forward: R2's three figures belong to step 1 and move with S1 only; R3's two to step 2 and move with S2 only;
R4's two to step 3 and move with no stump; the chain's 2026 hand-backs (2,509.6) are a small ask under instruction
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
| SF3 | 2026 for web hand-backs, and the booking-in lag no file states | handed back in 2026, arrivals placed back 0, 1, 2 or 3 days or spread over 1 to 3; booked in at the centre in 2026 | handed back, arrivals placed back two days | same call: every lag is in the battery (chain total 2,500.1 to 2,509.6; shares s122 1.69 to 1.75) |
| SF4 | the refund half of an exchange | refund and replacement at one till in one visit; any till that day | one till, one visit | the policy's definition of an exchange |
| SF5 | a store's share | of value; of lines | of value | the policy measures the threshold on value; same call (the lines form is in the battery: s122 1.86, s131 4.27) |
| SF6 | what is left | refunds less web hand-backs, exchange refunds and deposits paid back; also less with-receipt refunds | refunds less the three legitimate kinds | the policy's three kinds; with-receipt refunds are not no-receipt refunds |
| SF7 | more than 30,000 pounds | strictly over; at or over | strictly over | same call (no stacked reading within 18.7 of the line) |
| SF8 | deposits paid back in 2026 | deposits leaving the open book other than by collection in 2026; cancellations of orders placed in 2026 | the 2026 movement of the open book | the prompt's "paid back ... in 2026" and the policy's third kind (paid back on cancellation, in full) |
| SF9 | a cancelled order's deposit | paid back in full; kept in part as a cancellation charge | in full | the policy's special-order clause (refundable in full before collection) |
| SF11 | netting window and value floor where chance pairs most refunds | any window and floor; only where the value-weighted chance of a qualifying sale is under one half | under one half (the golden at 0.27) | the till journal's own chance figures: 40 minutes and any value 0.70 (12.3 per cent of refund value at 0.9 or more), 30 minutes and any value 0.61; the excess there is the small difference of two large counts; same call |
| SF12 | a netting in value cells only | value cells only; value cells by three parts of the day | value cells by parts of the day | each basis's own placebo moments: chance within the six value cells differs across the parts of the day (chi-square 360 to 1,816 on 12 degrees of freedom); same call |
| SF10 | open deposits at the year end | at 31 December; at the last trading day | at 31 December | the month-end file's field definition (calendar month ends); same call |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| review threshold | 30,000 pounds a year | refund_policy_2026.pdf, the covert review section |
| legitimate no-receipt refunds | web hand-backs, exchange refund halves and deposits paid back on cancelled special orders | refund_policy_2026.pdf, the no-receipt section |
| deposit paid back on cancellation | in full, before collection | refund_policy_2026.pdf, the special-order clause |
| open deposits | deposits on orders not yet collected or cancelled, at each month end | special_order_open_deposits_month_end.xlsx, its field definition |
| hand-back to booked-in lag | placed back two days | no file states it: estimator family spread, 0 to 3 days and spread over 1 to 3, 2,500.1 to 2,509.6 |
| exchange window and value floor | 20 minutes, 0.8 of the refund | the till journal: no forward excess in the ten minutes past 20 (-0.7 standard errors) or the fifth of value under 0.8 (0.4); estimator family spread 15 to 40 minutes and any value to 0.8, less the forms where chance pairs most refunds (next row) |
| opening hours, refund-enabled tills, home studio | per store | stores.csv |
| fit window for the shares | 2025 and 2026 | estimator family spread: eighteen forms, shares summing to 0.986 to 1.113 |
| the cell chance in the netting | the refund-value-weighted mean of the cell's chances, ten cells | estimator family spread: a plain mean, twenty cells (s131 37.1 to 37.8) |
| netting window and value floor where chance pairs most refunds | refused at a value-weighted chance of one half or more | the till journal: 40 minutes and any value at 0.70, 30 minutes and any value at 0.61, 25 minutes and any value at 0.55, 40 minutes at 0.6 at 0.51; the kept forms at 0.48 at most, the golden's 0.27 inside the estimator family spread of the kept forms; the blocks state the one-half cut as the analysis's convention |
| cells of a placebo netting | six refund-value cells by three parts of the day | the till journal: each basis's placebo chance across the parts of the day within the value cells, chi-square 360 to 1,816 on 12 degrees of freedom; estimator family spread of the kept bases s117 29.58 to 42.10 |

Variant battery: 7,650 variants a store, stacked (18 admitted share forms crossed with 85 admitted nettings and 5
readings of the web hand-back total; step 3 is an identity on the ledger, one answer), every variant filing one answer,
the golden review set. Refused, each on a figure from the files: the fit without own trade (shares sum to 1.504); the surge
differences over the chain's hand-backs (shares sum to 0.416 on the 2025-26 winter and 0.440 on 2024-25); the surge
differences over the chain's own surge excess (outside their weeks s140's refunds still load 1.70 share points of the
chain series, t 9.1, and s131's -1.69, t -7.8; they alone would move the set, s140 to 37.5 on 2025-26 and s131 to 27.8
on 2024-25, while the fit without the surge weeks agrees with the full fit within 0.19 points at every store); first
differences (residual lag-one autocorrelation -0.60 to -0.42, white level errors differenced; they file the golden set
all the same); the 10-minute netting (9,826 forward against 9,150 reverse pairs in the ten minutes past its window,
4.9 standard errors); full value or more (3,288 against 2,096 in the fifth of value under its floor, 16.2); the pooled
other-till rate (the other till's chance by refund value 0.10 to 0.51 over six value cells, under 15, 15 to 25, 25 to
35, 35 to 50, 50 to 75 and 75 pounds and over, chi-square 2,300 on 5 degrees of freedom); the nettings where chance
alone pairs most of the refund value (a value-weighted chance of one half or more over the six stores: any value at 25,
30 and 40 minutes and 0.6 at 40 minutes, for every basis, chance 0.51 to 0.70; 40 minutes and any value sits at 0.70
with 12.3 per cent of refund value at a chance of 0.9 or more and would put s117 at 46.4; the reverse-order baseline at
30 minutes and any value sits at 0.61 and would put s153 at 63.25, 64.0 in value cells only); every netting in value
cells only (its placebo's chance across the parts of the day within the value cells, chi-square 360 to 1,816 on 12
degrees of freedom).

## Tried and rejected

- Gift-return seasonal amplitude per store against a pooled seasonal factor, with exchanges netted from the till: dropped at draw because exchanges, gift returns and fraud all scaled with own trade and one regression absorbed them.
- Regression to the mean in the forward window from a case register: dropped at draw because its persistence factor needed the corrected excess, coupling it to the other steps.
- Placebo netting a week either side as the golden (first two runs of core.py): chance at refund moments sat above the week-apart chance in peak weeks, and a pooled rate mixed cheap exchange lines with dearer ones; replaced by a fitted chance model netted within tenths of the chance scale, the week-apart placebo kept as an admitted rival.
- The chain's 2026 web hand-backs and that per hundred pounds of web sales as step 3: refused at review because it is a filtered sum and a ratio every route earns and it shares the placed-back series with step 1's regressor; the total stays as a small ask under instruction following and step 3 became the deposit roll-forward.
- Third-step candidates screened in the repair: gift returns (they peak with the January web hand-backs and tangle with S1); a marketplace hand-back channel (S1's allocation again, two catches side by side); a product recall (a per-store before and after difference competes); price-promise claims (no plausible chain record without a store one); credit notes (the till records the refund tender, so a filter, and an exchange settled by credit note would double count S2); a forward run-rate (it needs steps 1 and 2).
- Warranty failures by age on each store's sales cohorts as step 3: deferred, because early-life failures after the Christmas electricals peak land beside S1's January surge, cohort completion is a saturated lesson, and the build would take about three and a half hours.

- Continuous values (lognormal refund, sale and web line values, deposits at 30 per cent of an order to the penny) as the price model: refused after the stage 3 cut because a value match attributed returns and deposits to stores, bypassing S1 and step 3; every value now sits on the chain's price points and deposits are round, so a return has a median of 37 candidate lines and an unapplied deposit almost never one.
- Admission cuts as the battery's test (shares summing within 0.90 to 1.10, a 10 per cent year-on-year change, a 4 per cent reverse residue, an 8 per cent shortfall): refused at the determinism check as house constants; every refusal now rests on a figure from the files and the rest are banded.
- Step 2 was graded at x_s117, x_s131 and x_s153: a five-minute full-value raw pairing landed x_s117 and x_s131 together, so a wrong-call run kept 48; s122 crosses its netting at a different setting, and of 130 raw pairing rules (windows 2 to 30 minutes, value floors any to full or more, value within 0 to 20 per cent) none lands two graded exchange figures with x_s122 in place of x_s131.
- Step 2 graded at x_s117, x_s122 and x_s153: the judge's grid of chance bases, windows and floors widened s117 and s122 so that five raw pairing rules landed both; graded at s117 and s153, which no raw rule lands together.
- Placing s140 so the 2025-26 surge-excess form keeps the set: not possible, because s140 is clean (its remainder sits at zero) and that form moves it by 40.2; the form is refuted on its outside-weeks loading instead.

## Frontier check

Run routes: generous (refund-share allocation, raw pairing at 15 minutes and 0.7 of value) reviews none; calibrated
(January refund share, value-matched pairing at ten minutes) reviews none; hedge (half till-sales and half refund share,
the mean of ten- and fifteen-minute raw pairing) reviews none; cut-off (till-sales share, value within 5 per cent inside
three minutes) reviews all six; six further settings each file a wrong set (core.py run_routes), among them value
matching with an equal split (reviews s131 alone, v6 rubric 19) and with unique matches only (reviews all six, 38).
The four named routes are given step 3 right, so their prices rest on the two hard steps alone; the value-matching
routes take step 3 by matching too.
Validation handles: none for either stump's quantity. The returns log carries no store; the till journal carries no
exchange link; the exception list carries no figure; the special-order ledger carries no cancellation; and on the price
points a line's value names no return, exchange or deposit. The reverse-order pairs check the chance netting, never a
store's exchanges forward; the shares summing to the chain and holding in the weeks a fit left out check the fits in
aggregate, never one store's share.
Forward window: the review is commissioned for 2027 against schemes running now, and each store's 2026 remainder is the
pace a review would stop (the world's schemes run through 2024 to 2026 at a steady rate on trade, so the 2026 pace is
the forward pace); the build files no leaver, suspension or case outcome that would end a scheme before 2027.

