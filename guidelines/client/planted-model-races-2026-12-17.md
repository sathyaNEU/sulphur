# Client Policy: Planted Model Races (2026-12-17)

Source: Client Fellow Guide (`planted_model_races_fellow_guide.html`), distributed 2026-12-17, accompanied by 27 anonymized returned submissions.

## The Binding Rule (Immediate Rejection)

> "If the deciding step of your task is finding a formula you planted in data you generated, the task will be sent back. A new industry, a different selection method, a fancier formula, more streams or an extra reconciliation does not change that. Reusing this setup as a template, whether it's your own or one shared with you, is sent back too. The fix is to rebuild the task, not to edit it."

## Before You Submit: Two Mandatory Disqualification Questions

Ask these two questions before every draw, build, and submission:

1. **Did I write code that generates the columns the answer depends on, using a formula I chose?**
2. **Does the winning model come from a contest (holdout error, BIC, cross-validation, diagnostic tests) that I set up so my formula wins?**

**If EITHER answer is YES: STOP and REBUILD the task before submitting.**

## What the Banned Pattern Looks Like

The same four steps keep recurring regardless of industry or nouns:

1. **Generate the data:** Write code that builds each outcome column from a formula you chose (a kink at 1.15, a 5-day window, a decay of 0.70, or a graduate econometric / structural equation).
2. **Tell the solver how a model wins:** A rule file (or only the reference answer) tells the solver to pick the model with the lowest holdout error, BIC, cross-validation score, or an in-sample diagnostic test.
3. **Repeat for each stream:** The solver tries candidate models stream by stream, and the author's planted formula wins each time.
4. **Add it up against a line:** Price the streams, sum them, compare with a budget or threshold, or rank the totals.

The client compares tasks by the steps that decide the answer, not by the setting. Swapping nouns across utilities, banking, transit, SaaS, healthcare, public finance, or survey operations does not change the task.

## Why It Comes Back (It Does Not Test Analysis)

- **The answer is fixed before the solver starts.** When the author writes the formula behind the data, the right model is already decided. The solver is recovering the author's constants, not reasoning about the business.
- **The method is handed over.** "Pick the lowest holdout error" removes the judgment the task is supposed to test. Putting the contest only in the reference answer is even worse: another reasonable model reaches a different answer, so there is no single deterministic right one.
- **The difficulty is a search.** A strong model that misses an author-chosen 5-day window or specific functional order has not reasoned badly; it just did not test that exact search point.
- **Several streams are one lesson.** Running the same pattern across three to five streams teaches the same lesson repeatedly.

## What to Build Instead

### Avoid
- Outcome data produced by a formula you wrote.
- Telling the solver how a model wins (holdout RMSE/MAPE/Brier/deviance, BIC, CV, or diagnostic-test contest).
- Several streams that are the same step with new names.
- A deciding number only a search over windows, lags, or thresholds would find.
- An answer that is just a sum against one line.

### Aim For
- **Real data from a credible public source, mess included**, where the **real public data itself decides the answer**.
- **Steps of genuinely different kinds that each matter**: a definition the real data forces, a reconciliation across real records that finds a real gap, and an estimate whose method follows from how the real process works.
- **At most one model-choice step**, decided by reasoning about the real process (never the deciding formula-hunt step, never won by an author-planted formula, and never repeated across streams).
- **A deciding step a strong analyst gets right by thinking, and a plausible model gets wrong for a reason you can explain.**
- **A prompt that sets the business question and leaves the method to the solver.**

## Explicitly Closed Loopholes (Common Questions)

1. **Q: I used BIC, cross-validation, or in-sample diagnostic tests (ARCH-LM, RESET, Hansen, LRT) instead of a holdout.**
   - **Client ruling:** *Same pattern. Sent back.* Changing how the winner is picked does not change the task (see Examples 5, 17, and 19).
2. **Q: There is no contest at all. Each stream just hides one planted identification step (an instrument, lag confounding, composite blocking key, or structural equation).**
   - **Client ruling:** *Same pattern. Sent back.* The answer still comes from something you planted in generated data (see Example 27).
3. **Q: Part of my data is real public data.**
   - **Client ruling:** *Only helps if the real data decides the answer.* If real public files are used only for a side gate or background check while generated streams still make the call, the task comes back (see Example 27: real NHES:2019 microdata accuracy gate + 3 generated cost streams -> sent back).
4. **Q: My planted formulas are advanced (SAR, Markov switching, ARFIMA, INGARCH, GARCH-X, Arellano-Bond GMM, Heckman FIML, Bai IFE, LSTAR, Hawkes, LOO-JIVE). Isn't that hard?**
   - **Client ruling:** *Sent back.* It is harder to guess, not harder to reason about. Missing an exact model order or planted specification is not an analytical mistake (see Examples 6, 8, 10, 15, 19, 26, 27).
5. **Q: Can I fix it by adding more streams, a GL ledger reconciliation, or a Monte Carlo uncertainty range?**
   - **Client ruling:** *No.* More of the same step does not add a different step. Rebuild the deciding step.
6. **Q: Can a task include model selection at all?**
   - **Client ruling:** *Yes, only as one step among steps of different kinds, when the right choice follows from how the process works.* It cannot be the deciding step, cannot be won by a formula you planted, and cannot repeat across streams.

## Summary of the 27 Anonymized Returned Examples

All 27 tasks below were **generated by the author with a hidden formula behind each deciding stream** and sent back:

| # | Group / Industry | Selection Mechanism | Planted Streams & Pattern | Why Returned |
|---|---|---|---|---|
| 1 | General / Electric utility | 2026 holdout RMSE in YAML | Hinge knot 1.15, 5-day overlap window, miles x year rate; sum vs $0 | Rule hands method; recovering generator constants |
| 2 | General / Bank capital (ICAAP) | 2025-2026 holdout RMSE + BIC in YAML | Floating-rate x SOFR vol, 12Q EBITDA drawdown, rolling corr; sum vs $218M | Charter-fixed race; CET1 walk is bookkeeping |
| 3 | General / Public transit BRT | Locked 2026 holdout RMSE in TXT | Competing logit, headway recursion, Weibull hinge, desk-cap NLS; compare 2 sums | 4 planted-form holdout races; corridor tradeoff does not save it |
| 4 | General / Subscription payments | Locked temporal holdout RMSE in MD | Referral elasticity, bi-weekly dunning, logistic ramp, 365-day replay; sum vs $8.75M | Per-stream race + sum; replay tie-out is bookkeeping |
| 5 | General / Manufacturing resin | Lowest BIC + 5-fold CV RMSE (seed 42) in YAML | Asymmetric beta, silo carryover lambda=0.703, grade-mix entropy; compare vs $1.45M | CV/BIC instead of holdout is the same pattern |
| 6 | Energy / Electric utilities | FY2026 holdout RMSE + 1-SE in INI | 5 streams: SAR, Markov switching, ARFIMA, INGARCH-X, GARCH-X; PV rank | Heavy estimators still only recover 5 planted formulas |
| 7 | Energy / HVDC transmission | 2025 holdout RMSE + 1-SE in XML | 5 streams: 9/11/4/3-dekad composite hinges; pair rank under GBP 20M cap | Guessing generator constants; CapEx pair rank is arithmetic |
| 8 | Energy / Natural gas storage | Chronological holdout RMSE in YAML | 4 streams: Arellano-Bond GMM, Heckman FIML, pooled hinge, Bai IFE; highest margin | Real econometric concepts still framed as 4 planted holdout races |
| 9 | Energy / Electric utility winter | Locked 2026 RMSE / Brier in MD/JSON | 4 streams: consecutive-hour/day weather hinges; 8-portfolio cap + cost rank | Same move repeated 4 times with nouns swapped |
| 10 | Finance / Banking CRT | 2026Q4 dollar RMSE in MD charter | 4 streams: 2SLS logit, CES CF, MC waterfall, FirstDiff IV; cap + max margin | Elaborate structural specs recovering 4 planted forms |
| 11 | Finance / Insurance WC run-off | 2024-2025 holdout RMSE / Brier in PDF | 3 streams: code-family + 5-yr mod cycle, 2^k Markov logit, wear spline; PV vs quotes | Contract layers are arithmetic; 3 streams are planted races |
| 12 | Finance / Audit long-term contract | 12-month total absolute error in DOCX | Person learning curve, log-log overhead, PO lateness hinge; EAC vs $9.45M materiality | Swapping RMSE for 12-mo absolute error does not change the move |
| 13 | Health / Public health RSV grant | 2026 holdout MAPE / RMSE in HTML | TSIR susceptible hazard, Hill transfer, 80-min vial replay, fixed GL; sum vs $0 | Shared 4-component scaffold; 2027 shift masked per stream |
| 14 | Health / Hospital finance HRRP | Q4 2025 / FY2026 RMSE / Brier in PDF | Queue replay, HHA rationing spillover, prior-stay logit + CMS shrinkage; rank 24 | Real CMS shrinkage step sits beside 3 planted per-stream races |
| 15 | Public / Elections finance | 2025 recursive RMSE / NLL in YAML | 4 streams: LSTAR, smooth-transition ECM, bilinear term, spatial ARCH; sum vs $82.6M | Advanced nonlinear TS forms still just recovering 4 planted equations |
| 16 | Public / Workforce training | 24-mo holdout MAPE + 1-SE / Brier in TXT | Contact lead + TAA, calendar window, 16-wk UI hinge, 3-mo streak; sum vs balance | Real text extraction still embedded in 4-stream race and sum |
| 17 | Public / Municipal fiscal backstop | **NO holdout rule**; in-sample diagnostic tests (ARCH-LM, Hansen, RESET) | 3 streams: AR(1)-GARCH-t, quadratic ARDL, 2-state HMM; sum rounded to EUR 25M vs EUR 200M | **Critical precedent:** removing holdout rule and using in-sample diagnostics is STILL sent back |
| 18 | Public / Official statistics PPI | 2025 holdout RMSE + 1-SE in XML | 5 accounts: 5 lagged / peer-relative hinge terms; lowest total across M1-M4 | 5 interchangeable planted-hinge slots all pointing to M4 |
| 19 | Public / Urban redevelopment bond | **No temporal holdout**; panel IC_p2 + PPML deviance + 5-fold CV + storm NSE | 3 streams: Bai IFE, Stouffer intervening-opportunities PPML, SCS-CN hydrograph; rank 5 | Technical estimators still planted forms winning resolution-pinned fit criteria |
| 20 | Tech / B2B SaaS pricing | 2026 holdout MAPE / RMSE / Brier in HTML | Graph relay^1.35, LRU stack Hill, sub-workspace logit, fixed GL; sum vs $0 | Shared kit with Ex 21; planted hidden features per stream |
| 21 | Tech / Subscription e-commerce | **No rule in inputs**; holdout Brier contest only in reference answer | Streak Markov chain, 3-day heatwave, overtime hinge, 21-day repeat; sum vs $0 | Reference-only contest + 3 planted-feature races; shared kit with Ex 20 |
| 22 | Tech / Online marketplace RCA | H1 2026 Bernoulli log-loss / Brier in HTML | 3 stages: 28-day search comp, sticker shock, post-booking drop; sum vs $650k | Shared kit with Ex 23; 3 planted trailing-window features |
| 23 | Tech / Consumer fitness RCA | H1 2026 RMSE / Poisson deviance in MD | 3 subsystems: LOO skill mismatch, cohort surge, 2D 16-cell entropy; rank largest | Shared kit with Ex 22; 3 planted constructs + ranking arithmetic |
| 24 | Cloud / Online marketplace capex | 2025 holdout RMSE in HTML/JSON | 4 initiatives: kitchen pool, block-held concurrency, peer halo, cohort saturation; cap $12M | 4 hidden pooled/peer features winning per-initiative holdout races |
| 25 | Cloud / Consumer subscription | 2025-2026 holdout RMSE in TXT | Squared price cliff, witness pair intensity, cross-zone relay cascade; max net EUR | 3 planted combinatorial/knot forms + subtraction |
| 26 | Cloud / Cloud ops SLA insurance | 24-mo dynamic RMSE / Poisson deviance in HTML | 5 streams: marked Hawkes, metro Gaussian mixture, log-logistic DDoS, deploy rate, backend logit | 5 per-stream holdout races summed against $39.20M attachment band |
| 27 | Survey / NHES methodology | **NO contest at all**; identification arguments + real NHES:2019 accuracy gate | Real NHES microdata drops P1/P2; **3 generated cost streams** (reactive lag logit, 4-col blocking key, 90-slot LOO-JIVE) decide P4 vs P3 | **Critical precedent:** real public microdata as a side gate does NOT save a task whose deciding call comes from generated streams with planted identification steps |
