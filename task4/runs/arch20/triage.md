# Triage: task4 Architecture 20 (Response 1, 2026-12-18)

- **Route:** `REDESIGN` (100.0/100 estimated; counterfactual 100.0; 0/3 hard steps missed; exact call landed; author confirmed "not stumped").
- **Resources:** 202 resources, single-response platform run saved verbatim at `task4/runs/arch20/run1.md`.
- **Target pack:** `target.zip` (`2217515396f11bc6484e26dcc40df9b6`), `prompt.txt` (`8b11beb054f7bc87d359888735d0daac`).

## Result-by-result map

| Step / Result | Golden (band) | Response 1 | Verdict | Precedent logged |
|---|---|---|---|---|
| Recommendation (`R5`, 15 pts) | `Kyoto-Sakyo` (PY 407.50, Avoided JPY 973.94M, #2 Kobe-Chuo 377.81) | `Kyoto-Sakyo` (PY 401.99, Avoided JPY 960.76M, #2 Kobe-Chuo 379.79, +22.20 gap) | **MADE (15/15)** | -- |
| Step 1 (`R1` + `R2`, 25 pts): Ecological routing | Osaka-Kita 335,956 [325,510-346,035]; Toyonaka 143,230 [138,933-148,473]; Osaka-Kita T1 0.6563 [0.6042-0.6760] | Osaka-Kita 335,955.94; Toyonaka 143,229.89; Osaka-Kita T1 0.656288; Kyoto 200,073.42 (0.00% error) | **MADE (25/25)** | `R270` |
| Step 2 (`R3`, 25 pts): Rebate-netted constant-quality inflation | Kyoto `u_27` JPY 8,010 [7,770-8,251]; Kobe `u_27` JPY 10,752 [10,430-11,075]; Kyoto `r` 6.01%/yr [5.15%-7.66%] | Kyoto `u_27` JPY 7,987.34; Kobe `u_27` JPY 10,708.45; Kyoto `r` 5.754%/yr (K=3 Gaussian mixture on 24-SKU FE + time) | **MADE (25/25)** | `R271` |
| Step 3 (`R4`, 25 pts): Imperfect-assay group-testing MLE + Dorfman | Sakai-Minami 123,242 [117,117-130,572]; Toyonaka 49,056 [47,136-51,303]; `Sp` 0.9179 [0.9042-0.9317] | Sakai-Minami 120,597.88; Toyonaka 48,316.84; `Se` 0.8968, `Sp = 1 - 0.0761 = 0.9239` (penalized 7-knot spline GAM pool-likelihood MLE + 200-bin optimal Dorfman) | **MADE (25/25)** | `R272` |
| Instruction following & deliverables (10 pts) | Ranked 11-site CSV + executive deck opening on Kyoto-Sakyo | `kansai_fy2027_lab_slate.csv` (11 rows) + `kansai_fy2027_capital_brief.pptx` (12 slides opening on Kyoto-Sakyo) | **MADE (10/10)** | -- |

## Root-cause postmortem (why all 3 steps were cracked cleanly)

1. **Step 1 (`R270`):** With 32 monthly observations and only 3 linearly independent tier volumes per district plus low noise (~1.3% CV) and exact conservation across active labs, unconstrained no-intercept OLS (`N_org ~ V_T1 + V_T2 + V_T3`) recovered exact simplex weights to 6 significant figures automatically.
2. **Step 2 (`R271`):** Panel `log(net_tariff) ~ SKU_FE + t` (equivalent to Time-Product Dummy) is an automatic frontier reflex whenever entering/discontinued SKUs appear; even `K=1` OLS (`5.639%`) and `K=3` BIC Gaussian mixture (`5.754%`) bypassed bilateral chaining completely and landed dead-center in the golden band once `REBATE_CREDIT` lines were netted per Charter Section 3.2(a).
3. **Step 3 (`R272`):** Charter Section 3.3(c) explicitly mentioned "observed physical screening assay behavior" (which Response 1 quoted directly as "the 'observed physical behavior' hook"), and comparing `k=1` vs `k=3,5,8` pool positivity immediately prompted fitting a joint `(Se, FP)` penalized-spline pool-level Bernoulli MLE plus 200-quantile-bin optimal Dorfman throughput.

## Action

Mark Architecture 20 spent in `cards/task4.json` and `pipeline.json`, log `R270`, `R271`, `R272` in `precedents.json`, record `## Tried and rejected` in `DESIGN_NOTE.md`, and re-root `task4` to Architecture 21 in a brand-new world and decision structure with zero overlap with `R270`–`R272`.
