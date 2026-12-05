# task29 determinism check, re-judge (Holistic Audit v4, determinism mode: Step 0, Part A, Part B)

In-house replay, 2026-12-05. This is the one re-judge after the SEND_BACK, on the re-cut pack; it overwrites the first pass at the coordinator's request.

- **Scope:** prompt.txt e6e1e0693043ed2fd8ff18d9a59b9f6b (unchanged, still the draft), target.zip 8cc1f3c215402eb9f09e3a6cd5f7bdac, submission.md ca4359f5e32c29a54e2867d24da2c319.
- **What changed in the pack:** five of the 17 files. These are loan_accounts, starter_loans, fraud_investigations, collections_contacts and the scorecard workbook. Application, referral and rota files and all six PDFs are byte-identical to the first cut.
- **How figures were computed:** every figure was computed in code from the shipped files. The scripts are in the workspace `work/`: the first pass's scripts, plus wmeth, batt, chk2 and chk3.

**Verdict:** DETERMINISTIC, with SOLUTION_WRONG on the stated ratio and on figures derived from it.

**Disposition:** FIX_NOW (answer blocks only).
- **Calls:** every channel's call is forced on my rebuild.
  - Every defensible rival lands on the same call.
  - Every rival that would flip a call is refuted by a figure from the files.
  - Retail partner, last pass's open fork, now sits 0.67 under its 5.00 trigger: base 4.327, jackknife SE 0.062.
- **What to fix:** the ratio the blocks state for the 2027-weighted referrals does not reproduce, so branch and several stated checks need restating.

## The audit's own lines

**Step 0.** The golden is present and the inputs belong to this task.

**correctness:** the six calls reproduce. The rates reproduce inside their bands. The stated ratio and several Step-by-Step claims do not reproduce (see mismatches).

**figures_checked.** My values use the blocks' own stated method: mixture fitted on kept and dropped weights, ratio on referrals weighted as the 2027 book, take-up weighted the same way.

| Figure | Mine | Blocks | Agree |
|---|---|---|---|
| Counts: 895,300, 15,300, 880,000, 726,464, 695,439, 104,115, 56,832, 47,283, 36,613 | same | same | yes |
| Defaults; fraud cases; confirmed | 50,479; 11,087; 7,777 | same | yes |
| Latest booking; latest Starter; latest closure | 2025-12-05; 2025-12-11; 2026-12-31 | same | yes |
| Hurried route: branch, online, broker, comparison site, motor dealer, retail partner | 3.991, 6.210, 7.272, 7.622, 7.502, 7.467 | same | yes |
| Take-up (2027-weighted) | 0.852, 0.703, 0.550, 0.646 | same | yes |
| Brokers 20 log points or more above basis; scatter | 72 of 130; 0.0282 | 72 of 130; 0.028 | yes |
| Online fraud share | 4.94 | 4.94 | yes |
| Frauds' basis-pass chance against other defaults (comparison site, motor dealer, retail partner) | 0.867 / 0.921 / 0.909 against 0.546 / 0.618 / 0.625; z 39.0, 41.0, 35.0 | 0.869 / 0.922 / 0.911 against 0.545 / 0.615 / 0.623; z 38.4, 40.0, 34.4 | yes |
| Fraud share among kept defaults; among dropped defaults | 0.545 / 0.500 / 0.518; 0.133 / 0.087 / 0.134 | 0.542 / 0.500 / 0.519; 0.132 / 0.083 / 0.136 | yes |
| Partner dropped against kept referrals, Starter two behind | 0.963 against 0.542 | 0.971 against 0.542 | yes |
| **Ratio, referrals weighted as the 2027 book** | **0.459** (jackknife SE 0.0226) | 0.493 (0.0214) | **no** |
| **Ratio, referrals as recorded** | **0.491** | 0.525 | **no** |
| Gap between the two ratios | 0.032; on the weighted balance, lenient less strict z is +1.18 at 0.459 and -0.07 at 0.491, so neither is refuted | z 3.73 | **no** |
| Branch 2027 rate | **6.352** (6.598 at the recorded ratio) | 6.611 (6.060 to 7.131) | in band, call same; the stated value reproduces only at the recorded ratio |
| Online | 3.598 | 3.598 (3.406 to 3.940) | yes |
| Broker | 3.663 | 3.701 (3.391 to 3.818) | in band |
| Comparison site | 3.861 | 3.958 (3.622 to 4.222) | in band |
| Motor dealer | 4.301 | 4.369 (4.031 to 4.632) | in band |
| Retail partner | 4.327 | 4.399 (4.069 to 4.777) | in band |
| Branch at the ratio ±2 SE | 6.008, 6.696 | 6.28, 6.94 | **no**; 6.008 sits under the band bottom of 6.060 |
| Branch rivals: approved referrals' rate, Starter default flag at face value, Starter arrears at face value, six most lenient | 3.991, 4.995, 10.474, 4.605 | same | yes |
| Online rivals: cut at fewer than two instalments with confirmed fraud; confirmed only | 4.820, 6.210 | same | yes |
| Frauds removed at full weight: partner defaults left with weight under zero | 9,760 of 30,042 | 10,735 of 30,042 | **no** (the point holds) |
| One take-up for all channels | chi-square 3,271 | 3,110 | near (the point holds) |
| Closing: confirmed fraud only, partner channels | 5.46 to 5.54, 5.85 to 5.94, 5.95 to 6.03 | 5.5 to 5.6, 5.9 to 6.0, 6.0 to 6.1 | low ends miss; same call |
| Closing: income as submitted, partner channels | 6.68, 6.61, 6.53 | 6.7 to 6.8, 6.7, 6.6 to 6.7 | low ends miss; same call |
| Step 8: nearest figure to a line | branch 6.008 at -2 SE (0.008 over its trigger); base branch 0.35 over | "0.15, online against its 4.00 limit" | **no** |

**mismatches** (all are answer-block errors; none moves a call):
1. **The ratio does not reproduce.**
   - Weighted as the 2027 book, I get 0.459, not 0.493.
   - As recorded, I get 0.491, not 0.525.
   - The z of 3.73 does not reproduce: the two ratios differ by 0.032, about 1.4 SE, and both pass the balance test.
   - The blocks' branch 6.611 and band rate 13.91 correspond to the ratio on referrals as recorded. Step 8 lists that ratio among the rebuilds refused.
   - By the stated method, branch is 6.352 and the partner channels are 3.861, 4.301 and 4.327.
2. **Branch at ±2 SE** is 6.008 and 6.696, not 6.28 and 6.94. The low end falls under the band bottom of 6.060.
3. **The Step 8 nearest-line claim** ("0.15, online") and the count of 10,735 do not reproduce. The Step 7 chi-square figures were not individually reproduced.
4. **The closing passage's ranges** for confirmed-fraud-only and income-as-submitted miss at their low ends by up to 0.07.

**decision_reproduces:** yes. Branch, online and broker are over trigger. Motor dealer is over limit. Comparison site and retail partner are within appetite.

**determinism:** pinned.

**unpinned_forks:** none that moves a call at any valid point estimate.
- **Review risk:** branch sits 0.352 over its 6.00 trigger on the stated method. That is 2.05 jackknife SE on the pooled ratio (SE 0.172) and 0.77 SE on branch's own-channel ratio (6.214; 5.935 at -1 SE).
- **The design's call, not this audit's:** widening this margin needs the architect.

**giveaway:** none.

## Pins (each decision point that could move a call)

| Decision point | Pin |
|---|---|
| Reference population, repeats out | LS 6.2 together with CP 2.4. The data has no boundary cases: all 15,300 repeats fall within 120 days, and no customer has three applications. |
| Default measure | RAS 3.1 (count basis). Every CHARGED OFF account is also 90 or more days past due. |
| As-of date | No document states it. It is pinned by the data: every ACTIVE and COLLECTIONS account carries 12 dpd months, and the latest booking (2025-12-05) is a year before the latest closure (2026-12-31). |
| Fraud out of numerator and denominator | RAS 3.2 ("whether or not an investigation was opened"). |
| Ring size | FC-OPS-07 s2. Every default linked to four or more others is in the register. |
| Two income tests, exactly 45 per cent | LS 4.1. One application sits exactly at 45 per cent (branch, auto-approved). |
| Lines | RAS 4.1 ("at or above"). |
| Comparison within each hub | CP 4.1 ("the next underwriter on the Hub's rota"). Intercept difference between the hubs is 0.0137, z 6.68. |
| Partner combination rule | Now stated in Step 6, and supported by RAS 3.2 with LS 4.1. Fraud and basis-pass are not independent: frauds pass with chance 0.87 to 0.92 against 0.55 to 0.63 for other defaults (z 35 to 41). This refutes my first pass's independence rule. |

## Evidence: fork battery around the stated method

Calls are written in the order branch, online, broker, comparison site, motor dealer, retail partner. T is over trigger, L is over limit, w is within appetite.

| # | Fork | Branch | Online | Broker | Comparison site | Motor dealer | Retail partner | Calls | Ruling |
|---|---|---|---|---|---|---|---|---|---|
| 0 | Stated method (ratio 0.459) | 6.352 | 3.598 | 3.663 | 3.861 | 4.301 | 4.327 | TTTwLw | |
| 1 | Ratio -2 SE / +2 SE | 6.008 / 6.696 | | | 3.746 / 3.977 | 4.186 / 4.416 | 4.203 / 4.450 | TTTwLw | same call |
| 2 | Ratio on referrals as recorded (0.491) | 6.598 | | | 3.944 | 4.383 | 4.415 | TTTwLw | same call |
| 3 | Ratio weighted by referrals per underwriter (0.470) | 6.435 | | | 3.889 | 4.329 | 4.356 | TTTwLw | same call |
| 4 | **Ratio by split-half IV** (0.499), last pass's flipping rival | 6.660 | | | 3.965 | 4.404 | 4.437 | TTTwLw | same call |
| 5 | Ratio by channel | 6.214 | | | 3.550 | 3.897 | 3.857 | TTTwLw | same call |
| 6 | Ratio without hub effects (0.403) | **5.923** | | | | | | wTTwLw | **refuted**: hub intercepts differ, z 6.68; CP 4.1 puts the rota within each hub. Recorded referrals without hub effects give 6.197 (T). |
| 7 | Starter default flag as the marker (OLS 1.253) | **5.536** | | | | | | wTTwLw | **refuted**: fit RMSE 0.01116 against 0.00738. Fitted together, the default flag's coefficient is +0.211 (SE 0.176), the wrong sign, against arrears' -0.524 (SE 0.058). The IV version (1.687) gives branch 6.464 (T). |
| 8 | Take-up pooled / by underwriter / by underwriter and channel | 6.767 / 6.815 / 6.406 | | | | 3.978 / 3.988 / 4.315 | | TTTwLw | same call. Pooled is refuted anyway: chi-square 3,271 on 3 df. |
| 9 | **Strongest standard rival: judge-leniency extrapolation** (branch data unchanged) | linear 4.675 (w), quadratic 5.562 (w), cubic 6.26 (T) | | | | | | | **ruled out**: the linear fit is refuted by curvature (RMSE 0.00676 against 0.00598). Starter arrears among declined takers rise from 0.415 to 0.657 across leniency quartiles. The quadratic and cubic differ by 1.9 points of band rate past the observed maximum approval share of 0.802. The never-approved tail (CP 4.2) is observed on the Starter ledger (CP 4.4). |
| 10 | Fraud profile from all confirmed cases | 6.354 | **4.151** | 3.675 | 4.199 | 4.631 | 4.685 | TLTwLw | **refuted**: confirmed cases linked to fewer than four others have zero mass at two or more instalments (the trigger truncates them). |
| 11 | Fraud profile from all ring defaults; credit anchor branch only or broker only | | 3.553 to 3.633 | 3.609 to 3.700 | 3.826 to 3.888 | 4.262 to 4.330 | 4.297 to 4.349 | TTTwLw | same call |
| 12 | Mixture cells: channel and score band, channel and linked class, channel only; credit profile by score band | | 3.572 to 3.621 | | | | 4.308 to 4.351 | TTTwLw | same call |
| 13 | Payment-count bins: 0, 1, 2-3, 4-5, 6+ / 0, 1, 2+ / 0-1, 2+ | | 3.583 / 3.778 / 3.778 | | | | 4.333 / 4.405 / 4.412 | TTTwLw | same call (these flipped retail partner last pass) |
| 14 | Independence rule (one fraud share for kept and dropped); stacked with the recorded ratio | 6.352 / 6.598 | | 3.706 | 4.319 / 4.401 | 4.699 / 4.780 | 4.686 / 4.773 | TTTwLw | same call; refuted anyway by the pass-chance z of 35 to 41 |
| 15 | Fraud cut at fewer than two instalments; confirmation rate carried | | 4.820 to 5.601 (L) | | | | | | refuted: 47 per cent of ring fraud paid two or more instalments |
| 16 | Income as submitted | | | 7.209 (L) | 6.677 | 6.612 | 6.532 | all L | refuted by LS 4.1 and 4.2 |
| 17 | Income conventions from Hub pairs only, or one haircut (pair file unchanged) | | | 4.67 to 5.66 (L) | | | | | refuted: R-squared on held-out pairs is 0.953 against 0.43 and 0.70 |
| 18 | Pair threshold 1 to 20, shrinkage 0.3 to 3, scatter 0 or doubled (rerun under combination A) | | | 3.625 to 3.866 | | | under 5.00 | | same call; doubled scatter is refuted by the held-out residual SD of 0.037 |
| 19 | Data hygiene: id prefixes, mixed date formats, June 2025 delivered twice, reissued underwriter ids | | | | | | | | forced |

**Stacked corner (computed).** I fitted branch's ratio on branch referrals alone, with hub effects and the stated weights.
- It comes out at 0.441, jackknife SE 0.0366. That is consistent with the pooled 0.459, about 0.5 SE apart, so pooling is the efficient estimate of the same quantity.
- Branch then lands at 6.214 at the point estimate, 5.935 at -1 SE and 5.657 at -2 SE.
- Branch-only without hub effects gives 5.746, which is refuted by z 6.68.
- Every valid point estimate lands over the trigger: branch runs 6.21 to 6.82 across rows 0 to 8. The pooled ratio at -2 SE gives 6.008.
- So I record the call as forced. The review risk is that branch's margin is 2.05 SE on the pooled ratio and 0.77 SE on its own-channel ratio.

No refuted switch is needed to keep any partner channel's call.

## Fix (solution only; FIX_NOW)

- Restate the 2027-weighted ratio as 0.459 (SE 0.0226), or state the specification that yields 0.493. Drop "0.525 ... z 3.73", or replace it with 0.491 and the measured gap of about 1.4 SE.
- Restate branch at the stated method, 6.352. Keep the band, and lower its bottom to take 6.008, the -2 SE figure, without reaching 6.00.
- Restate the ±2 SE figures as 6.01 and 6.70.
- Restate the partner rates as 3.861, 4.301 and 4.327, and broker as 3.663. All are already inside the bands.
- Correct the nearest-line sentence: branch, 0.35 over its trigger at the base and 0.008 at -2 SE.
- Correct 10,735 to 9,760.
- Correct the closing ranges: confirmed fraud only 5.46 to 5.54, 5.85 to 5.94, 5.95 to 6.03; income as submitted 6.53 to 6.68.
- No change to the prompt or the pack.
