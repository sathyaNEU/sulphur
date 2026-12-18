## Tags

Domain: Product Analytics (Feature adoption and diffusion modeling)
Analysis type: Forecasting and predictive modeling

## Final Recommendation

Set Vervain Collaborative Cloud's FY2027 Product Ops free-tier monthly allowance for Canvas Automate at Dial-240, rejecting Dial-160, Dial-320, and Dial-400. At Dial-240 with Data Engineering fixed at its dedicated 600 monthly run tier, 4,894 of the 10,000 eligible multi-department workspaces adopt Canvas Automate across both teams (compared with 3,797 at Dial-160, 5,626 at Dial-320, and 6,144 at Dial-400). Among active dual-team adopters, 82.96% convert to the CAD 150 per month Unlimited Automation Pack at Dial-240 (versus 90.03% at Dial-160, 73.29% at Dial-320, and 61.45% at Dial-400). Paid accounts upgrading under Dial-240 deliver a 1.1653x 12-month revenue-accrual billed-seat expansion multiplier (versus 1.0975x at Dial-160, 1.0160x at Dial-320, and 0.8703x at Dial-400).

## Supplementary Questions

### fy2027_allowance_dial_forecast.csv

A four-row billing-configuration CSV listing each candidate Product Ops monthly allowance tier alongside its committed FY2027 dual-team adopter forecast, flat-pack upgrade conversion rate, paid-year billed-seat expansion multiplier, annual free-tier compute cost, forecasted net incremental recurring margin, and recommendation flag.

1. Committed FY2027 active dual-team adopting workspaces out of 10,000 eligible multi-department workspaces (Data Engineering fixed at 600 monthly runs):
   a. Dial-160: 3,797 workspaces (band 3,683 to 3,912).
   b. Dial-240: 4,894 workspaces (band 4,747 to 5,042).
   c. Dial-320: 5,626 workspaces (band 5,456 to 5,795).
   d. Dial-400: 6,144 workspaces (band 5,959 to 6,329).

2. Committed FY2027 paid Unlimited Automation Pack upgrade conversion rates among active dual-team adopters (CAD 150 per month flat pack):
   a. Dial-160: 90.03% (band 87.33% to 92.73%).
   b. Dial-240: 82.96% (band 80.47% to 85.44%).
   c. Dial-320: 73.29% (band 71.09% to 75.49%).
   d. Dial-400: 61.45% (band 59.60% to 63.29%).

3. Committed FY2027 paid-year 12-month revenue-accrual billed-seat expansion multipliers:
   a. Dial-160: 1.0975x (band 1.065x to 1.130x).
   b. Dial-240: 1.1653x (band 1.130x to 1.200x).
   c. Dial-320: 1.0160x (band 0.986x to 1.046x).
   d. Dial-400: 0.8703x (band 0.844x to 0.896x).

### fy2027_canvas_automate_rollout_model.xlsx

A five-sheet launch-review workbook (`Executive_Summary`, `Dual_Team_Adoption`, `Flat_Pack_Conversion`, `Paid_Seat_Expansion`, and `Rollout_Margin_Model`) holding the Dial-240 recommendation on the opening sheet, the committed tier forecasts and structural parameter schedules on each analytical tab, and live Excel formulas assembling FY2027 net incremental recurring margin across all four candidate dials.

## Step-by-Step

### Independent step 1: FY2027 active dual-team adopting workspaces under decoupled Product Ops allowance caps

1. Joined all 12,000 historical unified-quota rollout records in `dept_adoption_rollout_history.tsv` to Product Ops CRM readiness scores in `ops_connector_profiles.csv` and Data Engineering CI workload indices in `eng_ci_telemetry.ndjson` on `workspace_id`, setting aside unrelated SSO latency (`workspace_sso_login_latency.ndjson`) and support SLA (`support_ticket_sla_rollups.xlsx`) operational files.
2. Tested whether cross-department adoption reflects only shared workspace shocks by fitting a standard seemingly unrelated bivariate probit (`d1 = d2 = 0`), which forecasts 2,564 dual-team adopters at Dial-160 and 3,923 at Dial-240 (or 2,458 and 3,745 under direct interpolation of historical unified-quota adoption rates). Checking the excluded Data Engineering CI index against Product Ops adoption rules that shortcut out: workspaces in the top quartile of `eng_ci_repo_index` show a +32.23 pp higher Product Ops adoption rate than workspaces in the bottom quartile, whereas bivariate probit predicts -0.32 pp and loses 913.7 points of joint four-cell log-likelihood.
3. Estimated the 10-parameter Tamer four-region simultaneous binary-game equilibrium maximum likelihood model over the joint `(ops_adopted, eng_adopted)` outcomes using department-exclusive readiness scores (`ops_crm_readiness_score` for Product Ops and `eng_ci_repo_index` for Data Engineering) with 16-node Gauss-Legendre Plackett quadrature for bivariate normal probabilities, recovering `b10 = -1.7942`, `b11 = 0.8949`, `g1 = 1.3668`, `b20 = -0.6246`, `b21 = 0.9515`, `g2 = 0.9596`, strategic spillovers `d1 = 2.0971` and `d2 = 1.3663`, workspace error correlation `rho = 0.3346`, and high-equilibrium selection probability `lam = 0.3251` (strictly positive-definite Hessian minimum eigenvalue 27.09, reproducing a +31.91 pp cross-department quartile lift).
4. Evaluated equilibrium joint dual-team adoption probability `P(ops_adopted = 1, eng_adopted = 1)` across all 10,000 eligible workspaces in `fy2027_target_workspace_roster.csv` with Data Engineering fixed at 600 monthly runs per `FY2027_Canvas_Automate_Commercial_Brief.pdf` and Product Ops set to 160, 240, 320, and 400 monthly runs.
5. Result: FY2027 active dual-team adopting workspaces: Dial-160 3,797 (band 3,683 to 3,912), Dial-240 4,894 (band 4,747 to 5,042), Dial-320 5,626 (band 5,456 to 5,795), and Dial-400 6,144 (band 5,959 to 6,329).

### Independent step 2: FY2027 paid Unlimited Automation Pack upgrade conversion rates

1. Joined all 28,800 workspace-month rows across 1,800 workspaces and 16 months in `metered_automation_billing.csv` to each account's legacy contract schedule in `legacy_rate_cards.xlsx` (`Legacy_Metered_Plans`), dividing annual-cadence `included_runs_stated` by 12 to obtain monthly legacy caps and translating USD overage tariffs at the corporate 1.36 CAD per USD rate filed on `FX_and_FY2027_Rates` per `FY2027_Canvas_Automate_Commercial_Brief.pdf`.
2. Evaluated raw empirical exceedance `P(runs > q)` across metered workspace-months, which implies 99.20% conversion at Dial-160, 97.99% at Dial-240, 95.25% at Dial-320, and 90.30% at Dial-400, alongside a variance-stripped reduced-form panel regression plugged into the surplus cutoff, which yields 98.62%, 96.29%, 91.44%, and 82.93%. Stratifying workspace mean runs around each account's legacy contract cap refutes both shortcuts: 40.89% of workspaces cluster within plus or minus 45 runs of their own contract cap versus 12.33% expected under a smooth Gaussian distribution (3.3x kink-band density excess), causing reduced-form panel regression to suffer 2.9x slope attenuation (`gamma = 190.4` versus 560.2).
3. Maximized the exact Burtless-Hausman three-piece two-error smeared-kink panel log-likelihood separating transitory monthly workload noise (`sig_eps = 140.64` runs per month) from permanent cross-workspace unconstrained demand (`mu_eta = 880.31` runs per month, `sig_eta = 241.89` runs per month) and linear price responsiveness (`gamma = 560.15` runs per CAD per run; strictly positive-definite Hessian minimum eigenvalue 0.0114).
4. Applied the commercial brief's rational willingness-to-pay conversion definition (`FY2027_Canvas_Automate_Commercial_Brief.pdf`) under the CAD 150 per month Unlimited Automation Pack, integrating `P(eta > q + sqrt(2 * gamma * 150))` with surplus shift `409.9` runs per month over the recovered latent demand distribution at each candidate allowance `q`.
5. Result: FY2027 paid Unlimited Automation Pack upgrade conversion rates: Dial-160 90.03% (band 87.33% to 92.73%), Dial-240 82.96% (band 80.47% to 85.44%), Dial-320 73.29% (band 71.09% to 75.49%), and Dial-400 61.45% (band 59.60% to 63.29%).

### Independent step 3: FY2027 paid-year billed-seat expansion multipliers

1. Filtered `paid_seat_amendment_ledger.csv` to active quarter-close revenue-operations records (`record_state = active`, excluding superseded mid-quarter booking entries per `FY2027_Canvas_Automate_Commercial_Brief.pdf`), deriving log seat jumps `ln(new_seats / prev_seats)` across all 16,000 completed inter-amendment spells with mean spell duration `8.76817` months, expansion share `0.6215`, mean expansion log seat jump `Delta_U = 0.29982`, and mean contraction log seat jump `Delta_L = 0.23988`, and filtered `onboarding_utilization_benchmarks.json` to active quarter-end audits (2,400 active audits across the four historical pilot allowance cohorts) to obtain post-upgrade entry log-utilization gaps `z0(Dial-160) = +0.0484`, `z0(Dial-240) = +0.1189`, `z0(Dial-320) = -0.0507`, and `z0(Dial-400) = -0.2083`.
2. Tested flat historical 12-month net seat expansion from a reset-zero baseline (`1.0567x` across all four tiers) and a memoryless competing-risks continuous-time Markov chain with linear utilization adjustment (`1.1051x`, `1.1131x`, `1.0938x`, and `1.0763x`). The historical waiting-time distribution rules out memoryless survival models: empirical inter-amendment waiting times exhibit a sub-exponential coefficient of variation of `0.8098`, matching the zero-free-parameter two-sided drifted Brownian first-passage prediction of `0.8022` and rejecting exponential hazard models (`1.0000`).
3. Inverted the exact two-sided `(S, s)` inaction-band Brownian scale parameter `theta = 2.70031` from the expansion probability `p_U = 0.6215` and band widths `(Delta_U, Delta_L)`, then recovered monthly utilization drift `mu = 0.01090` and volatility `sigma = 0.08984` from mean first-passage duration `8.76817` months.
4. Propagated the expected billed-seat multiple from each tier's onboarding entry gap `z0(q)` across months 0 through 12 by solving the Crank-Nicolson Kolmogorov backward renewal PDE (`201` spatial nodes by `240` time steps) with reset boundary conditions `v(t, +Delta_U) = exp(Delta_U) * v(t, 0)` and `v(t, -Delta_L) = exp(-Delta_L) * v(t, 0)` and taking the 12-month revenue-accrual time average per `FY2027_Canvas_Automate_Commercial_Brief.pdf`.
5. Result: FY2027 paid-year billed-seat expansion multipliers: Dial-160 1.0975x (band 1.065x to 1.130x), Dial-240 1.1653x (band 1.130x to 1.200x), Dial-320 1.0160x (band 0.986x to 1.046x), and Dial-400 0.8703x (band 0.844x to 0.896x).

### Combine

Applying the pinned commercial margin identity in `FY2027_Canvas_Automate_Commercial_Brief.pdf` and `legacy_rate_cards.xlsx` (`FX_and_FY2027_Rates`), `V(q) = A_2027(q) * [p_pay(q) * 1,800 * M_exp(q) - 0.40 * q] / 1,000,000`, with annual free-tier compute costs of CAD 64.00, CAD 96.00, CAD 128.00, and CAD 160.00 per adopting workspace-year across the four tiers yields forecasted FY2027 net incremental recurring margins of CAD 6.511M for Dial-160, CAD 8.046M for Dial-240, CAD 6.821M for Dial-320, and CAD 4.931M for Dial-400. Dial-240 ranks first with a CAD 1.225M lead over runner-up Dial-320 because lifting Data Engineering to 600 runs per month sustains strong dual-team adoption at 240 runs, flat-pack consumer surplus remains high (82.96% conversion) before higher free caps cannibalize paid upgrades, and positive onboarding utilization (+0.1189) drives strong paid-year seat expansion (1.1653x) rather than the contraction observed at Dial-400 (0.8703x). Standard shortcut combinations miss these three structural effects and mistakenly shift the leader to Dial-400 (CAD 8.784M under bivariate probit, raw exceedance, and flat historical retention) or Dial-320 (CAD 8.829M under two-stage IV-probit, reduced-form panel regression, and memoryless CTMC).

## Alternative Answers / Paths

Valid routes:
1. Using 24-node Gauss-Legendre Plackett quadrature instead of 16-node quadrature in the simultaneous binary-game MLE produces 4,894 active dual-team adopters at Dial-240 and confirms Dial-240 at CAD 8.046M.
2. Adding light L2 regularization (penalty 0.05) or trimming extreme readiness-score covariates beyond absolute value 3.2 (about 2.55 standard deviations) in the simultaneous adoption MLE yields 4,894 and 4,905 dual-team adopters at Dial-240 respectively, both inside the 4,747 to 5,042 band and confirming Dial-240.
3. Evaluating decoupled FY2027 dual-team adoption over the empirical historical covariate distribution rather than the target roster yields 4,838 adopters at Dial-240, inside band and confirming Dial-240.
4. Estimating the smeared-kink metered-tariff likelihood via two-step within-workspace variance estimation (`sig_eps` fixed before maximizing over `mu_eta`, `sig_eta`, and `gamma`) or trimming 0.5% workspace-mean tails yields 82.95% and 84.58% flat-pack conversion at Dial-240 respectively, both inside the 80.47% to 85.44% band and confirming Dial-240.
5. Restricting the metered billing panel to a 14-month estimation window yields 83.07% flat-pack conversion at Dial-240, inside band and confirming Dial-240.
6. Solving the two-sided `(S, s)` renewal PDE on a finer `301` by `360` grid, using median rather than mean amendment jump sizes, or trimming waiting times at the 99.5th percentile yields 1.1653x, 1.1653x, and 1.1680x seat expansion multipliers at Dial-240 respectively, all inside the 1.130x to 1.200x band and confirming Dial-240.

Tempting wrong approaches:
1. Fitting a seemingly unrelated bivariate probit (`d1 = d2 = 0`) to dual-team adoption (3,923 adopters at Dial-240), using raw empirical metered-run exceedance for flat-pack conversion (97.99% at Dial-240, 90.30% at Dial-400), and applying flat historical 12-month net seat retention (1.0567x across all tiers) produces a top net margin of CAD 8.784M at Dial-400 (versus CAD 6.936M at Dial-240) and wrongly recommends Dial-400. This approach is ruled out by three independent historical data checks: bivariate probit predicts a -0.32 pp cross-department quartile lift against the empirical +32.23 pp lift (losing 913.7 log-likelihood points), raw exceedance ignores the 40.89% versus 12.33% kink-band clustering and the commercial brief's CAD 150 willingness-to-pay surplus rule, and flat retention ignores the dial-specific onboarding utilization audits and sub-exponential waiting-time CV (0.8098 versus 1.0000).
2. Running two-stage Rivers-Vuong control-function IV-probit for dual-team adoption (4,515 adopters at Dial-240), plugging variance-stripped reduced-form panel regression (`gamma = 190.4`) into the surplus cutoff (96.29% at Dial-240, 82.93% at Dial-400), and fitting a memoryless competing-risks CTMC to seat amendments (1.1131x at Dial-240, 1.0763x at Dial-400) produces a top net margin of CAD 8.829M at Dial-320 (versus CAD 8.277M at Dial-240) and wrongly recommends Dial-320. This approach is ruled out by standard econometric identification and three empirical data checks: two-stage control-function IV-probit is incoherent in a simultaneous binary game with multiple equilibria, reduced-form panel demand regression suffers 2.9x attenuation from the 3.3x kink-band mass excess (`190.4` versus `560.2`), and memoryless CTMC imposes an exponential waiting-time CV of 1.0000 refuted by the empirical 0.8098 dispersion and two-sided contraction barrier.
