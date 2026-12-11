# task33 determinism check, pass 2 (re-judge after /fix-determinism)

In-house replay of the platform's Holistic Audit v6 in determinism mode (Step 0, Part A, Part B), 2026-12-11.
prompt.txt 4c642f0dd68cf3ed742b298d0aaf73bf, target.zip e94ab84c4095a5d7abfe64f0002f6747, submission.md
c53ef1debc2f88c9ce672a5b5b042382 (from the workspace `manifest.json`). Workspace from `holistic.py task33 --mode
determinism` (15 input files, the four answer fields). Every figure below was computed in code from `inputs/` (Python,
`-I`); nothing outside the workspace was read.

**Verdict: DETERMINISTIC.** **Disposition: FIX_NOW** (answer-block edits only, listed under Fix). No re-judge needed:
the fix moves no graded figure, the prompt or the pack.

## Earlier findings: closed or open

| Earlier finding | Status | Evidence |
|---|---|---|
| 1. 2021 to 2026 flat rate per transit unpinned (alert trend, recent-window rate) | CLOSED | `patrol_policy_2027.docx` 3.5: "its genuine discharges per ship transit over the whole 2021 to 2026 record, taken as one rate for the six years, times the ship transits expected in that sector in that year". The golden's Combine is that sentence read literally; the two readings inside it (year-by-year discharges summed over all transits; mean of six annual rates) file the same tiers (Glasson Outer 88.7 and 89.2). |
| Residual-life battery and F1/F2 bands | CLOSED | 18 laws (lognormal, Weibull, log-logistic, gamma, two-exponential mixture, generalised gamma x 48/36/24 h) all file the golden tiers; 12-hour share 0.219 to 0.279 inside 0.203 to 0.295; Glasson Outer share reported 0.185 to 0.219 inside 0.178 to 0.227; Glasson Outer 83.6 (log-logistic, 48 h) to 98.9 (mixture, 24 h). |
| Falsification method stated | CLOSED | Observed 9.80 h over 80 alerts reproduces; chance-vessel gap 6.09 h reproduces; prediction 9.93 (lognormal, my grid) against 9.95 stated, hurried lifetime 14.97 exact. |
| Flight route and per-sector naming rate in the box | CLOSED, but see new finding | Route 5: Avon Lane 0.363, Brannock Deep 0.843, Glasson Outer 0.878, same tiers, 199 of 313 flights outside 08:00 to 16:00: all reproduce. Per-sector rate: Fenwick Shoal 1.255 (1 named of 5), chi-square 8.76 on 6 df, p 0.187: reproduce. |
| Route 6 refitted | Not identifiable | The box now lists five valid routes; all five reproduce (below). |
| SF16 to SF18 asserted in checks.py | Not verified | `checks.py` is outside the workspace (isolation rule). |
| New fork opened by the repair | OPEN (FIX_NOW) | Clause 3.6 selects the tightest estimate; the tightest estimate of the genuine share is a joint fit of matching runs and verification flights, which puts Brannock Deep at 0.677 to 0.680, outside its band 0.619 to 0.658. Call unchanged. |

## Step 0

Answer present (call, figures, Step-by-Step with values). Inputs belong to the task: seven sectors, AOIs 0417 to 0423,
the July 2025 scheme, every named file present.

## Part A: the deciding figures, derived then compared

| Figure | Mine | Golden | Agree |
|---|---|---|---|
| Lognormal residual-life fit | (1.574, 1.215), LL -1271.1; Weibull -1271.5; Erlang-2 -1315.9 | same | yes |
| Share of counted slicks visible after 12 h | 0.251 | 0.251 | yes |
| Share reported, all sectors | 0.266 / 0.210 / 0.253 / 0.237 / 0.208 / 0.220 / 0.205 | same | yes |
| Naming rate of genuine slicks a | 0.5662 (MLE 0.5648) | 0.566 | yes |
| Genuine share, all sectors | 0.429 / 0.638 / 0.434 / 0.584 / 0.890 / 0.374 / 0.580 | same | yes |
| Transits 2027 | 28,931 / 6,941 / 14,191 / 18,030 / 10,789 / 4,172 / 7,950 | same | yes |
| Expected genuine discharges 2027 | 97.9 / 98.1 / 61.9 / 186.1 / 405.3 / 26.4 / 89.0 | 97.9 / 98.0 / 61.9 / 186.1 / 405.1 / 26.4 / 88.9 | yes (grid rounding) |
| Tiers | weekly / weekly / radar / daily / daily / radar / weekly | same | yes |

Shortcuts and wrong approaches, recomputed: hurried lifetime (2.097, 1.496), 0.433, Glasson Outer 0.322, call Avon
radar, Brannock radar, Dunmore weekly, Glasson radar (66.3 / 62.8 / 122.7 / 56.9); "named or oil" 0.391 / 0.417, 0.389
unnamed among confirmed, call Brannock radar 64.0, Dunmore weekly 138.3, Glasson radar 62.1; both together as stated;
2021 to 2026 average transits 17,061 / 12,593, Dunmore weekly 130.0. Every Step-by-Step sub-step figure (994 finds,
2,594 checks, 39 re-processed rows, 0.364 / 0.394 / 0.160 / 0.052, 131 and 80, 6 filled rows) reproduces. Valid routes:
route 1 as above; route 2 (six splits of the shifts) Avon 0.422 to 0.436, Brannock 0.634 to 0.643, same tiers; route 3
dummies 14,190 / 18,043, scheme-level variant 14,176 / 18,029 (box says 18,020; inside the band, no action); route 4
growth 1.028 / 1.021, 14,251 / 17,949; route 5 as above. Internally consistent across the fields.

## Part B: determinism

Committed answer: daily Dunmore Lane and Ellery Bank; weekly Avon Lane, Brannock Deep, Glasson Outer; radar only
Carrick Inshore and Fenwick Shoal. Deciding steps: the residual life (step 1), the genuine share (step 2), the 2027
transits (step 3); the thinnest margin is Glasson Outer over 75.

### Fork list (run in code)

| # | Fork | Figure and call | Leaves a band? | Flips? | Pin |
|---|---|---|---|---|---|
| 1 | Lifetime law, 6 families | Glasson 83.6 to 98.9 | no | no | same call |
| 2 | Tracking window 48/36/24 h | inside row 1 | no | no | same call |
| 3 | Re-sightings read as lifetimes | 0.433; four sectors move | yes | yes | length-biased sampling (field practice); patrol log has no discharge time; falsification 14.97 vs 9.80 |
| 4 | Residual survivor G(12) reported as "after 12 hours" | 0.41 | yes | n/a | same error class as 3; "how long slicks last" |
| 5 | No 1 h floor (S(12) unconditional; share of all discharges times S(1)) | 0.227; Glasson 0.187; tiers same | no | no | prompt floor; inside bands anyway |
| 6 | Births even in time, not by transits | Glasson 88.9 | no | no | same call |
| 7 | Chance share from halves/near/far shifts | Brannock 0.634 to 0.643 | no | no | same call |
| 8 | a by MLE instead of moments | 0.5648; 0.430 / 0.640 | no | no | same call |
| 9 | Per-sector naming rate | Avon 0.557, Fenwick 1.255 (capped: 70.6, radar) , Dunmore 154.5 | Avon yes | no | 3.6 (per-sector rate far noisier) plus a share above 1; chi-square 8.76, p 0.19 |
| 10 | **Joint likelihood, matching runs plus verification flights (strongest rival)** | Avon 0.427 to 0.429, **Brannock 0.677 to 0.680**, night sighting rate fitted 0.905; tiers same (Glasson 99.3, Carrick 57.1, Dunmore 200.9) | **Brannock yes** | no | **NO PIN FOUND**: 3.6 favours it (bootstrap SE, seeds 1/2/3: Avon 0.054/0.056/0.057 vs golden 0.069/0.072/0.066; Brannock 0.079/0.077/0.068 vs 0.084/0.088/0.081) |
| 11 | Route 5, flights alone, decay-corrected | Avon 0.363, Brannock 0.843; same tiers | yes | no | 3.6: SE Brannock 0.177 vs 0.084, Glasson 0.166 vs 0.085, Avon 0.076 vs 0.069 |
| 12 | Raw verification share | Avon 0.241, Avon radar (54.8) | yes | yes | ignores slicks gone in the 1.50 to 4.99 h before the flight (manual C4.1 "some hours after the scene"); field practice |
| 13 | Named or oil as proof | 0.391 / 0.417; flips | yes | yes | shifted-date runs name 0.160 of Avon's alerts; 0.39 of confirmed unnamed |
| 14 | Re-processed duplicates kept | Glasson 92.1, tiers same | n/a | no | handbook 3.2 "a repeated id is the same feature" |
| 15 | Transit model (harmonics 1 or 2, dummies, no smear, scheme-level, last 12 grown) | Carrick 14,176 to 14,251, Dunmore 17,949 to 18,043 | no | no | same call |
| 16 | No scheme step | Carrick 14,800 | yes | no | Notice to Mariners 14/2025 1.1 |
| 17 | 2021 to 2026 average transits | Dunmore 130.0 weekly; Carrick 74.4 | yes | yes | Notice 14/2025 moved the northbound traffic |
| 18 | Rate basis inside 3.5 (yearly sums, mean of annual rates) | Glasson 88.7, 89.2 | n/a | no | 3.5 |
| 19 | Trend or recent window on the rate | (earlier finding) | n/a | was yes | 3.5 "taken as one rate for the six years" |
| 20 | Threshold inclusivity | nearest figures 61.9, 89.0, 186.1 | n/a | no | no figure at 75 or 150 |

### Pins, convention check, replay

- The strongest rival (row 10) is the most rigorous standard design the pack affords for step 2: one likelihood over
  every alert's scene-date match, its twenty shifted runs and, where flown, its OIL/NIL at 0.90 times the remaining
  life at the flight's delay. The record supports it: with the night sighting rate free the fit returns 0.905, so the
  box's "no sighting rate is filed" outside 08:00 to 16:00 is no refuting figure; the flights do not reject the
  golden's shares either (observed against expected confirmations, chi-square about 7 on 7 df). Clause 3.6 then reads
  toward the joint figure, not the golden's. It moves only a graded figure (Brannock Deep), never a tier, so it is
  settled in the blocks by a band.
- The box's claim "the matching run on every alert is the estimate the whole record supports most tightly" is true
  against route 5 alone and false against row 10: a wording fix.
- Prompt-instruction replay: the tier lines, the one-hour floor, the deliverables: the golden follows each literally.
- Margin: Glasson Outer 89.0 over 75 (gap 14.0); defensible variants 83.6 to 99.3 (spread 15.7). Every variant on the
  golden's side; gap under twice the spread, so thin, a note only. Carrick Inshore's highest defensible figure 68.8
  (mixture, 24 h, with duplicates kept) stays under 75.
- Reproducibility: the blocks use no random step (exact integration); nothing to seed. My own bootstrap (seeds 1, 2, 3)
  holds the SE ordering in Avon Lane and Brannock Deep at every seed.
- Data anomalies: 39 re-processed rows (handbook 3.2), mixed time offsets in 2023 alert rows (+00:00 and +01:00; only
  the falsification gap uses them, read offset-aware), 6 filled transit rows, NIL spelled three ways: none moves a
  graded figure.
- Giveaways: none; no file states a tier or a 2027 figure; past patrol counts (115 to 202 a year a sector) do not rank
  the sectors.

## The audit's lines

- correctness: correct; every deciding figure reproduces.
- figures_checked: 12-hour share, seven shares reported, seven genuine shares, a, seven 2027 transits, seven expected
  discharges, the tiers, every shortcut and wrong approach, the five valid routes, the falsification figures 9.80, 6.09,
  9.95, 14.97 (not computed: the other laws' 8.86 to 10.91, the interval-censored Weibull 12.82 and the 24 h lifetime
  15.43, which bear on no pin the verdict needs since row 3 is ruled out by field practice).
- mismatches: none in the answer fields; route 3's 18,020 reproduces as 18,029 (inside the band).
- decision_reproduces: yes.
- determinism: pinned.
- unpinned_forks: row 10, joint likelihood: Brannock Deep 0.677 to 0.680 (band 0.619 to 0.658), Avon Lane 0.427 to
  0.429; call unchanged (Avon 97.7, Brannock 104.2, Carrick 57.1, Dunmore 200.9, Ellery 414.5, Fenwick 31.6, Glasson
  99.3). Graded figure only.
- giveaways: none.

## Fix (where: solution; answer blocks only)

1. Supplementary answer 3b: change "Brannock Deep: 0.638 (band 0.619 to 0.658)" to "Brannock Deep: 0.638 (band 0.619
   to 0.700)", and the same band in Step-by-Step step 2's result line. The band still excludes the hurried 0.417 and
   route 5's 0.843.
2. Alternative Answers, add a valid route: "Matching runs and verification flights fitted together by likelihood (a
   flight finds a genuine slick at 0.90 times its remaining life at the flight's delay; the sighting rate outside
   08:00 to 16:00 fitted, 0.905): Avon Lane 0.427 to 0.429 and Brannock Deep 0.677 to 0.680 under the 18 laws, Glasson
   Outer 99.3, Carrick Inshore 57.1, Dunmore Lane 200.9; same tiers."
3. Route 5's last sentence: replace "199 of 313 flights fly outside 08:00 to 16:00 where no sighting rate is filed,
   and it borrows step 1's remaining life, so the matching run on every alert is the estimate the whole record supports
   most tightly, as the tasking rules ask" with "its spread is about twice the matching run's (Brannock Deep 0.18
   against 0.08, Glasson Outer 0.17 against 0.09), so under the tasking rules' 'most tightly' it does not set the
   figure; the flights enter the figure only inside the joint fit above."
