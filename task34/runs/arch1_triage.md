# Run triage, task34, 2026-12-09

**Verdict:** REDESIGN
**Runs:** run 1 saved (`runs/run1.md`); run 2 and the platform rubric owed. One run reaching the call fails the bar
("both miss the call"), so the route stands whatever run 2 files.
**Scores:** owed. In-house estimate for run 1 on the v6 shape: the call 15 of 15, step 1 about 25 of 25 (five of six
in band), step 2 nil (none of four in band), step 3 about 4 of 25 (one of six in band), instruction following 10:
about 54.

## The call

Run 1 filed the golden's six actions exactly: top up First home and Construction and land, release Rural and
lifestyle, hold Variable owner-occupier, Investor and Eastlake legacy. Its ratios of expected loss to the allowance
carried, per cent, against the golden's: Variable owner-occupier 106.17 (99.3), First home 211.66 (210.1),
Construction and land 188.64 (166.2), Investor 91.45 (97.0), Rural and lifestyle 63.19 (62.0), Eastlake legacy 91.59
(94.1).

## Loss map (run 1 figure against the golden and its band)

Step 1, principal-and-interest default rate (hard, S1, payments in advance as a first passage): made.
- Variable owner-occupier 1.477 (1.497, 1.451 to 1.555) in; First home 2.372 (2.391) in; Construction and land 1.768
  (1.732) in; Investor 1.604 (1.694, 1.636 to 1.745) out, low; Rural and lifestyle 1.846 (1.844) in; Eastlake legacy
  1.902 (1.835, 1.779 to 1.957) in.
- Method: "A clean onset defaults after ceil(A+2) months for advance A, requiring ceil(A)+3 missed instalments" with
  a fitted recovery rate and the December 2026 instruction held flat. The golden's structure, landed on sight (R117).

Step 2, interest-only default rate (hard, S2, the 2027 conversion wave at step-up 0.53): missed on every figure,
structure landed.
- First home 6.964 (8.004, 7.541 to 8.387); Construction and land 2.705 (2.906, 2.743 to 2.993); Investor 5.049
  (5.745, 5.427 to 6.017); Rural and lifestyle 5.429 (6.328, 6.014 to 6.662). All four low.
- Method: "IO additionally uses months since expiry and reset payment shock", current shock against peak-to-date
  chosen on a temporal hold-out, the peak form kept as a sensitivity (it flips Investor to a release at 65.53). The
  run saw its own model under-predict ("2026 IO distress ran above both models (actual 0.533074% vs current
  0.456549%)") and kept the estimate. A dismissed-own-evidence miss on the figures, but on the right side of the
  call: Investor's line sits at an interest-only rate of 4.674 (golden step 2, sub-step 5), and 5.049 clears it.
  The structure is now a reflex (R118).

Step 3, loss given default (filed basis, not a stump): missed on five of six figures, the basis landed.
- Variable owner-occupier 1.449 (1.337, 1.289 to 1.429) out; First home 3.874 (3.652, 3.454 to 3.769) out;
  Construction and land 2.957 (2.612, 2.517 to 2.861) out; Investor 2.472 (2.315, 2.231 to 2.440) out; Rural and
  lifestyle 2.561 (2.469) in; Eastlake legacy 2.729 (2.906, 2.754 to 3.049) out.
- Method: the security-level expected shortfall of section 6.4 with a spread growing with the valuation's age, fitted
  as a variance per class plus a per-year term. Off the bands on parameters (sale costs, the drift term), never on
  the basis.

## Why the call held with two steps off their bands

- The core priced "step lost" at the hurried route (Investor interest-only 2.590, Variable owner-occupier
  principal-and-interest 2.488). The run's route was a structural model one notch short, which lands between the
  band edge and the call's line on every book: Investor's interest-only line is 4.674 against a band floor of 5.427,
  and the run filed 5.049. The `each` profile held for the reflex, not for the strongest run's real route.
- Errors partly cancelled: interest-only low, loss given default high on the same books.
- The three holds sit 14 to 19 points above the 80 per cent line and 21 to 26 below the 120 line; the run moved them by
  2.5 to 7 points.

## Route

REDESIGN at stage 2 (architecture 1, loop 1): S1 and S2 are reflexes for the strongest run (R117, R118), and the
call's lines sit outside the reach of a structural model one notch short. The architect decides between a stage-2
redesign of this world and a re-root; the heart BLOCK on the card (axis bans against task33 v2 and ag_task12 v3) is
open either way.
