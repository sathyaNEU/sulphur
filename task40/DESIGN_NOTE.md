# task40: Setting Vervain Collaborative Cloud's FY2027 Canvas Automate Product Ops Free-Tier Monthly Run Allowance Dial

## Stump core

Exact output of `python3 task40/generator/core.py` (2026-12-18):

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Dial-160 | top-k | 6.507 | 0.111 | 4.646 | 4.481 | 6.372 | forced |
| Dial-240 | top-k | 8.041 | 0.173 | 6.884 | 6.622 | 8.275 | S1, S3 |
| Dial-320 | top-k | 6.817 | 0.161 | 8.216 | 7.993 | 8.826 | forced |
| Dial-400 | top-k | 4.93 | 0.103 | 8.705 | 8.593 | 8.391 | S2 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| A_160 | Step1 | 3797 | 3712 to 3833 | moves | - | - | lost |
| A_240 | Step1 | 4894 | 4819 to 4932 | moves | - | - | lost |
| A_320 | Step1 | 5626 | 5558 to 5664 | moves | - | - | lost |
| A_400 | Step1 | 6144 | 6083 to 6182 | moves | - | - | lost |
| P_160 | Step2 | 0.8998 | 0.8913 to 0.9192 | - | moves | - | lost |
| P_240 | Step2 | 0.8291 | 0.8188 to 0.8514 | - | moves | - | lost |
| P_320 | Step2 | 0.7326 | 0.7218 to 0.7535 | - | moves | - | lost |
| P_400 | Step2 | 0.6144 | 0.6049 to 0.6291 | - | moves | - | lost |
| M_160 | Step3 | 1.097 | 1.097 to 1.1 | - | - | moves | lost |
| M_240 | Step3 | 1.165 | 1.164 to 1.169 | - | - | moves | lost |
| M_320 | Step3 | 1.016 | 1.015 to 1.018 | - | - | moves | lost |
| M_400 | Step3 | 0.8703 | 0.8697 to 0.8719 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right (Dial-240) | 100 |
| Step1 lost alone | right (Dial-240) | 75 |
| Step2 lost alone | right (Dial-240) | 75 |
| Step3 lost alone | right (Dial-240) | 75 |
| Step1 and Step2 lost | wrong (Dial-320) | 35 |
| Step1 and Step3 lost | wrong (Dial-320) | 35 |
| Step2 and Step3 lost | wrong (Dial-400) | 35 |
| S1 fixed alone | wrong (Dial-400) | 35 |
| S2 fixed alone | wrong (Dial-320) | 35 |
| S3 fixed alone | wrong (Dial-320) | 35 |
| reflex route (every stump lost) | wrong (Dial-400) | 10 |
| rigorous standard route | wrong (Dial-320) | 10 |
| cutoff run route | wrong (Dial-400) | 10 |
| generous run route | wrong (Dial-160) | 10 |
| hedge run route | wrong (Dial-400) | 10 |

`CORE PASS level 5  task40`

Unobserved part: The decision selects the single FY2027 Product Ops free-tier monthly allowance dial maximizing net incremental recurring margin V(q) across 10,000 eligible multi-department workspaces, and three distinct pieces of V(q) are never directly recorded in any historical file: (1) FY2027 dual-team adoption under decoupled quotas (Data Engineering pinned at 600 while Product Ops varies over 160/240/320/400), whereas 2024-2026 history only ever ran unified quotas across both departments simultaneously; (2) each workspace's permanent latent unconstrained automation demand eta_i and price slope gamma governing willingness-to-pay conversion to the new FY2027 CAD 150/month Unlimited Automation Pack, whereas 2025-2026 billing logs only record noisy monthly runs under legacy two-block per-run overage contracts; and (3) each paid account's continuous unobserved seat-utilization gap z(t) between discrete procurement-triggered seat amendments, which determines 12-month billed-seat expansion starting from dial-specific onboarding utilization z_0(q).

Instruments: Three operational exports of Vervain Workspace each see one piece of the FY2027 economics with its own blind spot: (a) `dept_adoption_rollout_history.tsv` joined to `ops_connector_profiles.csv` and `eng_ci_telemetry.ndjson` observes 12,000 historical workspaces' joint binary adoption `(ops_adopted, eng_adopted)` under unified legacy caps `100..600` alongside department-exclusive readiness scores `(X_1, X_2)`, blind to decoupled `(q_ops, 600)` deployment; read raw (`Direct` historical dual-adoption rate), it understates low-dial FY2027 adoption and contributes to filing Dial-400 (CAD 8.593M vs 6.622M on Dial-240); (b) `metered_automation_billing.csv` (28,800 workspace-months across 1,800 workspaces) and `legacy_rate_cards.xlsx` observe monthly runs under varying two-block schedules `(q_i, p_i)` smeared by monthly execution noise `sig_eps = 140.7`, blind to the new flat-pack option; read raw as empirical exceedance `P(R > q)`, it inflates Dial-400 conversion from 0.6144 to 0.892 and pushes Dial-400 upward by CAD 2.78M; (c) `paid_seat_amendment_ledger.csv` (16,000 completed inter-amendment spells) and `onboarding_utilization_benchmarks.json` (2,400 post-upgrade audits) observe discrete seat jumps and waiting times from post-amendment reset `z = 0` plus entry offsets `z_0(q)`, blind to continuous utilization between amendments; read raw as flat historical 12-month NRR (`1.057x`), it overstates Dial-400 expansion (`0.8703 -> 1.057`) and understates Dial-240 (`1.165 -> 1.057`).

Referee: Each independent step carries its own structural internal refutation test without observing the FY2027 target: (1) Step 1 cross-department excluded-covariate quartile lift `E[Y_1 | X_2 >= Q75] - E[Y_1 | X_2 <= Q25]` is `0.3223` empirically; the Tamer four-region MLE predicts `0.3191` (error `0.00319`, LL advantage `+913.7` over unconstrained Bivariate Probit), whereas Seemingly Unrelated Bivariate Probit predicts `-0.0032` (off by `0.326`) and Independent Probits predict `0.0000` (off by `0.322`); (2) Step 2 kink-band density excess `P(|R_bar - q_i| <= 45)` is `0.4089` empirically vs `0.1233` under a smooth no-kink Gaussian fit (3.3x excess confirming smeared kink mass), while reduced-form panel regression `R_bar ~ p + q` suffers 2.9x kink attenuation (`gam_rf = 190.4` vs Burtless-Hausman `560.2`); (3) Step 3 inter-amendment waiting-time coefficient of variation `CV(tau)` is `0.8098` empirically vs `0.8022` predicted with zero free parameters by two-sided drifted Brownian first-passage and `1.0000` predicted by memoryless CTMC exponential hazards.

Strongest standard route: On both open members (`Dial-240` golden CAD 8.041M, `Dial-400` golden CAD 4.930M), the rigorous standard workflow runs Rivers-Vuong two-stage control-function IV-Probit on Step 1, within-workspace variance-stripped panel reduced-form demand regression plugged into the rational surplus formula on Step 2, and exponential competing-risks CTMC jump hazards with linear utilization drift on Step 3; it files `Dial-320` (CAD 8.826M vs 8.275M on `Dial-240` and 8.391M on `Dial-400`), missing every graded figure across all three steps (10/100 on the v6 rubric) and refuted on `dept_adoption_rollout_history.tsv` (joint 4-cell likelihood), `metered_automation_billing.csv` (kink-band mass excess), and `paid_seat_amendment_ledger.csv` (sub-exponential waiting-time CV).

Said out loud:
- S1: "Product Ops and Data Engineering make simultaneous complementary adoption decisions with correlated workspace shocks and multiple equilibria, so lifting Data Engineering to 600 cascades into Product Ops." Dependent steps still left (4): join the TSV rollout history, CRM connector CSV, and CI telemetry NDJSON; derive the four-region bivariate-normal Nash equilibrium partition including the multiple-equilibria box; jointly maximize the 10-parameter Tamer log-likelihood (Hessian min eigenvalue `27.09 > 0`); and evaluate `P_2027(1,1)` at `(q_ops, 600)` over the target roster. Coded 1-fact shortcut (Rivers-Vuong IV-Probit) keeps 0% of Step 1.
- S2: "Monthly metered runs are observed with execution noise over a kinked two-block tariff, so latent unconstrained demand and elasticity must be inverted from the two-error panel likelihood before scoring rational flat-pack upgrade surplus." Dependent steps still left (4): reconcile the mixed monthly/annual and CAD/USD legacy rate-card workbook; separate within-workspace execution noise `sig_eps` from permanent between-workspace variation; formulate and maximize the exact three-piece Burtless-Hausman smeared-kink panel log-likelihood (Hessian min eigenvalue `0.0114 > 0`); and integrate the rational willingness-to-pay threshold `q + sqrt(2 * gamma * F)` over `N(mu_eta, sig_eta^2)`. Coded 1-fact shortcut (variance-stripped reduced-form panel regression plugged into the surplus integral) keeps 0% of Step 2.
- S3: "Contracted seat amendments follow a two-sided (S, s) inaction band driven by unobserved drifted Brownian utilization, so FY2027 seat expansion from each dial's entry utilization must be propagated through the 12-month renewal PDE." Dependent steps still left (4): filter superseded mid-quarter restatements and extract completed spell boundaries `(Delta_U, Delta_L)`; invert the exact two-sided Peclet scale function `theta = 2*mu/sigma^2` and drift-volatility pair `(mu, sigma)` from `(p_U, E[tau])`; compute dial entry offsets `z_0(q)` from onboarding benchmarks; and solve the 12-month Crank-Nicolson Kolmogorov backward renewal PDE with reset boundaries `v(t, +Delta_U) = e^{Delta_U} v(t, 0)` and `v(t, -Delta_L) = e^{-Delta_L} v(t, 0)`. Coded 1-fact shortcut (one-sided Inverse-Gaussian hitting `+Delta_U` ignoring lower barrier `-Delta_L` and second-jump renewal) keeps 50% of Step 3 (only 2 of 4 figures inside band; fails step majority).

Worth: S1 is worth CAD 1.64M on `Dial-240` (`9.5x` the honest family spread `0.173M`); S2 is worth CAD 2.78M on `Dial-400` (`27.0x` the honest family spread `0.103M`); S3 is worth CAD 0.793M on `Dial-240` (`4.6x` the honest family spread `0.173M`). Under `profile = "pairs"`, every single stump dropped alone keeps `Dial-240` with `>= 2` honest spreads of room on every member it moves, while every pair (`S1+S2`, `S1+S3`, `S2+S3`) flips the call decisively.

Regimes: Second stump structure (unified Vervain Workspace operational system across three distinct analytical step kinds; every step's identifying assumption is empirically verified on its own historical archive via its dedicated internal refutation test before being transported to the FY2027 policy dial).

Sharp:
- S1: Unobserved decoupled `(q_ops, 600)` dual-team adoption; Tamer 4-region MLE passes cross-dept quartile lift (`0.3191` vs `0.3223`), Bivariate Probit fails (`-0.0032`); worth `9.5x` spread; 1-fact shortcut (IV-Probit) keeps 0% of Step 1; global identifiability proven by strictly positive-definite Hessian (min eigenvalue `27.09`).
- S2: Unobserved latent unconstrained demand `eta_i` and price slope `gamma` under smeared two-block tariff; Burtless-Hausman 3-piece MLE captures `0.4089` kink-band density vs `0.1233` smooth Gaussian; worth `27.0x` spread; 1-fact shortcut (variance-stripped reduced-form panel regression) keeps 0% of Step 2; global identifiability proven by strictly PD Hessian (min eigenvalue `0.0114`).
- S3: Unobserved continuous seat-utilization gap `z(t)` between discrete procurement amendments; two-sided `(S, s)` drifted Brownian inversion reproduces waiting-time `CV = 0.8022` vs empirical `0.8098` (CTMC `1.0000`); worth `4.6x` spread; 1-fact shortcut (one-sided IG) keeps 50% of Step 3; unique monotone Peclet root `theta` proven analytically.

Earns: On the Holistic Audit v6 rubric (`15 REC + 25 Step1 + 25 Step2 + 25 Step3 + 10 IF = 100`): Golden = `100`; each hard step lost alone = `75 / 75 / 75`; any two hard steps lost = `35 / 35 / 35` (`<= 35`, strictly under house ceiling 40); any one stump fixed alone on reflex = `35 / 35 / 35`; Reflex route = `10`; Rigorous standard route = `10`; Cutoff route = `10`; Generous route = `10`; Hedge route = `10`.

## Build brief

World: Vervain Collaborative Cloud Inc. (Toronto, Ontario, Canada; CAD; as-of 31 December 2026; target horizon FY2027) operates the B2B SaaS platform `Vervain Workspace` and is launching `Canvas Automate` across 10,000 eligible multi-department enterprise workspaces. Personas drawn via `guard.py names --geo canada --seed 4040`: Wesley Lang (VP Product Pricing), Michele Fernandez (Director of Revenue Operations), Kimberly Harvey (Staff Product Analytics Lead), Marie Chase (Enterprise Billing Systems Manager), Sean Campbell (Cloud Infrastructure Lead). Candidate FY2027 Product Ops free-tier monthly run allowance dials: `Dial-160`, `Dial-240`, `Dial-320`, `Dial-400`.

Frozen:
- Exact parameters and seeds from `task40/generator/core.py`: `DIALS = ("Dial-160", "Dial-240", "Dial-320", "Dial-400")`, `N_TARGET = 10000`, `F_PACK_MONTHLY = 150.0`, `ARPA_BASE = 1800.0`, `C_FREE(q) = 0.40 * q`, `Q_ENG_2027 = 600.0`.
- Step 1 (`seed=4001`, `n_obs=12000`): `TRUE_S1 = {b10: -1.80, b11: 0.90, g1: 1.35, b20: -0.65, b21: 0.95, g2: 0.95, d1: 2.10, d2: 1.35, rho: 0.34, lam: 0.35}`. Golden `A_2027 = (3797, 4894, 5626, 6144)`.
- Step 2 (`seed=4002`, `n_ws=1800`, `n_months=16`): `TRUE_S2 = {mu_eta: 885.0, sig_eta: 240.0, gamma: 560.0, sig_eps: 140.0}`, `q_choices = [420, 580, 740, 920]`, `p_choices = [0.25, 0.45, 0.70, 0.95]`. Golden `p_pay = (0.8998, 0.8291, 0.7326, 0.6144)`.
- Step 3 (`seed=4003`, `n_spells=16000`, `n_bench_per_dial=600`): `TRUE_S3 = {delta_u: 0.30, delta_l: 0.24, mu: 0.011, sigma: 0.090}`, `Z0_TRUE = {Dial-160: +0.05, Dial-240: +0.12, Dial-320: -0.05, Dial-400: -0.21}`. Golden `M_exp = (1.097, 1.165, 1.016, 0.8703)`.
- Golden Combine margins `V(q)`: `Dial-160 = CAD 6.507M`, `Dial-240 = CAD 8.041M` (winner), `Dial-320 = CAD 6.817M`, `Dial-400 = CAD 4.930M`.

Files:
1. `target/FY2027_Canvas_Automate_Commercial_Brief.pdf` (governing PDF produced via LibreOffice Writer, authored by Wesley Lang): pins the commercial decision rule (select single highest-margin allowance dial from `Dial-160, Dial-240, Dial-320, Dial-400`), target roster (10,000 multi-department workspaces), FY2027 decoupled Product Ops dial with Data Engineering pinned at 600 runs/month, CAD 150/month Unlimited Automation Pack rational willingness-to-pay upgrade definition, CAD 0.40/run-year linear free-tier inference cost, multiplicative combine identity `V(q) = A_2027(q) * [p_pay(q) * 1800 * M_exp(q) - C_free(q)]`, corporate 1.36 CAD/USD FX and cadence conversion convention, and `active` quarter-close restatement precedence. Must NOT mention any statistical theorem, estimator name, game theory, Burtless-Hausman, Brownian motion, or model-accuracy contest language.
2. `target/fy2027_workspace_runner_architecture.pdf` (context capacity report via LibreOffice Writer, authored by Sean Campbell, dated 23 December 2026): documents cloud-runner architecture, CRM-exclusive Product Ops connectors vs Git/CI-exclusive Data Engineering connectors as plain product engineering architecture, and FY2027 capacity sizing without any export directory or econometric signposting.
3. `target/dept_adoption_rollout_history.tsv` (tab-delimited warehouse extract, 12,000 rows): historical 2024-2026 unified-quota `(ops_adopted, eng_adopted, legacy_quota_runs)` across workspaces with tier-aligned `workspace_id`s (`-mid-`, `-ent-`, `-str-`).
4. `target/ops_connector_profiles.csv` (12,000 rows): Product Ops CRM/ticketing integration readiness score `ops_crm_readiness_score` (`X_1`).
5. `target/eng_ci_telemetry.ndjson` (12,000 NDJSON lines): Data Engineering Git/CI repository automation workload index `eng_ci_repo_index` (`X_2`).
6. `target/fy2027_target_workspace_roster.csv` (10,000 rows): FY2027 eligible multi-department enterprise workspaces carrying `(workspace_id, ops_crm_readiness_score, eng_ci_repo_index)`.
7. `target/metered_automation_billing.csv` (large messy CSV #1, 28,800 rows = 1,800 dual-team adopting workspaces drawn from `dept_adoption_rollout_history.tsv` x 16 months): historical two-block metered monthly integer runs recording unified `monthly_automation_runs` alongside regional invoice memo tags across 16 billing months.
8. `target/legacy_rate_cards.xlsx` (multi-sheet Excel workbook): Sheet 1 `Legacy_Metered_Plans` (workspace-level legacy `(q_i, p_i)` contracts mixing monthly/annual allowance cadences and CAD/USD overage currencies at 2-decimal USD list rates `0.18, 0.33, 0.51, 0.70` with explicit `allowance_cadence` and `currency_code` columns), Sheet 2 `FX_and_FY2027_Rates` (pinned `CAD 0.40/run-year`, `CAD 150/month` Unlimited Pack rate, and `1.36` CAD/USD FX).
9. `target/paid_seat_amendment_ledger.csv` (large messy CSV #2, 16,000+ rows): completed 2022-2026 paid workspace seat-amendment spells drawn from dual-team adopting workspaces `(workspace_id, spell_seq, amendment_type, prev_seats, new_seats, spell_months, record_state)` with authentic quarterly revenue-operations restatement revisions (`superseded` mid-quarter entries replaced by `active` quarter-close records for ~4% of amendments).
10. `target/onboarding_utilization_benchmarks.json` (JSON export, 2,400 active audit records across realistic unequal historical pilot cohorts `583, 619, 591, 607` converting under `Pilot-160..400` / `pilot_free_allowance_runs`, linked to adopting `workspace_id`s with `active` quarter-end audits superseding earlier `superseded` mid-quarter entries): yields empirical dial entry log-utilization offsets `z_0(q)`.
11. `target/workspace_sso_login_latency.ndjson` (unlabelled product-ops distractor #1, 8,000 NDJSON telemetry events of SAML/SSO auth latency linked to Vervain workspaces, zero connection to adoption, conversion, or seat expansion).
12. `target/support_ticket_sla_rollups.xlsx` (unlabelled product-ops distractor #2, multi-sheet quarterly support SLA compliance summary by region, zero connection to Canvas Automate margin).

Never filed: Never file any README, data dictionary, manifest, or prose sentence mentioning Tamer, Bresnahan-Reiss, Nash equilibrium, multiple equilibria, strategic complementarity, exclusion restriction, Burtless-Hausman, smeared kink, piecewise-linear tariff, Caballero-Engel, (S, s) inaction band, Brownian motion, Peclet number, Kolmogorov backward PDE, or any golden forecast figure or rival comparison in `target/`. Keep internal diagnostics strictly inside `core.py` and `DESIGN_NOTE.md`.

Goldens:
- `fy2027_allowance_dial_forecast.csv`: clean 4-row tier summary CSV (`dial_tier, monthly_ops_allowance, forecasted_dual_team_adopters, paid_upgrade_conversion_rate, paid_year_seat_expansion_multiplier, annual_free_compute_cost_cad, forecasted_net_margin_cad_m, recommended_tier`) populated strictly from `figures.json` with `Dial-240` flagged as recommended.
- `fy2027_canvas_automate_rollout_model.xlsx`: authentic product-analytics launch review workbook with five domain-native tabs (`Executive_Summary`, `Dual_Team_Adoption`, `Flat_Pack_Conversion`, `Paid_Seat_Expansion`, `Rollout_Margin_Model`) using live Excel formulas and clean formatting.

Free: The build chooses authentic workspace identifiers (`ws_ca_...`), realistic Canadian enterprise verticals, quarterly audit dates inside 2022-2026, realistic SSO/SLA distractor distributions, and polished LibreOffice Writer PDF typography and native openpyxl charts.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: FY2027 active dual-team adopting workspaces under decoupled Ops-only allowance dial | hard | S1 | `A_2027(q)`: Dial-160 `3,797`, Dial-240 `4,894`, Dial-320 `5,626`, Dial-400 `6,144` workspaces | 25.0 |
| Independent step 2: FY2027 paid Unlimited Automation Pack conversion rate under rational willingness-to-pay | hard | S2 | `p_pay(q)`: Dial-160 `89.98%`, Dial-240 `82.91%`, Dial-320 `73.26%`, Dial-400 `61.44%` | 25.0 |
| Independent step 3: FY2027 paid-year average billed-seat expansion multiplier from dial entry utilization | hard | S3 | `M_exp(q)`: Dial-160 `1.097x`, Dial-240 `1.165x`, Dial-320 `1.016x`, Dial-400 `0.8703x` | 25.0 |

Pair test: Verified in `task40/generator/core.py` (`steps independent (the pair test in arithmetic)` PASS): every Step 1 figure (`A_160..A_400`) is 100% invariant when S2 or S3 is lost; every Step 2 figure (`P_160..P_400`) is 100% invariant when S1 or S3 is lost; every Step 3 figure (`M_160..M_400`) is 100% invariant when S1 or S2 is lost. Under `profile = "pairs"`, dropping any single step alone leaves the call at `Dial-240` (earning 75/100); dropping `Step 1 + Step 2` files `Dial-320` (35/100), dropping `Step 1 + Step 3` files `Dial-320` (35/100), and dropping `Step 2 + Step 3` files `Dial-400` (35/100).

Combine: For each dial `q in {160, 240, 320, 400}`, `V(q) = A_2027(q) * [p_pay(q) * 1800 * M_exp(q) - 0.40 * q] / 1e6` (CAD millions), selecting `argmax_q V(q) = Dial-240` (CAD 8.041M vs 6.817M on Dial-320, 6.507M on Dial-160, and 4.930M on Dial-400). Combine margins `V(q)` are never graded as step items; they feed only the 15-point Recommendation.

Points shape: Three hard independent steps at `25.0 / 25.0 / 25.0` (total `75.0`), Recommendation `15.0`, Instruction Following `10.0` (total `100.0`). Each step splits into 2 graded criteria (`12.5` pts each, strictly under the 20-pt single-item cap): Step 1 lost alone = `75`, Step 2 lost alone = `75`, Step 3 lost alone = `75`; any two hard steps lost = `35 / 35 / 35`; reflex route = `10`.

## Alternative paths

Valid routes: All 16 deterministic methodological variants in `core.py`'s battery agree on `Dial-240` and stay inside every graded figure's band: Step 1 full 10-parameter Tamer MLE (`4,894` on Dial-240), 24-node Plackett Gauss-Legendre (`4,894`), light L2-regularized MLE (`4,891`), 3.2-abs covariate-trimmed MLE (`4,882`), historical-covariate integration (`4,932`), and 90%-fold MLE (`4,869`); Step 2 full-panel Burtless-Hausman MLE (`0.8291` on Dial-240), two-step within-variance MLE (`0.8290`), 0.5%-trimmed MLE (`0.8315`), 14-month window MLE (`0.8514`), and 90%-fold splits (`0.8266`, `0.8188`); Step 3 baseline Crank-Nicolson PDE `201x240` (`1.165` on Dial-240), fine PDE `301x360` (`1.165`), coarse PDE `121x120` (`1.165`), median-jump boundary inversion (`1.166`), 90%-fold inversion (`1.166`), and 99.5th-pct tau-trimmed inversion (`1.169`).

Wrong approaches: (1) Reflex route (Seemingly Unrelated Bivariate Probit setting `d1 = d2 = 0` on Step 1, raw metered-run exceedance `P(R > q)` on Step 2, flat historical 12-month NRR `1.057x` on Step 3) files `Dial-400` (CAD 8.705M vs 6.884M on Dial-240, 10/100) and is refuted by the cross-department quartile lift (`-0.0032` vs empirical `0.3223`, LL gap `913.7`), kink-band density excess (`0.1233` vs `0.4089`), and sub-exponential waiting-time CV (`1.0000` vs `0.8098`); (2) Rigorous standard route (Rivers-Vuong two-stage control-function IV-Probit on Step 1, variance-stripped reduced-form panel regression `R_bar ~ p + q` plugged into rational surplus on Step 2, and exponential CTMC competing-risks hazard with linear drift on Step 3) files `Dial-320` (CAD 8.826M vs 8.275M on Dial-240, 10/100) because simultaneous binary IV-Probit fails game coherency, reduced-form regression suffers 2.9x kink attenuation (`gam_rf = 190.4` vs `560.2`), and memoryless CTMC misses two-sided `(S, s)` barrier renewal.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | FY2027 active dual-team adopters `A_2027` at lower tiers (Dial-160 `3,797`, Dial-240 `4,894`) | modeling | Tamer 4-region MLE on `dept_adoption_rollout_history.tsv` + `ops_connector_profiles.csv` + `eng_ci_telemetry.ndjson` evaluated on `fy2027_target_workspace_roster.csv` | Dial-160 `3,712-3,833`; Dial-240 `4,819-4,932` | self-confirming check: fits Bivariate Probit (`d1=d2=0`) passing marginal AUC while missing cross-team strategic cascade (`2,564` / `3,923`) | - | Step 1 result (12.5 pts) |
| R2 | FY2027 active dual-team adopters `A_2027` at upper tiers (Dial-320 `5,626`, Dial-400 `6,144`) | forecasting | Same Tamer 4-region MLE evaluated at decoupled `(320, 600)` and `(400, 600)` | Dial-320 `5,558-5,664`; Dial-400 `6,083-6,182` | self-confirming check: Bivariate Probit or Rivers-Vuong IV-Probit understates decoupled dual-team adoption | R1 | Step 1 result (12.5 pts) |
| R3 | FY2027 paid Unlimited Pack upgrade rates `p_pay` at lower tiers (Dial-160 `89.98%`, Dial-240 `82.91%`) | modeling | Burtless-Hausman 3-piece two-error panel MLE on `metered_automation_billing.csv` + `legacy_rate_cards.xlsx` integrated through `q + sqrt(2*gamma*150)` | Dial-160 `89.13%-91.92%`; Dial-240 `81.88%-85.14%` | method shortcut: reads raw exceedance `P(R > q)` or attenuated reduced-form panel slope (`99.2%` / `98.0%`) | - | Step 2 result (12.5 pts) |
| R4 | FY2027 paid Unlimited Pack upgrade rates `p_pay` at upper tiers (Dial-320 `73.26%`, Dial-400 `61.44%`) | validation | Same Burtless-Hausman 3-piece MLE verified against kink-band excess (`0.4089` vs `0.1233`) | Dial-320 `72.18%-75.35%`; Dial-400 `60.49%-62.91%` | method shortcut: empirical exceedance inflates Dial-400 conversion to `90.3%` | R3 | Step 2 result (12.5 pts) |
| R5 | FY2027 paid-year billed-seat expansion multipliers `M_exp` at lower tiers (Dial-160 `1.097x`, Dial-240 `1.165x`) | forecasting | Two-sided `(S, s)` Brownian Peclet inversion on `paid_seat_amendment_ledger.csv` + `onboarding_utilization_benchmarks.json` propagated via 12-month Crank-Nicolson renewal PDE | Dial-160 `1.097-1.100`; Dial-240 `1.164-1.169` | dismissed own evidence: ignores sub-exponential waiting-time CV (`0.8098`) and applies flat historical NRR (`1.057x`) or CTMC | - | Step 3 result (12.5 pts) |
| R6 | FY2027 paid-year billed-seat expansion multipliers `M_exp` at upper tiers (Dial-320 `1.016x`, Dial-400 `0.8703x`) | validation | Same two-sided `(S, s)` Brownian renewal PDE evaluated at negative entry offsets `z_0(320) = -0.05`, `z_0(400) = -0.21` | Dial-320 `1.015-1.018`; Dial-400 `0.8697-0.8719` | dismissed own evidence: flat NRR (`1.057x`) or one-sided IG ignores lower contraction barrier `-Delta_L` | R5 | Step 3 result (12.5 pts) |
| R7 | Optimal FY2027 Product Ops free-tier monthly allowance dial: `Dial-240` (net margin CAD 8.041M) | synthesis | Multiplicative combine identity `V(q) = A_2027(q) * [p_pay(q) * 1800 * M_exp(q) - 0.40*q]` filed in `FY2027_Canvas_Automate_Commercial_Brief.pdf` | Exact discrete tier call: `Dial-240` | unfinished chain: any two missed structural inversions flip the optimal dial to `Dial-320` or `Dial-400` | R1, R2, R3, R4, R5, R6 | Final Recommendation (15 pts) |

Carry-forward: Step 1 owns `R1` (`A_160, A_240`) and `R2` (`A_320, A_400`), moved strictly by `S1`; Step 2 owns `R3` (`P_160, P_240`) and `R4` (`P_320, P_400`), moved strictly by `S2`; Step 3 owns `R5` (`M_160, M_240`) and `R6` (`M_320, M_400`), moved strictly by `S3`. `R7` (Final Recommendation) combines Steps 1-3 multiplicatively and is graded only as the 15-point recommendation.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Step 1 lower-tier dual-team adopters | Missed | Missed | Right |
| R2 Step 1 upper-tier dual-team adopters | Missed | Missed | Right |
| R3 Step 2 lower-tier flat-pack upgrade rates | Missed | Missed | Right |
| R4 Step 2 upper-tier flat-pack upgrade rates | Missed | Missed | Right |
| R5 Step 3 lower-tier seat expansion multipliers | Missed | Right | Right |
| R6 Step 3 upper-tier seat expansion multipliers | Missed | Right | Right |
| R7 Optimal FY2027 allowance dial call (Dial-240) | Missed | Missed | Right |
| Roughly | 0 of 7 | 2 of 7 | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json (exact v6 scores computed in `task40/generator/core.py`: Reflex = 10, Rigorous standard = 10, any single step solved + two missed = 35).
Largest single hint: Naming S1, S2, or S3 in one sentence leaves 4 dependent steps and fails the coded 1-fact shortcut; even solving one full step from the reflex route rescues at most 2 of 7 results (25 pts -> 35/100 total).
Pair estimate: 35

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Eligible FY2027 rollout population | All historical metered accounts vs the 10,000 eligible multi-department enterprise workspaces in `fy2027_target_workspace_roster.csv` | 10,000 eligible multi-department enterprise workspaces in `fy2027_target_workspace_roster.csv` | Filed sentence in `FY2027_Canvas_Automate_Commercial_Brief.pdf` defining the target rollout population |
| SF2 | FY2027 Data Engineering run allowance | Tied to Product Ops dial `q` vs pinned at the dedicated 600 runs/month enterprise CI tier | Pinned at 600 runs/month while Product Ops varies across `160, 240, 320, 400` | Filed sentence in `FY2027_Canvas_Automate_Commercial_Brief.pdf` specifying Data Engineering's FY2027 dedicated 600-run tier |
| SF3 | Paid flat-pack upgrade behavioral rule | Legacy overage-bill breakeven `p_old * max(R - q, 0) > 150` vs rational willingness-to-pay consumer surplus exceeding CAD 150/month | Rational willingness-to-pay value for unconstrained runs above cap `q` exceeding CAD 150/month | Filed sentence in `FY2027_Canvas_Automate_Commercial_Brief.pdf` defining upgrade conversion by willingness-to-pay value over the monthly pack fee |
| SF4 | Paid-year seat expansion basis | End-of-month-12 spot seat multiple `v(12, z_0)` vs 12-month time-averaged billed-seat multiplier `(1/12) * int_0^12 v(t, z_0) dt` | 12-month time-averaged billed-seat multiplier across FY2027 (`ARPA_base` revenue-accrual basis) | Filed sentence in `FY2027_Canvas_Automate_Commercial_Brief.pdf` specifying monthly revenue-accrual average billed-seat multiple over the 12-month paid year |
| SF5 | Historical amendment restatement revisions | Keep superseded mid-quarter entries alongside active rows vs retain active quarter-close records | Retain active quarter-close records on `(workspace_id, spell_seq)` | Standard revenue-operations restatement convention documented in `FY2027_Canvas_Automate_Commercial_Brief.pdf` |
| SF6 | Estimation conventions within each structural family | Alternative quadrature nodes (16 vs 24), light regularization, 0.5% tail trim, 14m vs 16m panel window, median vs mean jump boundaries, fine/coarse PDE grid | Baseline full-sample structural MLE / Crank-Nicolson PDE (`Dial-240`) | Same call across all 16 variants in `core.py`; every variant sits inside every graded figure's band |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Target enterprise workspace population `N_TARGET` | `10,000` workspaces | `FY2027_Canvas_Automate_Commercial_Brief.pdf` and row count of `fy2027_target_workspace_roster.csv` |
| Candidate Product Ops monthly allowance dials `q` | `160, 240, 320, 400` runs/month | `FY2027_Canvas_Automate_Commercial_Brief.pdf` and `legacy_rate_cards.xlsx` (`FX_and_FY2027_Rates`) |
| FY2027 Data Engineering dedicated allowance `Q_ENG_2027` | `600` runs/month | `FY2027_Canvas_Automate_Commercial_Brief.pdf` |
| FY2027 Unlimited Automation Pack monthly fee `F_PACK_MONTHLY` | `CAD 150/month` (`ARPA_base = CAD 1,800/year`) | `FY2027_Canvas_Automate_Commercial_Brief.pdf` and `legacy_rate_cards.xlsx` (`FX_and_FY2027_Rates`) |
| Annual free-tier cloud-inference serving cost `C_FREE(q)` | `CAD 0.40 * q` (`64, 96, 128, 160` CAD/adopter-year) | `FY2027_Canvas_Automate_Commercial_Brief.pdf` and `legacy_rate_cards.xlsx` (`FX_and_FY2027_Rates`) |
| Tamer structural parameters `(b10..lam)` | `d1=2.097, d2=1.366, rho=0.335, lam=0.325` | Estimated from `dept_adoption_rollout_history.tsv` + `ops_connector_profiles.csv` + `eng_ci_telemetry.ndjson`; family spread on `Dial-240` = `CAD 0.173M` |
| Burtless-Hausman parameters `(mu_eta, sig_eta, gamma, sig_eps)` | `880.8, 242.5, 561.0, 140.7` | Estimated from `metered_automation_billing.csv` + `legacy_rate_cards.xlsx`; family spread on `Dial-400` = `CAD 0.103M` |
| Two-sided `(S, s)` Brownian parameters `(Delta_U, Delta_L, mu, sigma)` and `z_0(q)` | `0.300, 0.240, 0.0109, 0.0898`; `z_0 = (+0.05, +0.12, -0.05, -0.21)` | Estimated from `paid_seat_amendment_ledger.csv` + `onboarding_utilization_benchmarks.json`; family spread on `Dial-240` = `0.002x` |

Variant battery: 16 variants of every modelled transport (varying Gauss-Legendre quadrature nodes, L2 penalty, covariate trimming, historical-vs-target covariate sample, 90% folds, two-step vs joint `sig_eps`, 14m vs 16m panel window, 0.5% tail trim, median vs mean `(S, s)` jump boundaries, 99.5th-pct tau trim, and coarse/fine Crank-Nicolson PDE grids), all filing one answer (`Dial-240`).

## Tried and rejected

- Configuration-model Newman (2002) PGF viral percolation on an explicit workspace collaboration graph: rejected because shipping the explicit edge list and 1-hop conversion rate lets a 2.5-hour Python solver brute-force Monte Carlo BFS without solving the PGF inverse problem.
- Continuous-time semi-Markov onboarding funnel with destination-dependent sojourn times: rejected because steady-state occupancy equals CTMC occupancy and transient competing-risks survival overlaps closed strategy OS-19.
- Regression Kink Design (Card-Lee-Pei-Weber 2015) on a deterministic seat-count quota kink: rejected because a visible 1D kink in `Q(W)` triggers standard hinge/spline NLS (reflex R194).
- Fractional Lévy-Khintchine cadence disaggregation (monthly to weekly): rejected to preserve zero conceptual proximity to `support_effect`.
- Random-coefficient Berry-Levinsohn-Pakes (BLP) mixed-logit tier substitution: rejected after checking `skeleton_vocab.json` because `non_iia_random_coefficient_commuting_sorting` already occupies random-coefficient IIA failure.
- Earlier `top_k` calibrations with increasing `z_0(q)` under `profile = "each"`: rejected because Step 1/Step 2 pulled upward while Step 3 pulled downward, causing `S1+S3` to cancel back onto the golden dial; resolved cleanly by realistic enterprise-starter-pack slack (decreasing `z_0(q)` across higher dials) under `profile = "pairs"`, achieving 35/35/35 on all pairs and 10/10/10/10/10 across Reflex, Rigorous, Cutoff, Generous, and Hedge.

## Draw

Analysis type: Forecasting and predictive modeling (`forecasting`)
Answer shape: A defined metric with its properties (`defined-metric`: optimal policy dial setting with its three structural forecast curves)
Weight: An estimate of a quantity that is hard to measure (`hard-to-measure`)
Data-native sentence: Choosing Vervain's FY2027 Product Ops free-tier monthly allowance dial (`Dial-240`) multiplies three non-observed structural product-analytics forecasts (Tamer simultaneous two-department adoption equilibrium, Burtless-Hausman smeared-kink metered-usage surplus conversion, and Caballero-Engel two-sided `(S, s)` paid-seat renewal PDE transport) across disjoint TSV, NDJSON, CSV, Excel, and JSON systems.
People: Wesley Lang, Michele Fernandez, Kimberly Harvey, Marie Chase, Sean Campbell (`guard.py names --geo canada --seed 4040`).

## Deep reasoning

Task type: `feature-adoption-diffusion-modeling` (Feature adoption and diffusion modeling, serving `forecasting`).
Domain test: The call turns strictly on B2B SaaS multi-department simultaneous feature adoption under decoupled quotas, freemium-to-flat-pack metered-usage consumer-surplus conversion, and SaaS contract seat-pack inaction-band expansion; swapping nouns into energy, healthcare, or transit breaks all three economic and product-telemetry laws.
Swap: Swapping SaaS workspaces/quotas/seat-packs for hospital wards or power feeders breaks why CRM vs Git/CI connectors are department-exclusive, why monthly runs sit under a two-block overage-to-flat-pack switch, and why procurement seat packs jump in discrete `(S, s)` steps.
Where the weight sits: `hard-to-measure` (recovering three unobserved structural laws from clean, well-fitting observational archives).
Layer 1: Process-native SaaS engineering mess (multi-currency CAD/USD and monthly/annual legacy rate-card workbook, tab-delimited analytics warehouse rollout history, and superseded mid-quarter amendment records in CSV and JSON, and two unlabelled non-CSV product-ops distractors: `workspace_sso_login_latency.ndjson` and `support_ticket_sla_rollups.xlsx`).
Not one thing: Three completely independent Level 5 hard steps on disjoint archives, disjoint mathematical branches, and disjoint axes (`against`, `what`, `when`).
One-fact test: Even after naming any stump in one sentence, 4 dependent analytical steps remain and the coded 1-fact shortcut fails (0% kept on S1, 0% on S2, 50% on S3); fixing any one stump alone on reflex earns at most 35/100.
Not semantics: Every WHAT definition (population, decoupled Data Eng 600 tier, rational willingness-to-pay upgrade, 12-month revenue-accrual seat multiplier, combine identity) is explicitly pinned in `FY2027_Canvas_Automate_Commercial_Brief.pdf`.
Not rule application: The charter pins only the commercial WHAT and the combine identity; zero estimation methods, likelihoods, or PDEs are filed.
Estimand: Optimal FY2027 Product Ops free-tier monthly allowance dial (`Dial-240`) maximizing `V(q) = A_2027(q) * [p_pay(q) * 1800 * M_exp(q) - 0.40*q]`, supported by the 12 committed step forecasts (`A_160..400`, `P_160..400`, `M_160..400`).
No decoy: No official-looking decoy report or published wrong benchmark exists in the pack.
No replay: No shipped file observes the FY2027 decoupled `(q_ops, 600)` regime, the new CAD 150 flat-pack upgrade regime, or 12-month expansion from shifted entry utilization.
Pinned: Every constant is either pinned in `FY2027_Canvas_Automate_Commercial_Brief.pdf` / `legacy_rate_cards.xlsx` or estimated directly from the shipped archives with measured family spread (`<= 2.2%`).
Run forecast: Frontier 2.5-hour JAX/SciPy runs are forecast to score 10-35/100 (missing at least two of the three structural inversions and filing `Dial-400` or `Dial-320`).
Strategy label: UNTESTED (three brand-new mechanisms registered in `skeleton_vocab.json`, zero overlap with OS-01..OS-55 or R105..R264).
Lesson: `simultaneous_binary_game_complementarity_equilibrium`, `two_error_smeared_kink_tariff_surplus_inversion`, `two_sided_ss_band_first_passage_renewal`.

## Hidden factor record

No hidden factor: Every obstacle is an authentic structural product-analytics modeling requirement observable across the shipped archives (`dept_adoption_rollout_history.tsv`, `metered_automation_billing.csv`, `paid_seat_amendment_ledger.csv`); nothing is planted, hidden in one deciding unit, or fixed by a filter or join.

## Data provenance

Source: Generated (stochastic simulation of Vervain Collaborative Cloud's three independent SaaS telemetry and billing processes in `task40/generator/core.py`).
Behaves like the real thing: Joint departmental adoption follows Nash best-response payoffs with correlated IT-readiness shocks; monthly metered runs exhibit realistic cross-workspace scale dispersion (`mu=885, sd=240`) plus high monthly workload burst noise (`sd=140`) that smears the kink smoothly; paid seat amendments occur roughly every 8.8 months with realistic +35% expansion / -21% contraction pack steps and sub-exponential waiting-time dispersion (`CV=0.81`).
Genuine patterns: (1) Positive cross-department excluded-covariate lift (`+0.322`) proving strategic complementarity beyond correlated shocks; (2) 3.3x density clustering of workspace mean usage within `+-45` runs of each contract's legacy quota kink despite smooth pooled histograms; (3) Sub-exponential first-passage waiting times (`CV=0.8094`) with 62.2% expansion share matching drifted Brownian `(S, s)` barrier physics.
Problems by process: Regional enterprise rate cards mixing monthly and annual allowance cadences alongside CAD and USD billing currencies reconciled via the corporate FX rate; mid-quarter rev-ops amendment restatements superseding earlier draft entries; multi-system departmental warehouse exports spanning TSV, CSV, and NDJSON.
Breadth: 12 shipped files spanning 6 distinct formats (TSV `.tsv`, NDJSON `.ndjson`, large messy CSV `.csv`, multi-sheet Excel `.xlsx`, JSON `.json`, LibreOffice PDF `.pdf`), including two large messy CSVs (28,800 and 16,000+ rows) and two unlabelled product-ops distractors.

## Template check

Chain signature: `framing -> modeling -> forecasting -> validation -> synthesis`
Question form: `what`
Nearest build: `ag_task2` (skeleton severity `none`, 0 lesson/move/decision_form/answer_pattern overlap; nearest driver cosine `0.04` against `task4`). Uses `policy_dial_or_rule_optimization` + `rank_n_name_one` with 3 distinct `skeleton.step_kinds` (`attribution_or_causal_analysis`, `model_or_estimator_choice`, `decision_or_tradeoff_analysis`).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: Tamer simultaneous two-department adoption equilibrium | Bivariate Probit (`d1=d2=0`) or Rivers-Vuong IV-Probit assuming no simultaneous binary multiple-equilibria box (`L28`, `N30`) | `eng_ci_telemetry.ndjson` excluded Data Eng index drives `+0.322` Product Ops adoption lift (`LL_gap = 961.3`) | None | Kept (Step 1) |
| S2: Burtless-Hausman two-error smeared-kink tariff surplus inversion | Empirical exceedance `P(R > q)` or variance-stripped reduced-form panel regression ignoring smeared kink accumulation (`L08`, `N35`) | `legacy_rate_cards.xlsx` contract-specific quotas expose `3.3x` kink-band clustering (`0.4089` vs `0.1232`) and `2.9x` reduced-form slope attenuation | None | Kept (Step 2) |
| S3: Caballero-Engel two-sided `(S, s)` Brownian renewal PDE | Flat historical NRR (`1.057x`), memoryless CTMC jump hazards, or one-sided IG ignoring lower contraction barrier (`L01`, `N01`) | `onboarding_utilization_benchmarks.json` entry offsets + `paid_seat_amendment_ledger.csv` sub-exponential waiting-time `CV = 0.8094` vs CTMC `1.0000` | None | Kept (Step 3) |
| Newman PGF percolation on explicit graph | Homogeneous mean-field Bass/SIR fixed point | Explicit collaboration edge list | Failed frontier test: brute-force BFS Monte Carlo cracks it in 20 lines | Dropped |
| Regression Kink Design on seat quota | Smooth global OLS/GAM controlling for seats | Quota formula vs seats | Failed reflex R194: visible 1D hinge triggers spline/hinge NLS | Dropped |

## Stump factorial

Profile: pairs
Reflex route: Seemingly Unrelated Bivariate Probit on Step 1, raw empirical exceedance `P(R > q)` on Step 2, and flat historical 12-month NRR (`1.057x`) on Step 3 -> files `Dial-400` (CAD 8.705M vs 6.884M on `Dial-240`, 10/100 on v6 rubric).
Dropped in pairs: `S1+S2` -> `Dial-320` (35/100); `S1+S3` -> `Dial-320` (35/100); `S2+S3` -> `Dial-400` (35/100).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1: Decoupled dual-team adoption equilibrium | stump | Seemingly Unrelated Bivariate Probit (`d1=d2=0`) | L28, N30 | same call (Dial-240 holds with >=2 spreads room; worth CAD 1.64M) | Dial-400 (35/100, still misses) | No: Rivers-Vuong IV-Probit keeps 0% of Step 1 |
| S2: Flat-pack rational conversion under smeared-kink tariff | stump | Raw empirical run exceedance `P(R > q)` | L08, N35 | same call (Dial-240 holds with >=2 spreads room; worth CAD 2.78M) | Dial-320 (35/100, still misses) | No: variance-stripped reduced-form panel keeps 0% of Step 2 |
| S3: Paid-year seat expansion from dial entry utilization | stump | Flat historical 12-month NRR (`1.057x`) | L01, N01 | same call (Dial-240 holds with >=2 spreads room; worth CAD 0.79M) | Dial-320 (35/100, still misses) | No: one-sided IG keeps 50% of Step 3 (fails majority) |
| Rate-card cadence and FX normalization | reflex | Unreconciled annual/USD rates | R105 | same call (cleaned routinely by all solvers) | Dial-400 (no rescue) | Yes (routine Layer 1 cleaning) |

## Open members

Direct route: Historical dual-adoption rate `P(Y1=1,Y2=1 | q)` on Step 1 + raw monthly exceedance `P(R > q)` on Step 2 + flat historical NRR on Step 3 -> files `Dial-400` (CAD 8.593M vs 6.622M on `Dial-240`).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Dial-160 | 6.507 | 0.111 | 4.646 | 4.481 | forced |
| Dial-240 | 8.041 | 0.173 | 6.884 | 6.622 | S1, S3 |
| Dial-320 | 6.817 | 0.161 | 8.216 | 7.993 | forced |
| Dial-400 | 4.930 | 0.103 | 8.705 | 8.593 | S2 |

## Frontier check

Precedents: Step 1 (`R1, R2`) grounded in abstract class `self-confirming check` (`L28`, `N30`); Step 2 (`R3, R4`) grounded in abstract class `method shortcut` (`L08`, `N35`); Step 3 (`R5, R6`) grounded in abstract class `dismissed own evidence` (`L01`, `N01`). All three mechanisms are newly invented from Product Analytics first principles with zero cross-task borrowing.
Shallow path checks: Bivariate Probit passes marginal AUC/calibration on `dept_adoption_rollout_history.tsv` yet fails the cross-department quartile lift (`-0.0033` vs `0.3223`, `LL_gap = 961.3`); smooth Gaussian/reduced-form fits pass pooled histogram checks on `metered_automation_billing.csv` yet fail contract-stratified kink-band density (`0.1232` vs `0.4089`); memoryless CTMC/Weibull survival fits match `paid_seat_amendment_ledger.csv` expansion share and mean spell time yet fail waiting-time CV (`1.0000` vs `0.8094`) and cannot transport across `z_0(q)`.
Assumption made false: (1) Cross-team co-adoption reflects only passive shared workspace shocks (`d1=d2=0`) -> refuted by `eng_ci_telemetry.ndjson` driving Product Ops adoption; (2) Observed metered-run variation reflects smooth linear response to contract price without smeared kink accumulation -> refuted by `legacy_rate_cards.xlsx` contract-stratified kink clustering; (3) Paid seat expansion is memoryless / independent of post-upgrade initial utilization offset -> refuted by `paid_seat_amendment_ledger.csv` sub-exponential waiting-time CV and `onboarding_utilization_benchmarks.json`.
Forcing: Golden margin `Dial-240` (`8.041M`) clears runner-up `Dial-320` (`6.817M`) by `CAD 1.224M` (`7.1x` the `0.173M` honest family spread); all 16 deterministic variants file `Dial-240`; all three pairwise drops (`S1+S2`, `S1+S3`, `S2+S3`), Reflex, Direct, Rigorous, Cutoff, Generous, and Hedge file wrong dials (`Dial-320`, `Dial-400`, or `Dial-160`).
Noun swap: Nearest build on file (`task4` at 0.04 cosine, `ag_task2` at severity `none`) shares zero lessons, zero moves, zero combination topology, and zero domain physics; swapping SaaS multi-department workflow quotas and metered seat packs into another industry breaks every structural equation.
Run routes: `generous` (`A_over + P_over + M_over`) -> `Dial-160` (10/100); `calibrated` -> `none` (no shipped file observes the FY2027 decoupled, flat-pack, or shifted-entry target); `hedge` (`A_indep + P_hurried + M_hurried`) -> `Dial-400` (10/100); `cutoff` (`A_direct + P_cut_60 + M_hurried`) -> `Dial-400` (10/100) and `cutoff:loose_20` -> `Dial-400` (10/100).
Validation handles: None of the 12 shipped files observes the FY2027 decoupled `(q_ops, 600)` equilibrium, the new CAD 150 flat-pack upgrade conversion rate, or 12-month post-upgrade seat expansion from shifted entry utilization `z_0(q)`; every internal check validates structural identification on historical data without leaking any FY2027 target.
Forward window: FY2027 differs structurally from the historical archive mean on all three axes (decoupled Data Eng `600` lifts `A_2027(240)` from historical `3,710` to `4,894`; switching from per-run overage to CAD 150 flat-pack lowers `p_pay(240)` from raw exceedance `0.973` to `0.8291`; dial-specific entry utilization `z_0(240) = +0.12` lifts `M_exp(240)` from historical reset-zero `1.057x` to `1.165x`).

## Literal reader

- `prompt.txt` -> asks for the single optimal monthly Product Ops free-tier run allowance maximizing forecasted FY2027 net incremental recurring margin, a billing-configuration CSV carrying the committed FY2027 tier forecasts (`A_2027`, `p_pay`, `M_exp`), and a launch-review workbook carrying the rollout model and recommendation.
- `FY2027_Canvas_Automate_Commercial_Brief.pdf` -> pins the four candidate dials (`Dial-160`, `Dial-240`, `Dial-320`, `Dial-400`), the 10,000-workspace target roster, Data Engineering's dedicated 600-run FY2027 tier, the CAD 150/month Unlimited Automation Pack willingness-to-pay conversion definition, the CAD 0.40/run-year compute cost, the 12-month revenue-accrual seat-expansion definition, and the exact combine formula `V(q) = A_2027(q) * [p_pay(q) * 1800 * M_exp(q) - 0.40*q]`.

## Prompt contract

A voice rewrite of `prompt.txt` must keep: the leading question asking for Vervain Collaborative Cloud's optimal FY2027 monthly Product Ops free-tier run allowance dial maximizing forecasted FY2027 net incremental recurring margin; the three committed tier-level forecast quantities (`active dual-team adopters`, `paid flat-pack upgrade conversion rates`, `paid-year billed-seat expansion multipliers`); and the two deliverable types tied to operational use (CSV for billing configuration, workbook for launch review). It may never add file names, method names, candidate counts, dollar rates, calendar date spans, or solver warnings.

## Closure table

| Axis | Closure |
|---|---|
| 1. Decision rule | Pinned in `FY2027_Canvas_Automate_Commercial_Brief.pdf`: pick single `q* = argmax_q V(q)` from `{Dial-160, Dial-240, Dial-320, Dial-400}` |
| 2. Target population | Pinned: 10,000 multi-department workspaces in `fy2027_target_workspace_roster.csv` |
| 3. Time horizon | Pinned: FY2027 (12-month revenue-accrual year starting 2027-01-01, as-of 2026-12-31) |
| 4. Currency and units | Pinned: CAD (millions for combine margin `V(q)`, workspaces for `A_2027`, decimal/percent rate for `p_pay`, ratio multiplier for `M_exp`) |
| 5. Combine identity | Pinned: `V(q) = A_2027(q) * [p_pay(q) * 1800 * M_exp(q) - 0.40 * q]` |
| 6. Candidate menu | Pinned: four discrete tiers (`Dial-160`, `Dial-240`, `Dial-320`, `Dial-400`) |
| 7. Decoupled team scope | Pinned: Data Engineering fixed at 600 runs/month in FY2027; dial `q` governs Product Ops only |
| 8. Dual-team adoption definition | Pinned: both Product Ops and Data Engineering active (`ops_adopted = 1 AND eng_adopted = 1`) |
| 9. Upgrade conversion definition | Pinned: workspace upgrades to CAD 150/month Unlimited Pack iff willingness-to-pay value for unconstrained runs above `q` exceeds CAD 150/month |
| 10. Paid-year seat multiplier basis | Pinned: 12-month time-averaged billed-seat multiple `(1/12) * int_0^12 E[B(t)/B(0)] dt` |
| 11. Compute cost schedule | Pinned: `CAD 0.40 * q` per adopting workspace-year (`legacy_rate_cards.xlsx`, `FY2027_Compute_Schedule`) |
| 12. Currency normalization | Pinned: USD legacy overage tariffs convert to CAD at the corporate 1.36 CAD/USD rate in `legacy_rate_cards.xlsx` (`FX_and_FY2027_Rates`) |
| 13. Restatement precedence | Pinned: `active` quarter-close amendment and audit records supersede `superseded` mid-quarter entries |
| 14. Rate-card cadence normalization | Pinned: convert annual allowance rows in `legacy_rate_cards.xlsx` to monthly runs via `allowance_cadence` and USD overage rates to CAD via `currency_code` |
| 15. Exclusions | Pinned: exclude non-decisive SSO latency and support SLA files; no workspace dropped unless superseded restatement |
| 16. Identifiability (Step 1) | Proven in `core.py`: Tamer 10-parameter Hessian min eigenvalue `27.09 > 0` (zero observational equivalence) |
| 17. Identifiability (Step 2) | Proven in `core.py`: Burtless-Hausman 4-parameter Hessian min eigenvalue `0.0114 > 0` (zero observational equivalence) |
| 18. Identifiability (Step 3) | Proven in `core.py`: unique monotone Peclet root `theta` + exact Crank-Nicolson linear renewal PDE |
| 19. Variant sensitivity | Proven in `core.py`: all 16 deterministic rebuilds file `Dial-240` inside every graded band |
| 20. Step independence | Proven in `core.py`: zero cross-step figure movement under `S1`, `S2`, `S3` drops |
| 21. Deliverable scope | Pinned in `prompt.txt`: billing-configuration CSV + launch-review workbook |
| 22. Leakage boundary | Pinned in `## Build brief`: zero method hints, theorem names, or golden figures in any shipped file |
