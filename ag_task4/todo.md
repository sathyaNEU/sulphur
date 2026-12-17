# ag_task4 Handoff & Surgical v4 Hardening Plan (`todo.md`)

**Last updated:** 2026-12-17  
**Repo / Branch:** `sathyaNEU/sulphur` on `main`  
**Current status in `ag_task4/pipeline.json`:** **`READY` (Stage 5 — Architecture v4 hardening COMPLETED on 2026-12-17; 16/16 gates PASS, double byte-identical build, isolated `determinism-judge` `DETERMINISTIC`, isolated `leak-reader` `CLEAR`)**  
**Domain / Analysis Type / Answer Shape:** `urban-regional-science` (`accessibility-agglomeration-location-analysis`) / `opportunity-sizing-decision` / `timeline` (2027-2032 Deltalijn Corridor phasing, station-precinct zoning, and national co-financing authorization for RSMSA, Zuid-Holland, Netherlands, EUR)

---

## 1. Complete Record of Prior Platform Runs & Audits (Both Preserved Verbatim)

### Run A — v3 Pre-Fix (`ag_task4/runs/v3_pre_fix/`)
- **Files:** `runs/v3_pre_fix/run1.md` (1h 49m, 238 resources), `runs/v3_pre_fix/triage.md`, `runs/v3_pre_fix/holistic_check_v6.md`
- **Model filed:** `Plan P3-0-2` (`2, 0, 2`, OFF_CALL vs golden `Plan P2-Standard` `1, 1, 1`)
  - Step 1: `+109.397k/day` (unconstrained log-log FE OLS, Band 2; static cohort `9.368k` hrs) -> **MISSED (`L169`)**
  - Step 2: `+111.76%` Office uplift (Band 0), `EUR 1,524.82/sqm` Res (stratified conditional quadratic hedonic MLE; `R249` logged for arithmetic smearing) -> **MISSED (`L170`)**
  - Step 3: `2.382` GVA mult (Band 2), `81.26%` retention (Flegg LQ `delta=0.30`, discarding 19,200-row CBS output panel) -> **MISSED (`L171`)**
- **Platform Holistic Audit v6 outcome:** **FAILED (Determinism only)** — Correctness 100% PASS, Step 2 (`unconditional` + `exclusionary single-use`) 100% PINNED, Part D 3/3 hard steps clean, but Steps 1 & 3 flagged unpinned (`0.60` provisional -> `0.21` once pinned).
- **Determinism fix executed (2026-12-16, commit `449260b`):**
  - Closed `SF11` (Step 1): Pinned fixed 2025 hub employment + free ward adjustment (`prompt.txt` + Charter §2.1) and shipped `historical_commuting_2022` (`1,440` rows, `352` upgraded inner + outer-suburban pairs, `+93,527`/day, `SEED_S1_HIST=24041`, Charter §2.3 validation criterion, cheat-proof against Log-Log & Linear DiD).
  - Closed `SF12` (Step 3): Pinned Charter §4.2 so regional purchase coefficients mean observed metropolitan supply retention measured empirically from the CBS Zuid-Holland sub-regional quarterly sectoral output panel rather than non-survey employment shares or location quotients.
  - Verified `freeze.py --mode determinism` PASS (0 frozen figures moved), Pass 3 `determinism-judge` **`DETERMINISTIC / APPROVE`** (`ag_task4/determinism_check_report_pass3.md`, `0` mismatches, `0` unpinned forks, `0` giveaways), and Pass 3 `leak-reader` **`CLEAR`** (`ag_task4/leak_check_report.md`).

### Run B — v3 Post-Fix (`ag_task4/runs/v3_post_fix/`)
- **Files:** `runs/v3_post_fix/run1.md` (6h 1m, 266 resources), `runs/v3_post_fix/triage.md`
- **Model filed:** `Plan P3-1-1` (`2, 1, 1`, OFF_CALL vs golden `Plan P2-Standard` `1, 1, 1`)
  - **Step 1 (`S1` — PROVEN STUMP, 2 for 2!):** Fitted only 4 homogeneous IIA PPML decay curves (`exp`, `sqrt`, `power`, `combined`), selected Power-law `tau^(-1.9086)` pivoted on observed 2025 flows -> **`+90.513k/day`** (Band 2 vs golden `46.58k` Band 1; 2022-2025 upgraded-pair RMSE `109.669` vs golden `36.66`, deviance `18,151` on `1,362` df) -> **MISSED `F1a` cleanly (`L172`)**, **BUT LEAKED `F1b` (`+11 pts`)** (`9.632k hrs/day` landed inside `[9.239k, 10.113k]`).
  - **Step 2 (`S2` — PARTIALLY CRACKED -> `R250`):** Diagnosed mixed-use auction selection unprompted (`rho ~ 0.85`) and ran bivariate-normal **Binary Heckman ML** (all 5 covs in selection + outcome, no exclusions) -> **`+234.109%`** (**RIGHT Band 1**, `+2.51 pp` over `[215.8%, 231.6%]`) and **`EUR 986.94/sqm`** (`-EUR 11.06` / `-4.69%` below golden `1,036`, under `[EUR 998, 1,098]`; two-step Heckman landed `EUR 1,027.66` INSIDE the band!). Even though Binary Heckman ML is provably inconsistent for 3-sector `max(B_0, B_1, B_2)` (`sum(P)` up to `1.909`, Vuong `Z = +12.2 / +16.5`, `-EUR 45 to -49` asymptotic Res bias), it landed Band 1 and missed our tight bands by only `1.1%`.
  - **Step 3 (`S3` — BYPASSED 25/25 -> `R251`):** Obeyed Charter §4.2 (rejected LQ), filtered to `19,200` `DEFINITIVE` rows, applied 2-way subzone + quarter FEs, and ran 1-line **leave-one-out unweighted mean OLS** (`X_k ~ mean_{j != k} X_j`, never using `A_nat` in regression, leaving `M70 = 1.1087 > 1.0`) -> **`1.50535`** (Band 1, dead center in `[1.443, 1.533]`) and **`32.69%`** (inside `[22.51%, 35.14%]`) -> **EARNED 25/25!**
- **Exact v6 score & Platform Holistic Audit v6 outcome:**
  - Band-literal score: **`46.0/100`** (`14/11` split; `47.5` on `12.5/12.5`; `43.0` on `17/8-16/9-16/9`), platform risk **`57–71/100`** (if `±5%` band on `F2b` or Binary Heckman admitted).
  - **Platform Holistic Audit v6 returned `FAIL`** (2026-12-17) -> Routed to **surgical v4 hardening (`REDESIGN`)**.
- **Precedents already logged in `.claude/skills/stumping/references/precedents.json`:** `R249`, `R250`, `R251`, `L169`, `L170`, `L171`, `L172`.

---

## 2. What ALREADY Works — DO NOT Throw Away in v4

1. **World, Domain Fit, Anti-Templating, and Surface Fingerprint (all PASS):**
   - Organization: `Rijn-Schie Metropolitan Spatial Planning Authority` (Zuid-Holland / Randstad South, Netherlands, EUR, as-of `2025-12-31`).
   - All 12 files across 6 formats (`.pdf`, `.sqlite`, `.csv`, `.xlsx`, `.json`, `.tsv`), `template_check.py` `0 BLOCK / 0 WARN`, `guard.py` / `skeleton.py` PASS against all approved & submitted builds, `audit_containers.py` `0 FAIL / 0 WARN`, `voice-check.py` `31/31 PASS`.
   - Option matrix (`Plan P1-Lite`, `Plan P2-Standard`, `Plan P3-Full`, hybrid `Plan P(Mode+1)-(LVC)-(Fin)`), deliverables (`deltalijn_spatial_appraisal.xlsx`, `deltalijn_phasing_forecast.csv`, `deltalijn_board_briefing.pptx`), and Charter structure (`RSMSA-DL-2026-01`, 2 clean pages) + Context Brief (`RSMSA-NET-2025-14`, 1 clean page).
2. **All Determinism Pins (`SF1`–`SF12`) — KEEP EVERY ONE:**
   - Prompt + Charter §§2.1 & 2.3: fixed 2025 hub employment, free ward adjustment, and selection by pair-level shift accuracy across the completed 2022-2025 timetable acceleration (`historical_commuting_2022`).
   - Charter §§3.1–3.2: unconditional exclusionary single-use valuation + arithmetic expected value (not geometric median).
   - Charter §4.2: empirical CBS sub-regional quarterly output panel definition for RPCs (explicitly excluding non-survey employment shares / location quotients).
3. **Step 1 Core (`S1`: `non_iia_random_coefficient_commuting_sorting`) — KEEP INTACT:**
   - Stumped BOTH live platform runs (`109.4k` at 1h 49m and `90.5k` at 6h 1m vs golden `46.58k`), even AFTER `historical_commuting_2022` and Charter §§2.1/2.3 were shipped!
   - `historical_commuting_2022` (`X5+X3`: 11 inner wards `+14m`, 5 outer-suburban wards `+22m`, `352` pairs, `SEED_S1_HIST = 24041`) already gives 3x–7x RMSE separation (`36.66` MXL vs `98.31–312.8` IIA) and drives naive Log-Log / Linear DiD cheats cleanly into Band 0 (`25.2k–26.3k`).

---

## 3. Exact 3 Surgical Hardening Upgrades for `ag_task4` v4

Target for v4: keep all 3 independent hard steps at **25 / 25 / 25** (+ **15** Rec + **10** IF), so a 6-hour frontier solver using Power/Spline PPML pivots, Binary Heckman ML / Two-step Heckman, and LOO-mean / Row-normalized OLS misses **ALL 3 hard steps AND ALL 6 graded figures AND the call -> `10 / 100`**!

### Upgrade 1 — Step 1 (`F1b` replacement): Kill the `+11 pt` Observed-Flow Pivot Leak
- **Root cause in v3:** `F1b_commute_hrs_saved_k` (`9.559k`, band `[9.239k, 10.113k]`) is 98% fixed at `9.368k` static baseline savings under any observed-2025-flow pivot, and Core (`-0.58k`) vs NonCore (`+0.48k`) behavioral reallocation errors cancel 82% of each other -> Power pivot (`9.632k`), Combined pivot (`9.934k`), and Spline-8 pivot (`9.565k`) ALL land inside `[9.239k, 10.113k]`.
- **Action in `core.py` & `analysis.py`:**
  1. Keep `S1` DGP (`SEED_S1=4041`, `SEED_S1_HIST=24041`, `F1a = 46.58k/day`) 100% unchanged!
  2. Replace `F1b` with a clean, Charter-pinned Step 1 secondary output that **moves sharply (> 4x family spread)** whenever IIA (both FE-gravity AND observed-2025-flow pivot!) overstates Outer Polder capture. Top candidate metrics to test in `core.py`:
     - **Candidate 1A (cleanest & most domain-authentic):** `2030 Core-to-Outer Polder Branch commuter share of Core RDH employment (%)` — Wait: check collinearity with `F1a`! (`(12.382 + F1a) / 283.893` is a deterministic linear function of `F1a`, which violates non-redundant two-figure criteria in v6!). **DO NOT use a deterministic affine transform of `F1a`!**
     - **Candidate 1B (genuinely distinct spatial distribution output — RECOMMENDED):** **2030 Inner-Core Residential Retention Share (%)** OR **2030 Peak Commute Diversion from Dense High-Congestion Core Hubs vs Suburban Hubs** OR **2030 Outer Polder Branch Mean Commuter Trip Length (minutes, flow-weighted across all 48 hubs -> 6 Outer wards)** OR **2030 Core-to-Suburban Ring Commuter Loss (thousands/day)** (how many Core commuters are cannibalized out of the 13 intermediate Suburban Ring wards vs the 11 Inner Core wards!).
       - *Why Core-to-Inner-Core vs Core-to-Suburban cannibalization is brilliant:* Under IIA, proportional substitution pulls heavily from **Inner Core wards** (where baseline flows are huge, `-54.9k` under Power pivot!) and less from Suburban Ring wards (`-35.6k`). Under heterogeneous random-coefficient Mixed Logit, low-aversion commuters who switch to Outer Polder are disproportionately drawn from **longer-commute Suburban Ring wards** rather than high-aversion Inner Core residents! That tests the exact *differential substitution pattern* (not just `F1a` rescaled), is NOT an affine function of `F1a`, and moves hugely under BOTH FE-gravity AND observed-2025-flow IIA pivots!
  3. **Mandatory test in `core.py`:** Add **ALL THREE observed-2025-flow IIA pivots (`Power_Pivot`, `Combined_Pivot`, `Spline8_Pivot`)** into `core.py`'s rival battery and verify that EVERY ONE of them misses BOTH `F1a` AND the new `F1b` by `>= 3x` family spread (and flips Mode to Band 2), while all 14 non-IIA variants (LogNormal GH12–48/QMC, Gamma/Weibull/InvGauss, Latent-Class K3–5, Pooled 22+25, Hub-dropped) stay cleanly inside BOTH bands!

### Upgrade 2 — Step 3 (`S3` DGP hardening): Break `R251` LOO-Mean & Row-Normalized OLS Cleanly
- **Root cause in v3:** In v3 `core.py`, `d_true = [2.5..3.0]^2` (nearly equal shock SDs across all 8 sectors) and `A_off` row sums were all `~0.50`, so dropping `A_nat`'s `~0.50` scale in `X_k ~ mean(X_{-k})` canceled `~2.0x` Leontief simultaneity bias (`0.50 * 2.0 ≈ 1.0`), making LOO-mean OLS (`1.505 / 32.69%`, asymptotic `1.475 / 30.87%`) and row-normalized `A_off` OLS (`1.502 / 33.29%`) land dead center inside BOTH bands!
- **Action in `core.py` & `sim.py`:**
  1. Keep the exact same mechanism (`leontief_covariance_cross_hauling_inversion`) and Charter §4.2 empirical CBS output-panel definition (already proven deterministic in Pass 3 `determinism-judge`!).
  2. Introduce **realistic heterogeneous sectoral shock variances `d_true`** (e.g., cyclical capital/civil/rail-equipment/energy sectors `F42, C28, H49, D35` having `2.5x–3.5x` higher idiosyncratic quarterly growth volatility than stable local real-estate/retail/services `F41, M70, L68, G47` — completely realistic Eurostat NACE macro volatility!) AND **asymmetric `A_nat` off-diagonal row sums** (e.g., `0.25–0.35` for upstream/capital rows vs `0.65–0.75` for services/utilities) so that:
     - `LOO_Mean_OLS` (`X_k ~ mean_{j != k} X_j`, BOTH uncapped and `[0,1]`-capped) explodes **above `1.59` (Band 2)** (or drops below `1.26` Band 0) by `>= 0.25` on `F3a` and `>= 15 pp` on `F3b`!
     - `RowNorm_Aoff_OLS` (`X_k ~ (A_off[k]/sum(A_off[k])) @ X`, BOTH uncapped and `[0,1]`-capped) ALSO flips cleanly **across `1.59` (Band 2)**!
     - `Unnorm_Aoff_OLS` (equation-by-equation `X_k ~ A_off[k] @ X`), `Raw_Panel_FIML`, `ZoneOnly_Demean_FIML`, `QtrOnly_Demean_FIML`, `UniformScalar_MLE`, `FLQ`, and `SLQ` ALL continue to miss BOTH bands and flip across a statutory threshold!
     - ALL 14 valid structural estimators (`Leontief_MLE_2Way`, `Decorr_GMM_Corr`, `MinDist_Frobenius`, `Leontief_QML_t15/t30`, `Leontief_MLE_MacroReg`, `Leontief_MLE_FirstDiff`, `Decorr_GMM_FirstDiff`, split-sample, winsorized, shrinkage) remain tightly clustered inside Band 1 `[1.26, 1.59)` (`spread <= 0.05`, margins `>= 4x` spread)!
  3. **Verify in `core.py`:** Check exact asymptotic population limits (`Sigma_true = L_true @ diag(d_true^2) @ L_true.T`) for `LOO_Mean_OLS`, `RowNorm_Aoff_OLS`, `Unnorm_Aoff_OLS`, `QtrOnly_FIML`, and `ZoneOnly_FIML` — confirm ZERO accidental cancellations even as `N -> infinity`!

### Upgrade 3 — Step 2 (`S2`): Break `R250` Binary Heckman ML & Two-Step Heckman (Test Option A First; Option B Fallback)
- **Root cause in v3:** 6h Response 1 diagnosed auction selection unprompted (`rho ~ 0.85`) and ran bivariate-normal **Binary Heckman ML** (`+234.11%` Band 1, `EUR 986.94`) and **Two-step Heckman** (`+235.33%`, `EUR 1,027.66`), missing our bands by only `1.1%` and landing the RIGHT Band 1!
- **First test Option A (15-min prototype in `core.py` — Harden 3-Sector Competing-Bid DGP):**
  - Add **4 Binary Heckman rivals** directly into `core.py`: `Binary_Heckman_ML_All`, `Binary_Heckman_ML_Own`, `Binary_Heckman_2Step_All`, `Binary_Heckman_2Step_Own` (plus stratified OLS, quadratic all-feature OLS, IPW OLS, and high-prob cutoff OLS).
  - Test strongly asymmetric 3-sector competing-bid parameters that maximize Binary Heckman's misspecification (because `max(B_Log, B_Res)` is maximally non-normal and non-constant-`rho` when the two rival sectors have **strongly contrasting variances, slopes, and cross-sector residual correlations** — e.g., `corr(eps_Off, eps_Log) = +0.70` vs `corr(eps_Off, eps_Res) = -0.35`, OR `sig_Log = 0.15` vs `sig_Res = 0.65`, OR strongly nonlinear rival dominance where Logistics caps mid-access and Residential caps low-access).
  - **PASS criterion for Option A:** ALL FOUR Binary Heckman variants (`ML_All`, `ML_Own`, `2Step_All`, `2Step_Own`) AND naive OLS MUST **flip `M2` cleanly across a statutory threshold** (e.g., `> 260%` Band 2 or `< 190%` Band 0 by `>= 15 pp` above/below threshold, AND miss `F2b` by `>= 15%` — never a 1–5% edge miss!), while coherent 3-sector polychotomous models (Correlated 3-Sector Alonso MLE, Dahl deg-2/3 multinomial CF, Bourguignon-Fournier-Gurgand multinomial CF) converge tightly inside Band 1 `[190%, 260%)`!
- **If Option A cannot force ALL Binary Heckman variants across a statutory band -> Execute Option B (Swap Step 2 for a Binary-Heckman-Proof Urban & Regional Science Land-Value Stump):**
  - Keep the exact same world, CSV (`zuid_holland_mixed_use_parcel_sales.csv`), JSON (`deltalijn_station_precinct_zoning_plan.json`), and Charter Band 1 (`190%–260%`) interface, OR adapt Step 2's mechanism on the parcel ledger to a genuinely Binary-Heckman-proof Urban & Regional Science mechanism (must pass `guard.py` / `skeleton.py` / 55-strategy closed list check and `precedents.json` `R###` check!).
  - Ideas to screen (check strictly against `guard.py mechanisms`, `template_check.py`, and 55-strategy closed list before committing!):
    1. **Endogenous Spatial-Lag / Network-Spillover Hedonic Equilibrium (`y = rho W y + X beta + eps`)** on the municipal parcel network (where parcel prices capitalize neighboring station-precinct equilibrium prices via a spatial weights matrix `W` across the 18 districts/precincts — OLS and standard Heckman omit the `(I - rho W)^-1` spatial multiplier and miss direct+indirect TOD land-value uplift by 50–80 pp!). *Check carefully that spatial-lag SAR/SDM is off all closed strategies & approved cards, and that Charter §3.1 pins total equilibrium corridor-wide upzoning uplift (`(I - rho W)^-1`) cleanly without method hints!*
    2. **Two-Sided Bid-Ask / Latent-Mixture Development-Rights Equilibrium** (e.g., unobserved parcel zoning-intensity / floor-area-ratio constraint or two-regime redevelopment real-option value where linear/Heckman models fail badly).
    3. **Multivariate Correlated-Bid Competing-Auction with Non-Normal (Heavy-Tailed / Skewed or GEV) Bids** if Gaussian Binary Heckman collapses cleanly across the `260%` or `190%` line.

---

## 4. Step-by-Step Execution Checklist for the Next Account

1. **Pull latest `main`** and confirm `ag_task4/pipeline.json` is at `status: "DESIGN"` and read `ag_task4/runs/v3_post_fix/triage.md` for full math diagnostics.
2. **Prototype & prove v4 in `ag_task4/generator/core.py`:**
   - Implement Upgrades 1, 2, and 3 (Option A first; Option B if Binary Heckman doesn't flip the band cleanly).
   - Include ALL newly discovered v3 rivals in `core.py`:
     - Step 1: `Exp/Tanner/Spline8/Power` both FE-gravity AND **observed-2025-flow pivots**, `Nested Logit`, `Unconstrained Log-Log FE`, `IPF`, `Log-Log/Linear DiD`.
     - Step 2: `Stratified OLS`, `Quad All-Feat OLS`, `IPW OLS`, `Cutoff OLS`, AND **all 4 Binary Heckman variants (`ML_All`, `ML_Own`, `2Step_All`, `2Step_Own`)** (if keeping competing-bid) or corresponding strong textbook rivals (if Option B).
     - Step 3: `SLQ`, `FLQ`, `Unnorm_Aoff_OLS`, **`LOO_Mean_OLS` (capped & uncapped)**, **`RowNorm_Aoff_OLS` (capped & uncapped)**, `Raw_Panel_FIML`, `ZoneOnly_FIML`, `QtrOnly_FIML`, `UniformScalar_MLE`.
   - Run `python3 .claude/skills/stumping/corelib.py ag_task4/generator/core.py` -> MUST return **`CORE PASS level 5`** with `reflex <= 15/100`, `rigorous <= 15/100`, every single-drop wrong, every 2-drop `<= 35/100`!
3. **Anti-template & fingerprint gate (mandatory right after Stage 2):**
   - Update `ag_task4/DESIGN_NOTE.md` (including syncing finalized `figures.json` bands!) and `.claude/skills/fingerprint/cards/ag_task4.json` (if Step 2 mechanism changes).
   - Run `python3 .claude/skills/fingerprint/template_check.py ag_task4` and `python3 .claude/skills/fingerprint/guard.py check ag_task4` -> MUST return `0 BLOCK`.
   - Run `python3 .claude/skills/stumping/precut.py ag_task4` -> MUST exit `0`.
4. **Update generator files (`sim.py`, `pack.py`, `docs.py`, `analysis.py`, `metadata.py`, `deliver.py`, `writeup.py`, `checks.py`, `verify.py`) and `prompt.txt`:**
   - Preserve ALL v3 determinism pins (`SF1`–`SF12`), plus pin the new `F1b` definition cleanly in Charter §2.2 (and any Step 2 wording update in Charter §§3.1–3.2, ZERO method hints!).
   - Run `voice-check.py ag_task4` -> `31/31 PASS` (`0 WARN`).
   - Run `python3 ag_task4/generator/make.py` **TWICE** and verify byte-identical `md5sum` on `ag_task4/target.zip` and `ag_task4/golden.zip`.
5. **Run EVERY mechanical gate:**
   - `python3 .claude/skills/build-pipeline/gates.py ag_task4 --full` -> `0 FAIL`!
   - `python3 .claude/skills/reduce-house-fixes/scripts/audit_containers.py ag_task4` -> `0 FAIL, 0 WARN`!
   - `python3 .claude/skills/determinism-check/holistic.py ag_task4 --mode determinism --check` -> `CHECK PASS`!
6. **Run isolated Stage 4 audits in parallel (`Model: inherit`, `Workspace: inherit`):**
   - `determinism-judge` (`determinism` mode via `holistic.py` packet) -> **`DETERMINISTIC / APPROVE`** (`0` mismatches, `0` unpinned forks, `0` giveaways, `Fix: none`).
   - `leak-reader` (isolated scratch copy of `prompt.txt` + `target/` + plain-text exports) -> **`CLEAR`** (`0 LEAK`).
7. **Update `ag_task4/pipeline.json` to `READY` (`architecture: "v4"`), commit & push `READY (ag_task4): v4 ...` (`git add -f ag_task4/target.zip ag_task4/golden.zip ag_task4/golden/...`), and upload for fresh platform run!**
