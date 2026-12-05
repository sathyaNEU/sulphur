# task29 determinism check (Holistic Audit v4, determinism mode: Step 0, Part A, Part B)

In-house replay, 2026-12-05, `/build` stage 4. Scoped to the cut it saw: prompt.txt e6e1e0693043ed2fd8ff18d9a59b9f6b, target.zip 42fd64de67e2577ad9543d29a6396362, submission.md 0ff624d9c4c9f4111b32bf91a2cd628c (17 input files; the prompt is the draft, not yet rewritten by the author). Every figure below was computed in code from the shipped files (workspace `work/`, scripts book, hurried, hub, hubfit, fraud, income, incval, full, sweep, band2, diag, diag2, final, eiv).

**Verdict:** NOT_DETERMINISTIC (the retail partner call; comparison site is thin too).
**Disposition:** SEND_BACK. In this reproduction, retail partner's "within appetite" sits less than one jackknife standard error under its 5.00 trigger, and a more rigorous estimator of the author's own ratio carries it over. On top of that, the three partner-channel figures do not reproduce within their bands, and several FIX_NOW items are owed in the blocks.

## The audit's own lines

**Step 0.** The golden is present, and the inputs belong to this task (Northmere Financial, the six channels, the Credit Hubs, CP-2024-01, LS-2027, RAS 2027, SL-1, FC-OPS-07 and CP-IVS-3 all appear in the pack).

**correctness:** partly reproduced. Branch, online and broker reproduce. Comparison site, motor dealer and retail partner do not reproduce within their bands. Each still lands on the author's call at the base estimate.

**figures_checked** (mine against the author's):

| Figure | Mine | Author | Agree |
|---|---|---|---|
| Counts (rows, repeats, first applications, loans, defaults, referrals, approvals and declines, Starter, fraud cases) | 895,300 / 15,300 / 880,000 / 726,464 / 695,439 / 50,678 / 104,115 / 56,832 / 47,283 / 36,613 / 11,096 / 7,777 | same | yes |
| Hurried route: branch, online, broker, comparison site, motor dealer, retail partner | 3.991, 6.210, 7.272, 7.622, 7.502, 7.678 | same | yes |
| Ratio, and its jackknife SE | 0.493 unweighted with hub effects (0.502 weighted), 0.0207 | 0.494, 0.0213 | yes |
| Take-up | 0.852, 0.703, 0.552, 0.647 | 0.852, 0.703, 0.550, 0.646 | near (third decimal) |
| Band rates: branch, comparison site, motor dealer, retail partner (income-weighted) | 13.91, 17.02, 18.51, 18.65 | 13.93, 17.17, 18.50, 18.67 | yes |
| Brokers 20 log points or more above the basis; scatter | 72 of 130; 0.0282 | 72 of 130; 0.028 | yes |
| Online fraud share; confirmed share | 4.94; 2.30 | 4.94; 2.30 | yes |
| Branch 2027 rate | 6.609 (author's r), 6.679 (weighted r) | 6.619 (6.202 to 6.837) | yes |
| Online 2027 rate | 3.598 | 3.598 (3.520 to 3.679) | yes |
| Broker 2027 rate | 3.706 (3.742 with my own shrinkage) | 3.701 (3.433 to 3.795) | yes |
| Comparison site 2027 rate | 4.375 to 4.406 | 3.960 (3.689 to 4.103) | **no** |
| Motor dealer 2027 rate | 4.769 to 4.791 | 4.372 (4.156 to 4.555) | **no**, same call |
| Retail partner 2027 rate | 4.937 to 4.962 | 4.572 (4.346 to 4.752) | **no** |
| Rival readings: branch at the Starter default flag, at the arrears rate, six most lenient underwriters | 4.995, 10.474, 4.605 | same | yes |
| Rival readings: online cut at fewer than two instalments (taken with confirmed fraud); broker on Hub pairs alone | 4.820, 5.608 | same | yes |
| Motor dealer, refer band at approved referrals' rate, other two steps made | 4.279 (over its 3.75 limit) | 3.640 ("under its limit") | **no**: the claimed shortcut call does not reproduce (Part A step 5) |
| Branch and online with the other two steps lost | 6.612, 3.598 | 6.858, 3.576 | **no** (branch has no introducers and 0.02 per cent fraud) |
| Online confirmation rate carried; broker one haircut | 5.58 by my construction; 5.132 | 4.999; 4.748 | not reproduced (same call) |
| Partner channels with the refer band step alone | 8.257, 8.090, 8.378 | 8.347, 8.176, 8.473 | near |

**mismatches:**
- **(a) The three partner rates are author error or unstated method (house rule 5).**
  - The Step-by-Step never says how the three estimates combine in a partner channel: the order of fraud removal and basis-pass weighting, and whether a fraud account the basis test would decline is still subtracted.
  - My rebuild takes the rule the text supports. RAS 3.2 takes fraud out of the numerator and the denominator, and LS 4.1 lets only a basis pass be booked. So the rate is expected genuine defaults over expected genuine approvals, each loan weighted by its chance of passing the basis test and by its fraud posterior. That gives comparison site 4.406, motor dealer 4.781 and retail partner 4.943.
  - Subtracting fraud at full weight from a basis-weighted book gives 4.45, 4.81 and 4.98.
  - Subtracting it from basis-weighted defaults gives 3.46, 4.11 and 4.18.
  - None of these reproduces 3.960, 4.372 or 4.572.
- **(b) "Every one files the same call, the nearest figure 0.24 from a line" is false on my rebuild.** Retail partner sits 0.04 to 0.06 from its trigger.
- **(c) The ratio moved by two SE puts branch at 6.36 and 6.99** (author: 6.29 and 6.94), above the band top of 6.837. The split-half IV ratio gives 6.888.
- **(d) Some online variants that hold the call fall below the band bottom:** 3.482 to 3.515 against 3.520.

**decision_reproduces:** yes for branch, online and broker (over trigger) and for motor dealer (over limit). Comparison site and retail partner are within appetite at the base estimate only, and retail partner is not forced (see below).

**determinism:** not_pinned.

**unpinned_forks:**
1. **Retail partner against its 5.00 trigger (Gate C margin, thin and contested).**
   - My base is 4.937 (the author's unweighted r) to 4.962 (weighted r). The jackknife SE over the 64 underwriters is 0.057, so the margin is 0.66 to 1.1 SE.
   - **The rival that flips it:** the author's own balance identity fitted with errors-in-variables correction. Instrument each underwriter's half-sample Starter regressor with the other half, keep hub effects, and average both directions over 20 seeds. That gives r = 0.530 (seed SD 0.010) against OLS 0.493, because the approved and declined counts drawn from the same referrals share sampling noise.
   - At r = 0.530 retail partner is **5.038, OVER TRIGGER**. Comparison site is 4.466 (0.03 under its 4.50) and branch is 6.888.
   - Other defensible variants land at the line: take-up by underwriter and channel gives 4.989, and full-weight fraud removal gives 4.982.
   - No shipped figure refutes the IV ratio. The balance test passes at r = 0.530 (z -0.43), and its jackknife SE is 0.0235. Its split-half construction is the standard fix for a noisy regressor on 64 cells.
   - Coarse payment-count bins in the fraud mixture also put retail partner over its trigger: 5.066 for bins 0, 1, 2+ and 5.073 for bins 0-1, 2+.
   - The jackknife SE covers the ratio only. Sampling noise in the fraud mixture and in the introducer conventions adds to it, so the true margin is thinner still.
   - The call the rival leads to: retail partner joins the over-trigger list, and the recommendation's "retail partner stays within appetite" is wrong.
2. **Comparison site against 4.50 (thin, holds).** The base is 4.375 to 4.406, 1.98 SE (SE 0.052) from the trigger, and the IV ratio gives 4.466. It holds, but no honest band clears the line by much.

**giveaway:** none. No file states a channel rate, the call or a deliverable. The scorecard workbook's bad rates include fraud and price nothing at the 2027 basis.

## Pins: each decision point that could move a channel's call

| Decision point | Pin |
|---|---|
| Reference population, repeats out | LS 6.2 ("an application closed as a repeat under Credit Policy 2024, section 2.4, is not a first application"). In the data, all 15,300 flagged repeats fall within 120 days, no unflagged gap is 120 days or less, and no customer has three applications. |
| Default measure, count basis | RAS 3.1 ("each account counts once whatever its amount"). Every CHARGED OFF account is also 90 or more days past due inside 12 months. |
| As-of date | **No filed sentence in any document** (the brief says it is filed; it is not). It is pinned by the data: every ACTIVE and COLLECTIONS account carries all 12 dpd months, and blanks occur only on CLOSED PAID. |
| Fraud out of numerator and denominator | RAS 3.2 ("whether or not an investigation was opened"). The confirmed-only rival (online 6.210, over limit) is refuted by that text. |
| Ring size | FC-OPS-07 s2 ("four or more other applications"). Every default linked to four or more is in the register (share 1.000). |
| Affordability, both tests, exactly 45 per cent | LS 4.1. One application sits at exactly 45 per cent (branch, auto-approved) and moves nothing. |
| Trigger and limit inclusivity | RAS 4.1 ("at or above"). |
| Refer band approved | LS 3.3 and 3.4. The Starter ledger covers the declined: CP 4.4, every declined referral offered it. |
| Partner-channel combination rule | **NO PIN FOUND in the blocks.** The text (RAS 3.2 with LS 4.1) supports expected genuine defaults over expected genuine approvals, which puts retail partner at 4.94 to 4.96. |
| Retail partner's position against 5.00 | **NO PIN FOUND.** The margin is inside the ratio's sampling noise, and the IV ratio crosses the line. |

## Evidence: the fork list (each run in code; channel rates in per cent; calls given as branch, online, broker, comparison site, motor dealer, retail partner; T = over trigger, L = over limit, w = within)

| # | Fork | Result | Ruling |
|---|---|---|---|
| 1 | Starter marker in the fitted ratio: default flag instead of arrears | OLS r = 1.354 to 1.426; branch 5.750 to 5.904 (**w**) | Refuted. The fit's RMSE is 0.0123 against 0.0081 for arrears. Fitted together, the default flag's coefficient is 0.22 (SE 0.19) against arrears' -0.56 (SE 0.06). De-attenuated (IV r = 1.718), branch is 6.529 (T). |
| 2 | Starter outcome at face value | Default flag: branch 4.995 (w). Arrears: 10.474 (L). | Refuted. Lenient less strict underwriters' total per referral is z = +5.49 and -8.53. |
| 3 | Refer band at the approved referrals' rate | Branch 3.991 (w). Other two steps made: wTTwLw (branch 3.989, comparison site 3.877, motor dealer 4.279, retail partner 4.333). | Refuted. Allocation is random (approval share's correlation with score -0.004, with amount -0.049, with branch share -0.04). Starter arrears among declined takers rise with leniency, 0.415 to 0.657 by quartile (correlation 0.938). |
| 4 | **Strongest standard rival: judge-leniency extrapolation to approval share 1** | Linear: band 8.64, branch 4.675 (w). Quadratic: 11.05, 5.562 (w). Cubic: 12.95, 6.26 (T). | Ruled out. The linear form is refuted in range (RMSE 0.00676 against 0.00598 for the quadratic) and by the arrears gradient in row 3. The quadratic and cubic fit equally well, yet differ by 1.9 points at share 1, so the extrapolation is unidentified past the observed maximum of 0.802. The never-approved tail (CP 4.2 file-check fails) is observed on the Starter ledger (CP 4.4), which the author's method uses. |
| 5 | Ratio fitting: hub effects, weights, by channel, reissued ids, credit-only defaults | Branch 6.278 to 6.680. Retail partner 4.665 to 4.963. | Same calls. |
| 6 | Ratio ±2 SE (jackknife) | r 0.461: TTTwLw. r 0.544: TTT**T**L**T** (comparison site 4.501, retail partner 5.077). | Margin finding. |
| 7 | **Ratio by split-half IV (errors in variables)** | r 0.530 (jackknife SE 0.0235): branch 6.888, comparison site 4.466, retail partner **5.038 (T)** | **Not refuted. Flips retail partner.** The balance test does not reject it: lenient less strict z is -0.43 on the full sample and -0.85 and +0.59 on the two halves. OLS 0.493 gives +1.00, +0.13 and +1.65. |
| 7b | Payment-count bins of the timing mixture | Bins 0, 1, 2-3, 4-5, 6+: online 3.583, retail partner 4.945. Bins 0, 1, 2+: online 3.778, retail partner **5.066 (T)**. Bins 0-1, 2+: online 3.778, retail partner **5.073 (T)**. | Coarse bins are not refuted by any figure. They flip retail partner. |
| 8 | Take-up grain | Pooled: branch 7.217. By underwriter: branch 7.264 (**L**). By underwriter and channel: branch 6.748, retail partner 4.989. By channel and hub: same as by channel. | Pooled and underwriter-only are refuted: take-up spans 0.852 to 0.552 across channels, and its correlation with leniency is 0.023. By underwriter and channel stands, and sits at the retail partner line. |
| 9 | Fraud profile taken from all confirmed cases | Online 4.151 (L); comparison site 4.670 (T); retail partner 5.275 (T) | Refuted. Confirmed cases linked to fewer than four others have zero mass at two or more instalments (the FC-OPS-07 trigger truncates them). Ring fraud's 0 to 1 instalment ratio is the same in both classes (1.15 and 1.17). |
| 10 | Fraud profile from all ring defaults in the four channels; credit anchor branch only, broker only, or branch and broker linked to fewer than four; cells by channel, linked class, score band or channel only; credit profile pooled or by score band | Online 3.482 to 3.633 | Same call. Some variants fall under the 3.520 band bottom. |
| 11 | Fraud as a cut at fewer than two instalments, or the confirmation rate carried | Online 5.601, 4.820, 5.582 (L) | Refuted. 47 per cent of unselected ring fraud (2,627 of 5,564) paid two or more instalments. |
| 12 | Income as submitted | Broker 7.209 (L); partner channels 6.6 to 6.8 (L) | Refuted by LS 4.1 and 4.2. |
| 13 | Introducer conventions from Hub pairs only (minimum pairs 1 to 10), or one haircut | Broker 4.671 to 5.662; haircut 5.132 (L) | Refuted on held-out pairs. The network fit has R-squared 0.953 on introducer pairs, against 0.429 and 0.699 for Hub-only. On Hub pairs, the network's residual mean is -0.001 (SD 0.037), against 0.021 (SD 0.080). The 69 brokers with a Hub pair sit low: 0.170 against 0.211 for all brokers. |
| 14 | Pair threshold 1 to 20, shrinkage weight 0.3 to 3 | Broker 3.736 to 3.821 | Same call. |
| 15 | Customer scatter 0, fitted, doubled | Broker 3.625, 3.706, 3.866. Doubled: retail partner 5.049 (T). | Doubled is refuted: the held-out residual SD of 0.037 matches √2 × 0.028. |
| 16 | Fraud in the declined referrals removed or not | Retail partner 4.962 against 4.968 | Same. |
| 17 | Partner combination rule | See mismatch (a): retail partner 4.18 to 4.98 | No pin in the blocks. |
| 18 | Data hygiene: ids prefixed from March 2025, mixed date formats, June 2025 bookings delivered twice, booking dates without separators | Exact duplicates removed (31,025). Day-first format forced by values like 31/10. | Forced. |

## Fix

- **Where:** input_files (the generator) and solution.
- **Pack:** move retail partner's world so its 2027 rate sits clear of the 5.00 trigger by several jackknife SEs under every combination and ratio estimator above, including the split-half IV. Then re-check comparison site against 4.50 the same way (it is 1.98 SE out now and 0.03 under at the IV ratio). The call cannot be forced by a band in the blocks, because any honest band straddles 5.00.
- **Blocks (FIX_NOW, once the pack moves):**
  - Add one Step-by-Step sentence giving the partner-channel combination: genuine defaults over genuine approvals, each loan weighted by its basis-pass chance and its fraud posterior.
  - Restate comparison site, motor dealer and retail partner from that rule.
  - Correct the closing paragraph's motor dealer shortcut. With the refer band at the approved referrals' rate and the other two steps made, motor dealer is 4.279, over its limit, not 3.640 under it; the shortcut files branch within appetite and motor dealer over limit.
  - Correct the "other two steps lost" figures (6.858 and 3.576).
  - Widen branch's band top to take 6.99 (±2 SE and IV).
  - Widen online's band bottom to 3.48.
  - Correct "nearest figure 0.24 from a line".
- **Optionally:** file the servicing extracts' as-of date, which the brief lists as filed but no document carries. The data pins it already.
