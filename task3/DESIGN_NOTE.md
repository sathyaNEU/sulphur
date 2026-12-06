# task3 design note

**State on 2026-12-06: the draw is not fixed and the core does not pass.** One stump is proved (S1, the recalled
2022 vote). The second (S2, the leaning of respondents who name no party) is not pinned and is dropped. No card is
registered, no prompt is drafted, `precut.py` has not been run to exit 0. `generator/core.py` prints `CORE FAIL` on
the shipped seed and on eight other seeds, and that verdict is the true one. This note records what holds, what
died and what a second stump has to be, so the redraw starts from here and repeats none of it.

## Draw

- Subdomain: Political Science & Public Policy (`political-science-public-policy`).
- Task type: `election-polling-forecasting`.
- Analysis type: Forecasting & Predictive Modeling (card objective `forecasting`). Unchanged.
- Decision: the final forecast of a national list-vote election with a 5 per cent threshold: which parties clear
  5 per cent of valid list votes on election day, with each party's share as a committed figure.
- Answer shape: a forecast with bands and drivers (`forecast-bands-drivers`), a set over a filed line on top.
- Weight: measurement.
- World (nouns fixed, nothing registered): Arlenmark, an invented German-speaking republic; parliament the
  Nationalrat; the asker is the election research desk of the public broadcaster Arlenmark Rundfunk; three weekly
  houses (Institut Quorum, Resonanz Demoskopie, Stimmbild Forschung) publish, to one decimal, named shares weighted
  on recalled 2022 vote to the 2022 result, and the share naming no party overall and inside each recalled-vote
  group; the Strukturstudie Wahl (48,000 interviews a week, weeks 78 to 220 after the 2022 election, two
  split-ballot arms: recall asked first, or vote intention asked first) files raw weekly counts of recalled 2022
  vote by party named today, including "names no party". Parties KON, SOZ, NAT, GRN, ZEN, LIB, LNK, FRW and a
  lumped remainder. Week 230 is election week.
- Data-native sentence: every published share is a sample re-weighted on what respondents say they voted in 2022,
  and that statement is itself moved by what they intend to vote now.

## Observation process

- The houses see a weekly sample. They ask the party named today and the 2022 vote, weight the recalled-vote groups
  to the official 2022 result, leave respondents with no 2022 vote at their sample share, and publish aggregates
  only. They cannot see the vote a respondent really cast in 2022.
- A respondent who has switched reports, with a chance that depends on the party left, today's party as the 2022
  vote. The recalled-vote groups of parties that lose voters shrink, the survivors are weighted up, and the party
  is overstated. Parties that gain are understated. Differential response by vote really cast shrinks or swells
  the same groups, and weighting is the right remedy for that part only.
- The structure study sees the same two answers on raw counts, in two arms that differ only in question order.
  Asking recall first lowers the misreport by a factor the study does not know. Neither arm is clean.
- No record holds the vote really cast, the misreport chance or its level in either arm. No election result since
  2022 is on file.
- Respondents who name no party are in every table. How they will vote is in no table (see S2 below).

## Stump core (figures as `generator/core.py` prints them, seed 3122)

**S1, proved (axis what, opens LIB).** The golden reads the arm ratio of declared leavers by party left (the
misreport chance up to the arm factor), sets the arm factor at the value that holds each party's cast-vote share
constant across arms and quarters (fitted 0.74, world 0.75), rebuilds the tables, fits each house's misreport scale
from its own quarterly releases (fitted Q 0.365, R 0.260, S 0.315; in the world 0.354, 0.241, 0.301) and inverts
the election-week releases.

| Member | Truth | Golden | S1 lost | Direct (last week, pooled) | Rigorous (house effects) |
|---|---|---|---|---|---|
| LIB | 4.20 | 4.17 | 6.10 | 5.95 | 5.38 |
| ZEN | 6.40 | 6.14 | 7.40 | 8.79 | 9.16 |
| FRW | 3.80 | 3.86 | 3.38 | 3.09 | 3.01 |
| KON | 27.60 | 27.88 | 26.10 | 24.41 | 24.51 |
| NAT | 18.80 | 18.47 | 17.02 | 14.69 | 15.14 |
| SOZ | 16.60 | 16.86 | 17.86 | 20.17 | 20.09 |

- S1's own figure: the share of its 2022 voters LIB still holds (study's last quarter, among those naming a party):
  truth 37.2, golden 37.8 (band 36.95 to 38.7), recall as filed 66.3.
- Worth on LIB 1.93, 15.9 times the family's spread of 0.121 (18 rebuilds of the golden's conventions, the call
  holding under every one).
- One-step fixes with the mechanism named, all filing LIB over the line: misreport set so the recalled shares meet
  the 2022 result (LIB 6.35, kept 63.4), the study's unweighted table (6.85), the recall-first arm weighted (5.35,
  kept 60.3), response weights of the study's first quarter (5.47). On seed 3126 the last of these files the
  golden's call, with the kept share still outside its band.
- S1's form is pinned by its own record: the arm factor read on the odds scale files a recalled-share gap of 0.126
  points against the golden's 0.080 and a sampling floor of 0.072 (sd 0.0048) (scratch run, not in core.py).
- Falsification check on the study's own tables: world's own account 2.02, golden 1.72, S1 lost 64.2, one rate
  52.1, arm gap 32.4, recall gap as misreport 159.9.

**S2, not pinned (axis who, opened LNK).** In the world the odds of naming no party are a group level times a
multiple for the party leant to. The golden fitted the multiples from the movement of named shares inside each
recalled group and filed LNK 6.32 (band 5.69 to 6.96; S2 lost 3.63).

- The reflex for an unlabelled pool (precedent R102) is a regression of each group's named shares on the group's
  undeclared share, on the study's own tables. Coded as 18 settings (changes or levels with a trend, 2, 4 and
  6-week blocks, plain or across arms), with S1 at the golden it files LNK 4.67 to 4.90 and LIB 4.51 to 4.64; with
  recall as filed, LNK 4.79 to 5.02. It recovers the marginal split, where the odds form needs the average split.
- Nothing shipped rules between the two. On the falsification check the regression's split scores 1.64 to 2.10
  against the golden's 1.72 and the world's own 2.02. `corelib` fails the check on that rival.
- Seed sweep with the family coded: 0 of 8 other seeds pass. Every seed fails the falsification check. On seeds
  3120, 3121 and 3123 regressions on the undeclared share (on the study's tables and on the houses' series) file
  the golden's call with S1 right (13, 29 and 16 of 54 partial routes, earning up to 60 on the house rubric and 57
  on v4-ECF). On seeds 3121, 3127 and 3128 a regression of the houses' shares on their undeclared share files the
  golden's call as a whole run (4, 5 and 1 of 77 run routes).
- So the LNK figure is a functional-form extrapolation to "nobody undeclared" that the records cannot test: an
  unpinned fork on a deciding figure, next to the margin card and the range card, and with a reflex beside it.

**Verdict.** One open member (LIB), one stump. A one-stump build dies on paper. Before the study-level regression
family was coded, core.py printed `CORE PASS level 4` on the shipped seed and on 5 of 8 others; that pass was an
artefact of a missing route.

## What a second stump has to be

- **Identified, not assumed.** Recall is a misclassified answer about a fixed past fact with an official margin,
  measured twice under a randomised difference; that is why S1 is pinned with no checked sample. The undeclared are
  missing data: their split rests on a form no record tests. Every missing-data candidate met here (the undeclared,
  turnout, electors with no 2022 vote, the diaspora, the days after the last release) is either unpinned or pinned
  only by a past result, and a past result is a calibration set a run uses end to end.
- **Not nested in S1.** Every further correction inside the recall tables (the destination pattern of misreport, a
  house's own scale, the campaign weeks after the study ends, winner over-recall, the interval of the estimate)
  needs S1's model first, so its figure falls with S1 as well and `critical components independent` fails.
- **On its own record with its own lever.** A second independent stump needs a second record system whose gap is a
  misclassification or an algorithm to invert, not a second reading of the same tables.
- A single-nation pre-election poll desk has one such record. The redraw should either add a second, independent
  record system to the decision or take another task type in the subdomain.

## Tried and rejected

- Recall drift with one global contamination rate and parties as members: a one-parameter sweep or a half blend
  lands every party at once (replaced by a chance per party left, two arms and an arm factor).
- Election-night partial counts and early or postal return files: reporting lag, completion and displacement
  cards.
- Selective release of sponsored polls: a filter or a house-effect adjustment, one step.
- Stale state polls plus the national trend: the textbook state-space chain, a reflex.
- Turnout from stated likelihood calibrated on the last election's official total: the calibration card.
- The undeclared resolved from a recontact panel, a leaner probe or a secret-ballot pilot: a checked sample, the
  calibration card, and a rate transfer from it files the call.
- The diaspora vote no poll covers: frame mismatch, taught twice, and its 2026 swing is not pinned.
- Runoff transfer rates by ecological regression: textbook, aggregation bias not identified.
- Pooled postal votes apportioned to small areas after a redistribution: the pro-rata and the like-in-person
  shortcuts bracket the truth, the remedy reads as the old-basis card, and pool apportionment by a fitted mixture
  is a reflex (R102).
- Electorate turnover by seat from roll transactions: the old-basis or composition card.
- S2 with the leaning itself as its component: a path figure with no reading on the hurried route.
- The falsification gaps as multiples of the world's own gap: unstable where the world's own gap is near the
  sampling floor (replaced by distances in sampling standard deviations).
- A weighted root-mean-square movement statistic for the check: dominated by thin cells.
- Swings left free at election week in the inversion: the family's spread tripled.
- LNK placed at 6.7, and a higher arm factor or a larger 2022 LIB result: margins bought by moving a member and not
  by the process.
- Quarterly undeclared releases by the houses, and a common swing across groups: each handed S2 a coarser estimator
  that filed the call.
- Seed 3120 as the shipped seed, and four regression windows in place of seven: a seed and a thinner family chosen
  for the verdict.
- S2 as built (odds of naming no party as a group level times a party multiple, fitted from block-to-block
  movement): the regression on the study's own tables files LNK 4.67 to 4.90 against 6.32 and no shipped record
  rules between the forms.
- A level split of the movement check as the form's referee: the noise-free signal (about 12 against 3 to 7 on
  the statistic) sits inside the sampled statistic's noise (14 to 22).
- The houses' agreement after correction as the form's referee: 0.143 to 0.148 points for every account, because
  each group's undeclared factor is matched in the inversion.
- Wider reticence levers between arms or houses: a two-point contrast then recovers 55 to 75 per cent of the
  correction and files the call, and a curved fit more.
- A share-scale world for the undeclared: the reflex regression lands, so nothing is left to stump.
- The form closed by a general clause of the desk's methods standard: a response the rows do not force, filed into
  a rule (the route task25's first cut died on), and the clause names the model.
- A past national result (a mid-term European election) as the form's referee: per-party poll-to-result ratios
  from it land LNK and threaten S1's member as well.
- An enthusiasm response by party named today, fitted from the drift of group sizes: shares the arm factor's
  identification with S1; and with a contact-wave gradient as its lever it is an extrapolation no record tests.
- Winner over-recall or forgetting of small parties as a second process in the recall table: identified only
  through cell-level arm ratios, so nested in S1.
- The destination pattern of misreport, each house's own misreport scale, and the re-solved inversion in the
  campaign weeks as second stumps: each needs S1's model, so its figure falls with S1 too.
- Over-reported 2022 participation with its own wording arm and the official margin of electors with no 2022 vote:
  one equation short (the group's own response is unknown), and the effect on any member is under half a point.
- Electors with no 2022 vote raised to their official share: a gross-up from an independent source, the
  completeness card.
- Houses publishing a carried-over "projection" with an undisclosed weight, inverted for a late surge: with fast
  episodes inside the study's window the lag is read off one plot and the weight calibrated on them; without any,
  the fast movement sits only in the deciding weeks. Published plus lag times last change is also the one-step
  fix once the lag is known, and rolling pools with a filed window are a rule.
- A house that does not weight on recall, or weights on a later election's recall: dropping it lands the call, and
  the second is S1 a second time.
- Regional entry (a direct mandate in a stronghold), seat conversion and coalition majorities: algebra on the
  stumped shares, or a swing form no record pins.
- Mortality-adjusted weighting targets from official age tables: the old-basis card and a two-table chain.
- An interval rule (call a party in only if its interval clears the line): nested in S1, and the clustered-interval
  and overdispersion cards.
- The election world as a whole (architecture 1): one proved stump (S1) and no second that is identified, not
  nested and on its own record; the core printed CORE FAIL on the shipped seed and on eight of eight others, so
  the slot was re-rooted.
- Redraw (architecture 2), the Political Science & Public Policy paper window, forty-five minutes, each idea
  counted as unknowns against the equations its records would give before any code:
  initiative petition validity from a signature sample with duplicates (one stump, a one-multiplication fix, and
  the state codes file the formula); ceasefire or protest monitoring with uneven observer exposure (the detection
  function is a fitted form no record pins); election forensics on precinct returns (the planted-defect family,
  and its checks are the checked-cases and spillover cards); notional results after a boundary review (pooled
  special votes give one stump and the regression reflex lands it); benefit issuance and renewal worlds (a
  re-key, censoring or checked cases); sanctions read through mirror trade (the closure-diversion card); campaign
  spending apportioned across races (rule application, and unpinned); polling-place queues (one equation short
  for arrivals, and the replay is the held-fixed-intermediate card); residual votes by equipment (a behavioural
  split no record separates).
- A referendum quorum on an inflated roll: the denominator is the certified roll, and the resident turnout the
  numerator needs is read off past votes only once the roll's stale entries at those dates are known, so it is
  one stump (the register's state at two dates).
- A population-estimation world for a band review (sociology and demography; 240 municipalities, residents at
  1 January 2028 against band thresholds; a register, verification rounds on each municipality's own irregular
  cycle that remove about 62 per cent of departed foreign citizens, the 2021 census, mirror emigration by
  citizenship group). Its first stump lives and is parked, not rejected: S_A, the departed still on the register
  at the register date, rebuilt as the census gap plus the municipality's own factor times the mirror outflow of
  the citizenships it holds, less logged removals, the factor and the hit rate fitted from the municipality's own
  round-to-round accounts. Prototype, nine seeds, error as per cent of register over all 240 units: the account
  0.31 to 0.40; the census ratio carried 1.20 to 1.66; a regression on group shares and years since the round
  plus the unit's own census residual 1.01 to 1.49; a pooled fit on mirror exposure times the unit's own ratio
  0.68 to 1.19; the balance with the unit factor at 1 1.21 to 1.56; own gap over own exposure with rounds taken
  to clear the register 2.11 to 3.32; face value 2.9 to 3.7. Held-back removals at the 2022 to 2026 rounds, mean
  absolute miss as per cent of register: 0.14 to 0.16 for the true stocks, 0.19 to 0.25 for the account fitted on
  the records before each round, and as multiples of the account's distance from the floor 3.9 to 9.0 for the
  census ratio carried, 5.5 to 12.2 for the one-step fix, 2.4 to 5.8 for the regression with own residual and
  2.2 to 3.7 for the pooled exposure fit with own ratio. The world is dropped because nothing else in it is an
  independent stump (the lines below), and S_A's mechanism sits next to ag_task2's card (a register that keeps
  silent exits, a partial verification).
- S_B in that world, persons moving into new dwellings in the window from the building-control stage record
  against the housing programme's dates (five seeds, unexplained share of the window's move-ins): the programme
  as filed 0.41 to 0.47, shifted by the mean delay 1.08 to 1.38, realisation ratios 0.42 to 0.51, delay by time
  since the plan date 0.28 to 0.35, but deterministic stage medians 0.08 to 0.12 against the stage-conditional
  simulation's 0.07 to 0.09 and a one-line stage filter 0.15 to 0.16: a run that opens the milestone log earns it.
- S_B with no stage record (completion by time since the plan date from past sites): the estimator itself sits
  at 0.28 to 0.35 and the programme as filed at 0.41 to 0.47, no separation.
- S_F, persons per new dwelling by type with the occupancy ramp (0.17 to 0.20 when lost): a group-by, and next to
  the young-cohorts card.
- An inspection or connection queue capping completions: the replay is the held-fixed-intermediate card's own
  fix (queue_or_capacity_replay). Site or developer pace carried from its own record: one multiplication, and
  the pooling is the shrinkage card.
- Net persons per new dwelling by following vacancy chains: the displacement card, and a regression of register
  change on completions lands the pooled figure.
- Earlier leavers returning as a forward inflow: a distributed-lag regression of returns on departures lands it,
  and following the departure cohorts is example 16's saturated lesson.
- Unregistered residents as a mirror-image stock found at rounds: they register themselves within a year or two,
  so the stock follows recent arrivals and a round is a checked sample (the checked-cases card). Irregular
  residents cleared at national amnesties: three events, with take-up and exits confounded.
- Residents struck off in error and not yet reinstated: a lag completion.
- Internal movers still registered at home: an age cross-tab shows them and an enrolment register counts them.
- Emigrated nationals who keep an administrative trace, counted by register and census alike and sized from
  mirror stocks: nationally an identity, by municipality a gross-up of late declarations by a share from an
  independent source (the completeness card) or a completion of departure cohorts (saturated).
- Two purge regimes inside every municipality (rounds for foreign citizens, a no-trace rule for nationals): the
  second is a lag window plus a completeness gross-up, two cards stacked.
- The same own-cycle rebuild on a second register (dwellings, electors, patients) for a ratio: one sentence names
  both stumps.
- The hit rate as a stump of its own beside the accrual: with the census anchor the account lands whether or not
  rounds are taken to clear the register (0.41 to 0.56 against 0.31 to 0.40, the unit factor moving 4 to 6 per
  cent), so the hit rate opens nothing, and it reads off the municipalities verified just before the census
  (checked cases). The balance and the accrual are one chain: the accrual has no route without the balance.
- What the census gap holds (recent leavers still counted, imputed addresses), an allocation base net of those
  already gone, joint registry districts, boundary changes, the latest years' group flows read back from recent
  rounds: each needs S_A's account, so its figure falls with S_A.
