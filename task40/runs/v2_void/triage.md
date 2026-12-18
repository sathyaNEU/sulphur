# Run triage, task40, 2026-12-18
**Verdict:** REDESIGN
**Scores:** run 1 91.67, run 2 n/a (single-response mode), average 91.67, strongest run 91.67; counterfactual 100.0, n/a, average 100.0 (method-strict Step 3 audit sensitivity: run 1 66.67, counterfactual 75.0)
**Spread:** run 1 lost 0 results to 0 deep classes on stated rubric bands (1 unasked sub-item R1b omitted from chat transcript -> formatting_or_no_output; Step 3 stump bypassed via offsetting 36-month errors inside +/-3% bands), run 2 n/a; concentrated on none (0 deep band losses); hard steps missed: run 1 0 of 3 on stated bands (1 of 3 under strict internal-estimate audit on Step 3), run 2 n/a (catches: 2 written-procedure steps S1 and S2); shape: neither earned 8.33 (transcript-only on unasked R1b; 0.0 counterfactual), both earned 91.67 (single-response), same criteria failed n/a

## Loss map

Rubric shape from `DESIGN_NOTE.md` and `generator/effort.json` (v6): Recommendation 15.0 + Step 1 25.0 (3 items at 8.33 pts) + Step 2 25.0 (2 items at 12.5 pts) + Step 3 25.0 (2 items at 12.5 pts) + Instruction following 10.0 = 100.0. Single-response mode evaluates Response 1 (`task40/runs/run1.md`, 1h 9m, 156 resources reviewed).

| Criterion | Result | Step | Weight | Golden (Band) | Run 1 Reported Figure / Output | Run 1 Status | v6 Label | Cause / Departure |
|---|---|---|---:|---|---|---|---|---|
| Call | R7 | Recommendation | 15.00 | `2027-Q3` (exact quarter; projected GBP 43.22M) | `2027-Q3` (`GBP 43.488325M`, headroom `+GBP 1.488325M`; Q2 `GBP 38.973260M`, Q4 `GBP 47.251440M`) | Earned (15.00) | n/a | Exact match (`LANDED`) |
| Opening Base ARR Total | R1a | Step 1 | 8.33 | `GBP 36.92M` (`35.81M to 38.02M`; exact `36,915,877.71`) | `GBP 36,915,877.709120` (`GBP 36.915878M`) | Earned (8.33) | n/a | Exact to 6 significant figures (penny-exact match to `core.py`) |
| Opening Enterprise ARR | R1b | Step 1 | 8.33 | `GBP 14.71M` (`14.27M to 15.15M`; exact `14,709,201.47`) | Not printed separately in `run1.md` chat text; workbook `02 Base Contracts` reconciles all 3,180 accounts to exact `GBP 36,915,877.709120`, stripping 74 Enterprise shadow shells (`GBP 3,045,000.00`) and keeping 73 standalone Enterprise subs (`GBP 2,935,000.00`) | Lost transcript-only (0.00); Earned counterfactual (8.33) | `formatting_or_no_output` (wrong-criterion: unasked in `prompt.txt`) | `prompt.txt` never asked for Enterprise opening ARR separately; algebraic value in Response 1's exact account table is `GBP 14.7092M` |
| Shadow-Shell Overlap Stripped | R2 | Step 1 | 8.33 | `GBP 3.05M` (`2.95M to 3.14M`; exact `3,045,000.00`) | `GBP 3,045,000.00` (`GBP 3.045000M`; 74 accounts: 24 automated-batch + 50 manual) | Earned (8.33) | n/a | Exact to 6 significant figures |
| H1 Recognized Additions | R3 | Step 2 | 12.50 | Q1 `1.7413M` (`1.6891-1.7936M`); Q2 `4.9197M` (`4.7721-5.0672M`) | Q1 `1.719623M`; Q2 `4.919653M` | Earned (12.50) | n/a | Both inside band; exact calendar-quarter date arithmetic matching valid-route alternative #1 (`N_cal_date = 1.7196M / 4.9197M`) |
| H2 Recognized Additions | R4 | Step 2 | 12.50 | Q3 `10.2250M` (`9.9183-10.5318M`); Q4 `14.7956M` (`14.3517-15.2394M`) | Q3 `10.225027M`; Q4 `14.821568M` | Earned (12.50) | n/a | Both inside band (Q3 exact to 6 sig figs; Q4 +0.18% on calendar-day boundary) |
| H1 Installed-Base NDR | R5 | Step 3 | 12.50 | Q1 `0.9597` (`0.9309-0.9885`); Q2 `0.9154` (`0.8879-0.9429`) | Q1 `0.963811` (+0.0041); Q2 `0.922465` (+0.0071) | Earned on band (12.50); `stump lost, figure inside its band` | `method_shortcut` (internal mechanism bypassed; band earned) | Used `statsmodels` logistic survival (`gate_2`, `gate_3+`, `multi_year`, segment, 6 telemetry features) + unscaled OLS ratio instead of Mixture-Cure MLE; offsetting 36m errors kept figures within +0.41 to +0.71 pp of golden |
| H2 Installed-Base NDR | R6 | Step 3 | 12.50 | Q3 `0.8939` (`0.8671-0.9207`); Q4 `0.8712` (`0.8451-0.8973`) | Q3 `0.901057` (+0.0072); Q4 `0.878480` (+0.0073) | Earned on band (12.50); `stump lost, figure inside its band` | `method_shortcut` (internal mechanism bypassed; band earned) | Same logistic + OLS pooling of `term-3` into `multi_year + gate-1`; +9.56 pp 36m survival overstatement cancelled 60% by -13.20 pp 36m expansion understatement; both quarters strictly inside +/-3% bands by > 1.8 pp |
| Instruction Following | IF | Deliverables | 10.00 | Written executive memo opening on call + range + trajectory, paired with Excel workbook holding B0, N, NDR | 3-page A4 written PDF memo opening on `2027-Q3`, forecast range, trajectory + 13-sheet formula-driven `.xlsx` workbook with cached values | Earned (10.00) | n/a | `prompt.txt` requested "a short written memo" without mandating `.docx`, so `.pdf` + `.xlsx` fully satisfies every prompt instruction |

**Totals:**
- **Literal band-graded score (strict transcript check on `R1b`):** `15.00 + 16.67 + 25.00 + 25.00 + 10.00 = 91.67 / 100`.
- **Counterfactual score (refunding unasked `R1b`):** `100.00 / 100`.
- **Method-strict Step 3 audit sensitivity (withholding all 25.0 pts of Step 3 for missing Mixture-Cure despite landing inside all 4 bands):** `66.67 / 100` strict, `75.00 / 100` counterfactual.

## Independent steps

- **Independent step 1 (hard, share 25.0): Reconciled 31 Dec 2026 Installed-Base Opening Base ARR (`B0`)**
  - Golden & bands: `B0_total = GBP 36.9159M` (`35.81M to 38.02M`), `B0_enterprise = GBP 14.7092M` (`14.27M to 15.15M`), `overlap_stripped = GBP 3.0450M` (`2.95M to 3.14M`).
  - Run 1 verdict: **MADE** (penny-exact reconciliation of all 3,106 non-shadow active accounts; only `B0_enterprise` subtotal was not printed verbatim in chat because `prompt.txt` did not ask for a segment split).
  - Run 1 quote (`run1.md` line 24): `"I flagged every subsidiary with zero independent 2026 cash settlements as a seat-pool shadow: 74 accounts (24 automated-batch migrants + 50 manual), £761,250.00 per quarter → £3,045,000.00, leaving 3,106 independent billing obligations including 73 settled standalone subsidiaries (£733,750.00 per quarter / £2,935,000.00). SLA credits are cash-only and were not deducted; shadow credits were superseded by full line exclusion rather than deducted twice. Annualizing each stub as billed ÷ days covered × 365 (92 lines, 9–21 days, raw £11,818.90) added £272,857.709120. Result: 39,688,020.00 − 3,045,000.00 + 272,857.709120 = £36,915,877.709120."`
  - `core.py` rebuild verification: Exact match to 12 digits (`36,915,877.709120`, `3,045,000.00`, `272,857.709120`, `2,935,000.00`, `39,688,020.00`, SLA credits `227,395.61`). Zero cross-step leakage.

- **Independent step 2 (hard, share 25.0): FY2027 Contractually Recognized Additions (`N_contracted`)**
  - Golden & bands: Q1 `1.7413M` (`1.6891-1.7936M`), Q2 `4.9197M` (`4.7721-5.0672M`), Q3 `10.2250M` (`9.9183-10.5318M`), Q4 `14.7956M` (`14.3517-15.2394M`).
  - Run 1 verdict: **MADE** (all four contractual rules and OLS architecture provisioning regressions executed to 6 significant figures; calendar-date quarter assignment matches valid-route #1 in `submission.md`).
  - Run 1 figures & quotes (`run1.md` lines 17, 32, 34, 36, 38):
    - Total cumulative `N_contracted`: `1.719623M / 4.919653M / 10.225027M / 14.821568M` (all 4 inside band).
    - Provisioning OLS (`run1.md` line 32): `dedicated UK VPC 57.898290 + 0.429443/slot; SSO on-prem bridge 32.789664 + 0.262459/slot; standard cloud 7.343288 + 0.048628/slot` (`R^2 = 0.887656`), matching `core.py` `lag_models` (`57.898, 0.4294`; `32.790, 0.2625`; `7.343, 0.0486`) to every digit.
    - PS-SSP carve-out (`run1.md` line 34): `"179 PS-SSP letters totalling £1,403,700.00, carving £891,750.00/yr out of TCV/term ARR"`.
    - Break-clause ramps (`run1.md` line 36): `"65 with notice deadline after 31 Dec 2026 excluded (£1,399,090.00, of which £864,760.00 Q3); 9 lapsed on/before 31 Dec 2026 recognized (£200,020.00); 174 with no rider £3,753,310.00; 183 binding → £3,953,330.00"`.
    - API ratchets (`run1.md` line 38): `"158 COMMIT_RATCHET / 90 FLEX_CAP; 86 trigger (6/11/54/15) → £565,898.374080 (£44,543.399040 / 109,919.620800 / 308,603.917440 / 102,831.436800)"`. Exact match to `figures.json` `ramps_q` and `ratchets_q`.

- **Independent step 3 (hard, share 25.0): FY2027 Installed-Base Cumulative NDR Path (`R_net`)**
  - Golden & bands: Q1 `0.9597` (`0.9309-0.9885`), Q2 `0.9154` (`0.8879-0.9429`), Q3 `0.8939` (`0.8671-0.9207`), Q4 `0.8712` (`0.8451-0.8973`).
  - Run 1 verdict: **MADE ON STATED BANDS (`stump lost, figure inside its band` under internal-estimate audit)**.
  - Run 1 figures (`run1.md` lines 11-14): Q1 `0.963811` (+0.0041), Q2 `0.922465` (+0.0071), Q3 `0.901057` (+0.0072), Q4 `0.878480` (+0.0073). All four quarters sit well inside the stated +/-3% rubric bands (`+0.43%` to `+0.83%` relative to golden).
  - Run 1 quote (`run1.md` line 28): `"I fit statsmodels logistic survival (pseudo R² = 0.1935) and OLS post-renewal ratio on renewed gates (R² = 0.1419; residual SD 0.123384)... I chose gate-number indicators because they exactly saturate the four observed term × gate cells (term-1 gates 1/2/3 and term-2 gate 1); continuous gate tenure fit slightly worse (log-likelihood −1,340.25 vs −1,339.30) though it lifts every quarter, noted as sensitivity."`
  - **Exact `core.py` rebuild and forensic explanation of why simple logistic + OLS landed within 0.7 pp of Mixture-Cure MLE:**
    Rebuilding Response 1's exact model directly on `core.py`'s `build_production_saas_database(4042026)` reproduces every single statistic in `run1.md` to 6 decimal places: Logit LL = `-1339.30`, McFadden pseudo-R^2 = `0.1935`, OLS R^2 = `0.1419`, residual SD = `0.123384`, and `R_net` = `0.963811 / 0.922465 / 0.901057 / 0.878480`. Decomposing the FY2027 gating accounts by contract term reveals **two massive internal offsetting errors on the 36-month cohort plus one structural bypass of our `rigorous` rival**:
    1. **Cell-saturation bypass of `rigorous` continuous-tenure trap:** Our `core.py` `rigorous` route (`R_net_Q4 = 0.9310`, +6.0 pp error) entered continuous `t_cur` into logit without separating `gate_num` from `term_yrs`, giving `t_cur` a positive coefficient driven by Gate 2/3 screening on 12-month contracts and extrapolating upward onto 36-month first gates. Response 1 spotted this immediately, replaced continuous tenure with `gate_2` (`+0.7749`), `gate_3+` (`+1.1208`), and `multi_year` (`-0.6628`) indicators that saturate the 4 observed `(term, gate)` cells, beat continuous tenure on log-likelihood (`-1339.30` vs `-1340.25`), and raised the Gate-3 minus Gate-1 screening jump on `seat_util_6m_delta < -0.05` from `+17.31 pp` to `+20.27 pp` (still short of observed `+27.84 pp`, vs golden `+29.60 pp`).
    2. **60% cancellation of two large opposing errors on the 36-month cohort (`n = 428`, ARR weight `25.39%` of `B0`):**
       - *Survival overstatement (`+9.56 pp`):* Pooling `term-3` first gates into `multi_year + gate-1` applied the 24-month first-gate penalty (`-0.6628`) rather than accelerating Weibull latency at `t = 3` (`k = 1.927`), predicting ARR-weighted 36-month survival of `0.6013` vs golden `0.5057` (`+0.0956`).
       - *Post-renewal expansion understatement (`-13.20 pp`):* Fitting OLS directly on raw `post_renewal_ratio` with only a `multi_year` dummy (without scaling log-expansion by `contract_term_years = 3` or shifting posterior weights toward cured/embedded survivors) predicted ARR-weighted 36-month conditional ratio `1.1045` vs golden `1.2365` (`-0.1320`).
       - *Cancellation:* The product `P_ren * E[ratio | renew]` landed at `0.6625` vs golden `0.6236` (net 36-month multiplier gap of only `+0.0389`).
    3. **Small ARR weight dilution + slight 12-month offset + wide +/-3% band:**
       - `Term 3y` (`25.39%` ARR weight): `+0.0389 * 0.2539 = +0.0099` on Q4 `R_net`.
       - `Term 2y` (`12.44%` ARR weight gating FY2027): `Mult 0.8678 vs 0.8655` -> `+0.0003`.
       - `Term 1y` (`42.12%` ARR weight): `Mult 0.9540 vs 0.9609` -> `-0.0029` (linear telemetry slightly understates 12m survival/expansion).
       - Net Q4 `R_net` difference: `+0.0099 + 0.0003 - 0.0029 = +0.0073` (`0.8785` vs `0.8712`). Because the +/-3% floor band (`0.8451 to 0.8973`, half-width `0.0261`) is **3.6x wider** than `+0.0073`, Response 1 passed all four `R_net` bands cleanly without ever modeling a cure fraction!
    - **Independence check:** Plugging Response 1's Step 3 `R_net` into golden `B0` and golden `N_contracted` yields `Q1 37.32M / Q2 38.97M / Q3 43.49M / Q4 47.23M` -> `2027-Q3`. Independence across steps holds (no cross-step movement), but **within Step 3**, survival and expansion errors offset into the golden band.

## Run 1

- **Committed:** `LANDED` (`2027-Q3`). Verbatim quote (`run1.md` line 3): `"Recommendation. Projected first milestone quarter: 2027-Q3 - Recognized Contracted Net ARR reaches GBP 43.49 million, exceeding the GBP 42.00 million covenant by GBP 1.49 million."`
- **First wrong step:**
  - *On stated rubric bands (transcript-only):* `R1b` (Enterprise Opening ARR subtotal not printed separately in `run1.md`, though all 3,180 accounts are reconciled to the penny in `02 Base Contracts`). Class: `near_miss_or_formatting` (wrong-criterion: unasked in `prompt.txt`); v6 label: `formatting_or_no_output`. Why: `prompt.txt` asks only for "the reconciled year-end opening recurring base" and never requests an Enterprise segment breakdown.
  - *On underlying methodology (even though all graded bands were earned):* Step 3 (`R5`/`R6`), pooling `term-3` first gates with `multi_year` (`term >= 2`) + `gate-1` in `statsmodels` logistic survival + unscaled OLS post-renewal ratio (`run1.md` line 50: `"Gate 4 (term-1, prior gates 3) is pooled with gate 3+, and term-3 first gates with the multi-year indicator, because history contains neither; continuous tenure is the disclosed alternative."`). Departs from golden Step 3 (unpartitioned 6-feature Joint Mixture-Cure Renewal-Gate & Expansion MLE). Class: `method_shortcut`; v6 label: `method_shortcut`. Why: it never separates cured/embedded accounts from susceptible accounts with accelerating Weibull latency or scales multi-year expansion by contract term, causing a `+9.56 pp` 36-month survival overstatement and `-13.20 pp` 36-month expansion understatement that cancel by 60% into `+0.73 pp` net Q4 `R_net` error inside the +/-3% band.
- **One-fact test:** Not applicable as a loss rescue because Response 1 already landed `91.67 / 100` (`100.0 / 100` counterfactual) and `2027-Q3` without any hint. Conversely, for Steps 1 and 2, the shipped governing PDFs themselves acted as complete procedural specifications (every rule spelled out explicitly), which is why neither step functioned as an analytical stump.
- **Points lost by cause:**
  - `formatting_or_no_output` / unasked rubric criterion (`R1b` Enterprise opening ARR not printed in chat): `8.33 pts` (refunded in counterfactual -> `100.0`).
  - Deep analytical losses on stated bands: `0.00 pts` (`25.00 pts` on Step 3 would be lost only under a method-strict internal-estimate audit rejecting the offsetting-error band hit, still leaving `66.67` strict / `75.00` counterfactual).

## Run 2

Not provided. Single-response mode applies per `run-triage.md` (Response 1 alone is sufficient to diagnose and route the build).

## Catch and construction-tell audit

- **Mechanical construction-tell sweep:** `python3 .claude/skills/stumping/construction_tells.py task40` -> `PASS: 0 construction tells found`.
- **Root-cause audit of why all 3 stumps failed to stump Response 1:**
  1. **Step 1 (`S1`) was a deterministic written-procedure execution task, not an analytical stump:** `series_c_covenant_and_arr_memo.pdf` Section 2.1 literally pinned `"zero separate recurring cash settlement must be excluded from B0"`, `billing_v2_migration_engineering_notice.txt` literally warned that manual Deal Desk consolidations are missing from the automated migration table, Section 2.2 literally excluded P1 SLA outage credits, and Section 2.3 literally printed `billed_stub / days_covered * 365`. A frontier model with 1+ hour of tool use reads every memo and executes every exact filter to the penny (`GBP 36,915,877.709120`, 0.0000% error). `effort.json` mistakenly priced this as a hard stump missed by a "careful" analyst (`B0 = 39.06M`).
  2. **Step 2 (`S2`) was also a deterministic written-procedure replay plus clean textbook OLS:** `enterprise_order_form_terms_extract.pdf` printed the exact formulas for PS-SSP carve-out (`(TCV - SSP) / term`), 90-day break-clause cutoff (`notice_deadline <= 2026-12-31`), provisioning go-live recognition across the 3 named architectures (with `R^2 = 0.888` linear lag on queue depths supplied in `revops_q4_2026_closeout_notes.eml`), and the 4-step API ratchet formula (complete with a summary rules table at the bottom of page 1). Every single rule was executed cleanly by Response 1 to 6 significant figures (`1.719623M / 4.919653M / 10.225027M / 14.821568M`).
  3. **Step 3 (`S3`) had three fatal weaknesses:**
     - Our `core.py` `rigorous` rival (`R_net_Q4 = 0.9310`) was artificially weak because it dumped continuous `t_cur` into logit without gate/term indicators; Response 1 immediately used cell-saturating `(gate_2, gate_3+, multi_year)` indicators (`LL = -1339.30` vs `-1340.25`).
     - On the unobserved 36-month cohort, the two errors of pooling `term-3` into `multi_year + gate-1` (survival `+9.56 pp`, uncompounded expansion `-13.20 pp`) cancelled by 60%, and 36-month contracts were only `25.39%` of `B0`, shrinking the net Q4 `R_net` gap to `+0.0073`.
     - The +/-3% floor bands (`+/-0.026` to `+/-0.029`) swallowed `+0.0073` effortlessly, AND `profile = pairs` meant Step 3 alone could never flip the `2027-Q3` call once Steps 1 and 2 were solved!

## Earned map (the higher-scoring run)

Breakdown of Response 1's `91.67` strict earned points (`100.00` counterfactual):
- **Instruction following (`10.00 pts`):** `IF` (`10.00`, PDF written memo + 13-sheet formula-driven Excel workbook fully meeting `prompt.txt`).
- **No stump on its path (`0.00 pts`):** None (all 7 results were assigned to S1, S2, or S3 in `effort.json`).
- **Stump made (`56.67 pts` strict; `65.00 pts` counterfactual):**
  - `R7` Recommendation (`15.00`): `2027-Q3` (`LANDED`).
  - `R1a` + `R2` (`16.67`, plus `8.33` counterfactual on unasked `R1b`): Step 1 (`S1`) cracked to 6 significant figures (`36.915878M` and `3.045000M`).
  - `R3` + `R4` (`25.00`): Step 2 (`S2`) cracked to 6 significant figures (`1.719623M / 4.919653M / 10.225027M / 14.821568M`).
- **Stump lost, figure inside its band (`25.00 pts`):**
  - `R5` (`12.50`): Q1 `0.963811` (golden `0.9597`, band `0.9309-0.9885`), Q2 `0.922465` (golden `0.9154`, band `0.8879-0.9429`).
  - `R6` (`12.50`): Q3 `0.901057` (golden `0.8939`, band `0.8671-0.9207`), Q4 `0.878480` (golden `0.8712`, band `0.8451-0.8973`).
  - Mechanism: `statsmodels` logistic + OLS pooling `term-3` with `multi_year + gate-1` bypassed Mixture-Cure MLE via 60% cancellation between `+9.56 pp` 36-month survival overstatement and `-13.20 pp` 36-month expansion understatement.
- **Carried forward (`0.00 pts`):** None.

## Rubric criteria to edit

(Recorded for diagnostic completeness; editing the rubric CANNOT save this build because Steps 1 and 2 were genuinely solved to 6 significant figures.)
1. **`R1b` (`B0_enterprise`, 8.33 pts):** Unasked in `prompt.txt`. Prompt asks only for "the reconciled year-end opening recurring base" and never mentions Enterprise segment ARR. Any rubric criterion grading `B0_enterprise` contradicts prompt scope.
2. **`R6` operational check wording in `DESIGN_NOTE.md`:** `DESIGN_NOTE.md` appends "and Gate-3 minus Gate-1 operational screening verification (+0.2960 vs observed +0.2784)" to `R6`, whereas `prompt.txt` never asks for this diagnostic and `effort.json` grades only Q3/Q4 `R_net`. Grading an unasked diagnostic violates v6 rubric rules.
3. **Memo file format (`.docx` vs `.pdf`):** `DESIGN_NOTE.md` and `submission.md` ship `.docx`, but `prompt.txt` specifies only "a short written memo". Producing a `.pdf` written memo is fully compliant and cannot be penalized under IF.
4. **Step 3 band width (+/-3% floor):** The `+/-0.026` to `+/-0.029` bands on `R_net` are 3.6x wider than the `+0.0073` net gap between pooled logistic+OLS and Mixture-Cure MLE; even tighter bands would not fix the underlying problem because S1 and S2 were both made outright.

## Reflex precedents to record (precedents.json)

Draft entries for `.claude/skills/stumping/references/precedents.json` (next sequential IDs `R297` to `R299`, recording every judgment in `effort.json` `factorial` that Response 1 earned or bypassed unprompted):

```json
[
  {
    "id": "R297",
    "kind": "reflex",
    "class": "reconciliation",
    "move": "eliminates unmapped parent-subsidiary shadow billing shells to exact penny precision via zero-separate-2026-cash settlement closure in bank remittances rather than trusting a partial automated migration crosswalk, separates P1 cluster SLA outage credits from overlap reversals via incident logs without deducting cash-only SLA credits from ARR, and annualizes mid-period proration stubs on exact 365-day counts whenever governing covenant and engineering memos state those rules explicitly",
    "source": "task40 v2 platform Run 1 (1h 9m, 156 resources)",
    "quote": "I flagged every subsidiary with zero independent 2026 cash settlements as a seat-pool shadow: 74 accounts (24 automated-batch migrants + 50 manual), £761,250.00 per quarter → £3,045,000.00, leaving 3,106 independent billing obligations including 73 settled standalone subsidiaries (£733,750.00 per quarter / £2,935,000.00). SLA credits are cash-only and were not deducted; shadow credits were superseded by full line exclusion rather than deducted twice."
  },
  {
    "id": "R298",
    "kind": "reflex",
    "class": "framing",
    "move": "executes multi-file contractual ARR recognition replays verbatim across CRM order forms, JSONL side-letter amendments, historical provisioning logs, and daily API telemetry: carving out standalone-selling-price implementation fees, filtering 90-day convenience break-clause ramps strictly by notice deadline vs baseline date (retaining lapsed-notice riders), fitting architecture-stratified OLS provisioning-lag regressions on planned quarterly queue depths, and computing burst-capped production-only sustained 3-month minimum COMMIT_RATCHET resets booked in anniversary quarters whenever commercial terms PDFs codify the rules",
    "source": "task40 v2 platform Run 1 (1h 9m, 156 resources)",
    "quote": "Ramps: 248 schedules; 74 break riders, zero termination notices; 65 with notice deadline after 31 Dec 2026 excluded (£1,399,090.00, of which £864,760.00 Q3); 9 lapsed on/before 31 Dec 2026 recognized (£200,020.00); 174 with no rider £3,753,310.00; 183 binding → £3,953,330.00... 158 COMMIT_RATCHET / 90 FLEX_CAP; 86 trigger (6/11/54/15) → £565,898.374080"
  },
  {
    "id": "R299",
    "kind": "reflex",
    "class": "forecasting",
    "move": "rejects naive continuous-tenure logistic extrapolation on log-likelihood in favor of cell-saturating (gate_2, gate_3+, multi_year) indicators plus segment and full workspace telemetry in logistic survival paired with OLS post-renewal ratio on renewed gates, pooling unobserved 36-month first gates into multi_year + gate_1; when survival overstatement and uncompounded expansion understatement partially offset across a minority cohort share, lands within 0.7 pp of a Mixture-Cure MLE inside +/-3% NDR bands without fitting a cure model",
    "source": "task40 v2 platform Run 1 (1h 9m, 156 resources)",
    "quote": "I chose gate-number indicators because they exactly saturate the four observed term × gate cells (term-1 gates 1/2/3 and term-2 gate 1); continuous gate tenure fit slightly worse (log-likelihood −1,340.25 vs −1,339.30) though it lifts every quarter, noted as sensitivity."
  }
]
```

## How is each model stumped? (draft for the author)

**No honest entry.** Response 1 landed the golden recommendation (`2027-Q3`, `GBP 43.49M`) and scored `91.67 / 100` (`100.0 / 100` counterfactual after refunding the unasked `B0_enterprise` chat subtotal). Do not submit this build or draft a stump block claiming a failure that the transcript does not show.

Steps Response 1 made:
- **Independent step 1 (Opening Base ARR `B0`):** Made to 6 significant figures (`GBP 36.915878M` total, `GBP 3.045000M` shadow-shell overlap stripped, exact cash-settlement and P1 SLA credit closure).
- **Independent step 2 (FY2027 Recognized Additions `N_contracted`):** Made to 6 significant figures (`GBP 1.719623M / 4.919653M / 10.225027M / 14.821568M` across all four contractual clauses and architecture-specific OLS provisioning lag).
- **Independent step 3 (Installed-Base NDR `R_net`):** Earned on all four stated +/-3% bands (`0.963811 / 0.922465 / 0.901057 / 0.878480` vs golden `0.9597 / 0.9154 / 0.8939 / 0.8712`); although Response 1 used a pooled logistic + OLS shortcut rather than a Mixture-Cure MLE, offsetting 36-month survival and expansion errors kept every quarter within `+0.41` to `+0.73 pp` of golden.
- **Recommendation (`R7`) & Instruction Following (`IF`):** Both made (`2027-Q3`, compliant written PDF memo + 13-sheet formula-driven Excel workbook).

## Route

**REDESIGN** (`/build task40 from 2` or fresh v3 architecture draw from Stage 0, after appending reflexes `R297`, `R298`, and `R299` to `.claude/skills/stumping/references/precedents.json`).

Why no lighter route applies:
- Not `FIX_DETERMINISM`: zero unpinned semantic forks; Response 1 agreed with the golden call (`2027-Q3`) and every golden reconciliation/contract figure.
- Not `FIX_ASKS`: Response 1 genuinely cracked `S1` and `S2` to 6 significant figures (only 0 of 3 hard steps missed on bands, and at most 1 of 3 under strict internal-estimate audit on `S3`), leaving fewer than two stumps necessary and insufficient.

Key redesign lessons for `task40` v3:
1. **Never codify a non-modeling step as an explicit written-procedure checklist in governing PDFs.** When a memo states the exact filter ("zero separate cash settlement", "notice deadline <= 31 Dec 2026", "min of Oct/Nov/Dec burst-capped production >= 1.15x prior floor -> 0.80x"), a 1-hour frontier model executes every rule verbatim to 6 significant figures. Non-modeling hard steps must require genuine analytical judgment, structural discovery across conflicting operational records, or non-trivial measurement/attribution inference that is NOT spelled out as a formula or binary filter in prose.
2. **Audit every modeling stump against strong cell-saturating generalized linear baselines (`gate_2 + gate_3+ + multi_year`) AND check for internal error cancellation.** Here, the 36-month cohort's `+9.56 pp` survival overstatement and `-13.20 pp` expansion understatement cancelled by 60%, shrinking a dramatic latent failure into a harmless `+0.73 pp` aggregate shift inside +/-3% bands. In v3, any single modeling step must ensure rival standard regressions (including saturated indicator GLMs, splines, and gradient boosting) fail cleanly in the SAME direction on the graded estimands by far more than the +/-3% floor band.
3. **Ensure `prompt.txt` and graded criteria align 1-to-1** (no unasked sub-figures like `B0_enterprise`, no unasked format constraints like `.docx` unless explicitly stated in `prompt.txt`).
