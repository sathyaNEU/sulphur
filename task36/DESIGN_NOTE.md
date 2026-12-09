# task36: which of Cressfield Homes' seven estates go into its 2025 to 2029 energy retrofit programme

## Draw

Analysis type: Descriptive & Distribution Analysis (each estate's distribution of energy ratings, read through the
certificates' own error and cut at band C, carried to 1 January 2030 through the homes that will not be re-let first).
Answer shape: distribution-cut (each estate's share of homes still below band C on 1 January 2030 against the
one-in-five line; the call is the set of estates over it).
Weight: hard-to-measure (a below-band share no file holds, and a five-year leaving rate of a selected pool).
Data-native sentence: a housing association that has brought every re-let home to band C since April 2021 must decide
where its own retrofit money goes, and the homes it must treat are the ones nobody will hand back before 2030.
People: Bethan Chambers (head of asset management), Dennis Knowles (asset data analyst), drawn with guard.py names
--geo England --seed 3636.

## Deep reasoning

Task type: Property & Real Estate Management (Batch 5 domain; house domain business-operations-analytics), task type
missing data, censoring and measurement error.
Domain test: a stock condition estimate from energy certificates read through their assessors' error, and a re-let
projection on the tenancy register's two clocks, are the asset manager's own analyses; swap the nouns into another
field and neither the certificate's reading error against a band's cut nor the void standard's re-let route to band C
has a counterpart.
Swap: in a retailer or a clinic the task stops making sense (no rating band, no void standard, no tenancy clock).
One-fact test: the best sentence ("a certificate is one assessor's reading, and two readings of a home with nothing
done between differ by several points") rescues step 1's name, not its figures: the coded one-step fix (average each
home's readings and count) misses the call and keeps none of step 1. Step 2's best sentence ("a tenancy ends at a rate
set by both its length and the tenant's age") is fixed in one step by adding the age the tenancy began at, which misses
both step 2 figures (Calder Mount 25.68, Hobart Green 22.08 against 38.41 and 18.57) and the call.

## Stump core

```
homes 4720, tenancies 23267, voids 17317, certificates 9597, works 6550; sigma^2 20.02 from 2088 clean pairs
estate           truth golden      family |     S1     S2   both direct | S1over S2over
Tanyard           54.5   55.0  54.2.. 55.3 |   52.4   55.6   53.0   65.0 |   58.6   68.2
Linnet Rise       17.5   17.3  17.2.. 18.2 |   22.5   17.5   22.9   27.9 |    0.0   21.4
Ferrier Fields    23.8   23.6  21.3.. 23.9 |   26.8   22.6   25.7   31.4 |    1.6   27.5
Calder Mount      15.0   17.1  16.9.. 18.3 |   18.4   22.4   24.2   30.6 |   14.9   28.3
Hobart Green       0.0    0.1   0.0..  0.1 |    1.6    0.1    1.5    1.9 |    0.0    0.1
Mossgate          23.2   23.4  23.2.. 24.0 |   23.4   23.7   23.5   33.6 |   23.5   33.9
Ravel Court       15.9   17.4  16.8.. 17.6 |   19.6   17.7   20.1   24.7 |   12.8   21.7
run routes:
  generous                      50.5  25.4  27.8  24.1   3.3  23.7  21.5
  generous:start-age            51.0  25.8  28.1  22.7   3.4  23.3  21.7
  generous:estate-length        50.2  26.7  29.5  18.6   3.8  23.8  21.3
  calibrated                    51.5  23.8  28.1  18.8   1.4  23.3  20.4
  calibrated:past-pool-2019     51.8  23.8  28.3  18.1   1.4  23.3  20.1
  calibrated:estate-length      52.2  24.2  28.5  18.2   1.6  23.9  20.0
  hedge                         46.8  21.8  25.1  18.6   1.2  18.8  19.1
  hedge:length                  53.0  22.9  25.7  24.2   1.5  23.5  20.1
  cutoff                        44.0  12.1  15.2  12.5   0.1  16.2  12.9
  cutoff:k2-L3                  46.7  15.3  18.7  14.9   0.4  18.3  14.6
  cutoff:k5-L3                  37.4   7.3   9.4   8.3   0.0  11.8   8.3
  cutoff:agree-L3               48.8  16.5  17.5  14.1   0.3  18.7  14.9
  cutoff:k3-L5                  44.2  12.2  15.4  12.1   0.1  16.6  12.9
  cutoff:k3-L10                 44.8  12.5  15.7  12.2   0.2  18.0  13.1
one-fact members: S1 53.9 21.7 26.4 17.8 0.6 23.9 19.8 | S2 56.1 17.8 22.9 21.1 0.1 23.3 17.8
  below_linnet     golden  28.39 family  28.18.. 29.61 | rigorous 35.2 generous 38.6 calibrated 35.7 hedge 35.2 cutoff 18.9
  below_ferrier    golden  39.57 family  34.19.. 39.89 | rigorous 43.0 generous 44.5 calibrated 43.6 hedge 43.0 cutoff 24.6
  empty_calder     golden  38.41 family  37.61.. 38.62 | rigorous 25.7 generous 21.4 calibrated 36.9 hedge 39.4 cutoff 35.0
  empty_hobart     golden  18.57 family  18.26.. 18.88 | rigorous 22.1 generous 22.4 calibrated 21.4 hedge 35.1 cutoff 22.9
  works_ravel      golden   4.29 family   4.29..  4.29 | rigorous 4.3 generous 4.3 calibrated 4.3 hedge 4.3 cutoff 4.3
  works_mossgate   golden   1.97 family   1.97..  1.97 | rigorous 2.0 generous 2.0 calibrated 2.0 hedge 2.0 cutoff 2.0
falsification: observed 25.5, golden 26.8, rivals {'face value': 0.0, 'flat prior': 20.774192978237277}
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Calder Mount | 20 | 17.12 | 1.18 | 24.24 | 30.62 | 22.75 | S2 |
| Ferrier Fields | 20 | 23.55 | 2.28 | 25.75 | 31.36 | 26.03 | forced |
| Hobart Green | 20 | 0.1172 | 0.117 | 1.465 | 1.852 | 1.485 | forced |
| Linnet Rise | 20 | 17.33 | 0.842 | 22.93 | 27.89 | 23.26 | S1 |
| Mossgate | 20 | 23.42 | 0.579 | 23.49 | 33.57 | 23.09 | forced |
| Ravel Court | 20 | 17.41 | 0.592 | 20.1 | 24.66 | 20.28 | forced |
| Tanyard | 20 | 55.04 | 0.806 | 52.95 | 65 | 53.5 | forced |

| Run route | Call | Calder Mount | Ferrier Fields | Hobart Green | Linnet Rise | Mossgate | Ravel Court | Tanyard |
|---|---|---|---|---|---|---|---|---|
| calibrated | wrong | 18.77 | 28.1 | 1.401 | 23.81 | 23.29 | 20.45 | 51.5 |
| cutoff | wrong | 12.49 | 15.18 | 0.1427 | 12.11 | 16.24 | 12.89 | 43.96 |
| generous | wrong | 24.07 | 27.76 | 3.348 | 25.43 | 23.73 | 21.54 | 50.45 |
| hedge | wrong | 18.56 | 25.1 | 1.203 | 21.83 | 18.8 | 19.14 | 46.84 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | Reflex route |
|---|---|---|---|---|---|---|
| below_ferrier | step1 | 39.57 | 32.76 to 41.32 | moves | - | lost |
| below_linnet | step1 | 28.39 | 27.82 to 29.97 | moves | - | lost |
| empty_calder | step2 | 38.41 | 37.35 to 38.87 | - | moves | lost |
| empty_hobart | step2 | 18.57 | 18.11 to 19.03 | - | moves | lost |
| works_mossgate | step3 | 1.967 | exact | - | - | earned |
| works_ravel | step3 | 4.294 | exact | - | - | earned |

| Step | Stumps | Share |
|---|---|---|
| step1 | S1 | 27.5 |
| step2 | S2 | 27.5 |
| step3 | none (demanding) | 20.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| step1 lost alone | wrong | 58 |
| step2 lost alone | wrong | 58 |
| step1 and step2 lost | wrong | 30 |
| reflex route (every stump lost) | wrong | 30 |
| rigorous standard route | wrong | 30 |
| calibrated run route | wrong | 44 |
| cutoff run route | wrong | 30 |
| generous run route | wrong | 30 |
| hedge run route | wrong | 44 |

PASS  shape                                    7 members, 2 stumps (two or more of each)
PASS  golden files the truth's call            golden (0, 1, 0, 0, 1, 0, 1), truth (0, 1, 0, 0, 1, 0, 1)
PASS  variant battery                          37 variants, the call holds under every one
PASS  lattice complete                         every stump alone, all together, all but one
PASS  reflex route misses the call             open members: Calder Mount, Linnet Rise, Ravel Court
PASS  stump S1                                 dropped alone moves its member Linnet Rise (worth 5.18, 6.2 times the family's spread 0.842); fixed alone on the reflex route still misses
PASS  stump S2                                 dropped alone moves its member Calder Mount (worth 5.25, 4.4 times the family's spread 1.18); fixed alone on the reflex route still misses
PASS  no easier route on an open member        the direct and the rigorous standard routes land wrong on every open member
PASS  distinct wrong answers                   3 distinct wrong calls across the lattice, 2 among the single drops
PASS  falsification check                      golden off by 1.3; rivals off by face value 25.5, flat prior 4.7
PASS  run routes listed                        the four routes the runs take are implemented: calibrated, cutoff, generous, hedge
PASS  run routes land wrong                    each files a wrong call: calibrated (0, 1, 0, 1, 1, 1, 1); cutoff (0, 0, 0, 0, 0, 0, 1); generous (1, 1, 0, 1, 1, 1, 1); hedge (0, 1, 0, 1, 0, 0, 1); with 10 further settings, every one wrong
PASS  both sides of the line                   the shortcuts and the run routes miss above and below the golden's classes
PASS  stump S1 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (0, 0, 0, 0, 1, 0, 1))
PASS  stump S2 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (1, 1, 0, 1, 1, 1, 1))
PASS  stumps on different axes                 axes: what, who
PASS  three or more independent steps, two or more hard 3 steps, 2 hard (step1 hard: S1; step2 hard: S2; step3 demanding: no stump)
PASS  graded figures by step                   every figure in one step; criteria per step: step1 2, step2 2, step3 2
PASS  every graded figure banded by the battery each figure's band holds its twelve or more variants
PASS  steps independent (the pair test in arithmetic) no figure moves with another step's stump
PASS  each hard step falls with its own stump  each hard step loses half its points or more when its stumps are lost
PASS  points shape                             shares step1 27.5, step2 27.5, step3 20.0 (20 to 30, never above 30; total 75.0, about 75); largest item 13.8 (under 20)
PASS  one hard step lost (the client's 0.60 to 0.75) step1 lost alone earns 58; step2 lost alone earns 58 (by the client's construction one missed step never clears the bar; the run must miss two)
PASS  two hard steps lost, the run lands under the bar step1+step2 lost earns 30 (45 or under; the bar is the pair's average under 50, built against the strongest careful run)
PASS  the reflex route on the v6 rubric        every stump lost earns 30 (35 or under; 10 of it is instruction following)
PASS  one stump fixed alone earns more, a third at most S1 fixed alone earns 58; S2 fixed alone earns 58
PASS  the rigorous standard route on the v6 rubric it earns 30 (45 or under: the most rigorous standard design misses two hard steps)
PASS  the calibrated route on the v6 rubric    it earns 44 (45 or under; built against the strongest careful run)
PASS  the cutoff route on the v6 rubric        it earns 30 (45 or under; built against the strongest careful run)
PASS  the generous route on the v6 rubric      it earns 30 (45 or under; built against the strongest careful run)
PASS  the hedge route on the v6 rubric         it earns 44 (45 or under; built against the strongest careful run)
PASS  stump S1 coded one-fact catch check      the one-step fix once named misses the call and keeps 50% of step step1 (the step stays hard once named)
PASS  stump S2 coded one-fact catch check      the one-step fix once named misses the call and keeps 0% of step step2 (the step stays hard once named)
PASS  open members opened by different stumps  2: Linnet Rise by S1; Calder Mount by S2
CORE PASS level 4  task36
```

Unobserved part: each pool home's rating on the programme's full assessment (no file holds one; every certificate is
one assessor's reduced-data reading), and whether each pool home falls empty between 1 January 2025 and 31 December
2029 (a forward window no record reaches).
Instruments: the certificates (9,597 readings of 4,720 homes: the 2011 to 2012 survey of half the stock, the 2019
survey, re-lets from October 2008, every re-let from April 2021), each one reading with about 4.5 points of assessor
error; read raw they file the share below C at Linnet Rise as 35.23 per cent against 28.39. The tenancy register
(23,267 tenancies running on or after 1 January 2010, with start, end, end reason and the lead tenant's birth year);
read as a tenancy-length curve it files Calder Mount's pool falling empty at 21.42 per cent against 38.41. The voids
record (who fell empty when, the void standard's works). The works log (6,550 jobs since 2008) and the scheme's table of
typical SAP improvements by measure and dwelling type.
Referee: the falsification check on the members' own records: pool homes read below C and read again with no works
and no void between; 25.5 per cent of the second readings are at C or above. The golden's error model predicts 26.8
(off by 1.3); face value predicts none (off by 25.5); a flat prior on each reading predicts 20.8 (off by 4.7). It does
not observe the target (no reading is a full assessment).
Strongest standard route: per open member. Linnet Rise: the certificates at face value with the works since, carried on
a tenancy-length survival curve with the age the tenancy began as a covariate, files 23.26 (IN); the clean repeat
readings refute it (their spread is the assessors' error, not the homes'). Calder Mount: the same route files 22.75
(IN); the register's own person-years refute it (the hazard of an 80 year old tenant in year twelve of a tenancy is
several times the hazard the start age predicts). Ravel Court: 20.28 (IN), refuted the same two ways.
Said out loud: S1 "a certificate is one assessor's reading of the home's rating, and two readings of the same home with
nothing done between differ by several points": still left are the clean pairs (works and voids between excluded), the
error variance from their differences, each estate's spread of ratings net of it, each home's chance of being below C
given its reading, and the pool's share (four dependent steps). S2 "a tenancy ends at a rate set by both its length and
the tenant's age, and the homes still to be re-let are long tenancies with older tenants": still left are the
register's person-years on both clocks, a joint fit, each pool home run forward month by month to 2030 on its own two
clocks, and the estate's share (four dependent steps).
Worth: S1 on Linnet Rise 5.18 points, 6.2 times the family's spread of 0.842; S2 on Calder Mount 5.25 points, 25.7
times the family's spread of 0.204. Bands: Linnet Rise golden 17.33 (family 17.2 to 18.2), Calder Mount 17.12 (16.9 to
18.3), every member's family on the golden's side of the line; the nearest is Ferrier Fields at 21.27 under the grid
prior (1.27 above the line, its own spread 21.3 to 23.9), with the call unchanged under every variant and every pair
of a step 1 and a step 2 form.
Regimes: S1's assumption (a reading is the rating plus an error that does not depend on the home, the same in every
estate) is checked on all seven estates: the error variance from clean pairs runs 19.13 to 20.08 over the gap limits
and a trim, and the re-read check holds in every estate. It cannot be checked against a full assessment (none is
filed). S2's assumption (a tenancy's hazard is a product of its length band, the tenant's attained age band and a flat
term) is checked on the register's own cells over 2010 to 2024; it fails for any model on tenancy length alone
(Calder Mount's older tenants, Hobart Green's maturing first lets) and for an estate's own past five years where a
founding cohort is ageing (Linnet Rise 15.58 against 18.24).
Sharp: S1 (1) face value reproduces every certificate in the file and the share it files looks like the estate's own
EPC register; (2) the right route commits to an error model (one reading is the rating plus independent error), the
clean pairs its evidence; (3) the evidence is in pairs of readings years apart at home grain against the estate's
spread of single readings; (4) the correction changes sign with where the estate sits against the cut (up at Linnet
Rise and Ferrier Fields, down at Tanyard, nil at Ravel Court); (5) step 1 owns two share figures. S2 (1) a tenancy-length
curve passes its own back-test on the register as a whole and the estate turnover is the figure the association
reports; (2) the right route commits to a two-clock hazard, the register's person-years by length and attained age
its evidence; (3) the evidence is the register at person-month grain against the voids record at home grain; (4) the
correction differs in sign (Calder Mount's tenancy-length figure far too low, Hobart Green's too high, Linnet Rise's own
past too low); (5) step 2 owns two figures.
Earns: each hard step lost alone 58; any two hard steps lost 30 (45 or under); the reflex route 30 (35 or under); the
rigorous standard route 30; the calibrated run route 44, cutoff 30, generous 30, hedge 44 (each 45 or under), with ten
further settings every one filing a wrong call.

## Build brief

World: Cressfield Homes, a housing association in the West Midlands with 4,720 homes on seven estates (Tanyard, a
pre-1950 terrace estate; Linnet Rise, 1986 houses; Ferrier Fields, 1993 houses; Calder Mount, 1979 bungalows let to
people of 60 and over; Hobart Green, 2005 houses and flats; Mossgate, 1967 system-built flats on electric heating;
Ravel Court, a pre-1950 estate whose cavities were filled in 2022 to 2023). Systems: the housing management system
(tenancies, voids), the asset system (properties, certificates as lodged on the national register, the works log), the
asset strategy paper. Records run to 31 December 2024. Every file is written by generator/core.py's build_world (each
estate on its own random stream, seed 3636): the tenancies month by month from 1950, the works programmes, the 2011 to
2012 and 2019 stock surveys, re-let certificates, the void standard from 1 April 2021.
Frozen: everything in core.py: ESTATES (homes, archetypes, rating means and spreads, first letting years), SEED, SIGMA,
H0, DUR_EDGES and DUR_MULT, AGE_EDGES and AGE_MULT, FLAT_MULT, OLDER, the succession and exchange rules, the void
lengths, the works programmes and TABLE, the extract (records to 31 December 2024), the void standard's date, CUT and
LINE; the golden estimators (step 1: empirical Bayes by estate and archetype on each pool home's last reading, the
error variance half the mean squared difference of clean consecutive pairs; step 2: Poisson fit of tenancy-length bands
times attained-age bands with a flat term on the register's 2010 to 2024 person-months, each pool home run forward
month by month from January 2025 to December 2029; step 3: the works log against each home's last inspection date by
the table). Margins: every member's golden 2.4 points or more from the line.
Files (target/, ten or more real files in two or more categories):
  tenancy_register.csv (housing system; one row per tenancy running on or after 1 January 2010; about 23,000 rows;
  tenancy ref, property ref, estate as the housing system spells it, start date, end date, end reason, lead tenant's
  birth year, how the tenancy began). Mess by process: estate names written two ways across systems; the end reason
  free-typed in a minority of rows before 2014; re-keyed tenancy refs after a 2016 system upgrade.
  voids.csv (housing system; one row per void from 2019; void start, let date, void standard works and their cost from
  April 2021).
  epc_certificates.csv (asset system; one row per lodged certificate: certificate number, property ref, inspection
  date, lodgement date, SAP rating, band, assessment reason, assessor number; about 9,600 rows plus corrected
  re-lodgements of the same inspection flagged as superseded).
  works_log.csv (asset system; one row per completed job since 2008: property ref, measure, completion date, programme,
  contractor, and for a boiler the type it replaced; dates in two formats across contractors).
  properties.csv (asset system; property ref, estate, address, dwelling type, build year, heating).
  improvement_table.xlsx (the scheme's typical SAP improvement by measure and dwelling type: TABLE).
  asset_strategy_2025.pdf (the asset strategy paper: the void standard since 1 April 2021, the programme rule of one
  home in five still below band C on 1 January 2030 with only the void standard's works, band C as SAP 69 to 80, the
  programme's full SAP assessment before works as the measure of a home's band).
  epc_band_scale.pdf or a sheet in the table workbook (the bands A to G by SAP).
  Two or more unlabelled distractors: responsive_repairs_2024.csv, rent_account_snapshot_2024_12.csv, a tenant
  satisfaction survey summary.
  Never: a full assessment of any home, a validation sample, an error figure for certificates, a list of homes "still
  to treat", any per-estate figure of the call.
Never filed: the words measurement error, reliability, shrinkage, deconvolution, empirical Bayes, hazard, survival,
attained age, Lexis, cohort, pool, selected survivors, turnover bias; any sentence saying certificates disagree, that
older tenants leave faster, that a founding cohort is ageing, or how to count the homes; the variable names of core.py.
Goldens: estate_retrofit_need_2030.csv (one row per estate: homes, homes not fallen empty since 1 April 2021, the share
of them below C at their last assessment, the share of them that will fall empty before 1 January 2030, the average
points works since their last assessment have added, the share of all the estate's homes still below C on 1 January
2030, in or out); retrofit_programme_2025_2029.xlsx (first sheet the decision; then the estate table, the error
measurement from clean pairs, the hazard fit, the forward run, the works since, a routes sheet with the face-value,
tenancy-length, turnover and own-past figures and why each is set aside). One set of numbers everywhere.
Free: addresses, refs, assessor numbers, contractor names, document genre and length, the distractors' content, the
superseded lodgements' share, chart choice.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: each estate's homes not fallen empty since 1 April 2021 that were below band C at their last assessment, as a full assessment would rate them | hard | S1 | Linnet Rise 28.39, Ferrier Fields 39.57 per cent | 27.5 |
| Independent step 2: each estate's homes not fallen empty since 1 April 2021 that will fall empty before 1 January 2030 | hard | S2 | Calder Mount 38.41, Hobart Green 18.57 per cent | 27.5 |
| Independent step 3: the SAP points works completed since each such home's last assessment have added | demanding | none | Ravel Court 4.29, Mossgate 1.97 points on average | 20 |

Pair test: core.py's lattice moves step 1's figures only with S1 and step 2's only with S2; step 3's figures move with
neither (the works log against certificate dates and the table). Each step left out alone files a wrong call: step 1
at face value puts Linnet Rise in (22.5); step 2 on a tenancy-length curve puts Calder Mount in (22.4); step 3 left out
(the certificate read as today's rating) puts Ravel Court in (33.9 with every other step golden).
Combine: an estate's share of homes still below C on 1 January 2030 = the sum over its pool homes of the chance the home
is below C today (its last assessment's posterior carried by the points of the works since) times the chance it does
not fall empty before 2030, over all the estate's homes; IN at 20 per cent or more. The Combine figure needs all three
steps and is not graded; only the call is.
Points shape: step 1 27.5, step 2 27.5, step 3 20 (75 in all), the largest item 13.75; one hard step lost 58, two lost
30, the reflex route 30.

## Alternative paths

Valid routes: (1) the posterior on every reading of a home, each carried by the table's points for the works since it,
to the last assessment with the group's prior from the last readings or to today with it from the homes' averaged
readings (Linnet Rise 28.2 to 28.9, Ferrier Fields 39.2 to 39.9 per cent below C); (2) the error variance from clean
pairs with a gap limit of 96 or 60 months or a four-sigma trim (19.13 to 20.08), or groups by estate alone; (3) a grid
(nonparametric) prior for the group's own ratings instead of a normal one (Linnet Rise 29.3 to 29.6, Ferrier Fields 34.2
to 35.3 per cent below C; Ferrier Fields 21.3 to 22.0 in 2030, the nearest any variant comes to the line, so the step 1
bands run 27.54 to 29.97 and 32.76 to 41.32); (4) tenancy-length bands 0-1-2-5-10-20-30 or 0-1-2-3-5-10-15-20-30,
attained-age bands in fives from 60 and the hazard fitted on 2015 to 2024 only, alone or together, or estate effects
added (Calder Mount 37.6 to 38.6 per cent falling empty); (5) the works since forced by the table (strategy 3.2), a home
with no certificate counted with all its works giving Ravel Court 4.38 points. All 40 variants file the golden's call.
Wrong approaches: (1) the band read with part of the certificates' error left in: face value, a cut at 69 rather than
68.5, or the full assessment taken as one more reading with the certificates' scatter: Linnet Rise 22.5, 20.4 or 23.0
per cent in 2030, IN; ruled out by the clean repeat readings, the whole-number scale and the prompt's definition of the
band (no file gives the full assessment a scatter; the call moves only past 2.6 points of it). (2) The re-let share
without the tenant's age: a tenancy-length curve (Calder Mount 22.4 in 2030, IN) or each estate's own 2022 to 2024
turnover (Mossgate 19.0, OUT); ruled out by the register's person-years by attained age and by the short tenancies
behind the recent turnover. Each measure's effect read off the certificate pairs rather than the table is not the
programme's valuation (strategy 3.2) and files the same call (Ravel Court 18.1 in 2030).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | each estate's homes not fallen empty since 1 April 2021 (3,775 in all; Calder Mount 449) | assembly-reconciliation | the void standard's date and the voids record | exact | narrow look at broad data: homes with a succession or exchange since 2021 dropped as re-let (a careful run files it right) | - | not graded (rebuilt by every run) |
| R2 | the share of those homes below C at their last assessment as a full assessment would rate it (Linnet Rise 28.39, Ferrier Fields 39.57 per cent) | missingness-measurement | the asset strategy's full assessment and the certificates | the 24 admitted forms | method shortcut: the latest certificate counted at face value (35.23, 43.05) | - | Step 1 result |
| R3 | the share of those homes that will fall empty before 1 January 2030 (Calder Mount 38.41, Hobart Green 18.57 per cent) | modeling | the register and the void standard's meaning of falling empty | the 13 admitted forms | method shortcut: a tenancy-length survival curve on the whole register (21.42, 22.41) | - | Step 2 result |
| R4 | the points works since each home's last assessment have added (Ravel Court 4.29, Mossgate 1.97 on average) | assembly-reconciliation | the works log, the certificates' inspection dates and the table | exact | unfinished chain: the last certificate read as today's rating (0 points) | - | Step 3 result |
| R5 | the re-read check: 25.5 per cent of pool homes read below C are read at C or above with nothing done between (the golden's model 26.8) | self-verification | the certificates and the works log | 23 to 29 | self-confirming check: readings taken as exact, so a re-read above C is put down to unlogged works | R2 | not graded (referee) |
| R6 | the programme set: Tanyard, Ferrier Fields, Mossgate | synthesis | the asset strategy's one-in-five rule | every admitted variant | stopped at the first story: the estates with the most certificates below C taken as the programme | R2, R3, R4 | Recommendation |

Carry-forward: R2's two figures belong to step 1 and move with S1 only; R3's two to step 2 and move with S2 only;
R4's two to step 3 and move with no stump; R6 is the call and needs R2, R3 and R4.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 the homes not fallen empty since April 2021 | Right | Right | Right |
| R2 the share below C at the last assessment | Missed | Missed | Right |
| R3 the share falling empty before 2030 | Partly | Missed | Right |
| R4 the works points since the last assessment | Missed | Right | Right |
| R5 the re-read check | Missed | Missed | Right |
| R6 the programme set | Missed | Missed | Right |
| Roughly | 1 of 6 | 2 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: "a certificate is one assessor's reading, and two readings of a home with nothing done between
differ by several points"; rescues 1 of 6 results (R5 at most; the coded fix keeps none of step 1 and misses the call).
Pair estimate: the careful but hurried pass earns 30 on the v6 rubric (step 3 and instruction following).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | below band C | the certificate's band; the rating the programme's full assessment would give | the full assessment's rating (SAP below 69) | the prompt and the asset strategy's definition of a home's band for the programme |
| SF2 | a home that has fallen empty | any tenancy end; an end that leaves the home empty | an end that leaves it empty (a succession or mutual exchange passes the home on) | the void standard applies at a void; the register's end reasons and the voids record |
| SF3 | the homes the programme must treat | every home below C; homes below C not fallen empty since 1 April 2021 | not fallen empty since 1 April 2021 (a home re-let since is at C) | the asset strategy's void standard |
| SF4 | a home void on 31 December 2024 | in the pool; out | out (it is being brought to C) | the void standard; same call |
| SF5 | before 1 January 2030 | from 1 January 2025 to 31 December 2029 | five years from the extract | the prompt's date; the records end on 31 December 2024 |
| SF6 | works since the last assessment | completed after the inspection date; after the lodgement date | after the inspection date | the certificate's inspection date is when the reading was taken; same call |
| SF7 | a boiler replacement's points | by the boiler it replaced (non-condensing 5 house, 4 flat; condensing 1) | by the boiler replaced | the table's rows and the works log's replaced-type field |
| SF8 | future works other than the void standard's | counted; left out | left out | the prompt and the programme rule ("with only the void standard's works") |
| SF9 | a pool home with no certificate | dropped; given its estate's spread | its estate's spread | same call (under one per cent of the pool) |
| SF10 | the share's denominator | the pool; all the estate's homes | each result as the prompt names it (steps over the pool, the call over all homes) | the prompt and the programme rule |
| SF11 | a tenant's age | from the birth year at mid-year; the birth year as given | mid-year | same call (the battery's age bands) |
| SF12 | a superseded lodgement | kept as a reading; dropped | dropped (a corrected lodgement is the same inspection) | the certificates' superseded flag; same call |
| SF13 | below band C on a continuous rating | under 69; under 68.5 | under 68.5 | whole-number ratings and band edges (Band scale, C 69 to 80): 68 and 69 part at 68.5; a cut at 69 files Linnet Rise in |
| SF14 | the full assessment's own scatter | none; the certificates' | none (the band is the home's own rating) | the prompt's definition; no file gives the full assessment a scatter; the call moves only past 2.6 points |
| SF15 | a measure's points | the table's typical improvement; effects read off certificate pairs | the table | the asset strategy 3.2 (the typical improvement each measure gives, kept for planning works); same call |
| SF16 | step 3 for a pool home with no certificate | 0 points; all its works | 0 points (no assessment to count from) | same call (Ravel Court 4.38 with all its works) |
| SF17 | the shape of the group's spread of own ratings | normal; a grid (nonparametric) prior | normal | same call (Ferrier Fields 21.27 at the lowest); the step 1 bands cover both |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| the programme line | one home in five (20 per cent) still below C on 1 January 2030 | asset_strategy_2025.pdf, the programme rule; the prompt |
| band C | SAP 69 to 80 | asset_strategy_2025.pdf and the band scale sheet in improvement_table.xlsx |
| the void standard's start | 1 April 2021 | asset_strategy_2025.pdf |
| typical improvement by measure | TABLE in core.py | improvement_table.xlsx |
| the assessors' error variance | 20.02 SAP points squared | estimator family: half the mean squared difference of clean pairs, spread 19.13 to 20.08 |
| the hazard's length and age bands | core.py's DUR_EDGES and AGE_EDGES | estimator family: the 13 admitted band schemes, windows and effects, spread on Calder Mount 37.6 to 38.4 |

Variant battery: 37 variants (24 step 1 forms: error variance four ways, last reading, every reading or a grid prior,
two groupings;
13 step 2 forms: three tenancy-length schemes, two age schemes, two fit windows, estate effects), all filing one answer.

## Template check

Chain signature: assembly-reconciliation, missingness-measurement, modeling, forecasting, assembly-reconciliation,
synthesis; shared in part with task2 v6 and ag_task8 (answer shape and weight), which read a forward tail share through
compelled joining and claims-based coverage; task36's first stump is a tail share under repeat-reading error and its
second a two-clock hazard of a selected pool, with no compelled population, linkage or coverage step.
Question form: which (the decision picks estates).
Nearest build: task10 v1 loop 3 (a pool carried on survival by tenure with frailty selection); task36's survival runs
on two clocks and is graded where tenure alone and an estate's own past both miss.

## Frontier check

Precedents: S1 N49 (the survey variable used as given, its error named and left in), L33 (never checked whether units
vary more than sampling error allows); S2 L14 (selected survivors priced on population tables), L58 (effects read one
at a time, no joint fit); R08 is the reflex the step-2 lattice prices (a censored survival fit on time since the
clock's own reset).
Shallow path checks: face value, flat prior, retest calibration, averaging repeats, cut-offs at 2, 3 and 5 points,
agreement of every reading; tenancy-length curve, start-age covariate, estate tenancy-length tables, the estate's own
past pool (2019 and 2020), turnover, long-tenancy turnover at 3, 5 and 10 years: each coded in core.py, each filing a
wrong call.
Assumption made false: that a certificate is the home's rating; that a tenancy's leaving rate is read off its length.
Forcing: the re-read check on clean pairs (golden 26.8 against 25.5 observed; face value 0, flat prior 20.8).
Noun swap: fails (see Deep reasoning).
Run routes: generous, calibrated, hedge and cutoff with ten settings, every one a wrong call; generous and cutoff 30,
calibrated and hedge 44 on the v6 rubric (each lands one step 2 figure inside the audit's 3 per cent floor).
Validation handles: none (no full assessment ships; the register's past cannot show 2025 to 2029).
Forward window: 1 January 2025 to 31 December 2029.

## Tried and rejected

- A three-year window (records to 2026): the re-let step moved the call too little for turnover or a tenancy-length curve to cross the line; the extract moved to the end of 2024 (a five-year window).
- Steady-state estates only: each estate's own past pool followed for five years landed every estate within a point; old-age exit rates made realistic and the 1980s and 1990s estates let to families at their real ages, so Linnet Rise's founding tenants age into the steep exit ages.
- Ferrier Fields with flats: neither shrunk counting nor turnover could flip it with its golden margin; all houses with a narrow spread of ratings.
- Step 2 graded at Linnet Rise: the tenancy-length curve lands it (the reflex earned 44 against 35); graded at Calder Mount and Hobart Green, where the curve misses both.
- One random stream for the whole world: each placement moved every estate; each estate on its own stream.
