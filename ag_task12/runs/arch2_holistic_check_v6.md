In-house replay of the platform's Holistic Audit v6, 2026-12-08; prompt.txt 7bc55327a998302a077ba84eea7e9d7b, target.zip 8f8741307275d9cb33ddd03b8d8cf869, submission.md cf11eb853b34cd69556ddcf665444baa; pair runs/run1.md (fe672952890ee8b8b871fbd8061a46ba), runs/run2.md (db98986d8c188aa66afdafdf031fdc2d); the runs' files supplied: no

## verdict
failed

## score
2

## failed_checks
- too easy: usable runs averaged 0.68 (Run 1: 0.50, Run 2: 0.86), at or above the 0.50 bar

## summary
- correctness: passed
- determinism: pinned
- gate: Run 1 0.50, Run 2 0.86, mean 0.68, failed (0.50 or above)
- steps: 3 independent steps (3 hard), labels present, heaviest step share 25%, largest item 15%
- verdict: failed

## figures_checked
- Final workout-channel recommendation: Internal Legal (KOUV-KYMI, VAAS-POHJ), Hybrid Agency (PORI-SATA, JYVA-KESK), External Sale (TAMP-PIRK, JOEN-KARJ, KUOP-SAVO) | yours: same | author: same | agree (exact)
- Full-portfolio unweighted mean 24-month net recovery rate: yours 39.27% (39.2664%) | author 39.27% | agree
- Total portfolio shortfall below 52.0% internal-legal hurdle: yours 107.24 pp (107.2432 pp) | author 107.24 pp | agree
- Active valuation base reconciliation: 7 ACTIVE 2027 pools (4 DRAFT_2026 dropped), 2,600 ACTIVE_DISTRESSED accounts at 2026-10-31, EUR 227,769.69k EAD | yours: exact match | author: exact match | agree
- Step 1 fitted collateral parameters (NLS on bundle rates): RESIDENTIAL_APT 0.7390, COMMERCIAL_RETAIL 0.5782, LIGHT_INDUSTRIAL 0.4826, TIMBERLAND 0.6594, u 0.0604 | yours: exact match | author: exact match | agree
- Gross collateral realization rate (% EAD) by pool: KOUV-KYMI 83.39%, VAAS-POHJ 76.29%, PORI-SATA 62.16%, JYVA-KESK 54.45%, TAMP-PIRK 77.48%, JOEN-KARJ 35.18%, KUOP-SAVO 15.79% | yours: 83.39%, 76.29%, 62.16%, 54.45%, 77.48%, 35.18%, 15.79% | agree (all 7 exact to 0.00 pp)
- Step 2 fitted sector garnishable wage shares (employer-quarter NLS): MANUFACTURING 0.2401, TIMBER_FORESTRY 0.1896, RETAIL_HOSPITALITY 0.1598, PUBLIC_SERVICES 0.3010 | yours: exact match | author: exact match | agree
- 24-month discounted payroll-garnishment recovery rate (% EAD) by pool: KOUV-KYMI 9.22%, VAAS-POHJ 8.42%, PORI-SATA 6.50%, JYVA-KESK 9.14%, TAMP-PIRK 5.78%, JOEN-KARJ 3.63%, KUOP-SAVO 12.52% | yours: 9.22%, 8.42%, 6.50%, 9.14%, 5.78%, 3.63%, 12.52% | agree (all 7 exact to 0.00 pp)
- Step 3 court stock-flow conservation and CAR-TMP 2026-10 stocks/rates: 0 max error across 406 court-months; CAR-TMP Stage A 420 -> 3,169 (EWMA hl=6 mu_A 0.0278/mo), Stage B 4,800 -> 1,103 (mu_B 0.0701/mo) | yours: exact match | author: exact match | agree
- 24-month judicial PV realization factor (%) by pool: KOUV-KYMI 67.00%, VAAS-POHJ 63.71%, PORI-SATA 57.77%, JYVA-KESK 54.80%, TAMP-PIRK 25.28%, JOEN-KARJ 58.35%, KUOP-SAVO 59.15% | yours: 67.00%, 63.71%, 57.77%, 54.80%, 25.28%, 58.35%, 59.15% | agree (all 7 exact to 0.00 pp)
- Projected 24-month net discounted recovery rate (% EAD) and shortfall (pp) by pool: KOUV-KYMI 65.09% (0.00 pp), VAAS-POHJ 57.02% (0.00 pp), PORI-SATA 42.40% (9.60 pp), JYVA-KESK 38.98% (13.02 pp), TAMP-PIRK 25.36% (26.64 pp), JOEN-KARJ 24.15% (27.85 pp), KUOP-SAVO 21.86% (30.14 pp) | yours: exact match on all 7 pools | agree
- Author single-step drop and shortcut claims: drop Step 1 (LNE OLS) KUOP-SAVO 36.55% (yours 36.55%), drop Step 2 (super-priority-omitted OLS) JOEN-KARJ 51.51% (yours 51.51%; note Step 2 prose calls this "unclipped OLS", whereas linear (gamma*W - SP)*SH without max(0, .) gives 3.12% and omitting SP gives 30.98%), drop Step 3 (single-stage EWMA) TAMP-PIRK 34.31% (yours 34.31%); rigorous route 36.94% to 66.21% (yours 36.94% to 66.21%), reflex route 42.00% to 52.35% (yours 41.99% to 52.34%) | agree (minor wording imprecision on "unclipped OLS" does not affect any deciding figure)

## alternatives_table
- S1 Huber-loss parcel-deed waterfall deconvolution (`S1_huber`) | source: box valid route | figure & call: KUOP-SAVO gross 15.70%, net 21.81%, JOEN-KARJ 24.12%, TAMP-PIRK 25.37%, mean 39.27%, same 7-pool call | pin: valid route, reaches author answer
- S1 L1/LAD parcel-deed waterfall deconvolution (`S1_lad_l1`) | source: box valid route | figure & call: KUOP-SAVO gross 15.64%, net 21.74%, JOEN-KARJ 24.07%, TAMP-PIRK 25.38%, mean 39.26%, same 7-pool call | pin: valid route, reaches author answer
- S1 bundle EUR-cash L2 NLS (`NLS_cash_L2`) | source: run (Run 1) | figure & call: KUOP-SAVO gross 15.81%, net 21.87%, mean 39.29%, same 7-pool call | pin: valid route, reaches author answer (within 0.06 pp across all 7 pools)
- S1 rounded parameters 0.74/0.58/0.48/0.66/0.06 | source: run (Run 2) | figure & call: KUOP-SAVO gross 15.81%, net 21.88%, mean 39.27%, same 7-pool call | pin: valid route, reaches author answer (within 0.03 pp across all 7 pools)
- S1 recent 2025-2026 closed bundles or class-specific unsecured rate u | source: choice point | figure & call: KUOP-SAVO net 21.66% (recent) / 21.74% (4-u), mean 39.18% / 39.25%, same 7-pool call | pin: valid route, reaches author answer
- S1 linear net-equity OLS `alpha * min(EAD, max(0, V - P_prior))` (unconstrained or non-negative) | source: box wrong approach | figure & call: KUOP-SAVO gross 40.62%, net 36.55% (unconstrained) or 41.40% (non-neg), flips KUOP-SAVO External -> Hybrid | pin: SKO-2027-03 s1.2(a) ("prior-ranking bearer mortgage deeds registered on a pledged parcel ahead of Savo-Karjala's deed rank are satisfied in full from gross parcel auction proceeds before Savo-Karjala collects up to its loan EAD"); unconstrained OLS also produces impossible beta_u = -56.67%, and both fail heavily encumbered closed bundles | class: stated + forced
- S1 pooled historical bundle realization by pool | source: box wrong approach | figure & call: KUOP-SAVO gross 59.40%, net 47.66%, flips KUOP-SAVO External -> Hybrid | pin: SKO-2027-03 s1.2(a) statutory mortgage priority + data check (pooled rate shows 35-43 pp upward bias on heavily encumbered closed bundles vs <0.17 pp for waterfall deconvolution; active KUOP-SAVO is 93.7% rank 2-3 vs 38.1% in closed KUOP-SAVO) | class: stated + forced
- S2 Huber-loss employer-batch garnishment deconvolution (`S2_huber`) | source: box valid route | figure & call: JOEN-KARJ garn 3.61%, net 24.13%, mean 39.26%, same 7-pool call | pin: valid route, reaches author answer
- S2 recent 2025-2026 employer-batch fit (`S2_recent_2025_2026`) and monthly 19,040-row NLS | source: box valid route / choice point | figure & call: JOEN-KARJ net 24.13% / 24.16%, mean 39.25% / 39.27%, same 7-pool call | pin: valid route, reaches author answer
- S2 Jul-Oct 2026 fit with rounded gammas 0.24/0.30/0.16/0.19 | source: run (Run 2) | figure & call: JOEN-KARJ garn 3.61%, net 24.13%, mean 39.26%, same 7-pool call | pin: valid route, reaches author answer (within 0.02 pp across all 7 pools)
- S2 hardcoded W/3 - SP multiplied by Jul-Oct 2026 employer capture ratio | source: run (Run 1) | figure & call: JOEN-KARJ garn 5.63% (+55% error), net 26.16% (other pools +0.6 to +1.2 pp), same 7-pool call but outside JOEN-KARJ garnishment band | pin: data refutation (fitting W/3*cap on pre-Jul 2026 misses Jul-Oct JOEN-KARJ batches by +114.55% bias vs -0.04% bias for pre-Jul gamma_sector, proving gamma_sector is stationary across all 34 months and W/3 is misspecified; extrapolating Jul-Oct capture to ACTIVE_BOOK's 880.65 EUR mean SP repeats the misspecification) | class: forced
- S2 super-priority omitted OLS, pro-rata super-priority (24m), SP-before-gamma `max(0, gamma*(W-SP))*SH`, or pooled monthly garnishment rate | source: box wrong approach / choice point | figure & call: JOEN-KARJ garn 30.98% / 22.53% / 25.5% / 11.58%, net 51.51% / 43.06% / 46.02% / 32.11%, all flip JOEN-KARJ External -> Hybrid | pin: SKO-2027-03 s1.2(c) ("statutory super-priority monthly maintenance and tax orders are satisfied first out of each debtor's monthly garnishable wage surplus before ordinary creditors share any remaining monthly surplus pro rata by active claim balance") + data check (RMSE 195 EUR vs 749 EUR for SP-before-gamma; heavy-SP batch error 0.02-0.54% vs 64-112% for pro-rata/omitted/pooled) | class: stated + forced
- S2 discrete end-of-month discounting instead of continuous annuity | source: choice point | figure & call: mean 39.25%, same 7-pool call | pin: SKO-2027-03 s1.2(c) ("continuous 24-month annuity factor (1 - exp(-24 * 0.005)) / 0.005 = 22.615913 months") | class: stated
- S3 4-month half-life EWMA (`S3_ewma_hl4`), post-break 2025-2026 stationary (`S3_post_break_2025_2026`), trailing 12m/24m mean hazard, and post-break 38m (2023-09+) mean hazard | source: box valid route / choice point | figure & call: TAMP-PIRK PV 24.64% to 24.92%, net 24.87% to 25.08%, mean 38.98% to 39.28%, same 7-pool call | pin: valid route, reaches author answer
- S3 continuous-time hazard conversion `mu = -ln(1 - h)` and discrete-time two-stage monthly Markov chain | source: choice point (you) | figure & call: TAMP-PIRK PV 26.07% / 25.25%, net 25.97% / 25.34%, KOUV-KYMI net 67.30% / 66.22%, mean 40.50% / 39.79%, shortfall 102.80 / 105.64 pp, same 7-pool call and rank order | pin: valid route, reaches author answer (admitted into Part C rubric bands)
- S3 trailing 12m/24m mean flow divided by Oct-2026 current stock, with `dayfirst=True` ISO date bug (Run 2 / Run 1) or clean dates | source: run (Run 1, Run 2) | figure & call: TAMP-PIRK PV 21.18% (Run 1) / 21.96% (Run 2) / 21.59% (clean 24m) / 22.78% (clean 12m), net 22.98% / 22.79% / 22.50% / 23.43%, same 7-pool call (swaps TAMP-PIRK and JOEN-KARJ rank #5/#6) | pin: `dayfirst=True` on 2024-2026 ISO fee dates is directly contradicted by Core_Banking_Migration_Note_2024.pdf s1.1 ("entries posted from 1 January 2024 onward use ISO YYYY-MM-DD formatting"), losing 42 orders in 12m and 40 in 24m; dividing trailing 12m-24m orders by Oct-2026 stock Q_A = 3,169 is a period-mismatch denominator error when Q_A grew +52.8% over 24m (+17.1% over 12m) and orders(t) = -0.16 + 0.02702 * Q_A(t-1) (r = 0.9261, p = 8.12e-17) | class: contradicted + forced
- S3 full 58-month EWMA hl=12 | source: choice point | figure & call: TAMP-PIRK PV 29.22%, net 28.41%, mean 39.91%, same 7-pool call | pin: data check (CAR-TMP Stage A hazard underwent a structural drop from 0.14/mo in 2022-early 2023 to stationary 0.027/mo across all 38 months 2023-09 to 2026-10; full-58m hl=12 retains ~16% weight on the superseded pre-break regime, whereas post-break hl=12 gives 24.72% PV) | class: forced
- S3 non-exponential stage distributions (Erlang/Gamma k=2 or k=3, Lognormal CV=0.5) | source: choice point (you) | figure & call: TAMP-PIRK net 16.24% / 11.89% / 7.87%, mean 37.44% / 36.87% / 37.33%, same 7-pool call (0 flips) | pin: unidentifiable arbitrary shape parameter from aggregate monthly stock-flow counts; memoryless exponential stages are the unique Markov law identified by (Q_A, orders, Q_B, settled) and match Poisson proportional clearing (chi2/df = 0.81)
- S3 deterministic duration `T = 1/mu_A + 1/mu_B` (`exp(-r*T) * 1{T <= 24}`) | source: choice point (you) | figure & call: PORI-SATA 61.87% (Internal), JYVA-KESK 9.14% (External), JOEN-KARJ 35.01% (Hybrid), 3 pool flips | pin: SKO-2027-03 s1.2(b) explicitly specifies random-duration expectation `E[exp(-r * T) * 1{T <= 24}]`, not point evaluation at E[T], and data show proportional Poisson clearing (`orders(t) ~ Poisson(mu_A * Q_A(t-1))`, r = 0.9261, chi2/df = 0.81) incompatible with deterministic fixed-lag FIFO | class: stated + forced
- S3 single-stage exponential (5-year pooled 53.95%, recent EWMA-6 36.83%, 34m current stock 36.36%, 12m current stock 32.86%) | source: box wrong approach / choice point | figure & call: TAMP-PIRK net 47.58% / 34.31% / 33.95% (all flip TAMP-PIRK External -> Hybrid) or 31.23% (12m current stock, outside PV band at 32.86% PV) | pin: exact two-stage stock-flow identity from District_Court_Census_2021 + court_statutory_fee_ledger_2022_2026.tsv (`Q_A + Q_B == pending`, 0 error across 406 court-months) + CAR-TMP 12m forward settlement validation (single-stage EWMA error 30.04%, 5-yr 87.57% vs two-stage 3.32%) | class: forced
- Portfolio mean EAD-weighted instead of unweighted | source: choice point | figure & call: mean 39.96% (vs 39.27%), same 7-pool call | pin: SKO-2027-03 s2.1 ("Full-portfolio mean recovery equals the unweighted arithmetic mean of projected 24-month net discounted cash recovery rates across all seven active regional credit pools") | class: stated

Alternatives box status: filled (6 valid routes, 2 tempting wrong approaches; all reproduced; minor omission of `mu = -ln(1 - h)` and discrete Markov valid routes which keep the exact same call).

## prompt_instructions
- "What 24-month net discounted cash recovery rate (% EAD) should Savo-Karjala Osuusluotto book across our regional distressed-credit pools for 2027, and which pools belong in internal legal workout, hybrid agency servicing, or external portfolio sale?" -> Literal solver computes 24-month net discounted cash recovery rate (% EAD) per SKO-2027-03 across the 7 active pools and assigns each pool to Internal Legal (>= 52%), Hybrid Agency (32% to < 52%), or External Sale (< 32%). Author matches literally.
- "Back the channel calls with a linked Excel workbook showing the supporting calculations along with the full-portfolio mean recovery and total shortfall below the internal-legal hurdle." -> Literal solver delivers a linked Excel workbook containing the required SKO-2027-03 s2.2 schedules, unweighted full-portfolio mean recovery, and summed shortfall below 52.0%. Author matches literally.
- "Also include a CSV with each pool's 2027 recovery review figures and channel assignment for our credit register." -> Literal solver delivers a 7-row CSV sorted descending by projected net recovery rate with all SKO-2027-03 s2.2 columns and channel assignments. Author matches literally.

## margin
- Tightest threshold clearance across all 7 pools: VAAS-POHJ at 57.02% vs 52.0% Internal Legal hurdle (+5.02 pp; range across all defensible variants 55.62% to 58.97%, spread 3.35 pp, worst-variant clearance +3.62 pp).
- External Sale threshold (32.0%): highest External Sale pool is TAMP-PIRK at 25.36% (defensible range 24.46% to 25.97%, clearance -6.03 pp below 32.0%); lowest Hybrid Agency pool is JYVA-KESK at 38.98% (defensible range 38.56% to 40.17%, clearance +6.56 pp above 32.0%).
- Verdict: clear (zero defensible variants cross any hurdle or swap any pool channel).

## reproducibility
no random step (deterministic nonlinear least squares converging to max diff 3.37e-11 across widely separated starting points; exact algebraic stock-flow accounting; closed-form EWMA and analytical hypoexponential integral).

## result_map
- R1 | Gross collateral realization rate (% EAD) across all 7 active regional pools via parcel-level mortgage-priority deconvolution of settlement bundles | author label: Independent step 1 | hard: yes | depends_on: none | share: 25%
- R2 | 24-month discounted payroll-garnishment recovery rate (% EAD) across all 7 active pools via statutory first-cut super-priority deconvolution of employer batches | author label: Independent step 2 | hard: yes | depends_on: none | share: 25%
- R3 | 24-month judicial PV realization factor (%) across all 7 district courts via two-stage stock-flow conservation from 2021 census and fee ledger plus hypoexponential integral | author label: Independent step 3 | hard: yes | depends_on: none | share: 25%
- Combine | Combines Net(p) = Coll(p) * Court_PV(p) + Garn(p) to assign channels, portfolio mean 39.27%, and total shortfall 107.24 pp | author label: Combine | Recommendation share: 15%

Pair test:
- R1 vs R2: A solver who fits linear net-equity OLS on bundles (missing R1, getting KUOP-SAVO 40.62%) can still deconvolve sector garnishable wage shares from employer batches (getting R2 right, JOEN-KARJ 3.63%), and conversely Run 1 got R1 right (15.81%) while missing R2 (5.63%). Independent.
- R1 vs R3: A solver who deconvolves mortgage-priority waterfalls correctly (R1) can still mis-parse ISO court fee dates or use single-stage court velocity (missing R3, as both runs missed TAMP-PIRK's PV band), and vice versa. Independent.
- R2 vs R3: A solver who deconvolves sector garnishment shares correctly (R2, as Run 2 did at 3.61%) can still miss two-stage court clearing estimation (missing R3, as Run 2 missed TAMP-PIRK at 21.96%), and vice versa. Independent.

Independent steps: 3 independent steps pass the pair test (3 hard).
One main recommendation: yes (one unified 7-pool 2027 workout-channel recommendation fed by R1, R2, and R3).
One-insight sentence: "Deconvolve each loan's prior-ranking mortgage waterfall from settlement bundles using Kiinteistorekisteri deed ranks" (at most 25% of positive weight on its own, leaving R2 and R3 at 50% untouched; no single sentence makes the remaining two steps routine).

## insight_type
none (the task has 3 independent analytical steps and does not fail on one insight, rule application, or planted defect; note under improve that several synthetic construction tells were observed in code: exact round generating parameters 0.74/0.58/0.48/0.66/0.06 in Step 1 and 0.24/0.19/0.16/0.30 in Step 2, exact 1.15x EAD deed face on active loans, and an isolated 25x super-priority step jump in JOEN-KARJ starting on 2026-Q3).

## fairness_table
| Check | Result |
|---|---|
| Largest item weight (must be below 20) | 15 (REC); largest step item 14 |
| Final recommendation item weight (must be 15), and it contains no figure, count or band | 15, yes |
| Share per step (list each, target 20 to 30, none above 30, recommendation item not included) | R1: 25%, R2: 25%, R3: 25% |
| Independent steps (count from C0, three or more) and how many are hard (two or more) | 3 independent steps, 3 hard |
| Step-by-step labels | present |
| Instruction following plus small supporting asks (total, about 10) | 10 (10 IF items at 1 point each) |
| No criterion is graded against another step's result, and no own-basis or follow-through credit | yes |
| Every band contains your value, the author's value and every same-conclusion variant in the alternatives table | yes |
| Narrowest band on a modelled or estimated figure, as % of value (3% or more each side) | 3.00% (VAAS-POHJ gross collateral 74.00% to 78.58%) |
| Linked bands agree by arithmetic | yes (component criteria sit strictly inside their own step; no cross-step arithmetic item graded) |
| No two criteria grade the same number, the same claim, or a constant multiple of one | yes |
| No set or order criterion is all-or-nothing on marginal members | yes (all multi-pool items pass on at least 5 of 6 pools) |
| Every criterion is asked for by the prompt, or is the deciding figure | yes |
| Method or process items total 5 points or less, and only when the prompt asks how | yes (0 points) |
| Location of each criterion follows the prompt | yes (REC: either; R1/R2/R3 schedules and figures: workbook/CSV, graded from saved responses here because run files were not supplied) |
| No zero or negative weights | yes |
| The author's written answer would pass every criterion | yes |

## run_scores
- Run 1 score: 0.50 (50 / 100)
- Run 2 score: 0.86 (86 / 100)
- Mean score: 0.68 (fails the < 0.50 difficulty bar)
- Usable runs: 2 (both runs produced complete final responses with full pool tables and recommendation; deliverable files were not supplied locally, so per C2 step 3 all criteria were graded substantively from the explicit CSV and workbook tables reported in each saved response, representing the substantive score expected on the platform where both runs' .xlsx and .csv files are present)
- Instruction-following points assumed: 10 points (10 items at 1 point each, assumed passed for both runs)
- Shape: weight neither run earned = 14 points (Item 6, TAMP-PIRK judicial PV factor); weight both runs earned = 50 points (Item 1 REC 15, Item 2 R1 KUOP-SAVO 14, Item 3 R1 other 6 pools 11, IF 10); both runs did NOT fail the same criteria (Run 1 also failed Items 4, 5, and 7 = 36 points, which Run 2 passed); highest run score = 0.86.
- Criteria graded from files: none (runs' deliverable files were not provided locally; all criteria were graded from the saved final responses, which state exact cell-level workbook and CSV figures).
- Run 1 first-break label: `method_shortcut` | evidence: Run 1 solved Step 1 within 0.06 pp (`KUOP-SAVO 15.81%`), but on Step 2 hardcoded statutory surplus as `wage/3 - super_priority` multiplied by Jul-Oct 2026 employer capture ratios (`JOEN-KARJ 5.63%` vs `3.63%`, reconstructed to 0.000000 diff across all 7 pools) instead of deconvolving `gamma_sector`, and on Step 3 parsed 2024-2026 ISO fee dates with `dayfirst=True` while dividing trailing 24m orders by Oct-2026 stock `3,169` (`TAMP-PIRK 21.18%` vs `25.28%`, reconstructed to 0.000000 diff) | noticed deciding issue: yes (identified all three regional drivers and assigned all 7 pools to the exact right channels).
- Run 2 first-break label: `method_shortcut` | evidence: Run 2 solved Step 1 within 0.03 pp (`KUOP-SAVO 15.81%`), solved Step 2 within 0.02 pp (`JOEN-KARJ 3.61%`), and solved Step 3's two-stage stock-flow conservation (`3,169 Stage A / 1,103 Stage B`, 0 error) and hypoexponential integral, missing only `TAMP-PIRK`'s judicial PV band (`21.96%` vs `24.15% to 26.10%`, reconstructed to 0.000000 diff across all 28 pool figures) because it parsed 2024-2026 ISO fee dates with `dayfirst=True` (losing 42 auction orders in 12m) and divided trailing 12m orders by Oct-2026 stock `3,169` rather than period stock `Q_A(t-1)` | noticed deciding issue: yes (identified all three regional drivers and assigned all 7 pools to the exact right channels).

## lost_points
Run 1:
- Item 4 (14 pts, R2): Reports JOEN-KARJ 24-month discounted payroll-garnishment recovery rate as 5.633618% in Response 1 Section 2 table, outside the 3.50% to 3.75% band (from misspecified W/3 - SP employer-capture shortcut).
- Item 5 (11 pts, R2): Reports other 6 pools' garnishment rates as KUOP-SAVO 13.71%, KOUV-KYMI 9.78%, JYVA-KESK 9.90%, VAAS-POHJ 9.37%, PORI-SATA 7.32%, TAMP-PIRK 6.57% in Response 1 Section 2 table; 0 of 6 fall within their +-3% bands (requires at least 5 of 6).
- Item 6 (14 pts, R3): Reports TAMP-PIRK 24-month judicial PV realization factor as 21.179789% in Response 1 Section 2 table, outside the 24.15% to 26.10% band (from `dayfirst=True` ISO fee-date parsing bug plus trailing-24m flow divided by Oct-2026 stock).
- Item 7 (11 pts, R3): Reports other 6 pools' judicial PV factors in Response 1 Section 2 table; only 2 of 6 pass (PORI-SATA 58.08%, KUOP-SAVO 58.36%), while KOUV-KYMI 63.57%, VAAS-POHJ 61.27%, JYVA-KESK 52.04%, and JOEN-KARJ 54.35% fall below their bands (requires at least 5 of 6).

Run 2:
- Item 6 (14 pts, R3): Reports TAMP-PIRK 24-month judicial PV realization factor as 21.957798% in Response 2 Final answers table, outside the 24.15% to 26.10% band (from `dayfirst=True` ISO fee-date parsing bug plus trailing-12m flow divided by Oct-2026 stock). (Note: on Item 7, Run 2 passes 5 of 6 other courts, missing only JOEN-KARJ at 56.28% vs 56.59% to 60.69%.)

## must_fix
1. (blocking) Redesign the analytical steps that failed to stump the two platform runs so that the final channel call and at least two independent steps are genuinely missed by frontier solvers and the mean rubric score drops below 0.50:
   - Both Run 1 and Run 2 immediately solved Independent step 1 (parcel-priority waterfall deconvolution via `scipy.optimize.least_squares` from `SKO_Recovery_Valuation_Standard_2027.pdf` s1.2(a), within 0.06 pp on all 7 pools) and earned the full 15-point channel recommendation.
   - Run 2 also immediately solved Independent step 2 (sector garnishment deconvolution via `scipy.optimize.least_squares` from s1.2(c), within 0.02 pp on all 7 pools), and even Run 1's wrong `W/3 - SP` shortcut kept JOEN-KARJ inside External Sale.
   - Both runs also solved the intended analytical core of Independent step 3 (exact two-stage stock-flow conservation `Q_A + Q_B == pending` and the two-stage hypoexponential PV integral), keeping TAMP-PIRK in External Sale and missing TAMP-PIRK's PV band only due to a `dayfirst=True` ISO date-parsing slip plus trailing-flow/current-stock denominator mismatch.
   - Replace at least two of the three steps with independent analytical steps whose deciding inference cannot be directly transcribed into standard nonlinear least squares from a prose formula in the governing standard, ensure at least two hard steps flip the channel recommendation when missed by strong models, and re-run both platform responses to confirm a mean score strictly below 0.50.
2. (required, not blocking) In the Alternatives Box and sensitivity bands of `submission.md`, add the defensible continuous-time hazard conversion `mu = -ln(1 - h)` (TAMP-PIRK PV 26.07%, net 25.97%, portfolio mean 40.50%, shortfall 102.80 pp, same 7-pool call) and discrete-time monthly Markov chain (TAMP-PIRK PV 25.25%, mean 39.79%, shortfall 105.64 pp, same call), and revise the Step 2 label "unclipped OLS (30.98%)" to "super-priority-omitted OLS (30.98%)" to match the actual regression that produces 30.98%.

## improve
1. Remove synthetic construction tells in the input pack when rebuilding: use realistic non-round underlying parameters instead of exact two-decimal values (`0.74/0.58/0.48/0.66/0.06` in Step 1 and `0.24/0.19/0.16/0.30` in Step 2, which Run 2 explicitly spotted and rounded to), avoid an exact constant `1.15 * EAD` ratio on active Savo mortgage deed faces, and avoid an isolated 25x single-quarter jump in `JOEN-KARJ` super-priority (`15-27 EUR` -> `480 EUR` on `2026-Q3`, then `881 EUR` in `ACTIVE_BOOK`).
2. Save the platform runs' delivered `.xlsx` and `.csv` files alongside `runs/run1.md` and `runs/run2.md` in future audits so file-located workbook and CSV checks can be verified directly against delivered files rather than inferred from response tables.
3. Explicitly specify the exact bundle/batch/court subset cutoffs used for the F1, F2, and F3 diagnostic checks in Step-by-Step so every reported diagnostic bias reproduces uniquely.

## reasoning
Every deciding figure, total, channel assignment, and alternatives-box route in the author's answer reproduces exactly from the 14 input files, and the seven-pool recommendation is deterministically pinned across more than 15 forks with a clear 5.02 pp minimum hurdle margin, no random step, and no giveaway. The task also has three genuinely independent steps (R1 collateral priority deconvolution, R2 payroll-garnishment deconvolution, R3 two-stage court stock-flow and PV integration) with clean labels and no single-insight collapse. However, the task fails the difficulty gate decisively: on a frozen, fairness-passed rubric (15 REC, 25 R1, 25 R2, 25 R3, 10 IF; all bands >= 3.00% each side), Run 1 scores 0.50 and Run 2 scores 0.86 for a mean of 0.68, well above the 0.50 cutoff. Both runs nailed the exact seven-pool channel recommendation and all Step 1 collateral rates, Run 2 also nailed all Step 2 garnishment rates and 5 of 6 non-Tampere court PV factors, and even the lone item both runs missed (TAMP-PIRK's judicial PV factor) happened only because both runs mis-parsed 2024-2026 ISO fee dates with `dayfirst=True` and used trailing flow over current stock after already solving the two-stage stock-flow conservation and hypoexponential integral.

## feedback
Your answer is mathematically exact and well-pinned: every pool figure, total, and channel call reproduces cleanly from the inputs across three independent workstreams with a 5.02 pp margin.

However, the task failed the difficulty gate because the two responses averaged 68% on the rubric (Run 1 scored 50% and Run 2 scored 86%), above the below-50% bar. Both responses delivered the exact seven-pool channel call and reproduced all seven Step 1 collateral rates within 0.06 pp. Run 2 also reproduced all seven Step 2 garnishment rates within 0.02 pp and five of six non-Tampere court factors. On Step 3, both responses solved the two-stage stock-flow conservation and hypoexponential integral and placed Tampere in External Sale, missing Tampere's 24.15% to 26.10% PV band only from an ISO date-parsing slip and a denominator mismatch.

To fix this, redesign the analytical core of Steps 1, 2, and 3 so direct nonlinear least squares from the standard's definitions no longer yields the channel calls and component figures, bringing the two-run mean below 50%. Also add the continuous-hazard conversion (`mu = -ln(1 - h)`) to your alternatives box and clarify the Step 2 "unclipped OLS" label.

For what we are looking for, see https://project-sulfur.learn.joinhandshake.com/nov-09-updates.

**How your task was graded**

| # | Criterion | Points | Step | Run 1 | Run 2 |
|---|---|---|---|---|---|
| 1 | Recommends Internal Legal for KOUV-KYMI and VAAS-POHJ, Hybrid Agency for PORI-SATA and JYVA-KESK, and External Sale for TAMP-PIRK, JOEN-KARJ, and KUOP-SAVO. | 15 | Rec | Pass | Pass |
| 2 | Reports KUOP-SAVO gross collateral realization rate between 15.30% and 16.30% EAD. | 14 | 1 | Pass | Pass |
| 3 | Reports gross collateral realization rates within 3% bands for at least 5 of the other 6 active pools. | 11 | 1 | Pass | Pass |
| 4 | Reports JOEN-KARJ 24-month discounted payroll-garnishment recovery rate between 3.50% and 3.75% EAD. | 14 | 2 | Fail | Pass |
| 5 | Reports 24-month discounted payroll-garnishment recovery rates within 3% bands for at least 5 of the other 6 active pools. | 11 | 2 | Fail | Pass |
| 6 | Reports TAMP-PIRK 24-month judicial PV realization factor between 24.15% and 26.10%. | 14 | 3 | Fail | Fail |
| 7 | Reports 24-month judicial PV realization factors within defensible bands for at least 5 of the other 6 active pools. | 11 | 3 | Fail | Pass |
| IF | Instruction following (10 items, 1 point each) | 10 | | 10/10 | 10/10 |
| | **Score** | 100 | | 0.50 | 0.86 |

Stumped both runs: items 6 (step 3).
Both runs got right: items 1 (Rec), 2, 3 (step 1).
Step 1 was not missed by either run, so it is not doing any stumping.

Routes: blocking redesign of Steps 1, 2, and 3 to pass the < 0.50 difficulty gate through `stump-architect` (or `/fix-rubric` if rebuilding only the weakest steps while preserving any frozen step, though here both runs solved the recommendation and Step 1, Run 2 solved Step 2, and both runs solved Step 3 structurally, indicating a full core redesign via `stump-architect`); non-blocking Alternatives Box addition (`mu = -ln(1 - h)` and discrete Markov) and Step 2 "unclipped OLS" wording clarification through `submission-writeup`.
