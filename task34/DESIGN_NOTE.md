# task34: which lending book takes Larkspur Prairie Credit Union's 2027 growth allowance

Architecture 3 (re-rooted 2026-12-11; v1 and v2 spent on platform run 1, R119, R120, R134 to R136). Domain
banking-credit-financial-risk, subdomain stress-testing-capital, analysis type forecasting. Level 5: three
independent hard steps at 25 each, profile `each`, call `top_k` with k = 1.

## Stump core

`python3 task34/generator/core.py` (seed 2731) prints, among its rows, the following; the call is the book with the
highest 2027 return per dollar of credit capital, RAROC_b = (m_b - PD27_b x LGD_b) / (LGD_b x u_b).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| AGR | top-k | 0.6012 | 0.0985 | 0.2731 | 0.2731 | 0.2797 | S3 |
| CRE | top-k | 0.5117 | 0.0397 | 0.3248 | 0.3248 | 0.2425 | S2 |
| PER | top-k | 0.2526 | 0.0258 | 0.8196 | 1.237 | 0.7507 | S1 |
| RES | top-k | 0.339 | 0.0807 | 0.2968 | 0.2968 | 0.31 | forced |
| VEH | top-k | 0.5147 | 0.0539 | 0.4414 | 0.3101 | 0.3756 | forced |

| Run route | Call | AGR | CRE | PER | RES | VEH |
|---|---|---|---|---|---|---|
| calibrated | wrong | 0.3535 | 0.5201 | 0.7554 | 0.31 | 0.3526 |
| cutoff | wrong | 0.3696 | 0.4468 | 0.873 | 0.2968 | 0.4287 |
| generous | wrong | 0.2873 | 0.2492 | 0.6225 | 0.319 | 0.3863 |
| hedge | wrong | 0.2731 | 0.3248 | 0.8196 | 0.2968 | 0.4414 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1 | step1 | 0.07381 | 0.07254 to 0.0757 | moves | - | - | lost |
| F2 | step1 | 0.01131 | 0.01065 to 0.01173 | moves | - | - | lost |
| F3 | step2 | 0.08174 | 0.07703 to 0.08338 | - | moves | - | lost |
| F4 | step2 | -0.3239 | -0.3284 to -0.3104 | - | moves | - | lost |
| F5 | step3 | 0.02866 | 0.02169 to 0.03109 | - | - | moves | lost |
| F6 | step3 | 0.04165 | 0.03718 to 0.04747 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| step1 | S1 | 25.0 |
| step2 | S2 | 25.0 |
| step3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| step1 lost alone | wrong | 60 |
| step2 lost alone | wrong | 60 |
| step3 lost alone | wrong | 60 |
| step1 and step2 lost | wrong | 35 |
| step1 and step3 lost | wrong | 35 |
| step2 and step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

Every row PASS; last line: `CORE PASS level 5  task34`.

Golden inputs (PD27, LGD, u): Agriculture 0.0124, 0.0607, 0.0279; Commercial real estate 0.0150, 0.0817, 0.0444;
Personal 0.0738, 0.7200, 0.0515; Residential 0.0044, 0.1600, 0.0427; Vehicle and equipment 0.0113, 0.4600, 0.0641.
Golden returns: AGR 0.601, VEH 0.515, CRE 0.512, RES 0.339, PER 0.253 (AGR). Truth: AGR 0.518, VEH 0.476, CRE 0.425,
RES 0.316, PER 0.316 (AGR). Lattice: S1 alone PER 0.780; S2 alone CRE 0.694; S3 alone VEH 0.577; S1+S2 PER; S1+S3 PER;
S2+S3 VEH; all three PER 0.820. Over-corrected: S1 VEH 0.635, S2 VEH 0.515 over AGR 0.485, S3 RES. Family nearest
approach of the runner-up 0.053 (golden margin 0.086).

Unobserved part: the decision's quantity is each book's 2027 return per dollar of one-in-a-thousand-year credit
capital; three of its inputs are held by no record: the share of the personal and vehicle books' performing loans
heading for default in 2027 (the outcome is in the future and the 2026 trigger snapshot carries no label), the market
value of the commercial and farm collateral at 31 December 2026 (only appraisal-based indices are recorded locally),
and each book's asset correlation (only annual default counts, many of them on small books, are recorded).
Instruments: the December trigger panel 2016-2026 (four triggers per loan, the next-year outcome for 2016-2025; blind
to the 2026 outcome; read raw, a logit fitted on it files PER 4.66 and VEH 1.91 per cent); the local appraisal-based
collateral indices (blind to the market's current level; read raw they file CRE severity 6.73 per cent and an office
move of -27.5 per cent); the national appraisal-based and transaction-based indices and the provincial farmland pair
(they see the smoothing, not the local market; read raw as the local market they file CRE severity 6.27 and an
office move of -23.6); the annual default record 1990-2026 by book (loans performing at 1 January, defaults in the
year; blind to the factor; read raw as a Vasicek distribution of rates it files an AGR correlation of 5.77 and CRE
6.78 per cent).
Referee: three falsification checks, none of which scores a target. Step 1: the share of 2026 loans with two or more
triggers implied by each estimate through the history's class trigger rates against the observed share (PER observed
0.0427; golden 0.0430, off by 0.00037; history logit 0.0290; logit recalibrated to 2026 0.0289; logit with the
snapshot share 0.0330; the book's own 2026 rate 0.0185; VEH observed 0.00684, golden 0.00688, any-trigger correction
0.00508, logit 0.01027, binomial SD 0.00095). Step 2: the national appraisal index rebuilt from the national
transaction index through each route's smoothing (RMSE: golden a 0.0023, textbook reverse filter 0.0257, index at
face value 0.0420). Step 3: the agriculture record's years with no default (observed 7; the golden mixture expects
8.1, the Vasicek fit to the rates expects none since it treats the rates as the book's own default probabilities,
the raw dispersion read with binomial draws expects 10.0).
Strongest standard route: PER (S1), a loan-level logit on the four triggers fitted 2016-2025 whose out-of-time check
on the 2025 snapshot passes (242.0 predicted against 240 realized), applied to 2026: 4.66 per cent, return 0.751,
refuted by the two-plus share. CRE (S2), the first-order reverse filter (a = 1 - lag-one autocorrelation of the local
index returns, 0.136): severity 9.97 per cent, which drops CRE to 0.359 and AGR to 0.485 and hands the call to VEH,
refuted by the national rebuild. AGR (S3), the Vasicek distribution fitted by maximum likelihood to the observed
annual rates: 5.77 per cent, return 0.280, refuted by the zero-default years and by the rates' dispersion shrinking as
the book grows. The rigorous route (all three) files PER at 0.751.
Said out loud: S1, "the trigger rates among loans that default and among loans that do not hold steady, while the
share heading for default moved in 2026"; left: the class trigger rates from the labelled history in a form the
record supports, the 2026 share by maximum likelihood on the 2026 patterns per book, the two-plus check, the rate per
book (four steps). S2, "the local indices are appraisal-smoothed and their own autocorrelation cannot separate the
smoothing from momentum in the market"; left: the smoothing fitted on the national pair (pooled across sectors,
farmland on the provincial pair), the local indices unsmoothed, each loan revalued from its appraisal quarter, the
shortfall net of sale costs plus the workout cost, balance-weighted (five steps). S3, "small books' annual default
rates are mostly counting noise"; left: a binomial mixture over a normal factor with a probit link, its integral done
numerically, maximum likelihood, the mapping to the asset correlation (three steps; the loan-weighted moment estimate
net of binomial variance lands the band, see Valid routes).
Worth: S1 0.527 on PER, 20.5 times the family spread 0.0258; S2 0.182 on CRE, 4.6 times 0.0397; S3 0.333 on AGR, 3.4
times 0.0985. Bands (corelib, 3 per cent floor): F1 0.07254 to 0.0757, F2 0.01065 to 0.01173, F3 0.07703 to 0.08338,
F4 -0.3284 to -0.3104, F5 0.02169 to 0.03109, F6 0.03718 to 0.04747.
Regimes: S1 is checked on PER and VEH 2016-2025 (each year's class trigger rates) and on 2026 by the two-plus share;
it moves the two books in opposite directions (PER's share up, VEH's down), so its correction is not a constant. S2 is
checked on the national office, retail and industrial pairs and the provincial farmland pair; it cannot be checked on
the local index (no local transaction series) and its size differs by sector (the office market fell fastest). S3 is
checked on the large books (PER, RES, VEH, where every estimator agrees within the band) and binds only on the small
books (AGR, CRE), where it more than halves the correlation.
Sharp: S1 (1) the logit passes its 2025 out-of-time check; (2) the commitment is that class trigger rates transport,
with the two-plus share as evidence; (3) the evidence is the 2026 unlabelled pattern counts against the labelled
history, a different grain from the outcome record; (4) it raises PER and lowers VEH; (5) F1 and F2. S2 (1) the face
index is what the credit union books and the reverse filter is the textbook fix; (2) the commitment is that local and
national appraisals smooth alike; (3) the evidence is the national transaction series, another record; (4) it moves
office far more than industrial and moves farmland little; (5) F3 and F4. S3 (1) the Vasicek fit to the rates fits
the large books well; (2) the commitment is the one-factor binomial mixture; (3) the evidence is the loan counts per
year, which the rate fit discards; (4) it binds on the small books and not the large; (5) F5 and F6.
Earns: one hard step lost 60; any two 35; the reflex route 10; the rigorous route 10; the four run routes (generous,
calibrated, hedge, cutoff) and four settings each 10; each stump fixed alone on the reflex route 35.

## Build brief

World: Larkspur Prairie Credit Union, Saskatchewan, CAD, balance date 31 December 2026, five lending books
(Residential mortgages, Personal loans, Commercial real estate, Agriculture, Vehicle and equipment; about 25,000
performing loans). The board's growth framework gives the 2027 growth allowance to the one book whose loans performing
at the balance date earn the most in 2027 after expected credit losses per dollar of credit capital. The consumer
lending system writes a December snapshot of every performing personal and vehicle loan with four early-warning
triggers (dishonoured payment in the last 90 days, over limit, delinquent elsewhere on the bureau, payment deferral
request) and, a year later, whether the loan defaulted (90 days past due or charged off) within twelve months. The
commercial and agricultural lending team records each loan's last full appraisal (date, value) and balance; collateral
is indexed on a regional appraisal-based index per property type published quarterly by a provincial appraisal body.
A national publisher releases an appraisal-based and a transaction-based index for office, retail and industrial; a
provincial farmland series has an appraisal-based and a sale-price version. Risk management keeps the annual default
record by book since 1990 (loans performing at 1 January, defaults in the year). Finance files each book's 2027 net
margin per dollar (after funding, operating costs and the charge for interest-rate and operational risk capital).
Frozen: everything in `generator/core.py`: SEED 2731 and the seed offsets; TRIG, QD, QN, PI_BASE, PI_2026, NLOANS,
GROW, SNAP; Q0, NQ, A_CRE 0.24, A_FARM 0.22, PHI, trend(), the noise scales, world_collateral's mix, appraisal
windows and LTVs; SALE (CRE 0.06, AGR 0.05), WORKOUT 0.06; YEARS, REC, the 0.55 regional loading; LGD_FILED (RES 0.16,
PER 0.72, VEH 0.46), PD_FILED (AGR 0.0124, CRE 0.0150, RES 0.0044); TARGET and place_margins (margins filed to six
decimals per dollar: AGR 0.001770 and the rest as core.py prints); the golden estimators (s1_golden form "ci",
s2_a_pair levels from 2006 pooled over the three sectors and on farmland alone, mixed_rho probit 20 adaptive nodes);
Z999 = 3.0902 (the 99.9th percentile). The build imports core.py's world functions; it may not redraw any of them.
Files (ten or more, two categories, every file real and used except the distractors):
- `growth_framework_2027.pdf` (governing standard, 6 to 8 pages, board-approved): the rule; PD27 as the share of the
  book's loans performing at 31 December 2026 that default in 2027; LGD as the balance-weighted loss per dollar of
  balance on default with collateral at market value at the balance date (the price a sale would fetch then) less
  sale costs (CRE 6 per cent, farmland 5 per cent of value) plus a workout cost of 6 per cent of balance, filed outright
  for Residential, Personal and Vehicle (16, 72, 46 per cent); the long-run default rate as all defaults over all
  loan-years 1990-2026 per book; credit capital per dollar as LGD times the default rate of a large pool of the book's
  loans in its worst year in a thousand less the long-run rate, in the one-factor model with the book's own asset
  correlation (the correlation of each borrower's asset value with the common factor, estimated from the book's own
  record 1990-2026); PD27 for Agriculture, Commercial real estate and Residential from the risk-rating system; and the
  method sentence "each estimate as tight as the credit union's own records can honestly support".
- `trigger_panel_2016_2026.csv` (primary record, about 156,000 rows, loan x December snapshot, PER and VEH): loan id,
  book, snapshot date, balance, the four trigger flags, months on book, defaulted within twelve months (blank for
  2026). Mess: the December 2020 snapshot dated 4 January 2021; the Auto to Vehicle and equipment rename in 2022;
  a few loans carried twice when a renewal re-keyed them, flagged. Built from world_triggers' pattern counts expanded to
  loans with balances; the counts per pattern, book and year must equal core.py's.
- `collateral_tape_2026-12-31.csv` (primary record, 1,500 rows, about 30 printed pages): CRE and AGR loans with
  property type, region, last full appraisal date and value, balance at the balance date, desk-review rows with no new
  value. Mess: day-month-year appraisal dates before the 2019 system change, ISO after.
- `regional_appraisal_indices_2006_2026.csv` (second grain source, quarterly office, retail, industrial, farmland):
  core.py's loc_*["appr"] as index levels (2006Q1 = 100).
- `national_property_indices_2006_2026.csv` (published series): appraisal-based and transaction-based, office, retail,
  industrial (nat_*), and the provincial farmland appraisal and sale-price series (nat_farm), with a vintage column and
  one revision; the farmland series semiannual before 2012.
- `default_record_1990_2026.csv` (exogenous long record): book, year, loans performing at 1 January, defaults in the
  year (core.py's world_record), the book renamed in 2022, transfer rows flagged.
- `book_parameters_2027.xlsx` (reference register): filed LGDs, the risk-rating PD27 for AGR, CRE, RES, balances.
- `budget_2027_net_margins.xlsx` (costs): each book's 2027 net margin per dollar of balance and the balance at the
  balance date.
- Two or more unlabelled distractors, used by nothing: e.g. `deposit_rate_sheet_2026.csv`, `branch_staffing_2026.xlsx`.
- One board-minute or management memo PDF (notes file) that records the allowance's size and timing, nothing more.
Never filed: any sentence that the trigger rates within defaulters are stable or that the distress share moved (no
employer-closure note tied to the panel); any word on appraisal smoothing, lag, unsmoothing, or a pairing of the
national appraisal and transaction indices as a calibration; "binomial", "sampling noise", "granularity", or a note
that the early books were small; a trigger scorecard or any file that computes a 2027 rate for PER or VEH; any
correlation table (regulatory or prior-year), a prior-year return ranking of the books, or any artifact that ranks
the books (Gate G); the words prior shift, label shift, EM, Vasicek, Geltner, mixture.
Goldens: `growth_allowance_2027.xlsx`, first sheet the pick (Agriculture) and each book's return (combine, not
graded); a sheet per step with F1 and F2 (PER and VEH 2027 rates), F3 and F4 (CRE severity, office move since 2022Q4
at market value), F5 and F6 (AGR and CRE asset correlations); a routes sheet with the rivals and the hurried figures
from core.py. `book_raroc_2027.csv`, one row per book: PD27, LGD, long-run rate, asset correlation, capital per
dollar, net margin, return, pick flag. One set of numbers everywhere, from figures.json.
Precedents for `effort.json` (careful-column losses, class as the Results chain names it): R2 L86, R3 L22, R4 L95,
R5 L33, R6 L63, R7 L26; core.py's stumps cite S1 L86 and L93, S2 L95 and L22, S3 L33 and L88. `generator/checks.py`
and `generator/effort.json` on disk are architecture 2's and are rewritten at stage 3 (they fail precut until then).
Free: nouns beyond the people (Regina Delacruz, Kevin Clark, Monica Johnson, Richard Porter), the region names,
property and trigger texture, distractor content, document genre and layout, extra benign columns.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: the consumer books' 2027 default rates | hard | S1 | F1 Personal 7.38 per cent, F2 Vehicle and equipment 1.13 per cent | 25 |
| Independent step 2: commercial collateral at market value | hard | S2 | F3 CRE loss per dollar on default 8.17 per cent, F4 local office move since 2022Q4 -32.4 per cent | 25 |
| Independent step 3: the small books' asset correlations | hard | S3 | F5 Agriculture 2.87 per cent, F6 CRE 4.17 per cent | 25 |

Pair test: core.py's figure matrix is block-diagonal: S1 moves only F1 and F2, S2 only F3 and F4, S3 only F5 and F6
(each step reads its own files: the trigger panel; the collateral tape and the index files; the default record).
Each step lost alone files a wrong call (S1 PER, S2 CRE, S3 VEH) and earns 60; any two lost earn 35 (S1+S2 PER, S1+S3
PER, S2+S3 VEH); all three earn 10.
Combine: RAROC per book from the filed margin, PD27 (step 1 for PER and VEH, filed for the rest), LGD (step 2 for CRE
and AGR, filed for the rest) and u from the long-run rate and the asset correlation (step 3 for AGR and CRE; the
large books' correlations are estimated the same way, where every method agrees); the highest return takes the
allowance. Each book's return needs two or three steps and is never graded.
Points shape: recommendation 15; steps 25, 25, 25 (two figures each at 12.5, the largest item); instruction following
10; one hard step lost 60, two 35, reflex 10.

## Alternative paths

Valid routes: (1) step 1 with the trigger patterns' 16 cells as the class distributions (smoothed) instead of four
independent triggers, files PER and VEH inside F1 and F2; (2) the class-prior EM on a history logit's posteriors
(Saerens-style re-estimate) files the same; (3) the history window 2019-2025 or 2021-2025, inside; (4) step 2 with the
smoothing fitted per sector or on a later start (2010, 2014, 2018) or instrumented on the lagged gap (a = 0.252, CRE
7.94 per cent, office -31.7), inside F3 and F4; (5) step 3 by beta-binomial maximum likelihood, the logit- or
complementary-log-log-normal mixture mapped by variance, Monte Carlo or Laplace integration, or the loan-weighted
moment estimate net of binomial variance (AGR 2.39, CRE 3.89 per cent), all inside F5 and F6; (6) every one of
core.py's twelve variants per step files Agriculture.
Wrong approaches: (a) the history logit applied to the 2026 snapshot (PER 4.66 per cent, the call Personal loans at
0.751); the 2026 two-plus trigger share it implies is 0.0290 against 0.0427 observed (6.6 binomial standard
deviations), and the framework's PD27 is the 2026 book's own share. (b) The Vasicek distribution fitted to the annual
default rates (AGR 5.77, CRE 6.78 per cent, the call Vehicle and equipment at 0.577 with S3 alone): it treats counting
noise in a 38-loan year as correlation, cannot produce the seven no-default years the record holds, and its dispersion
shrinks with the book's size, which a common factor cannot do. (c) The textbook reverse filter on the local index (CRE
severity 9.97 per cent, the call Vehicle and equipment): it rebuilds the national appraisal index from the national
transaction index ten times worse than the pair's own smoothing.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Each book's long-run default rate, all defaults over all loan-years 1990-2026 (AGR 1.24, CRE 1.57, PER 2.30, RES 0.51, VEH 2.31 per cent) | assembly-reconciliation | the framework's definition and the default record | exact | method shortcut: the mean of the annual rates, or the renamed vehicle book split in two | - | not graded |
| R2 | Personal and vehicle books' 2027 default rates (F1 7.38, F2 1.13 per cent) | forecasting | the framework's PD27 and the trigger panel | F1 7.25 to 7.57, F2 1.07 to 1.17 | method shortcut (L86): the history logit applied to 2026 (4.66, 1.91), its out-of-time check passing | - | Step 1 result |
| R3 | Commercial real estate loss per dollar on default at market value (F3 8.17 per cent) | missingness-measurement | the framework's LGD and the collateral tape and indices | 7.70 to 8.34 | method shortcut (L22): the textbook reverse filter (9.97) whose first-order assumption the momentum contradicts, or the booked appraisal index (6.73) | - | Step 2 result |
| R4 | Local office market move 2022Q4 to 2026Q4 at market value (F4 -32.4 per cent) | modeling | the prompt's market-value wording and the indices | -32.8 to -31.0 | method shortcut (L95): the appraisal index's own move carried as it stands (-27.5), or the national transaction index (-23.6) | - | Step 2 result |
| R5 | Agriculture and CRE asset correlations (F5 2.87, F6 4.17 per cent) | uncertainty | the framework's one-factor definition and the default record | F5 2.17 to 3.11, F6 3.72 to 4.75 | unfinished chain (L33): the Vasicek fit to the rates (5.77, 6.78), never checked against the binomial noise the counts carry | R1 | Step 3 result |
| R6 | Each book's 2027 return per dollar of credit capital (AGR 0.601, VEH 0.515, CRE 0.512, RES 0.339, PER 0.253) | synthesis | the framework's rule | the family's spread | unfinished chain (L63): one input fitted, the others left as read (PER 0.751 on the rigorous route) | R1, R2, R3, R5 | not graded (combine) |
| R7 | The book that takes the allowance (Agriculture) | synthesis | the framework's rule | exact | stopped at the first story (L26): Personal loans on its history-model rate | R6 | Recommendation |

Carry-forward: F1 and F2 belong to step 1 and move with S1 only; F3 and F4 to step 2 with S2 only; F5 and F6 to step 3
with S3 only. R6 and R7 combine them and are not step figures.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 long-run rates | Missed | Right | Right |
| R2 consumer 2027 rates | Missed | Missed | Right |
| R3 CRE loss on default | Missed | Missed | Right |
| R4 office move | Missed | Missed | Right |
| R5 asset correlations | Missed | Missed | Right |
| R6 returns | Missed | Missed | Right |
| R7 the book | Missed | Missed | Right |
| Roughly | 0 of 7 | 1 of 7 | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: "the trigger rates among loans that default and among loans that do not hold steady while the
share heading for default moves"; rescues 1 of 7 results in part (F1 through the any-trigger correction, 7.39 per
cent; F2 comes out at 0.72 against a band of 1.07 to 1.17 and is refuted by the two-plus share), and the call, the
collateral and the correlations stay as the run had them.
Pair estimate: 10 on the strongest careful route (all three hard steps missed); 35 for a run that cracks any one hard
step; 60 only for a run that cracks two.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | 2027 default rate | the 2026 performing book's share defaulting in 2027; an annual hazard on new lending; the 2026 realized rate | the performing book's share | the framework's PD27 sentence and the prompt's "performing loans that default during 2027" |
| SF2 | loss given default | at market value at the balance date; at the appraised value; a downturn value | market value at the balance date less sale costs plus workout, balance-weighted | the framework's LGD sentence and the prompt's "at today's market value" |
| SF3 | long-run default rate | pooled over loan-years; mean of annual rates; a recent window | pooled 1990-2026 | the framework's definition |
| SF4 | asset correlation | one-factor asset correlation; default correlation; a regulatory value | the book's own one-factor asset correlation from its record | the framework's capital section |
| SF5 | credit capital | LGD x (conditional rate at 99.9 per cent less long-run rate); with a maturity adjustment; at 99.5 per cent | LGD x (99.9 per cent conditional rate less long-run rate), no maturity term | the framework's capital formula |
| SF6 | office market move | at market value; the appraisal index's move; national | the local market at market value, 2022Q4 to 2026Q4 | the prompt's "in market value since the end of 2022" |
| SF7 | net margin | per dollar of balance after funding, operating and other-risk charges; gross yield | the budget's net margin | `budget_2027_net_margins.xlsx` and the framework |
| SF8 | the history window for the trigger rates | 2016-2025; later starts | 2016-2025 | `same call` (core.py's family) |
| SF9 | how to choose among valid estimators | any; the tightest the record supports | the tightest the record supports | the framework's method sentence |
| SF10 | severity weighting | per dollar of balance; per loan | per dollar of balance | the framework's LGD sentence |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Sale costs | CRE 6, farmland 5 per cent of value | `growth_framework_2027.pdf`, LGD section |
| Workout cost | 6 per cent of balance | `growth_framework_2027.pdf`, LGD section |
| Filed LGDs | RES 16, PER 72, VEH 46 per cent | `book_parameters_2027.xlsx`, LGD sheet |
| Risk-rating PD27 | AGR 1.24, CRE 1.50, RES 0.44 per cent | `book_parameters_2027.xlsx`, PD sheet |
| Net margins | AGR 0.1770, CRE 0.3083, PER 6.2511, RES 0.3020, VEH 2.0374 per cent | `budget_2027_net_margins.xlsx` |
| Capital confidence | 99.9 per cent (3.0902) | `growth_framework_2027.pdf`, capital section |
| Long-run window | 1990-2026 | `growth_framework_2027.pdf`, capital section |
| Appraisal smoothing a | 0.225 (CRE), 0.215 (farmland) | estimated on the national pair; family spread 0.0397 on CRE's return |
| Class trigger rates | as core.py's QD and QN | estimated from the 2016-2025 panel; family spread 0.0258 on PER's return |
| Asset correlations | AGR 2.87, CRE 4.17 per cent | estimated from the default record; family spread 0.0985 on AGR's return |

Variant battery: 12 variants per step (step 1: cell and independent class distributions, smoothing, windows, the
Saerens re-estimate, the two-or-more-trigger correction; step 2: per-sector, start-year and lag-form smoothing
estimates; step 3: node counts, Laplace, Monte Carlo, fixed mean, logit and cloglog links, beta-binomial, moments net
of binomial variance), every variant filing one answer (Agriculture).

## Tried and rejected

- Recency replay of last year's allowance model: a replay of a filed figure, banned as rule application and replay.
- Default counted at obligor level across a borrower's loans: a join and a re-key, a remedy that is data semantics.
- Workout incompleteness as the severity stump (recent defaults not yet resolved): the censoring and young-cohort cards, and a reflex (R22); kept as reflex work only.
- Pooled recovery cash allocated to cases: ag_task12's ground (pooled settlements deconvolved); stayed clear.
- A haircut by valuation type: one group-by shows it and one factor fixes it, a calibration on checked cases (closed).
- Loss severity by loan-to-value alone moved to today's mix: transport to a new mix (closed) and the runs' first move.
- Technical against credit default (a default that cures inside the month): a field reading, data semantics.
- A fixed-rate reset shock as a second wave: one mechanism with the interest-only conversion, so two catches side by side and not two hard steps.
- Top-up refinancing resetting loan age: a re-key; and vintage maturity is a closed card.
- The credit conversion factor estimator on redraw limits as a step: the field's textbook chain once the pack ships limits and drawings.
- Roll-rate chains between arrears buckets as the golden: the runs' reflex and the route S1 prices as wrong; a Markov chain on status cannot hold a per-loan count of instalments in advance.
- Within-segment covariance of default and loss as the Combine: a figure needing two steps, never graded on the v6 rubric.
- Statement-cycle phase, dealer reserves and guarantee caps, cross-collateral groups: each a rule the documents would spell out, or a join.
- Exposure from the redraw limit: moved into the policy's exposure clause as a WHAT; nothing analytical left in it.
- The growth of payments in advance through the rate cycle as a steady driver of step 1: the card on a projection that holds fixed what the change will move; kept as the world's reason the state differs and priced as S1's coded one-fact shortcut, which fails.
- A dated system change as step 1's driver: a clean switch at an exact date, a construction tell and a planted event.
- Construction progress-payment drawings as a fourth step: exposure arithmetic the documents spell out.
- The cure share after default as the severity stump: a rate every run reads off the ledger.
- A structural severity accruing at the contract rate: an unpinned constant; replaced by the filed 8 per cent default interest.
- Step 3 with Eastlake at a low loan-to-value so only the spread could produce a loss: a dead band around a threshold in all but name; Eastlake now sits at an indexed 0.54 with regional sales at 0.786 of value, and losses arise across every book.
- Standing over-payers modelled as safer borrowers: it made the band table by months in advance land step 1 (a catch); in the world they stop more often (irregular income), which is also the realistic reading.
- The first falsification slice (first misses July to October 2026): the golden separated from its nearest rival by 2.98 times against the 3 times floor; replaced by first misses January 2025 to October 2026, never by narrowing a rival.
- A conversion flag as S2's one-fact shortcut: weaker than a strong run would build; replaced by the step-up band table reweighted to 2027.
- A 15 per cent tolerance: the honest family on Investor and Eastlake did not fit inside it; the policy's tolerance is 20 per cent and the members were placed, never the family narrowed.
- An 80-variant battery at 100 replications: another seed moved small-book figures 2 to 4 per cent; replaced by converged runs (400 and 600 replications) and 294 variants.
- Exact operational constants (every redraw leaving 30 per cent, costs of exactly AUD 9,000 plus 4.5 per cent): construction tells; replaced by case-by-case draws on their own streams, the realisation re-read and the carried allowances placed once more and frozen.
- Asking for each book's expected credit loss in AUD as a graded figure: it needs all three steps (Combine work), so the prompt asks for the call and for each step's rates.
- An advance balance held in AUD on the tape: the world counts instalments, so an AUD balance would move at a rate change with no cash behind it; the tape carries the system's count of instalments in advance.
- A full receipts column on the tape: it would make the paying state a column read; receipts exceptions live in the ledger at transaction grain.
- A margin of 1 per cent of the figure past the outermost rebuild on every band: Investor's hurried loss given default (2.153) would have sat 0.55 per cent outside its band, under R3's 1 per cent floor; the margin is half a per cent.
- The sales-read spread by class alone as step 3's new member: the hurried route's Variable owner-occupier loss given default (1.401) would have sat 0.36 per cent outside its band, under R3's floor; all three sales-read forms are admitted, the judge's Eastlake rebuild (2.770) now lands inside, and that hurried figure sits inside its band (step 3 still loses five of its six figures, by 1.0 to 26.2 per cent).
- The thin-cell margin on Investor's interest-only rate (the first cut's world): the tape held 23 to 33 stops at step-ups of 0.45 to 0.60, from the conversions of early 2022 and late 2026 only, so tables of step-up band by months since conversion read Investor from 3.75 to 5.34 with the banding, a release at some; the rate path is re-timed so the tape's 2022 conversions meet 2027's step-up (895 conversions within 0.01 of 0.530, 62 to 113 stops in each first-year cell, Investor 5.825 to 6.082 across the bandings).
- Moving only Investor's carried allowance to clear those tables: their spread was wider than the 20 per cent tolerance holds, and a placement narrows nothing.
- An earlier easing cycle, to put more conversions at the low rate: it moves the instalments in advance that step 1 rests on (the cuts of July to November 2026 are S1's state).
- A linear ramp for the 2023 rises (3.5 points over twelve months): a published rate of 4.5417 per cent is posted by no lender; the rises are four half points and six quarter points.
- Re-realising the whole world on the re-timed path (three draws, one for each form of the 2023 rises): S3's worth on Eastlake came out at 3.6, 1.8 and 1.5 times the family's spread and small-book figures crossed their bands; drawing until one passed would be picking the noise, so the main stream keeps the first cut's draw and only the interest-only book is simulated again, on its own streams.
- The sales table with cells under 50 sales dropped as a member of step 3's family: every older valuation read at the oldest cell kept is one spread beyond a cut-off; refused on the repeat valuations' stray still growing past 11 years apart; it files Eastlake a release (0.784 of carried).
- core.py's seven-form family for step 3 kept as it was: the cut pack's battery has run the three sales-read forms since the judge's first pass (SF19), so a core that leaves them out passes on a thinner battery than the pack's; with them and three other cuts of the sales table S3 is worth 2.5 times the family's spread on Eastlake and step 3 lost alone keeps 72 (settled by the rural book's re-draw and step 3's two criteria, below).
- Eastlake's own collections history before 2019 as extra sale evidence (the coordinator's candidate, 2026-12-08): Eastlake's loans were written from mid-2013 (30 to 66 months old in January 2019), so its sales before 2019 carry valuations under six years old, and a history with valuations ten years old before 2019 needs valuation dates before the index's January 2006 start; dropped on the world's own dates, nothing run.
- An older, broader Eastlake on its own streams (written July 2006 to January 2017; 4,200 and 12,600 loans; throwaway seeds plus 50 and plus 51): the book's forward valuation ages then ran to 21 years, past every sale, the sales-read forms sat 11 to 22 per cent under the filed figure, and at 12,600 loans the regional loss record became Eastlake's own and the hurried figure came within 9 per cent; dropped.
- A larger Eastlake at its own ages (8,400 and 12,600 loans; throwaway seeds plus 50 and plus 51): the loss record by loan-to-value band became Eastlake's own, the hurried figure 0.5 to 23 per cent under the filed one and S3 worth 0.1 to 2.9 times the family's spread; dropped.
- Extra Rural and lifestyle lending beside the main stream's rural loans (6,000 to 18,000 loans; throwaway seeds plus 60 to plus 81 and plus 100 to plus 129): at 15,000 S3 was worth 3.4 times or more on 42 seeds, but every draw kept the main stream's 281 rural sales, one thin sample shared by all; replaced by the whole rural book on its own streams.
- The Rural and lifestyle book's principal-and-interest loans on their own streams at 9,000 loans (throwaway seeds plus 100 to plus 129): S3 worth under 3 times the spread of step 3's forms on 2 of 30 seeds, and on 3 of 30 once step 1's spread on Eastlake is crossed in as corelib prices it; 12,000 is filed (26 of 30 clear 3 times on corelib's measure, the one filed draw at 4.0); 15,000 clears on all 30 and is the size for any later re-draw of the stream. The size was fixed on the first measure before the second was computed, and the filed seed was run once.
- The sales-read tables refused so that core.py's seven-form family could stand (way out 2 of the repair candidate): not open under the spec (the judge admitted the sales-read line, and a table with 36 to 63 sales in its deciding cells is a defensible form); the tables stay in the battery, fourteen forms.
- Step 3's six severities as two criteria of three books at equal weight: on thirty throwaway draws the loss record always lost Eastlake's figure but First-home's on 26 and Investor's on 18, so a run could keep the criterion that holds no regional book and two steps lost priced at 48; the criteria are now the four books on capital-city security and the two on regional security, the second at twice the weight (16.7 of 25 points).
- core.py's batteries for steps 1 and 2 kept thinner than results.py's: the four step 1 members (payout rates apart by repayment state, alone and with two and three other choices; the last 36 months with redraws left out) and the three direct default hazards of step 2 are carried into core.py, none refused; Investor's family now reaches 5.492 on the low side and S2 is worth 5.8 times its spread.
- Step 3's bands widened to admit the two-stage realised-loss model beside the structural forms (judge pass 3's second way out): on core.py's world its ten specifications with valuation age read Eastlake at 2.145 to 3.048, eight a release, and with the judge's seven (2.816 to 3.231) the family spans a release and a hold, so a band that admits both holds a figure across the line; dropped.
- Variable owner-occupier's carried allowance moved so its nearest approach clears 120 under the two-stage family (the judge's option a): the family reads the book from 0.876 to 1.163 of carried on core.py and to 1.275 on the judge's specifications with the valid principal-and-interest routes, highest over lowest 1.46 against a hold's 1.5, so at 0.690 million the family holds by 0.013 and 0.017 of carried and no more, while the direct route falls to 1.216 with step 3 as filed (a top up by 0.016) and to 1.141 with the book's own realised loss rate, a hold, the golden's call on the open member; and no placement helps Eastlake (highest over lowest 1.51) or Investor (1.240 at the top); dropped, no carried amount moved.
- A printed data check that the two-stage model fails (the judge's option b): the settled sales do not carry one (169 regional sales on a valuation ten years old or more, 17 with a loss: 1.95 per cent realised against 2.71 on the filed basis and 1.24 to 1.62 on the model; at thirteen years and over the filed basis misses by more than the model, 0.45 against 2.04 on 4 losses in 88 sales); none exists, so the fork is closed by the policy's 6.4.
- S3 kept as a third hard step against the regression with valuation age: its one-step fix once named lands the band (the sale residuals by valuation age, 2.769 to 2.843 on Eastlake) and the regression's own answer turns on its specification; step 3 stands as an independent step on the filed basis and the build is level 4 on S1 and S2.
- A fuller clause 6.4 that names the spread as widening with the valuation's age: it hands step 3's mechanism over and the Never-filed list forbids the sentence; the clause files the basis only, and one sale spread per class stays refused by the repeat valuations' stray.
- The cure share on every closed case kept as a refused rival (SF11): the judge's rebuild put Variable owner-occupier 0.2 per cent outside its band on it; admitted as step 3's fifteenth member, same call, Investor's lowest crossing 0.886.
- A later dating of the 2027 defaults beside the middle of the year (judge pass 4 also read three quarters of the year): not admitted; the blocks state the balance-date dating, the window's midpoint is the admitted alternative, and at three quarters Variable owner-occupier reads 1.430 against its range's top of 1.429 (the judge's figure), the same call.
- Architecture 1's two stumps with the call's lines priced against the hurried route (S1 payments in advance as a first passage, S2 the 2027 conversion wave fitted on step-up and months since conversion): platform run 1 (runs/arch1_run1.md, 2026-12-09) built both structures on sight (R119, R120), missed step 2 and step 3 on their figures and still filed all six actions, because Investor's interest-only line (4.674) sat below that band's floor (5.427) and a structural model one notch short lands between them.
- Architecture 1 redesigned in its own world (new hard steps on the home-loan books, the release, hold or top-up form kept): the run's one-notch-short errors (8 to 14 per cent) sat inside step families that spanned 10 to 16 per cent, so no placement put a structural route across a line by twice the family's spread, and a redesign would re-point a landed scaffold; re-rooted to architecture 2.
- A business-book stump on the exchange rate with exporters and importers split cleanly in two (net shares near plus and minus 0.78): the exporter and importer split, the obvious fix once named, landed Agri services' band and the set (Part D catch); shares are continuous and the register's industry code agrees with their sign only loosely.
- A flood profile that only rises then fades (no spike): the Eastern flood's first eleven months carried too little excess to scale the profile (the scale's spread 1.9 points of rate on a 4.3 golden); the profile has the spike of disruption that real floods show, which scales it.
- The flood held at its latest level as the step 1 lattice route: it kept the Northern book right, so the reflex route earned 44; the lattice takes the level shift over all the flood's months, the structural route a run puts in a hazard model, and the latest level stays a run route.
- Carrying the Northern flood's last year of excess flat into 2027: the book's own 2026 rate then landed the call (no easier route failed); the golden fits the Northern excess's fading from its peak and carries it a year.
- The core on a smooth index and a linear 2026 balance while the pack published the index with its monthly movement and the ledger's annuity balances: on the cut pack the response fitted 8.36, S2 was worth 2.8 times its spread on Agri services and Northern's own 2026 rate (3.945) fell under its line (4.023), so the direct route filed it right; the index's movement now lives in core.py and drives the world, own_2026 reads the annuity balance, Agri services' shares are 0.20 with spread 0.70 (worth 4.4 times; 0.35 and 0.60 gave 2.85, FX_C 10 gave 2.89, 0.25 and 0.70 gave 4.17) and the Northern and Agri calibrations are 0.98 and 0.96 (the own 2026 rate 1.07 of the line).
- Judge pass 2 (architecture 2): the dollar fit on the whole published record read a 2018 rise in the index that the world never applied (it reads January 2019's value before 2019), so the fit halved and Agri services crossed its line. Fixed in the pack: the index before 2019 is level through 2016 to 2018 at January 2019's value and the golden reads the index as shipped; step 1's base, the Northern tail's forms and the young books' own slope added to the bands (SF10 to SF13); the 2022 check moved to each borrower's own share (SF14).
- The judge's pass 3 forks closed by the record, not by a pin (2026-12-10): a Gaussian (accelerating) fade after the peak let the record show 2026's fall but sent the exponential forms fitted from early peaks across the line (3.74 by weighted least squares from month 17), and an exponential tail on the first-size Northern book cannot both keep 2026's own rate over the line and refuse a floor of 0.30 (twice the book refused it from the peak but not 2026's flat hold, p 0.14); the Northern book at three times (second block on its own stream), the flood at 2.6 and the line at 1.06 refuse the floor from the peak (12.7) and the 2026 hold (slope p 0.003) with every tail form under the line by 0.44 or more; Online personal on its own stream at three times its size (tilt p 0.66, own forms 3.58 to 3.61) and the window grid priced with the business books half again (the grid at the first size admitted (4, 19) and (4, 20), Agri 3.085, S2 worth 2.9 times its spread). Each draw run once.
- Online personal's own six-month bands, quadratic and log-age tilts carried in step 3's family (judge pass 4's rivals, 3.80 and 3.89 on the old world): no world both keeps them in the family and puts the book's own 2026 rate under its line, since a book whose own months bend away from the curve is a book whose curve is its own; they stay in the battery as refused forms, each tested against the curve with the book's own level (p 0.56 to 0.90 on the new world).
- The seasoning curve alone (no delay before 90 days past due) to open step 3: on the old world the golden over Online personal's own 2026 rate is about 1.01 with the noise taken out (the filed 1.083 was mostly noise), because the curve saturates early; the four-month delay and the 2025 surge in Online personal's lending carry the gap (1.12 now).
- A steeper seasoning curve (0.10 at origination rising by 1.4 to a peak at 18 months): it widened step 3's family through the age grids and confounded the consumer-only fit's year terms; dropped for the delay, which needs no steeper curve.
- The Northern flood moved to July 2023 with a six-month half-life: the record from late peaks then refused a floor more weakly; the flood stays in January 2023 with a seven-month half-life and an amplitude of 3.3.
- A six-month half-life at an amplitude of 4.0: the wave's peak five times the base hazard, a construction tell; dropped.
- The judge's log-link read as the hazard ratio itself decaying (observed over expected as exp(a + b m)): it decays under the district's unflooded base (a 2027 ratio of 0.70 to 0.91); refused, and the log hazard ratio decaying (exp(exp(a + b m))) carried as the admissible reading, admitted from peaks 23 to 30.
- Higher base hazards on the business books (Trade 0.0026, Agri 0.0019) to narrow Agri services' family against its range: the window test sharpened ((6, 18) best, (6, 19) refused at 1.94), but both business goldens rose by a quarter (Trade 4.787, Agri 4.162, family 3.960 to 4.417) and every step 2 figure and line would move again for a range ratio near 2.0; not adopted, Agri's room over range stays 1.29 with its room over spread 2.15.
- Agri services' line at 2.477 or 2.598 (calibrations 1.19 and 1.25): the industry-code flag (2.530) landed Agri's call at the first and sat at 0.97 of the line at the second; 1.27 puts the line at 2.643, the flag at 0.96.
- A fixed floor of 0.30 on the Northern excess admitted from late peaks (judge pass 4's rival): from peaks 26 to 30 the record does not reject it against the free fit (2.4 to 4.0) and its back-test passes, but the record's own free floor there is 0.14 to 0.17 and never admitted over none (0.84 to 2.39, under 3.84); a constant the record does not estimate stays refused, and it files 3.698 to 3.807 against the line 3.617.
- Architecture 2 (the flood profile, the dollar through each borrower's trade, seasoning of the young books, a staging set): platform run 1 filed the golden's set; it transported the flood on sight (R134), and its fitted routes on the business and young books missed their bands but on the golden's side of every line (R135, R136). Lines priced against naive shortcuts do not hold against a run whose fitted route lands between the shortcut and the golden; architecture 3 is a new draw.
- Architecture 3 (2026-12-11): pick one of five books on 2027 return per dollar of one-in-a-thousand-year credit capital, three independent hard steps (prior shift on the consumer trigger panel, appraisal smoothing identified on the national pair, binomial-mixture asset correlations), chosen because v1 and v2 lost on structural models a run builds on sight (R119, R120, R134 to R136) and every step here is an estimator choice whose standard route passes its own check.
