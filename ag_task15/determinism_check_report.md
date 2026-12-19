# Holistic Audit v6 — Determinism Mode Pre-Platform Report (`ag_task15`)

In-house replay of the platform's Holistic Audit v6 (`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`), `determinism` mode (Step 0, Part A, Part B, Gates A–E, and House Rules 1–10), run on 2026-12-19 in strict isolated workspace `/tmp/holistic-ag_task15-determinism-0wcjzgor` staged via `python3 .claude/skills/determinism-check/holistic.py ag_task15 --mode determinism`.

- **Workspace manifest md5s**:
  - `prompt.txt`: `e73dcefa8cdb130a0589960a49ceeea7`
  - `target.zip`: `dd3ff058db953b9d40aa14346f5d5fe6` (11 input files)
  - `submission.md`: `e484d391ad65d25773ad9ac820937da2`
- **Isolation note**: Strictly obeyed `determinism-judge.md` Contract #3. Only the isolated workspace (`audit_prompt.md`, `manifest.json`, and the 11 files in `inputs/`) was read; `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `golden/`, `runs/rubric.md`, prior reports, and all other tasks were never accessed. Cross-artifact tie-out below covers all artifacts inside the isolated audit surface (`prompt.txt`, all 11 shipped input files, and all written answer blocks of `submission.md`).

---

## Executive Summary

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Rule 8 (Zero template closeout in answer blocks):** `PASS`
- **Rule 9 (Zero planted model-selection contests):** `PASS`
- **Rule 10 (Production-data realism & mixed step kinds):** `PASS`
- **Audit fields:**
  - `correctness`: `correct`
  - `figures_checked`: `29` (9 headline supplementary figures, 5 Combine quarterly cash-flow checkpoints, 6 Alternatives Box valid routes, 9 Step-by-Step / Alternatives Box hurried & wrong-approach claims)
  - `mismatches`: `0` (all headline figures and checkpoints reproduce to reported precision; max rounding delta on Q2/Q4 FY2028 cumulative CF is `GBP 0.1k`, `< 0.005%`)
  - `decision_reproduces`: `yes` (`Q1 FY2028`; cumulative undiscounted net incremental cash flow = `GBP 1,416.9k` in Q4 FY2027 vs `GBP 1,805.0k` in Q1 FY2028 against the `GBP 1,645.0k` upfront outlay)
  - `determinism`: `pinned`
  - `unpinned_forks`: `none` (0 of 32 defensible variants across Step 1, Step 2, Step 3, Combine, and worst-case joint corners flip the payback quarter; all call-flipping shortcuts and mis-specifications are refuted by quoted memo text, physical conservation across 464 audits, pre-trends/event-study tests, or `M_t/G/infinity` queueing identities)
  - `giveaways`: `none`

---

## Step 0: Pre-Flight

1. **Answer present:** **PASS.** Final Recommendation, Supplementary Questions Answers (`bramley_flexplus_payback_model.xlsx`, `bramley_flexplus_payback_sizing.py`, and items 1a–1c, 2a–2c, 3a–3c), Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box (6 valid routes, 2 tempting wrong-approach blocks) are all populated with concrete computed values.
2. **Inputs belong to this task:** **PASS.** All 11 files belong coherently to Bramley Flex Ltd's 16 UK hubs as of cut-off 31 October 2026:
   - `bramley_flexplus_capex_memo_oct2026.docx`: pins Q1 FY2027–Q4 FY2028 window, GBP `1,645,000` upfront outlay (`1,109,000` hub refit = `sum(refit_capex_gbpk)` in `hub_property_lease_schedule.tsv` + `416,000` hardware = `64 pods * GBP 6,500` + `120,000` portal), undiscounted payback definition, 85.0% adoption, renewal cohort eligibility, two recurring landlord lease charges, and GBP `8.40` net pod contribution with Wave-1 (Q1 FY2027) and Wave-2 (Q2 FY2027) launch waves.
   - `estates_and_telemetry_notes.txt`: pins structural bay wall partitioning (private suites demised on full acoustic bay lines vs open-plan coworking flex), RICS audits and separate dilapidation/refit voids, pilot telemetry fields and CRM casing/spacing drift, 08:00–18:00 Mon–Fri operating hours, UK/Scottish bank holidays, ceiling PIR occupancy interval logging, and sensor maintenance outages.
   - Operating data: `hub_property_lease_schedule.tsv` (16 hubs, 64 pods), `fy2027_2028_renewal_schedule.csv` (266 renewing accounts, 2,427 seats), `hub_floorplate_audit_ledger_2024_2026.csv` (464 audits), `tenant_contracts_2024_2026.csv` (21,439 rows), `tenant_monthly_ops_2024_2026.csv` (21,439 rows), `pod_occupancy_episodes_2025_2026.csv` (64,031 episodes).
   - Unlabelled distractors: `art_wall_gallery_rotations_2026.tsv` (48 rows), `hub_espresso_roaster_orders_2026.json` (296 orders), `member_networking_events_2026.ndjson` (186 events).

---

## Part A: Independent Derivation & Solution Correctness (Gate A)

All deciding figures were derived independently from the raw input files in `python3 -I` before comparing against the author's written answer blocks.

### 1. Headline Deciding Figures & Completeness

| Item | Quantity | Derived Value | Author Value | Author Band | Status |
|---|---|---:|---:|---|---|
| **Main Call** | Programme payback quarter (`>= GBP 1,645.0k`) | **Q1 FY2028** | **Q1 FY2028** | — | **EXACT** |
| **Step 1a** | Reconciled physical floorplate desks (266 renewals) | `3,799.0` | `3,799.0` | `3,685` – `3,913` | **EXACT** |
| **Step 1b** | Renewing cohort physical-to-billed desk ratio | `1.5653x` (`1.565x`) | `1.565x` | `1.518x` – `1.612x` | **EXACT** |
| **Step 1c** | Annualized bay-slack landlord lease overhead (full cohort) | `GBP 2,395.06k/yr` | `GBP 2,395.1k/yr` | `2,284.3k` – `2,494.5k` | **EXACT** |
| **Step 2a** | Monthly net sub rev lift / baseline seat (DR-ATT) | `+GBP 120.51` | `+GBP 120.51` | `+115.00` – `+128.02` | **EXACT** |
| **Step 2b** | 12-month corporate seat expansion rate lift (DR-ATT) | `+16.80 pp` | `+16.80 pp` | `+15.12` – `+20.70 pp` | **EXACT** |
| **Step 2c** | 2-yr cumulative gross Flex-Plus rev lift @ 85.0% adoption | `GBP 3,936.29k` (`l2=0`) / `3,936.9k` (`l2=1`) | `GBP 3,936.4k` | `3,747.9k` – `4,192.3k` | **AGREE** (`0.003%`) |
| **Step 3a** | Annualized distinct drop-in pod visits (64 pods) | `181.452k/yr` | `181.45k/yr` | `174.82k` – `186.90k` | **EXACT** |
| **Step 3b** | Tier-1 peak Tue–Thu midday (10:00–15:00) arrival intensity | `2.0808/pod-hr` | `2.081/pod-hr` | `1.934` – `2.143` | **EXACT** |
| **Step 3c** | Annualized metered drop-in pod net contribution @ GBP 8.40 | `GBP 1,524.20k/yr` | `GBP 1,524.2k/yr` | `1,468.5k` – `1,569.9k` | **EXACT** |

### 2. Combine Cash-Flow Schedule Tie-Out (GBP thousands)

Using exact whole-bay Step 1, DR-ATT Step 2 (`+120.51`, `+16.80%`), and 2x3 vacant-time Step 3 (`181.45k` visits across Wave-1 Q1 FY2027 and Wave-2 Q2 FY2027), with 85.0% adoption applied to subscription revenue, adopting cohort bay-slack overhead, and expansion-seat physical lease charges (`account_eff` and `cohort_q_eff` are algebraically identical):

| Quarter | Sub Rev Lift | Bay-Slack Lease | Expansion Lease | Pod Net Contrib | Net Quarterly CF | Cumulative CF | Author Checkpoint |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 FY2027 | 124.15 | 88.67 | 40.00 | 251.62 | 247.10 | 247.10 | — |
| Q2 FY2027 | 241.54 | 163.72 | 76.40 | 381.05 | 382.48 | 629.58 | — |
| Q3 FY2027 | 375.22 | 241.07 | 116.51 | 381.05 | 398.69 | **1,028.27** | **1,028.3** |
| Q4 FY2027 | 499.07 | 334.22 | 157.30 | 381.05 | 388.59 | **1,416.86** (`-228.14k`) | **1,416.9** (`-228.1k`) |
| **Q1 FY2028** | 583.88 | 392.53 | 184.31 | 381.05 | 388.09 | **1,804.96** (`+159.96k`) | **1,805.0** (`+160.0k`) |
| Q2 FY2028 | 661.02 | 440.84 | 208.07 | 381.05 | 393.16 | **2,198.11** | **2,198.2** |
| Q3 FY2028 | 705.58 | 478.00 | 223.39 | 381.05 | 385.24 | 2,583.35 | — |
| Q4 FY2028 | 745.83 | 508.95 | 236.72 | 381.05 | 381.21 | **2,964.56** | **2,964.7** |

### 3. Reproduction of Every Step-by-Step & Alternatives Box Claim (Rule 3)

- **Step 1 claims:**
  - 464 audits match `tenant_contracts_2024_2026.csv` billed seats 100%; network total `net_occupied_desks = 566,156` vs exact whole-bay `566,048` -> network gap **`0.019%` (`0.02%`)** (exact).
  - Hub-FE OLS `net_occupied ~ billed_seats + hub_FE`: slope **`0.9859x` (`0.986x`)**, **`R^2 = 0.9899`** -> projects **`2,392.74` (`2,392.7`) desks** (exact).
  - Pooled historical ratio `566,156 / 456,006 = 1.2416x` (`1.242x`); per-hub ratio projects **`3,015.41` (`3,015.4`) desks** -> pulls payback to **Q4 FY2027 at `GBP 1,959.4k`** (author `1,959.2k`, exact).
  - 266 renewing accounts = `199 PRIVATE_SUITE + 67 COWORKING_FLEX`, `2,427` Oct 2026 seats (mean `9.12` seats vs `232` anchor leases).
  - Valid Route #1 (surveyor audit-calibrated bays): **`3,798.22` desks (`1.565x`), `GBP 2,393.49k/yr`, Q1 FY2028 `GBP 1,806.4k`** (author `3,798.2`, `1.565x`, `2,393.5k`, `1,806.1k`; exact).
  - Valid Route #2 (multi-bay 1-desk partition flex): **`3,735.0` desks (`1.539x`), `GBP 2,284.27k/yr`, Q1 FY2028 `GBP 1,905.5k`** (author `3,735.0`, `1.539x`, `2,284.3k`, `1,905.2k`; exact).
- **Step 2 claims:**
  - Cohort counts: `459` flex-eligible (`193` pilot + `266` scheduled renewals), excluding `232` `LOCKED_ANCHOR`, `23` `EXITED_PRIOR`, `23` `NEW_SIGNUP_FY26` (exact).
  - Unadjusted pilot DiD (May–Oct 2026 vs Jul–Nov 2024): **`+GBP 172.30`** (`+22.76 pp` expansion) -> pulls payback to **Q4 FY2027 at `GBP 1,811.3k`** (exact).
  - Kitchen-sink concurrent regression: **`R^2 = 0.9537`, `GBP -35.72`** (with nonnegative expansion floor `0%`, Q1 FY2028 = **`GBP 15.0k`** vs author `15.1k`; Beyond FY2028). Kitchen-sink DR: **`GBP -36.95`** (`l2=0`, author `-37.08`, Beyond FY2028). 1-month lagged controls: **`GBP -32.15`** (author `-32.14`, Beyond FY2028). *(Note: 30-month panel TWFE with concurrent mediators gives `GBP -109.86`, `R^2 = 0.9585`, also Beyond FY2028.)*
  - Enrollment-month event study (`rel_m in [0,1,2]` vs `[-3,-2,-1]` across 193 pilot accounts): badge **`+13.19 pp`**, meeting-room overage **`GBP -375.55`**, NPS **`+15.28 pts`** (exact).
  - Valid Route #3 (pre-enrollment OLS-DiD): **`+GBP 123.79`**, **`+17.46 pp`**, **`GBP 4,043.4k`** 2-yr gross rev, Q1 FY2028 **`GBP 1,832.2k`** (exact).
  - Valid Route #4: Hajek IPW-ATT **`+119.61`–`+119.86`** (`Q1_28 = 1,797.7k`–`1,799.2k`), CS staggered DR **`+120.68`–`+121.69`** (`Q1_28 = 1,805k`–`1,842k`), AIPW-ATE **`+122.09`–`+122.13`** (`Q1_28 = 1,796.1k`–`1,797.0k`), DR-ATU **`+123.23`–`+123.28`** (`Q1_28 = 1,789.0k`–`1,789.8k`) — all match author figures within ~0.1% logit regularization rounding and stay cleanly on **Q1 FY2028**.
- **Step 3 claims:**
  - `64,031` episodes; `15,494 / 15,894 = 97.48%` (`97.5%`) sensor availability; `obs_hub_days == open_workdays_fy26` for all 16 hubs.
  - Raw outage-adjusted episodes: **`65.68k` visits/yr (`GBP 551.7k/yr`)**, Q1 FY2028 **`GBP 673.2k`** (author `673.0k`, Beyond FY2028; exact).
  - Linear occupied-hours / Mon–Fri shoulder duration (`53.99` min = `54.0` min): **`94.19k` visits/yr (`GBP 791.2k/yr`)**, Q1 FY2028 **`GBP 952.2k`** (author `951.9k`, Beyond FY2028; exact).
  - Midday clump duration diagnostic: observed Tue–Thu 10:00–15:00 mean = **`105.09` min (`105.1` min)**; vacant-time inversion `occ_hrs / starts` = **`103.93` min (`103.9` min, `1.16` min error)**; raw counts predict **`54.0` min**; occupied-hours linear division predicts `(exp(lam_lin * 54/60) - 1)/lam_lin =` **`81.81` min (`81.8` min)** (all exact).
  - Valid Route #5 (1-hour intraday vacant-gap bins): **`181.55k` visits/yr** (`181.51k` hub-day weighted; author `181.39k`), **`GBP 1,525.0k/yr`**, Q1 FY2028 **`GBP 1,806.3k`** -> **Q1 FY2028**.
  - Valid Route #6 (log-vacancy with per-hub Mon/Fri deconvolved `mu_hat` mean = **`47.10` min**): **`175.040k` visits/yr**, Tier-1 peak midday lambda = **`1.9351`** (inside `[1.934, 2.143]`), **`GBP 1,470.3k/yr`**, Q1 FY2028 **`GBP 1,743.2k`** (author `1,742.5k`) -> **Q1 FY2028** (exact to 4 significant figures).

**Internal consistency:** Every figure agrees across Final Recommendation, Supplementary Answers, Step-by-Step, and Alternatives Box; all arithmetic identities reconcile.

---

## Part B: Determinism, Fork Battery & Strongest Rivals (Gates B–E)

### 1. Committed Answer & Deciding Steps
- **Committed recommendation:** `Q1 FY2028` payback (`>= GBP 1,645.0k` upfront outlay).
- **Deciding steps:** (1) Account-level whole-bay floorplate reconciliation vs aggregate historical scaling; (2) pre-enrollment causal attribution avoiding both selection bias and post-enrollment mediator/collider conditioning; (3) time-stratified `M_t/G/infinity` vacant-time occupancy inversion vs raw episode counting / linear occupied-hours / unstratified or raw-duration inversion.

### 2. Comprehensive Fork List & Strongest Rivals (30 Rows Run in Code)

*(All bands tested against `1a [3685, 3913]`, `1b [1.518, 1.612]`, `1c [2284.3, 2494.5]`, `2a [115.00, 128.02]`, `2b [15.12, 20.70]`, `2c [3747.9, 4192.3]`, `3a [174.82, 186.90]`, `3b [1.934, 2.143]`, `3c [1468.5, 1569.9]`.)*

| # | Alternative / Choice Point | Source | Key Figure(s) | Q4 FY27 / Q1 FY28 CF (GBPk) | Payback Call | Band Status | Pin / Verdict |
|---|---|---|---|---:|---|---|---|
| 1 | Audit-calibrated bay reconciliation | Box Valid #1 | 3,798.2 desks, 1.565x, 2,393.5k | 1,417.8 / 1,806.4 | **Q1 FY2028** | All in band | Valid route (same call) |
| 2 | Multi-bay 1-desk partition flex | Box Valid #2 | 3,735.0 desks, 1.539x, 2,284.3k | 1,489.8 / 1,905.5 | **Q1 FY2028** | All in band | Valid route (same call) |
| 3 | Include historical `refit_void_desks` (`allocated_physical_desks`) | Choice point (Step 1) | 3,928.0 desks, 1.618x, 2,620.0k | 1,325.1 / 1,669.9 | **Q1 FY2028** | 1a–1c high | Pinned out by notes (`"separate dilapidation or refit void desks"` + refit capex in GBP 1,109k); even if included, call holds |
| 4 | Use `init_seats_may2024` instead of `current_seats_oct2026` | Choice point (Step 1/2) | 3,632.0 desks, 2c=3,693.8k | 1,410.3 / 1,793.5 | **Q1 FY2028** | 1a, 2c low | Pinned out by `fy2027_2028_renewal_schedule.csv` (`current_seats_oct2026`, cut-off 31 Oct 2026); even if used, call holds |
| 5 | Pre-enrollment OLS-DiD | Box Valid #3 | +123.79, +17.46pp, 4,043.4k | 1,435.4 / 1,832.2 | **Q1 FY2028** | All in band | Valid route (same call) |
| 6 | Hajek IPW-ATT | Box Valid #4a | +119.61–119.86, +16.68pp | 1,412.9 / 1,799.2 | **Q1 FY2028** | All in band | Valid route (same call) |
| 7 | Callaway–Sant'Anna staggered cohort DR (`g-1`) | Box Valid #4b / Strongest rival | +121.69 (`+120.68` vs Jul–Nov 24) | 1,441.9 / 1,841.8 | **Q1 FY2028** | All in band | Valid route (same call) |
| 8 | AIPW-ATE (all 459 flex-eligible) | Box Valid #4c | +122.09–122.13, +17.78pp | 1,410.8 / 1,796.1 | **Q1 FY2028** | All in band | Valid route (same call) |
| 9 | DR-ATU (targeted to 266 renewals) | Box Valid #4d / Strongest rival | +123.23–123.28, +18.49pp | 1,406.0 / 1,789.0 | **Q1 FY2028** | All in band | Valid route (same call) |
| 10 | BJS covariate-adjusted imputation (`BJS-X`) | Strongest rival | +122.90 (May–Oct 26) / +123.91 (all post) | 1,426 / 1,818 | **Q1 FY2028** | All in band | Valid route (same call) |
| 11 | Nonlinear Poly2-Ridge DML (`5-fold`, 3 seeds `42/101/2026`) | Strongest rival + Seeds | +121.53 / +120.72 / +119.83 | 1,422–1,436 / 1,813–1,833 | **Q1 FY2028** | All in band | Valid route; seed-invariant |
| 12 | Propensity-score matching (MLE 3-NN / 5-NN / Kernel / AI bias-corr) | Strongest rival | +124.12 / +122.15 / +118.97 / +126.19 | 1,404–1,435 / 1,786–1,832 | **Q1 FY2028** | All in band | Valid route (same call) |
| 13 | Seat-weighted DR-ATT (`init_seats`) & DR-ATU (`oct26_seats`) | Choice point (Weighting) | +119.19 (`16.53pp`) / +124.18 (`16.17pp`) | 1,410–1,435 / 1,795–1,832 | **Q1 FY2028** | All in band | Valid route (same call) |
| 14 | Alternative pre-windows (`May–Dec 24`, `May–Oct 24`, `Oct–Dec 24`) | Choice point (Window) | +119.42 / +119.27 / +121.58 | 1,406–1,410 / 1,789–1,794 | **Q1 FY2028** | All in band | Valid route (same call) |
| 15 | Hub FEs instead of `hub_tier` in Step 2 `X` | Choice point (Covariates) | +121.18 (DR-ATT) / +124.89 (OLS) | 1,424.4 / 1,816.1 | **Q1 FY2028** | All in band | Valid route (same call) |
| 16 | Panel TWFE + `(pre_growth_6m * month)` trend | Strongest rival | +125.30, +17.40pp | 1,452.3 / 1,857.0 | **Q1 FY2028** | All in band | Valid route (same call) |
| 17 | Exact 12m post-enroll horizon (`h=12`, `n=138` orgs) for seat expansion | Choice point (Outcome def) | +16.84 pp (vs +16.80 pp primary) | 1,416.8 / 1,804.8 | **Q1 FY2028** | All in band | Valid route (agrees to 0.04 pp) |
| 18 | 1-hour intraday vacant-gap bins (`2x10` & `5x10` dow x hr) | Box Valid #5 + Choice point | 181.55k / 182.16k visits | 1,418–1,423 / 1,806–1,812 | **Q1 FY2028** | All in band | Valid route (same call) |
| 19 | Tier-pooled `2x3` vacant-gap inversion | Choice point (Aggregation) | 178.42k visits, T1 lam=1.996 | 1,396.3 / 1,778.2 | **Q1 FY2028** | All in band | Valid route (same call) |
| 20 | Log-vacancy with per-hub Mon/Fri deconvolved `mu_hat = 47.10m` | Box Valid #6 | 175.04k visits, T1 lam=1.935, 1,470.3k | 1,368.4 / 1,743.2 | **Q1 FY2028** | All in band | Valid route (same call) |
| 21 | Log-vacancy with Mon/Fri shoulder deconvolved `mu = 46.30m` / `E[B]` inv `44.78m` | Choice point (Step 3 `mu`) | 178.52k (`T1=1.982`) / 184.15k | 1,389–1,438 / 1,769–1,832 | **Q1 FY2028** | All in band | Valid route (same call) |
| 22 | No pod sensor outage adjustment (`97.5%` unscaled) | Choice point (Missingness) | 176.91k visits, 1,486.0k | 1,382.2 / 1,760.9 | **Q1 FY2028** | All in band | Pinned by notes (`"adjusted for historical sensor maintenance outages"`); even unadjusted holds call |
| 23 | Combine expansion lease basis (`global_eff`, `raw_1x`, `discrete_step`, `4q_ramp`) | Choice point (Combine) | Identical Steps 1–3 | 1,414–1,612 / 1,801–2,051 | **Q1 FY2028** | All in band | Every operationalization stays on Q1 FY2028 |
| 24 | Combine unscaled 100% bay-slack (charging non-adopters too) | Choice point (Combine) | Identical Steps 1–3 | 1,271.0 / 1,590.0 | **Q2 FY2028** | All in band | **PINNED OUT** by memo Sec. 3: `"carried on the adopting cohort's reallocated Flex-Plus suites"` (`85.0%`) |
| 25 | Aggregate historical floorplate scaling (`hub ratio 1.242x` / `Hub-FE 0.986x`) | Box Wrong #1 | 3,015.4 / 2,392.7 desks | 1,959.4 / 2,408.5 (Q4_27) | **Q4 FY2027** | 1a–1c OOB | **PINNED OUT** by 464 surveyor audits (`0.02%` conservation for whole bays vs fractional walls) |
| 26 | Unadjusted pilot DiD (`+172.30`) & Clean panel TWFE without trend (`+153.16`) | Box Wrong #1 + Rival | +172.30 / +153.16 | 1,811.3 / 1,662.0 (Q4_27) | **Q4 FY2027** | 2a–2c OOB | **PINNED OUT** by untreated pre-trend test (May–Jun to Nov–Dec 2024: `+35.15 GBP, t=+4.27, p<0.0001`; restored to `-1.02, t=-0.31` with `X_pre`) |
| 27 | Kitchen-sink OLS (`-35.72`), KS-DR (`-37.08`), 1m-lagged (`-32.14`), 30m KS-TWFE (`-109.86`) | Box Wrong #2 | -35.72 / -37.08 / -32.15 / -109.86 | 15.0 / -77.9 / 116.2 (Q1_28) | **Beyond FY2028** | 2a–2c OOB | **PINNED OUT** by enrollment event study (`+13.19 pp` badge, `-375.55` overage, `+15.28` NPS at `t=0..2`): post-treatment mediator/collider bias |
| 28 | Raw pod episodes (`65.68k`) & Linear occ-hrs / `54.0m` (`94.19k`) | Box Wrong #2 | 65.68k / 94.19k visits | 673.2 / 952.2 (Q1_28) | **Beyond FY2028** | 3a, 3c OOB | **PINNED OUT** by midday clump duration (`105.1m` obs vs `54.0m` raw & `81.8m` linear; `103.9m` vacant-time) |
| 29 | Unstratified `1x1` vacant-gap inversion (pooling all hours & days) | Choice point (Step 3) | 150.28k visits, 1,262.4k | 1,177.8 / 1,500.6 | **Q2 FY2028** | 3a, 3c OOB | **PINNED OUT** by standard `M_t/G/infinity` practice + data: intensity varies 4.5x (`0.46`–`2.08/hr`, `z>50`), causing vacant-time Jensen weighting bias |
| 30 | Log-vacancy using raw Mon/Fri shoulder duration `54.0m` (no deconvolution) | Choice point (Step 3) | 152.70k visits, 1,282.9k | 1,196.7 / 1,524.5 | **Q2 FY2028** | 3a–3c OOB | **PINNED OUT** by `M/G/infinity` identity: `54.0m` is clumped `E[B]`, not solo `mu`, contradicting `starts/vac_hrs` by ~16% in every cell |

- **Joint worst-case valid corners:**
  - *Lowest valid corner* (Exact bays + DR-ATU + Log-vacancy `mu=47.1m`): Q4 FY2027 = `GBP 1,357.9k` (`-287.1k` below threshold), **Q1 FY2028 = `GBP 1,727.7k` (`+82.7k` above threshold) -> `Q1 FY2028`**.
  - *Highest valid corner* (Multi-bay 1-desk flex + OLS-DiD + `5x10` hourly vacant-gap): **Q4 FY2027 = `GBP 1,513.9k` (`-131.1k` below threshold)**, Q1 FY2028 = `GBP 1,939.8k` -> **`Q1 FY2028`**.
- **Finite-capacity 6-seat pod check:** At peak Tier-1 midday (`lambda = 2.081/hr`, `mu = 47.1m`), offered load is `1.63 erlangs`; Erlang-B blocking for `c = 6` seats is `0.48%` (`P(Poisson >= 6) = 0.62%`), confirming the `M_t/G/infinity` approximation is exact to `< 0.5%`.

### 3. Convention Check, Prompt-Instruction Replay, Margin, Reproducibility, Anomalies & Giveaways

- **Convention check (Part B step 5):** Every deciding rule is either **stated** in `bramley_flexplus_capex_memo_oct2026.docx` / `estates_and_telemetry_notes.txt` (capex envelope `1,645,000`, undiscounted Q1 FY2027–Q4 FY2028 payback, 85.0% adoption on renewing cohort, adopting-cohort bay-slack + expansion lease charges, GBP `8.40`/visit, Wave-1/Wave-2 timing, whole-bay acoustic partitioning, 08:00–18:00 hours, sensor outage adjustment) or **forced** by empirical identities (0.02% audit conservation, pre-trends `t = +4.27` vs `-0.31`, event-study mediator jump, `M_t/G/infinity` vacant-time hazard). Zero unstated or contradicted rules.
- **Prompt-instruction replay (Part B step 6) & Population as named (Rule 4):**
  - `"recover its GBP 1.645 million upfront buildout outlay"` -> followed literally (`1,645.0k`).
  - `"quarterly cumulative cash-flow trajectory across FY2027 and FY2028 along with the underlying floorplate, subscription, and pod drivers"` -> followed literally across Q1 FY2027–Q4 FY2028 and all 3 driver pillars.
  - `"Deliver a reproducible Python script generating the full quarterly payback model"` -> included verbatim (`bramley_flexplus_payback_sizing.py`).
  - Literal named nationwide population (16 hubs, 64 pods, 266 scheduled renewing accounts) reproduces every figure and `Q1 FY2028`.
- **Gate B vocabulary check:** Every distinctive term in Final Recommendation (`Bramley Flex`, `Flex-Plus`, `drop-in`, `pod`, `Q1 FY2028`, `Q4 FY2027`, `Beyond FY2028`, `floorplate`, `desks`, `bay`, `pilot`, `seat`, `hub_tier`, `08:00`–`18:00`, `8.40`, `1,645`) is grounded in the shipped inputs and prompt.
- **Margin (Part B step 7):** Deciding threshold = `GBP 1,645.0k`. Baseline Q4 FY2027 = `1,416.9k` (`-228.1k` below), Q1 FY2028 = `1,805.0k` (`+160.0k` above). Across all 6 Author Valid Routes, Q1 FY2028 spans `[1,742.5k, 1,905.5k]` (spread `163.0k`) and Q4 FY2027 spans `[1,368.4k, 1,489.8k]`. Zero defensible variants cross the threshold. *(Minor note for `improve`: because the Q1 FY2028 baseline margin `+160.0k` is slightly less than 2x the valid-route spread `163.0k`, note as mildly thin on Q1 FY2028 — though even the joint worst-case lower corner stays `+82.7k` clear.)*
- **Reproducibility (Part B step 9):** Primary solution is 100% deterministic (zero random steps). Stochastic rival (5-fold cross-fitted Poly2-Ridge DML) held all figures in-band and `Q1 FY2028` across 3 seeds (`42`, `101`, `2026`).
- **Data anomalies (Part B step 10):** CRM whitespace/casing drift (`171` `vertical` rows with spaces, `82` `suite_type` whitespace + `98` lowercase rows), `16` missing hub-month surveyor audits (`464` of `480`), `400` pod-day sensor outages (`97.48%` availability), and optional-field nulls (`account_manager_code`, `billing_po_ref`, `crm_notes_tag`, `survey_note_code`, `sensor_firmware`) are all explicitly noted in `estates_and_telemetry_notes.txt` and cleanly handled without ambiguity (and even leaving CRM strings uncleaned does not change Step 2 OLS-DiD). Zero duplicate `(org_id, month)` keys, zero overlapping pod episodes, zero out-of-range timestamps (`08:00`–`18:00`).
- **Giveaways (Part B step 11):** None. Regex scan across all 11 files confirmed zero leaked answers, formulas, or solution scripts.

---

## House Rules 8, 9, and 10 Audit

### Rule 8 — Zero Template Closeout in Answer Blocks: **PASS**
Regex and full-text audit of all author answer blocks found **zero** hits for internal generator boilerplate (`F1`/`F2`/`F3` checklists, `"drop-one lattice"`, `"Cartesian method grid"`, `"0/N flips"`, `"closed-archive"`). All prose is plain commercial finance and workplace operations reasoning.

### Rule 9 — Zero Planted Model-Selection Contests: **PASS**
Full XML/text scan of `prompt.txt`, `bramley_flexplus_capex_memo_oct2026.docx`, `estates_and_telemetry_notes.txt`, and all author answer blocks found **zero** prescribed model-selection contests (`holdout`, `RMSE`, `MAPE`, `Brier`, `BIC`, `AIC`, `deviance`, `cross-validation`, `"lowest error"`, or `"select the specification"`).

### Rule 10 — Production-Data Realism & Mixed Step Kinds: **PASS**
Direct statistical forensics executed on all shipped CSVs/TSVs/JSON/NDJSON confirmed every production-realism requirement:
1. **Month-to-month SD smoothness (`m = 0..29`, zero `m=5 -> 6` cliff):**
   - `monthly_tue_thu_badge_rate`: `0.0771` (`m=0`) -> `0.1191` (`m=5`) -> `0.1234` (`m=6`, `+3.63%`) -> `0.1630` (`m=29`). Control-only: `0.1195 -> 0.1241` (`+3.86%`).
   - `meeting_room_overage_gbp`: `201.81` (`m=0`) -> `244.57` (`m=5`) -> `257.27` (`m=6`, `+5.19%`) -> `373.46` (`m=29`).
   - `account_nps_pulse`: `9.52` (`m=0`) -> `14.26` (`m=5`) -> `14.92` (`m=6`, `+4.65%`) -> `18.97` (`m=29`).
   - `monthly_net_rev_per_base_seat_gbp`: `28.58` (`m=0`) -> `90.35` (`m=5`) -> `100.63` (`m=6`, `+11.37%`) -> `212.47` (`m=29`). Completely smooth diffusion throughout.
2. **Zero hard boundary clipping walls:**
   - `monthly_tue_thu_badge_rate`: `[0.1751, 0.9338]` (`n_min=1`, `n_max=1`).
   - `meeting_room_overage_gbp`: `[0.00, 2045.13]` (`n_min=1`, `n_max=1`, single zero across 21,439 rows).
   - `account_nps_pulse`: `[9.56, 96.18]` (`n_min=1`, `n_max=1`).
   - `monthly_net_rev_per_base_seat_gbp`: `[68.46, 998.45]` (`n_min=4`, `n_max=1`).
   - `pods.occupied_minutes`: `[0.01, 592.61]` (`n_min=1`, `n_max=1`), with uniform 60-second granularity (`990`–`1,152` per second).
3. **Varying hub/suite/CPI-indexed monthly seat rates reconciled to revenue:** `2,114` unique rates (`GBP 249.47–390.69`), `1,706` within-org anniversary CPI uplifts tightly centered at `+3.20%`, reconciling to `monthly_net_rev_per_base_seat_gbp` at `r = 0.9501` (with Flex-Plus enrollment adding mean `+GBP 60.6` net over contract seat billing).
4. **Unbalanced org panel (no round grid):** `737` unique orgs across `21,439` rows — `266` scheduled renewals, `232` locked anchors, `193` staggered pilot adopters (`2025-01` to `2026-02`), `23` staggered prior exits (`EXITED_PRIOR`), and `23` staggered post-2024 signups (`NEW_SIGNUP_FY26`).
5. **Whole-integer audit desks & geographically accurate RICS codes:** All 4 audit desk columns are exact integers with `allocated_physical_desks == net_occupied_desks + refit_void_desks` across all 464 rows; RICS regional codes (`SW`, `WM`, `EE`, `WL`, `SC`, `YK`, `NW`, `NE`, `EM`, `SE`) match every UK hub's true region.
6. **Business-workday-only dates (`<= 2026-10-31`):** Zero weekend dates across `audit`, `pods`, and all three distractors (`art_wall_gallery_rotations_2026.tsv`, `hub_espresso_roaster_orders_2026.json`, `member_networking_events_2026.ndjson`); nationwide UK bank holidays (Christmas, Boxing Day, New Year's Day, Good Friday) and Scottish regional holidays (`2025-12-01`, `2026-01-02`) reflected cleanly.
7. **Realistic Kitchen-Sink `R^2` & no `N(0,1)` / Gen-2 tells:** Kitchen-sink OLS `R^2 = 0.9537` (realistic noisy operations, not `0.999+`); zero `N(0,1)` latent index columns; distractors internally reconciled (`espresso` invoice max error `< GBP 0.01`, `events` `checked_in <= registered`, `art` consistent 2.2%/mo gallery rental).
8. **Mixed step kinds (anti-Gen-2):** Step 1 = `reconciliation_or_entity_linkage` (floorplate physical bay conservation), Step 2 = `attribution_or_causal_analysis` (pre-enrollment longitudinal causal attribution), Step 3 = `model_or_estimator_choice` (single model-choice step: `M_t/G/infinity` vacant-time occupancy inversion). No retired Gen-2 policy-PDF + SQLite restatement + Provisional/Ratified Excel + ratified tier-table shell.

---

## Optional Improvements (`improve` — Non-Blocking Notes)

- **Fix:** `none` (no prompt, input, or answer-block edit required for determinism or correctness).
- **Non-blocking `improve` notes:**
  1. *Margin note (Part B step 7):* Q1 FY2028 baseline margin (`+GBP 160.0k`) is slightly below 2x the valid-route spread (`GBP 163.0k`), though every single defensible variant (32/32) and both worst-case joint corners stay solidly on `Q1 FY2028`.
  2. *Minor wording polish:* In Alternatives Box Tempting Wrong Approach #2, `"Kitchen-sink concurrent TWFE (R^2 = 0.9537, GBP -35.72)"` is specifically the 2-period DiD/TWFE regression (whereas 30-month panel TWFE with concurrent mediators gives `GBP -109.86`, `R^2 = 0.9585`, same Beyond FY2028 outcome).
  3. *Pooled vs per-hub deconvolved `mu_hat`:* Per-hub Mon/Fri `mu_hat` (`47.10m`) lands cleanly inside all Step 3 bands (`175.04k`, `T1 = 1.935`), whereas a single network-pooled Mon/Fri `mu_hat` (`47.30m`) sits 0.3% below the `3a`/`3b` lower bounds (`174.33k`, `1.915`) while keeping `Q1 FY2028` (`1,736.0k`).

---

## Final Determinations

- `Verdict: DETERMINISTIC`
- `Rule 8: PASS`
- `Rule 9: PASS`
- `Rule 10: PASS`
- `Disposition: APPROVE`
