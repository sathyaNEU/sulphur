# Determinism Audit Report -- `task4` (Holistic Audit v6, Determinism Mode)

- **Audit date:** 2026-12-16 19:06 UTC (R2 verified after minor realism refresh; `created: 2026-12-16T19:04:13`)
- **Workspace:** `/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/08b99e42-0412-4c16-b669-3befbb59d4ef/scratch/judge-task4-arch19-r2/`
- **Mode:** `determinism` (pre-platform: Step 0, Part A, Part B; no model runs yet; Part C/D and difficulty not priced)
- **Manifest MD5s:**
  - `prompt.txt`: `3e880f0938bf9eb1cd00f2b99e48d84f`
  - `target.zip`: `23ee75bcab481a10f9fac291a1b58547`
  - `submission.md`: `725d48d4d52f10360e38284bb13a30a2`
- **Input files verified:** 13

---

## Summary Verdict & Audit Lines

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `correct`
- **figures_checked:** 39 (6 primary 2027 statistical forecasts, 2 combined operating-axis metrics, 1 rollout authorization + 2 track labels, 13 archive conformation counts/grand mean, 15 hurried/wrong-approach/diagnostic claims)
- **mismatches:** `0` (all primary forecasts, conformation counts, policy calculations, and hurried-method claims reproduce within rounding or well inside the stated bands)
- **decision_reproduces:** `true` (`AUTHORIZED` | `Burst-Elastic Compute` | `Tier-2 Elevated SLA Reserve (AUD 7.5M funded)`)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 of 22 code-run forks unpinned; every defensible alternative and strongest rival across all three independent steps remains inside the stated bands and preserves the exact call)
- **giveaways:** `none`
- **Fix:** `none` (no `must_fix`, `FIX_NOW`, or `SEND_BACK` items; see non-blocking `improve` notes at the end)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. All four written answer fields (`Final recommendation`, `Answers to the supplementary questions`, `Step-by-step solution` labeled `Independent step 1` / `Independent step 2` / `Independent step 3` / `Combine`, and `Alternatives the author considered and ruled out`) are populated with concrete computed figures and domain reasoning. Zero internal generator boilerplate (`F1`/`F2`/`F3`, "drop-one lattice", "Cartesian method grid", "0/N flips") appears anywhere in the written answer.
2. **Inputs belong to this task:** PASS. All 13 files in `inputs/` match the entities (`Yarra Predictive Systems`, `MERIDIAN-9`, `SAP-2027`, clearing hubs `MEL-01`, `SYD-02`, `BNE-03`, `PER-04`), valuation date (`2026-12-31`), January 2027 rollout scope, and file schemas referenced by `prompt.txt`, `SAP-2027_statistical_assurance_policy.pdf`, and the author's answer.
3. **Vocabulary grounding (Gate B):** PASS. Every distinctive action/track term in `Final recommendation` (`Burst-Elastic Compute`, `Tier-2 Elevated SLA Reserve`, `Standard Compute`, `Dedicated-Peak Compute`, `Tier-1 Standard Reserve`, `Tier-3 Containment`) appears verbatim in both `SAP-2027_statistical_assurance_policy.pdf` and `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`).
4. **Giveaways check:** PASS. Full-corpus grep across all 13 files (CSV, TSV, JSON, TXT, SQLite, XLSX XML, PDF extracted text) returned zero occurrences of the author's decisive forecasts, exposure total, or methodological terms (`warped`, `FPCA`, `Feynman`, `Ornstein`, `deconvolution`, `minimum-phase`, `non-minimum`) in any policy document, correspondence, spreadsheet, changelog, or metadata.

---

## Part A: Solution Correctness

### A.1 Deciding Figures, Completeness & Independent Derivation

All scripts were written and executed independently under `work/` using `python3 -I`:
- `work/inspect_inputs.py`, `work/step0_conformation_and_giveaways.py`, `work/forks_conformation_and_combine.py`
- `work/step1_explore.py`, `work/step1_audit.py`, `work/step1_rivals_and_box.py`, `work/step1_srvf_and_extras.py`, `work/step1_remaining_checks.py`
- `work/step2_explore.py`, `work/step2_rivals.py`, `work/step2_variants_fast.py`
- `work/step3_audit.py`, `work/step3_check_xdist.py`, `work/step3_extras.py`, `work/final_checks.py`
- `judge-task4-arch19-r2/work/verify_r2_diff.py`, `judge-task4-arch19-r2/work/verify_r2_monitor_details.py`

#### R2 Pack Refresh Verification (`5540782f` -> `23ee75bc`)

Independent byte-level diff against the initial Arch 19 workspace confirmed `audit_prompt.md` and 10 of 13 input files are byte-identical (`SAP-2027_statistical_assurance_policy.pdf`, `deployment_tracks_2027.xlsx`, `governance_correspondence_nov2026.txt`, `pipeline_cycle_profiles_2026.csv`, `pipeline_registry_2026.tsv`, `buffered_settlement_load_2026.csv`, `clearing_buffer_audit_2026.sqlite`, `compute_vendor_tariffs_2026.xlsx`, `meridian8_2025_postmortem.pdf`, `support_ticket_queue_2026.csv`), and only the three intended realism-patched files changed:
1. `meridian9_changelog_2026.txt` (`c60c0e87` -> `f6eb4c41`): single phrase change on line 10 (`for integer meter compatibility` -> `matching legacy SCADA fixed-decimal telemetry bus scaling`); `deci-CU scale (10x native CU)` and `v9.2.3` cutover (`2026-08-01 00:00 UTC`) remain explicitly pinned with zero new ambiguity.
2. `clearing_stream_registry_2026.json` (`92d71773` -> `21c5e9ac`): only top-level `catalog_as_of` changed (`2026-12-18` -> `2026-12-29`, cleanly following the latest `window_end_utc` `2026-12-24T22:22:00Z` and `ingest_utc` `2026-12-24T20:12:56Z` ahead of the `2026-12-31` valuation date); all 836 stream records in `streams` are 100% identical.
3. `adaptive_risk_monitor_2026.csv` (`7bd9bd8f` -> `95447a06`): same `14,882 x 6` shape; all 14,097 conformed `ACTIVE_PRODUCTION` latest rows are **100% bit-for-bit identical**; only the 185 superseded stale duplicate packets (continuous jitter across `[-0.4767, +0.5185]`, 185 unique values, 0 `ingest_utc` ties) and the 600 excluded `TEST_SHADOW` (361) + `DECOMMISSIONED` (239) rows (aligned to the `0.01h` clock, `min dt = 0.0100`, 0 `dt <= 0`, `max |obs_hour - (event_utc - window_start_utc)| = 0.000000` across all 14,882 rows) changed.

Bit-for-bit DataFrame equality (`equals() == True`) was confirmed across all three conformed active datasets (Step 1 `96,000` rows, Step 2 `14,097` events / `800` active streams, Step 3 `20,000` intervals), preserving all 39 verified figures (including direct R2 FK-OU re-check `P_stat = 0.0811`, `E_stat_excess = 0.0369`, `LL = -60,434.5`) with zero giveaways.

#### Archive Conformation Reconciliation

| Archive / Rule | Author Value | Independent Code Value | Status |
|---|---|---|---|
| Step 1 raw profile rows / registry rows | 99,754 / 1,690 | 99,754 / 1,690 | Exact match |
| Step 1 excluded ABORTED / SUPERSEDED runs | 52 / 38 | 52 (1,474 rows) / 38 (2,280 rows) | Exact match |
| Step 1 conformed COMPLETED runs / obs | 1,600 / 96,000 | 1,600 / 96,000 (all 60 steps, rev=max) | Exact match |
| Step 1 grand mean active load `P_bar_hist` | 80.66 CU | 80.660523 CU (2.17% negative, signed) | Exact match |
| Step 2 raw rows / registry streams | 14,882 / 836 | 14,882 / 836 | Exact match |
| Step 2 excluded non-prod streams / rows | 36 / 600 | 36 (21 TEST_SHADOW + 15 DECOMM) / 600 | Exact match |
| Step 2 dropped duplicate retransmissions | 185 | 185 (0 `ingest_utc` ties) | Exact match |
| Step 2 conformed streams / events / trans / zero-ev | 800 / 14,097 / 13,297 / 0 | 800 / 14,097 / 13,297 / 0 | Exact match |
| Step 3 raw rows / `SHADOW_REPLAY` dropped | 20,280 / 280 | 20,280 / 280 | Exact match |
| Step 3 pre-Aug-1 deci-CU rows divided by 10 | 7,008 | 7,008 (exact match with `engine_build=9.2.0`) | Exact match |
| Step 3 SQLite `FINALIZED` / `SUPERSEDED_PRELIM` | 145 / 145 | 145 (v2) / 145 (v1); 50 pre-Aug, 95 post-Aug | Exact match |
| Step 3 conformed consecutive 15-min obs | 20,000 | 20,000 (exact 15-min spacing, `idx 0..19999`) | Exact match |

#### Primary Forecasts, Operating Axes & Rollout Call

| Item | Author Value (Band) | Independent Derivation (Primary / Rivals) | Agreement |
|---|---|---|---|
| **Rollout Determination** | **AUTHORIZED** | **AUTHORIZED** (`Annual_SLA_Exposure_M < 7.75M`) | Agree |
| **Compute Posture** | **Burst-Elastic Compute** | **Burst-Elastic Compute** (`kappa_sync` in `[2.00, 2.95)`) | Agree |
| **SLA Reserve Tier** | **Tier-2 Elevated SLA Reserve (AUD 7.5M)** | **Tier-2 Elevated SLA Reserve (AUD 7.5M)** (`[5.40M, 7.75M)`) | Agree |
| `P_sync` (CU) | `213.5` (`201.8-220.1`) | `213.50` (sin-init RBF26), `213.13` (2-bump init); rivals `203.46-217.63` | Agree |
| `kappa_sync` | `2.647` (`2.502-2.728`) | `2.6469` (`213.50 / 80.6605`); rivals `2.5224-2.6981` | Agree |
| `P_stat` (`X > 1.40`) | `0.0811` (`0.0753-0.0865`) | `0.0812` (snap G=75, exact LL `-60434.5`), `0.0811` (snap G=95 / lin G=115), `0.0806` (lin G=75); rivals `0.0787-0.0847` | Agree |
| `E_stat_excess` | `0.0369` (`0.0350-0.0394`) | `0.0369` (snap G=75, G=115), `0.0367` (lin G=115), `0.0363` (lin G=75); rivals `0.0360-0.0387` | Agree |
| `P_burst` (`X > 405.0 CU`) | `0.0118` (`0.0111-0.0128`) | `0.01152` (exact unconstrained MLE `h=[0.0500,0.1400,0.2900,0.5200]`); `0.01182` at author's `h_hat=[0.052,0.1407,0.2899,0.5175]` (and Weibull MLE); rivals `0.01117-0.01258` | Agree (both in band, 2.4% diff) |
| `E_burst_excess` (CU) | `0.462` (`0.437-0.497`) | `0.4528` (exact unconstrained MLE); `0.4622` at author's `h_hat`; rivals `0.4467-0.4908` | Agree (both in band, 2.0% diff) |
| `Annual_SLA_Exposure_M` | `AUD 6.672M` (`6.67M`) | `AUD 6.672M` (`178 * 0.08113 * 0.4622`; rounded `178*0.0811*0.462 = 6.669M`); unconstrained MLEs `AUD 6.536M`; all valid route pairs `AUD 6.258M-7.400M` | Agree |

**Note on Step 3 `h_hat` comparison:** Independent unconstrained frequency-domain Jacobian MLE across Shifted-Gamma (`k = 0.494, loc = 260.0, scale = 45.72`, KS `p = 0.473`), Johnson-SU, LogNormal, Inverse-Gaussian, EMG, and 5-tap NMP all converge tightly to `h = [0.0500, 0.1400, 0.2900, 0.5200]`, yielding `P_burst = 0.01152` and `E_burst_excess = 0.4528 CU` (with exact backward recursion agreeing to `6.25e-13`). Evaluating the author's reported `h_hat = [0.052, 0.1407, 0.2899, 0.5175]` (Euclidean distance `0.003` from exact MLE, matching free-filter Weibull MLE `[0.0517, 0.1412, 0.2896, 0.5175]`) reproduces `0.01182` (`0.0118`) and `0.4622 CU` (`0.462 CU`). Both sit cleanly inside the author's stated bands (`0.0111-0.0128` and `0.437-0.497 CU`), and both place Annual SLA Loss Exposure solidly inside Tier-2 (`AUD 6.536M` vs `AUD 6.672M` against `[5.40M, 7.75M)`).

### A.2 Internal Consistency & Reproduction of Hurried/Baseline/Diagnostic Claims

Every figure is stated consistently across `Final recommendation`, `Supplementary questions`, `Step-by-step`, and `Combine`. Every claimed hurried baseline and diagnostic in the Step-by-Step and Alternatives box was recomputed in code:

- **Step 1 claims:**
  - Cross-sectional mean: `94.68 CU` (author `94.7 CU`), `kappa = 1.1738` (`1.174`), residual SD `72.473 CU` (`72.47 CU`), model-free 2nd-difference noise floor `27.116 CU` (`27.12 CU`) -- **exact match**.
  - Per-curve GCV smoothing-spline maxima: author `3.372`; independent `BSpline 16-knot GCV = 3.412`, `scipy make_smoothing_spline = 3.183`, `Whittaker GCV = 3.584` -- **reproduces** (all > 2.95 Dedicated-Peak).
  - Rigid cross-correlation shift alignment: author `3.560`; independent `corr = 3.629`, `SSE = 3.792`, `circular = 3.801` -- **reproduces** (> 2.95 Dedicated-Peak).
  - Single-template elastic warping EM: author `3.718`, residual SD `39.51 CU`, `dLL = 22,786 nats`; independent `3.741`, residual SD `38.78 CU`, `dLL = 20,792 nats` (minor penalty/quadrature convention delta; same >20k nat gap and >2.95 call) -- **reproduces**.
  - Local Gaussian peak centering: author `3.959`; independent `sig=0.8: 3.935`, `sig=0: 3.985` -- **reproduces** (> 2.95 Dedicated-Peak).
  - Warped-FPCA EM diagnostics: `log-warp SD = 0.8330` (author `0.833`), `residual SD = 30.30 CU` (author `30.25 CU`) -- **exact match**.
- **Step 2 claims:**
  - Raw empirical `0.4911` (`0.4911`), equal-weighted per-stream `0.4793` (`0.4793`), LOCF `0.4118` (`0.4118`), trapezoidal `0.4124` (`0.4124`), uniform hourly / piecewise-linear interpolation `0.3907` (`0.3905`) -- **exact match**.
  - Non-preferential CT-OU MLE: `mu = 1.233` (`1.232`), `P_stat = 0.4298` (`0.4293`), joint LL `-63,036.38` (`-63,036.4`) -- **exact match**.
  - Naive Exp/Cox gap-intensity IIW: `beta = 0.2453` (`0.245`), `P = 0.3956` (`0.3956`) -- **exact match**.
  - Short-gap right-censored IIW (interior gaps): `1.0h -> 0.1939`, `0.5h -> 0.1527`, `0.1h -> 0.1098` -- **all three exact matches**.
  - Full-path killed-generator FK-OU MLE (`G=75`, `[-4.8, 5.6]`): `mu = +0.0033` (`+0.0029`), `sd = 0.9996` (`1.000`), `theta = 1.4635` (`1.464`), `lam0 = 0.0427` (`0.0427`), `beta = 1.3746` (`1.375`), `LL = -60,434.5` (`-60,434.5`), gain `+2,601.9 nats` (`+2,601.9`) -- **exact match**.
- **Step 3 claims:**
  - Sample ACF lags 1-5: `0.5253, 0.2327, 0.0714, -0.0030, 0.0023` -- **all five exact matches**.
  - Direct time-reversibility test: lag-1 `z = -17.00` (`-17.0`), lag-2 `z = -14.56` (`-14.6`) -- **exact match**.
  - Raw buffered `Y`: `0.0137 CU` (`0.014 CU`); Gaussian MA(3): `0.00048 CU` (`0.000 CU`); causal AR(8) whitening: `0.1004 CU` (`0.100 CU`); uniform 4-tap Wiener (`reg=0.002`): `1.5578 CU` (`1.558 CU`) -- **all exact matches**.
  - Invertible minimum-phase MA(3): `h_min = [0.5203, 0.2885, 0.1396, 0.0516]`, min `86.47 CU` (`86.5 CU`), excess `0.1112 CU` (`0.111 CU`), `c3z = -6.12` (`-6.1`), Johnson-SU LL `-81,794.0` vs max-phase spectral twin `-67,083.4` -> exact gain **`+14,710.6 nats`** (`14,710.6 nats`), `c3z = -1.11` (`-1.1`) -- **exact match**.
- **Combined wrong-approach exposure claims:**
  - Non-pref CT-OU / LOCF / Cox IIW × min-phase MA(3) (`0.1112`): `AUD 7.83M-8.50M` -> **exact match** (`7.830M, 8.151M, 8.498M`).
  - Raw buffered `Y` (`0.01374`) × LOCF/trap (`0.412`): `AUD 1.01M` -> **exact match** (`1.009M`).
  - Short-gap IIW 0.1h (`0.1098`) × min-phase (`0.1112`): `AUD 2.17M` -> **exact match** (`2.173M`).
  - Over-IIW (`0.0168`) × true `E_burst` (`0.4622`): `AUD 1.38M` -> **exact match** (`1.382M`).
  - True `P_stat` (`0.0811`) × uniform Wiener (`1.558`): `AUD 22.50M` -> **exact match** (`22.49M`).

### A.3 Step Independence Check

- **Independent Step 1** uses only `pipeline_cycle_profiles_2026.csv` + `pipeline_registry_2026.tsv` -> produces `P_sync` and `kappa_sync` -> selects Compute Posture (`Burst-Elastic Compute`).
- **Independent Step 2** uses only `adaptive_risk_monitor_2026.csv` + `clearing_stream_registry_2026.json` -> produces `P_stat` and `E_stat_excess`.
- **Independent Step 3** uses only `buffered_settlement_load_2026.csv` + `clearing_buffer_audit_2026.sqlite` + `meridian9_changelog_2026.txt` -> produces `P_burst` and `E_burst_excess`.
- **Combine** maps `kappa_sync` and `178.0 * P_stat * E_burst_excess` onto `deployment_tracks_2027.xlsx` (`Ratified_Nov2026`).
Every pair of steps reads disjoint archives and solves an unrelated statistical problem (amplitude-phase functional registration, preferential-sampling killed-generator diffusion inference, and non-minimum-phase non-Gaussian blind deconvolution); error in any one step cannot propagate into the other two steps' forecasts.

---

## Part B: Determinism

### B.1 Committed Answer & Deciding Steps

- **Committed answer:** Authorize the January 2027 MERIDIAN-9 rollout under **Burst-Elastic Compute** (`kappa_sync = 2.647`, `P_sync = 213.5 CU`) and **Tier-2 Elevated SLA Reserve (AUD 7.5M funded)** (`Annual_SLA_Exposure_M = AUD 6.672M`, from `P_stat = 0.0811`, `E_stat_excess = 0.0369`, `P_burst = 0.0118`, `E_burst_excess = 0.462 CU`).
- **Deciding steps:**
  1. Separating monotone cycle-timing phase shifts from antithetic two-stage execution amplitude variation (`P_sync` / `kappa_sync`, deciding Standard vs Burst-Elastic vs Dedicated-Peak Compute).
  2. Correcting continuous-time preferential event-driven sampling bias (`P_stat` / `E_stat_excess`, entering `Annual_SLA_Exposure_M`).
  3. Identifying the non-minimum-phase causal 4-tap release buffer from higher-order non-Gaussian structure (`P_burst` / `E_burst_excess`, entering `Annual_SLA_Exposure_M`).

### B.2 Alternatives Box Verification (Valid Routes & Strongest Rivals)

All three groups of valid routes in the Alternatives box plus our own strongest independent rivals were run in code:

- **Step 1 Valid Routes & Rivals** (author bands: `P_sync 201.8-220.1 CU`, `kappa_sync 2.502-2.728`):
  - RBF 22-knot: `210.10 CU` (`2.6048`); RBF 30-knot: `214.52 CU` (`2.6595`); Extended-knot RBF: `210.71 CU` (`2.6123`).
  - Cubic B-spline 16-knot (18 basis): `203.46 CU` (`2.5224`); Cubic B-spline 20-knot: `211.26 CU` (`2.6191`); Cosine 22-term: `214.11 CU` (`2.6544`).
  - Wider warp grid `[-3, 3]`: `211.27 CU` (`2.6193`); Correlated `(w, a)` prior: `213.08 CU` (`2.6417`); NPMLE free-prior EM: `213.04 CU` (`2.6412`); Boundary-preserving logit warp: `210.01 CU` (`2.6036`); Parametric 2-bump warped EM: `207.65 CU` (`2.5744`).
  - **Strongest independent rivals:**
    - `K=2` amplitude-mode warped-FPCA EM (captures secondary scale mode, drops resid SD to `28.64 CU`, `+3,703 nats`): **`203.78 CU` (`2.5264`)** -- inside band, Burst-Elastic Compute.
    - `2-Component` warped mixture model (`pi=[0.517, 0.483]`): **`212.88 CU` (`2.6392`)** -- inside band, Burst-Elastic Compute.
    - `3-Component` warped mixture model (`pi=[0.394, 0.225, 0.382]`): **`209.49 CU` (`2.5972`)** -- inside band, Burst-Elastic Compute.
    - Hub-stratified warped-FPCA (weighted avg across 4 hubs): **`211.90 CU` (`2.6270`)** -- inside band, Burst-Elastic Compute.
    - Directly unwarped aligned curve mean: **`205.89 CU` (`2.5526`)** -- inside band, Burst-Elastic Compute.
- **Step 2 Valid Routes & Rivals** (author bands: `P_stat 0.0753-0.0865`, `E_stat_excess 0.0350-0.0394`):
  - Grid sizes `G=55, 75, 95, 115` (snap & linear): `P_stat 0.0806-0.0813`, `E_stat_excess 0.0363-0.0369`.
  - Domains `[-4.0, 5.2]` & `[-6.0, 6.5]`: `P_stat 0.0802-0.0808`, `E_stat_excess 0.0360-0.0365`.
  - Capped intensity `<= 6, 8, 12 /h`: `P_stat 0.0799-0.0802`, `E_stat_excess 0.0363-0.0364`.
  - Log-quadratic intensity (`g2 = -0.0247`, `dLL = +2.3`): `P_stat 0.0787`, `E_stat_excess 0.0362`.
  - Interior-transitions-only likelihood: `P_stat 0.0839`, `E_stat_excess 0.0384`.
  - Short-interval trim `dt >= 0.015h`: `P_stat 0.0847`, `E_stat_excess 0.0387`.
  - **Strongest independent rivals:**
    - Non-Gaussian Skew-Quartic Langevin killed diffusion (`c3=-0.0014, c4=0.001`, `dLL=+0.98`, confirms Gaussianity): **`P_stat = 0.0817`, `E_stat_excess = 0.0365`** -- inside band, Tier-2.
    - 5-knot piecewise-linear nonparametric log-intensity FK (`dLL=+0.99`, confirms exponential polling elasticity): **`P_stat = 0.0798`, `E_stat_excess = 0.0360`** -- inside band, Tier-2.
    - Hub-stratified FK-OU (separate MLE per hub, stream-weighted avg, `dLL=+4.0` for 15 df): **`P_stat = 0.0806`, `E_stat_excess = 0.0363`** -- inside band, Tier-2.
- **Step 3 Valid Routes & Rivals** (author bands: `P_burst 0.0111-0.0128`, `E_burst_excess 0.437-0.497 CU`):
  - Exact backward time-domain recursion: `0.01152 / 0.4528 CU` (at exact MLE; `0.01182 / 0.4622` at author `h_hat`).
  - Exact sample-ACF spectral max-phase root reflection: `0.01152 / 0.4516 CU`.
  - Parametric Shifted-Gamma MLE tail (`k=0.494, loc=260.0`): `0.01156 / 0.4775 CU`; MoM Shifted-Gamma tail: `0.01117 / 0.4503 CU`.
  - EVT POT Generalized Pareto tail (`u = 320, 340, 360, 380 CU`): `0.01121-0.01164 / 0.4544-0.4585 CU`.
  - Free-filter MLE across Johnson-SU (`0.01152 / 0.4529`), EMG (`0.01152 / 0.4508`), Weibull (`0.01182 / 0.4621`), LogNormal (`0.01152 / 0.4528`), Inverse-Gaussian (`0.01152 / 0.4529`).
  - Lii-Rosenblatt cumulant matching (3rd: `0.01141 / 0.4481`; 2+3: `0.01152 / 0.4490`; 2+3+4: `0.01141 / 0.4467`).
  - Minimum Entropy Deconvolution (max kurtosis 4-tap): `0.01258 / 0.4908 CU`.
  - Over-specified 5-tap NMP MLE (`h_0 = -0.0002`): `0.01152 / 0.4537 CU`; edge trim `0..500` intervals: `0.01140-0.01163 / 0.4483-0.4584 CU`.

### B.3 Code-Run Fork List (22 Rows)

| # | Fork / Dimension | Source | Code Figure(s) | Leaves Band? | Call Flips? | Pin / Refutation |
|---|---|---|---|---|---|---|
| 1 | **Step 1 population:** include `SUPERSEDED` rev-1 runs (`n=1,638`) | Choice point (who counts) | `P_bar=79.81`, `P_sync=210.65`, `kappa=2.6393` | No | No (Burst-Elastic) | **Stated pin:** SAP-2027 §2.1 excludes `ABORTED` and `SUPERSEDED` prior to estimation. |
| 2 | **Step 1 active load:** gross `total_cu` (omit standby deduction) | Choice point (unit/basis) | `P_bar=202.52`, `kappa≈1.65` | Yes | Yes (Standard) | **Stated pin:** SAP-2027 §3.1: "recorded total compute draw minus the run's cluster standby allocation". |
| 3 | **Step 1 censoring/clipping:** zero-clip negative `active_cu` (2.17% rows) | Choice point (boundary) | `P_bar=80.88`, `P_sync=213.09`, `kappa=2.6345` | No | No (Burst-Elastic) | **Stated pin:** SAP-2027 §3.1: "retained signed without zero-clipping". |
| 4 | **Step 1 denominator:** `mean(mu_sync) = 84.73` vs `P_bar_hist = 80.66` | Choice point (denominator) | `kappa=2.5165` | No | No (Burst-Elastic) | **Stated pin:** SAP-2027 §3.1: "`P_bar_hist` is the grand mean active compute load across all completed 2026 observations". |
| 5 | **Step 1 estimator family:** cross-sectional mean | Box wrong / notes | `P=94.68`, `kappa=1.1738` | Yes | Yes (Standard) | **Data check + SAP-2027 §3.4:** resid SD `72.47` vs `27.12` noise floor; ignores phase jitter (`log-warp SD 0.833`). |
| 6 | **Step 1 estimator family:** single-template elastic EM / rigid shift / peak-center / per-curve GCV | Box wrong / notes | `kappa=3.183-3.985` | Yes | Yes (Dedicated-Peak) | **Data check + SAP-2027 §3.1, §3.4:** stacks negatively correlated stage bursts (`r=-0.595`); single-template EM loses `>20,792` nats (`resid SD 38.78-39.51` vs `30.25`); GCV computes `E[max f]` not `max E[f]`. |
| 7 | **Step 1 estimator neighbor:** SRVF Fisher-Rao single-template elastic alignment (power warp) | Choice point (field neighbor) | `P=233.37`, `kappa=2.8932`, `sd=52.21` | Yes | No (Burst-Elastic) | **Data check + SAP-2027 §3.4:** leaves `resid SD = 52.21 CU` vs `27.12 CU` noise floor (unmodeled antithetic amplitude variance). |
| 8 | **Step 1 fitted form / ceiling:** `K=2` amplitude modes vs `K=1`; 2- & 3-component warped mixtures; logit warp; hub-stratified | Strongest rivals | `P=203.78-212.88`, `kappa=2.5264-2.6392` | No | No (Burst-Elastic) | **Admitted by band:** all strongest rivals land inside `[201.8, 220.1]` / `[2.502, 2.728]`. |
| 9 | **Step 1 basis coarseness:** 16-knot B-spline (18 basis) vs 16-basis (14 knots) | Box valid route | `203.46 (2.5224)` vs `201.09 (2.4931)` | No (16-knot) / Edge (14-knot) | No (Burst-Elastic) | **Admitted by band:** proper 16-knot cubic B-spline (`18` basis) is inside band; 14-knot loses `1,674` nats from over-smoothing narrow bursts (`s=0.045`). |
| 10 | **Step 2 population:** include `TEST_SHADOW` & `DECOMMISSIONED` (`836` streams, R2) | Choice point (who counts) | `P_stat=0.0834`, `E_stat=0.0390`, `Exp=6.86M` | No | No (Tier-2) | **Stated pin:** SAP-2027 §2.2 explicitly excludes `TEST_SHADOW` and `DECOMMISSIONED`. |
| 11 | **Step 2 duplicate rule:** keep earliest `ingest_utc` instead of latest (R2) | Choice point (anomalies) | `P_stat=0.0813`, `E_stat=0.0370` | No | No (Tier-2) | **Stated pin:** SAP-2027 §2.2 & `meridian9_changelog_2026.txt` v9.1.2 retain strictly latest `ingest_utc`. |
| 12 | **Step 2 estimator family:** raw / per-stream / LOCF / trap / interp / non-pref CT-OU / Cox IIW | Box wrong / notes | `P_stat=0.3907-0.4911` | Yes | Yes (Tier-3 Hold w/ min-phase) | **Standard practice + SAP-2027 §3.4:** preferential sampling bias; non-pref CT-OU loses `2,601.9 nats` joint LL (`-63,036.4` vs `-60,434.5`). |
| 13 | **Step 2 estimator neighbor:** short-gap right-censored IIW (`tau = 1.0, 0.5, 0.1h`) | Box wrong / notes | `P_stat=0.1939, 0.1527, 0.1098` | Yes | Yes (Tier-1 w/ min-phase; Tier-3 w/ true `E_burst` at 0.5-1.0h) | **Data check + standard practice:** severe left-tail support depletion (`n=0` events in `[-3.5,-1.0)` at `tau=0.2h`) and mean-reversion bias during unobserved calm gaps. |
| 14 | **Step 2 fitted form & ceiling:** Skew-Quartic non-Gaussian Langevin FK; 5-knot piecewise-linear intensity; capped (6/8/12); log-quadratic; hub-stratified; interior-only; `dt>=0.015h` | Strongest rivals & box | `P_stat=0.0787-0.0847`, `E_stat=0.0360-0.0387` | No | No (Tier-2) | **Admitted by band:** all empirically consistent rivals (`dLL <= +2.3`) land inside `[0.0753, 0.0865]` / `[0.0350, 0.0394]`. (Misspecified linear-tail softplus `log(1+exp(a+bx))` gives `0.0749 / 0.0366`, still Tier-2 at `6.16M`, while losing `53.3 nats` LL.) |
| 15 | **Step 3 conformation:** omit SQLite `FINALIZED` restatements (145 intervals) | Choice point (anomalies) | `P_burst=0.01182`, `E_ex=0.4683`, `min=179.2` | No | No (Tier-2) | **Stated pin + data check:** SAP-2027 §2.3 requires `FINALIZED` restatements; omitting them corrupts `min(X)` from `260.0` to `179.2 CU`. |
| 16 | **Step 3 estimator family:** raw buffered `Y` / Gaussian MA(3) / causal AR(8) / min-phase MA(3) / uniform 4-tap Wiener | Box wrong / notes | `E_ex=0.0005, 0.014, 0.100, 0.111, 1.558` | Yes | Yes (Tier-1 or Tier-3) | **Data check + SAP-2027 §3.4:** buffered time-reversibility `z=-17.0/-14.6`; min-phase MA(3) leaves `c3z=-6.1` and loses `14,710.6 nats` JSU LL to exact max-phase twin; uniform Wiener fails ACF (`0.525, 0.233, 0.071`). |
| 17 | **Step 3 estimator neighbor:** AR(1) leaky-bucket IIR buffer (`alpha=0.5253`) | Choice point (filter family) | `P_burst=0.00735`, `E_ex=0.1965`, `min=68.0` | Yes | Yes (Tier-1, `2.84M`) | **Data check + SAP-2027 §3.4:** sample ACF cuts off at lag 4 (`-0.0030` vs AR(1) `0.0762`, `10.7σ` rejection); AR(1) residual ACF lag 4 = `-0.0588` (`-8.3σ`). |
| 18 | **Step 3 filter order:** under-specified 3-tap MA(2) NMP vs over-specified 5-tap MA(4) NMP | Choice point (order) | 3-tap: `0.00586 / 0.2015`; 5-tap: `0.01152 / 0.4537` | 3-tap Yes / 5-tap No | 3-tap Yes (Tier-1) / 5-tap No | **Data check + SAP-2027 §3.4:** 3-tap leaves lag-1 resid ACF `+0.1481` (`21σ`) and loses `>8,000 nats`; 5-tap recovers `h_0=-0.0002` and matches 4-tap inside band. |
| 19 | **Step 3 innovation family & tail estimator:** exact Shifted-Gamma, Johnson-SU, EMG, Weibull, LogNormal, InvGauss, MoM Gamma, EVT GPD (`u=320..380`), Lii-Rosenblatt cumulants, MED, trim `0..500` | Strongest rivals & box | `P_burst=0.01117-0.01258`, `E_ex=0.4467-0.4908` | No | No (Tier-2) | **Admitted by band:** every consistent NMP deconvolution & tail method lands inside `[0.0111, 0.0128]` / `[0.437, 0.497]`. |
| 20 | **Policy constants / schedule:** `Provisional_Aug2026` (`1.8/2.5`, `4.2/6.1`, `AUD 7,800`) vs `Ratified_Nov2026` | Choice point (constants/source) | `kappa=2.647 >= 2.5` (Dedicated-Peak); `Exp=5.845M` (Tier-2 vs `6.1M`) | N/A | Yes (Dedicated-Peak) | **Stated pin:** SAP-2027 §1.3 & `governance_correspondence_nov2026.txt` explicitly supersede `Provisional_Aug2026`. |
| 21 | **Rounding & order of operations:** rounded inputs (`0.0811 * 0.462 * 178`) vs unrounded | Choice point (rounding) | `AUD 6.669M` vs `AUD 6.672M` | No | No (Tier-2) | **Stated pin:** SAP-2027 §4.1-4.2 mandates unrounded evaluation; difference is `0.003M` (0.04%). |
| 22 | **Background distractors:** `meridian8_2025_postmortem.pdf`, `compute_vendor_tariffs_2026.xlsx`, `support_ticket_queue_2026.csv` | Choice point (scope) | N/A (excluded) | No | No | **Stated pin:** SAP-2027 §1.2 excludes all three as background context only. |

### B.4 Convention Check, Prompt-Instruction Replay & Population as Named

- **Convention check:** Every deciding convention (`active_cu` signed without zero-clipping, `P_bar_hist` denominator, `COMPLETED` at max revision, `ACTIVE_PRODUCTION` latest `ingest_utc`, `PRODUCTION` + pre-Aug deci-CU `/10` + SQLite `FINALIZED`, `c_risk = 1.40`, `c_burst = 405.0 CU`, `20,000` annual windows, `AUD 0.0089M` unit penalty, `178.0` multiplier, unrounded evaluation with inclusive lower bounds, `Ratified_Nov2026` schedule, Section 3.4 empirical consistency) is **stated** verbatim in `SAP-2027_statistical_assurance_policy.pdf`, `deployment_tracks_2027.xlsx`, `governance_correspondence_nov2026.txt`, or `meridian9_changelog_2026.txt`. Zero unstated, contradicted, or unsourced rules.
- **Prompt-instruction replay:**
  1. *"Should Yarra Predictive Systems authorize the 2027 MERIDIAN-9 settlement screening rollout under SAP-2027, or hold it in containment, and which compute posture and SLA reserve tier apply?"* -> Literally demands one authorization decision, one compute posture, and one SLA reserve tier under SAP-2027. Author follows literally.
  2. *"Base the determination on the settled 2026 operating archives ahead of the January launch."* -> Literally directs using the three settled 2026 archives enumerated in SAP-2027 Section 2 (excluding prior-generation/procurement/support context files). Author follows literally.
  3. *"Put the rollout configuration and primary 2027 statistical forecasts in a JSON file for production deployment, with an Excel workbook backing every figure for the external risk assurance review."* -> Literally specifies the two deliverables defined in SAP-2027 Section 4.4. Author follows literally.
- **Population as named:** Pricing the literal population named by the prompt and SAP-2027 Section 2 (1,600 completed runs, 800 active production streams, 20,000 conformed production intervals) reproduces the golden call identically.

### B.5 Margin, Reproducibility & Data Anomalies

- **Margin analysis (Part B step 7):**
  - **Axis 1 (`kappa_sync` vs `[2.00, 2.95)`):** Committed `2.647`. Independent defensible variant range (all valid routes + `K=2`, 2/3-component mixtures, 16-knot B-spline, logit warp, hub-stratified, converged seeds): `2.5224 to 2.6981` (spread `0.1757`; author valid-route spread `0.150`). Headroom to nearest threshold (`2.95`): `0.303` from point estimate (`0.252` from upper variant; `0.522` from lower variant to `2.00`). Zero variants cross either boundary. Because `0.303 < 2 * 0.1757 = 0.3514` (though `> 2 * 0.150`), noted under `improve` per Part B step 7 (non-blocking).
  - **Axis 2 (`Annual_SLA_Exposure_M` vs `[AUD 5.40M, AUD 7.75M)`):** Committed `AUD 6.672M` (unconstrained MLE `AUD 6.536M`). Worst-case Cartesian product of all valid Step 2 (`0.0787-0.0847`) × Step 3 (`0.4467-0.4908`) routes: `AUD 6.258M to AUD 7.400M` (spread `AUD 1.142M`; author box `6.143M-7.340M`; even extreme band corners `178*0.0753*0.437 = 5.857M` to `178*0.0865*0.497 = 7.652M` stay strictly inside `[5.40M, 7.75M)`). Headroom to nearest threshold (`7.75M`): `AUD 1.078M` from point estimate (`0.350M` from upper Cartesian corner; `0.858M` from lower corner to `5.40M`). Zero variants cross either boundary. Because `1.078M < 2 * 1.142M`, noted under `improve` per Part B step 7 (non-blocking).
- **Reproducibility & seeds:** All three primary methods are deterministic (quadrature-grid EM, tridiagonal eigendecomposition L-BFGS-B/BFGS, frequency-domain FFT/backward-recursion MLE).
  - Step 1 tested across deterministic `sin(2*pi*t)` init (`213.50 / 2.6469`), antisymmetric 2-bump init (`213.13 / 2.6424`), and three random seeds (`seed=7: 209.87 / 2.6019`, `seed=202: 217.27 / 2.6936`, `seed=303: 217.63 / 2.6981`; even an unmonitored trapped start `seed=101` losing 15,200 nats stayed in Burst-Elastic at `2.1265`). Call holds across all initializations and converged starts stay inside the band.
  - Step 2 tested across two far-separated initializations (`mu=1.0, b=0.3` and `mu=-0.5, b=1.8`): converged to identical parameters (`P_stat = 0.0806, E_stat_excess = 0.0363, LL = -60,357.6`) to 4 decimals.
  - Step 3 is deterministic with exact agreement (`6.25e-13`) between FFT and backward recursion.
- **Data anomalies:** Every anomaly (52 partial aborted runs, 38 superseded rev-1 runs, 2.17% signed negative active loads, 36 non-production streams, 185 duplicate retransmissions with 0 `ingest_utc` ties, 0 exact `risk_index == 1.40` ties, 280 `SHADOW_REPLAY` rows, 7,008 pre-Aug deci-CU rows matching `v9.2.0`/`v9.2.3` cutover exactly, 145 `FINALIZED` vs 145 `SUPERSEDED_PRELIM` SQLite restatements) has an explicit, unambiguous governing policy rule.

---

## Fix & Non-Blocking `improve` Notes

- **Fix:** `none` (ready for platform runs).
- **Optional non-blocking `improve` notes:**
  1. **Thin-by-2×-spread margin notes (Part B step 7):** Both operating axes stay cleanly on the author's side across every defensible variant (zero crossings, `>= 0.25` headroom on `kappa_sync` and `>= AUD 0.35M` headroom on worst-case Cartesian `Annual_SLA_Exposure_M`), but point-estimate headroom is slightly below `2 ×` the widest independent variant spread (`0.303` vs `0.351` on `kappa_sync`; `1.078M` vs `2.284M` on `Annual_SLA_Exposure_M`). Informational note only per audit rules.
  2. **Step 3 filter precision note:** Exact unconstrained frequency-domain MLE across Shifted-Gamma (`k=0.494, loc=260.0`), Johnson-SU, LogNormal, Inverse-Gaussian, and 5-tap converges to `h = [0.0500, 0.1400, 0.2900, 0.5200]` (`P_burst = 0.01152`, `E_burst_excess = 0.4528 CU`) vs the author's `h_hat = [0.052, 0.1407, 0.2899, 0.5175]` (`0.0118`, `0.462 CU`). Both sit well inside the stated bands (`0.0111-0.0128`, `0.437-0.497 CU`), so no band edit is needed. Similarly, "all three moving-average zeros outside the unit circle" is standard DSP Z-transform convention (`H(z) = sum h_k z^{-k}`); optional clarity could note "in the z-plane".
