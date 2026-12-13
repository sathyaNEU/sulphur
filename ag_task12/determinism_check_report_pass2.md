# ag_task12 determinism check, pass 2 (Holistic Audit v6, determinism mode)

In-house replay, 2026-12-13, by the determinism-judge. Workspace `/tmp/holistic-ag_task12-determinism-9qaegv9p`
(manifest md5: prompt.txt `3645606fb99d88aa36f1b4ce7ec1af34`, target.zip `14f7219e9e59ba3e6283ce3680522b66`,
submission.md `c0c539e953db4cba85fa4972010d207d`). All scripts are in that workspace's `work/` and were run as `python3 -I`.

**Snapshot drift:** target.zip and submission.md changed while this pass was running. I took a second snapshot
(`/tmp/holistic-ag_task12-determinism-2xy8ue8u`: target.zip `3b1081813772753b3ec228bbc57b361e`, submission.md
`7a42fe4c19c085a2ce9fb3ab7dfb994c`) and diffed the two:
- all 15 CSVs and the docx are byte-identical; the complaints register was renamed only (same md5);
- the term sheet changed only in its title, reference and closing line (it is now Coralhaven's internal bid term sheet).
  Clauses 1 to 4 and Schedules A and B have the same text;
- one closing sentence of the Q&A thread changed;
- the answer blocks changed only in wording ("It is ruled out by the held-out checks").

None of these changes touches a definition, a figure or a record, so every finding below holds for both snapshots.

## Verdict: DETERMINISTIC
## Disposition: FIX_NOW (edits to the answer blocks only)

The call (bid Lot 2, Lot 4, Lot 5 and Lot 6; decline Lot 1 and Lot 3) reproduces from the shipped files. I ran a grid of
360 combinations of the valid PD, LGD and EAD routes and the call did not change in any of them. Each rival that moves
the call is ruled out by a quoted clause or by a data check that only the golden reading passes. Two of those pins exist
only in the data and are missing from the blocks. One Step-by-Step sentence misstates the method: read literally, it
gives a different PD and a different call. Several bands and hurried-route figures also need correcting.

---

## Step 0
- **Answer present:** yes. Every asked figure has a value (6 lots × PD, LGD and EAD, plus the call).
- **Inputs belong to this task:** yes. The six lot names, Schedule A, Schedule B, LedgerLink, Tallyo and the 31 March 2027
  cut-off all appear in the term sheet, docx, Q&A thread and CSVs.

## Part A: correctness

Record rules (clause 4.1) applied: drop repeated ids, then drop VOID_* and CANCELLED rows. My counts match the blocks
exactly for all eight files (panel 239,280 / 2,835 / 2,344 / 234,101; settlements 457,609 / 5,372 / 4,409 / 447,828; and
so on). Duplicate ids are identical copies (0 columns differ), so keeping the first or the last copy is not a fork.

| Figure | Judge | Author | Agree? | My method |
|---|---|---|---|---|
| FY2026 cover → FY2028 cover (limit-weighted) | 35/36/8/32/30/32 → 15/7/2/18/11/5 % | same | yes, exactly | Each quarterly forward ≈ 0.25 × cover × FY2026 net exposure \|R−P\| (median 0.250, IQR 0.238 to 0.263). FY2028 cover = notional maturing 1 Jul 2027 to 30 Jun 2028 ÷ (FY2027 \|R−P\| × 12/9). |
| PD, no FX term | 2.08/2.27/1.65/2.21/2.22/2.39 | same | yes | logit on lot, division, log revenue, GDP, cash rate change, Δln TWI |
| PD interaction coefficient | 31.389 | 31.389 | yes, exactly, **but only with net FX share = (R−P) ÷ annual revenue** | see the first row of the alternatives table |
| PD FY2028 L1 to L6 (%) | 3.72 / 1.588 / 1.72 / 3.409 / 2.72 / 1.737 | 3.70 / 1.58 / 1.73 / 3.39 / 2.72 / 1.74 | yes, within 0.02 pp | revenue-scaled share; FY2027 flows × 12/9 over the tape revenue; cover as above; limit-weighted |
| LGD (two-valuation unwind) k / w / ageing | 0.8449 / 0.4037 (se 0.0049) / 0.0265 | 0.8451 / 0.407 / 0.0240 | yes (ageing differs slightly) | log sale = ln k + ln(fresh × I_sale/I_val) − a × years from last valuation to sale; fresh = (L − (1−w) × Prev) / w |
| LGD FY2028 L1 to L6 (%) | 11.17 / 9.83 / 33.92 / 10.62 / 14.02 / 19.77 | 10.8 / 9.5 / 33.4 / 10.2 / 13.6 / 19.2 | inside band (3 to 4% above the author, near the top of each band) | sale months Jul 2028 to Jun 2029, quarter index, costs 3.5% + 15,000, limit-weighted |
| LGD haircut route | 6.5 / 5.77 / 23.25 / 6.18 / 8.59 / 12.45 | 6.5 / 5.7 / 23.2 / 6.2 / 8.6 / 12.4 | yes | |
| Realised LGD by property type | 3.5 / 3.5 / 10.0 / 3.8 / 4.7 / 8.0 | same | yes, exactly | |
| EAD coefficients (connected / feed / alert) | 0.1442 / −0.4954 / 0.0381 | same | yes, exactly | connected = consent granted before default; feed = share of the 6 months with consent in force and delivered to all three systems |
| EAD FY2028 L1 to L6 (AUD M) | 656.5 / 681.2 / 675.1 / 633.1 / 642.5 / 693.5 | same | yes, exactly | feed = alert = 0, connection = ACTIVE consent at cut-off, cap at limit |
| Outage defaults | n 31; held-out miss 0.0246 | 31; 0.0246 | yes | |
| ECL (AUD M) | 2.728 / 1.063 / 3.939 / 2.292 / 2.450 / 2.382 | 2.625 / 1.020 / 3.897 / 2.201 / 2.384 / 2.318 | same side of the line for all six lots | PD × LGD × EAD at full precision (clause 2.2) |
| Call | bid 2, 4, 5, 6 | bid 2, 4, 5, 6 | **yes** | |

Internal consistency: the call follows from the figures, and the figures are the same in all three blocks. The "dropping
one step" lines (bid 1,4,5 / bid all six / bid 2–6) reproduce. Wrong approaches 1 and 2 both bid all six lots, as the
blocks say. The claims that do not reproduce are listed under Fix.

## Part B: determinism

**Committed answer:** bid Lot 2, Lot 4, Lot 5 and Lot 6. The deciding figures are the three per-lot estimates. Lots 2 and
6 have the thinnest margins.

### Fork list (every row run in code; ECL recombined with the judge's main figures for the other two steps)

| # | Step | Fork | Figure it gives (L1 to L6) | Leaves the band? | Call | Pin / class |
|---|---|---|---|---|---|---|
| 1 | PD | **Net FX share over settled FX turnover (R+P)**, the blocks' own words | PD 2.40 / 1.99 / 1.66 / 2.45 / 2.28 / 2.12 | yes | **flips L1, L2, L6 (bid 1,4,5)** | Data check: with both forms in one logit, revenue-scaled z = 10.4 and turnover-scaled z = 0.1; ΔLL = 53.5 at equal parameters; held-out FX-gap miss 0.87 vs 0.45. A share of FX turnover also drops the scale of exposure. **Pinned by data, but the Step-by-Step states the wrong definition (FIX_NOW 1)** |
| 2 | PD | probit / cloglog link | 3.535 / 1.546 / 1.706 / 3.267 / 2.61 / 1.699; cloglog 3.748 … | probit: L1, L4, L5 below band | holds | valid route → widen the bands |
| 3 | PD | panel window from FY2017 / FY2019 | FY2019: 4.084 / 1.526 / 1.656 / 3.804 / 2.923 / 1.655 | L1, L2, L4, L5, L6 | holds | valid route (listed by the author) → widen the bands |
| 4 | PD | FY2026 shares instead of FY2027 | 3.545 / 1.628 / 1.722 / 3.258 / 2.665 / 1.806 | L1, L4, L6 | holds | valid route → widen the bands |
| 5 | PD | lagged FX share in training; no cash rate; no lot effects; lower-order FX terms added | L1 3.58 to 3.89; L6 1.667 to 1.754 | no-lot L6 1.667 (edge) | holds | valid |
| 6 | PD | FY2028 cover over FY2026 net exposure | 3.777 / … / 3.501 / 2.753 / 1.733 | no | holds | valid |
| 7 | PD | FY2027 flows / cover base not annualised (9 months) | share: 3.162 / 1.651 / 1.681 / 3.005 / 2.482 / 1.799 | yes | holds | Stated: clause 4.2 "FY2027 run from 1 July 2026 to the cut-off"; macro series basis ACTUAL_9M_ANNUALISED |
| 8 | PD | June-2027 maturities counted as FY2028 cover | 3.405 / … / 3.13 | yes | holds | Stated: clause 1.3 (FY2028 = 1 Jul 2027 to 30 Jun 2028) and 3.2 (contracts run to maturity) |
| 9 | PD | no FX term / division TWI / unsigned FX / cover ignored | L1 2.02 to 2.75; L2 1.80 to 2.27 | yes | flips L1, L2, L6 | wrong approaches. Held-out FX gap misses 1.24 / 1.08 / 1.24 pp vs 0.45; unsigned ΔLL −71; clause 3.2 makes cover matter |
| 10 | LGD | **one haircut on the indexed latest valuation** (all sales, or recent by property type from Jul 2023 / Jul 2025, or with ageing) | L1 6.5 to 8.0; L3 23.3 to 30.5 | yes | **flips L1 (and L3 except the Jul-2025 property-type variant)** | Data check: the single-haircut restriction w = 1 is rejected (w 0.404, se 0.005, F = 2,566). The strongest rival (property-type haircut fit Jul 2023 to Jun 2025) is biased out of sample on sales from Jul 2025, +0.0425 (se 0.0043; Office +0.106), against −0.0039 (se 0.0037) for the unwind. **Pinned by data** |
| 11 | LGD | fit on sales before Jul 2022; sale at the window's middle month; post-2014 sales | L6 19.79 to 20.15; L3 33.95 to 34.37 | L6 (19.94, 20.15), L1/L2/L4/L5 on the pre-2022 fit | holds | valid → widen the bands |
| 12 | LGD | realised LGD by property type | 3.5 / 3.5 / 10.0 / 3.8 / 4.7 / 8.0 | yes | flips L1, L3 | wrong (an average of past outcomes, not FY2028) |
| 13 | EAD | **connection term set to nil, because consents lapse at completion (clause 3.5)** | 634.9 / 618.3 / 592.1 / 620.6 / 612.6 / 628.2 | yes (L2, L3, L5, L6) | **Lot 3 ECL 3.421 on the author's PD/LGD (flips to bid); 3.454 on mine; below 3.45 in 35% of valid PD×LGD pairs** | Data check: the premium belongs to the borrower, not to a consent in force. The 370 connected defaulters whose consent had ended before the default date keep it in full ("no consent in force" coefficient +0.006, se 0.007, where the rival needs −0.144). Window months before the consent began carry +0.132 (se 0.012), close to outage months (+0.162). The 8 borrowers who connected only after default draw 0.676 vs 0.533 for never-connected. **Pinned by data, but the blocks give no reason (FIX_NOW 3)** |
| 14 | EAD | 2024 pilot read as the feed's effect (history + pilot) | 598.8 / 525.7 / 488.4 / 602.4 / 574.1 / 526.4 | yes | flips L3 | Quoted: memo "The Limit Review Engine and Covenant Watch kept receiving LedgerLink data for both arms throughout", against clause 3.5 "no LedgerLink data will reach any Coralhaven system" |
| 15 | EAD | lot effects; no division; Huber; defaults from 2017 / 2019 | L3 674.1 to 691.6 | no | holds | valid |
| 16 | EAD | lot history (last five years) | 610.7 / 547.2 / 491.0 / 607.2 / 581.7 / 548.8 | yes | flips L3 | wrong (outage held-out miss 0.259 vs 0.025) |
| 17 | all | population / records: dedup first vs last; tape status | identical | no | holds | duplicates are byte-identical; every tape row is PERFORMING; clause 1.1 names the population |
| 18 | all | margin over every valid combination | ECL ranges: L1 2.357 to 3.073 (2.17), L2 0.925 to 1.120 (1.15), L3 3.648 to 4.336 (3.45), L4 2.000 to 2.623 (2.75), L5 2.197 to 2.717 (2.85), L6 2.107 to 2.530 (2.55) | – | 0 of 360 flip | **Thin** for L6 (worst case 0.02 below the line) and L2 (0.03): a note only |

**Strongest rival:** a single indexed haircut by property type, calibrated on recent sales (row 10). It is the most
rigorous standard LGD design the pack allows that is not the blocks' method. It flips Lot 1. It is refuted by figures from
`collateral_valuation_history.csv` × `workout_realisations.csv`: the w = 1 restriction gives F = 2,566, and the
out-of-sample bias is +0.0425 vs −0.0039.

**Population as named:** clause 1.1, "every facility on the cut-off loan tape carrying that lot's code": 16,523
facilities, all PERFORMING. The blocks' own steps on that population give the golden call.

**Seeds:** nothing in the method is random (GLM, OLS and deterministic NLS), so no seed is needed.

**Prompt-instruction replay:** "using the data room as at the 31 March 2027 cut-off": no record is dated after
2027-03-31, so this holds. "worth bidding … only when its FY2028 expected credit loss stays below its Schedule A
contribution" matches clause 2.1, and ECL = PD × LGD × EAD at full precision matches clause 2.2. No departure.

**Data anomalies:** repeated ids, VOID/CANCELLED rows, dd/mm dates and AUD-prefixed amounts are all covered by clause 4.1.
FY2027 is nine months (clause 4.2). Onboarding revenue for 1,691 facilities is covered by clause 4.2. The 402
PENDING_SALE workouts have no price, so they cannot enter a sale regression. No drawdown shares are negative. Each anomaly
has a policy.

**Giveaways:** none. No input states a PD, LGD, EAD, ECL or the call.

### Audit lines
- correctness: **pass**. The call reproduces. PD and EAD figures reproduce exactly or within 0.02 pp. My LGD sits 3 to 4%
  above the author's, inside every band.
- figures_checked: 18 PD, 18 LGD, 18 EAD and 6 ECL figures, plus the cover, coefficient, record-count and shortcut figures.
- mismatches: the Step-by-Step's FX-share definition ("over settled turnover") reproduces neither the 31.389 coefficient
  nor any PD. Hurried-route figures that do not reproduce are listed under Fix.
- decision_reproduces: **yes**.
- determinism: **pinned**. Every rival that moves the call (rows 1, 9, 10, 12, 13, 14, 16) has a quoted clause or a data
  check, and no valid combination crosses a line.
- unpinned_forks: **none**. Rows 1, 10 and 13 move the call (rows 1 and 13 are pinned only by data that the blocks do not
  cite):
  - row 1: PD L1 2.40, call bid 1,4,5;
  - row 10: LGD L1 7.98 to 6.5, call bid 1,2,4,5,6 or all six;
  - row 13: EAD L3 592.1, Lot 3 ECL 3.421 (bid).
- giveaways: none.

## Fix (where: solution; answer blocks only)

1. **Step-by-Step, Independent step 1, sub-step 2:** the current text is "signed net FX share (export receipts less import
   payments over settled turnover, from the settlement statistics)". Replace it with "signed net FX share (export receipts
   less import payments over the borrower's annual revenue in that year's review; FY2027 nine-month flows annualised by
   12/9 over the tape revenue)". Taken literally, the current words mean (R−P)/(R+P). That reading gives a coefficient of
   4.58, PD L1 2.40 and L2 1.99, and the call bid 1,4,5. The revenue reading gives exactly 31.389.
2. **Alternatives box, valid route 1:** add "net FX share scaled by FX turnover rather than revenue" as a tempting wrong
   approach with its figure (PD L1 2.40, L2 1.99, L6 2.12; bids Lot 1, Lot 4 and Lot 5). State what rules it out: with
   both scalings in one logit, the turnover term carries z = 0.1 and the revenue term z = 10.4.
3. **Alternatives box:** add "connection term set to nil because consents lapse at completion" as a tempting wrong approach
   with its figure (EAD L3 592.1, Lot 3 ECL about 3.42, bids Lot 3). State what rules it out: the 370 connected defaulters
   whose consent ended before the default date keep the full connection premium (coefficient on "no consent in force"
   +0.006, se 0.007), and window months before a consent began carry +0.132. The premium belongs to the borrower, so it
   survives the lapse. Also add one clause to Step 3 sub-step 4: "keeping the connection term, since the premium persists
   once a consent has ended".
4. **Bands** (every valid route I ran, with the wrong approaches still outside):
   - PD: L1 3.50–4.10; L2 1.50–1.64; L3 1.65–1.83; L4 3.24–3.82; L5 2.60–2.95; L6 1.65–1.81.
     - Note that Lot 3's no-FX PD, 1.652, sits on the edge. Lot 3 carries 2% cover and a small net share, so its PD does not
       separate the FX step; leave that separation to the other lots.
   - LGD: L1 10.5–11.5; L2 9.2–10.1; L3 32.4–34.9; L4 9.9–10.9; L5 13.2–14.4; L6 18.7–20.4.
   - EAD: the bands hold.
   - Update the matching ranges in the box's valid routes 1 and 2. The probit route gives PD L1 3.535, L4 3.267 and L5
     2.61, not "3.57 to 3.98".
5. **Step 1 sub-step 3:** remove "(the largest TWI moves of each sign)". The macro series gives Δln TWI of −0.0811 for
   FY2014 and −0.0730 for FY2015, both larger than FY2016's −0.0706. Either hold out FY2014 and FY2021, or describe FY2016
   simply as a large negative move. With FY2014 and FY2021 held out, the golden misses by 0.54 pp and no-FX by 1.21 pp, so
   the ordering holds.
6. **Hurried figures that do not reproduce.** State the definition behind each, or replace it with the reproduced value:
   - FX-gap misses: golden 0.39 / no-FX 1.41 / division 1.22 / unsigned 1.41 pp. I get 0.45 / 1.24 / 1.08 / 1.24 with
     exporter = net > 0 and importer = net < 0. Name the exporter/importer split.
   - LGD held-out bias: 0.0013 / 0.0258 / 0.0430 (indexed origination). I get 0.0036 / 0.0238 / 0.0186.
   - Pilot effect 0.0421: I get 0.0476 for defaults during the pilot and 0.027 to 0.028 over longer windows. Name the window.
   - History + pilot EAD 588.3 / 482.8 / 416.3 / 595.1 / 549.4 / 487.1. I get 598.8 / 525.7 / 488.4 / 602.4 / 574.1 / 526.4.
     The call claim still holds (bid all six with the haircut LGD).
   - Its outage miss 0.468: I get 0.391.
   - Lot-history outage miss 0.251: I get 0.259.
   - Outage less feed-on gap 0.5167: I get 0.5130.
7. **Step 2 sub-step 3:** name the ageing clock (I get a = 0.0265 a year measured from the last valuation to the sale date,
   against 0.0240 stated) so the LGD rebuilds to the stated figure rather than 3 to 4% above it.

No prompt or pack change is needed: every pin is already in the shipped files.

## Author's fix pass (2026-12-12, answer blocks only; prompt and pack unchanged)

1. Step 1 sub-step 2 now names the revenue denominator: "export receipts less import payments over the borrower's annual revenue in that year's review; FY2027 nine-month flows are annualised by 12/9 over the tape revenue". Coefficient 31.389 unchanged.
2. and 3. Folded into the box's wrong approach 2 as "two near readings": FX turnover scaling (coefficient 4.58; PD L1 2.40, L2 1.99, L6 2.12; bids Lot 1, Lot 4 and Lot 5; joint logit z 0.1 against 10.4) and the connection term at nil (EAD L3 592.1, Lot 3 ECL 3.418 against 3.45, bids L2 to L6). Both reproduced by the author on the shipped pack (generator/figures.py review_routes) and asserted in checks.py. The lapsed-consent pin did not reproduce on a month grid, because every defaulter's consent end falls in its default month. The pin used instead is the Tallyo outage hold-out: 31 connected defaults with no feed to any system drew 0.696, missed by 0.163 by the never-connected level against 0.025 by the golden. Step 3 sub-step 4 states why the connection term stays.
3. Bands widened to the review's envelope (PD L1 3.50 to 4.10, L2 1.50 to 1.64, L3 1.65 to 1.83, L4 3.24 to 3.82, L5 2.60 to 2.95, L6 1.65 to 1.81; LGD L1 10.5 to 11.5, L2 9.2 to 10.1, L3 32.4 to 34.9, L4 9.9 to 10.9, L5 13.2 to 14.4, L6 18.7 to 20.4). The valid routes quote the bands, probit included. checks.py still finds the hurried, rigorous and one-fact routes outside on four or more lots.
4. "(the largest TWI moves of each sign)" is removed; FY2016 and FY2021 are described as "a large fall and a large rise in the TWI".
5. Hurried figures now name their definitions, which reproduce the stated values:
   - exporter/importer split at plus and minus 8% of revenue, with the mean absolute miss over the two years;
   - haircut = median sale over indexed latest valuation of the fitting sales, error = absolute value of the mean log of actual over predicted;
   - pilot effect = connected pilot-arm defaults whose six-month window touched March 2024 to January 2025;
   - history route = division mean of feed-on connected defaults (never-connected division mean otherwise);
   - lot history = defaults from July 2021;
   - outage contrast = Tallyo-connected defaults with all six window months in the outage against feed-on connected defaults (every window month delivered, no alert withheld), refit without them for the hold-out.
6. Step 2 sub-step 3 now names the ageing clock (years from the latest valuation before default to the sale month), the fitting scale (both sides multiplied by latest over origination valuation) and the 0.0005 grid.
