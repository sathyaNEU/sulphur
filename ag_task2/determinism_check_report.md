# Holistic Audit v6 Determinism Check Report (Pass 2 Re-Judge): ag_task2 (v8)

- **Workspace:** `/tmp/holistic-ag_task2-determinism-i_d5levu` (strictly isolated; nothing read or modified inside `/home/antigravity/sathyaNEU/sulphur`)
- **Mode:** `determinism` (pre-platform pass: Step 0, Part A, and Part B only)
- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`

## Exact Holistic Audit v6 Output Lines (Part A & Part B)

- `correctness`: `correct`
- `figures_checked`: `24/24 agreed (within rounding at reported precision; all 10 data files + prompt.txt 100% byte-identical to Pass 1)`
- `mismatches`: `none`
- `decision_reproduces`: `yes` (Zahodna Slovenija SI04 = Tier II at EUR 133.11M; Vzhodna Slovenija SI03 = Tier III at EUR 269.77M)
- `determinism`: `pinned`
- `unpinned_forks`: `none`
- `giveaway_check`: `clean`
- `must_fix`: `none`

---

## Step 0: Pass 2 Pre-Flight & Integrity Check

1. **Byte-for-byte data preservation:** Verified MD5 hashes of all 12 files in `/tmp/holistic-ag_task2-determinism-i_d5levu/inputs/` against Pass 1. Exactly 10 data files (`cadastral_dwelling_frame_2027.xlsx`, `e_uprava_signs_of_life_2026.csv`, `field_residency_audits_2024.csv`, `field_residency_audits_2025.csv`, `industrial_producer_price_index_2024_2026.xlsx`, `linked_household_employer_panel_2025_2026.tsv`, `municipal_meter_registry_2026.sqlite`, `municipal_utility_meters_2026.csv`, `public_library_circulation_2025.json`, `slovenia_vineyard_census_2025.csv`) and `prompt.txt` (`f1c01ea25f326a8a1c9d1f7e9f9b2bab`) are 100% byte-identical. Only `Parliamentary_Resolution_2027_Housing_Equalization.pdf`, `statutory_appropriation_bands_2027.json`, and `submission.md` (written answer fields in `audit_prompt.md`) were updated.
2. **Visual & container check on updated PDF:** `Parliamentary_Resolution_2027_Housing_Equalization.pdf` renders cleanly on a single page (LibreOffice 24.2 Writer, zero text overflow/clipping, zero annotations, metadata CreationDate `2026-12-31`).
3. **Giveaway check on updated PDF and JSON:** CLEAN. Full substring sweep on extracted PDF text and JSON confirms zero method vocabulary (`AKM`, `two-way`, `fixed effect`, `KSS`, `Kline`, `Saggio`, `Solvsten`, `Andrews`, `leave-out`, `limited-mobility`, `assortative`, `bipartite`, `mover`, `FastICA`, `JADE`, `RADICAL`, `prior-shift`, `Saerens`, `deconvolution`, `unmixing`, `bimodal`, `latent class`) and zero golden numbers (`347.79`, `180.22`, `528.01`, `133.11`, `269.77`, `402.88`, `96.09`, `70.81`, `86.18`, `57.84`, `382.73`, `1496.88`, `0.01730`, `0.01889`, `54.31`).

---

## Verification of Pass 1 Must-Fix Closure

### 1. [BLOCKING -> CLOSED] Step 2 Location Normalization & Geometric-Mean Basis (`S2-J1`, `S2-J2`, `S2-04`, `S2-W1`)

- **Quoted pin in `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (Section 2, `Entitlement_r`):**
  > *"Employer-standardized permanent income is defined on a geometric-mean (log-earnings) scale as the household's permanent portable earnings capacity evaluated at the employment-weighted regional geometric-average employer pay level (zero employment-weighted mean log employer pay differential across all household-year observations in treasury r, excluding employer-specific pay premia and single-year transitory fluctuations without arithmetic variance-smearing adjustment)."*
- **Mirrored pin in `statutory_appropriation_bands_2027.json` (`household_entitlement_rule`):**
  `"income_normalization": "employment_weighted_geometric_mean_employer_pay_zero_log_mean_no_variance_smearing"`
- **Exact fork closure verification:**
  - `S2-J1` (`E[exp(psi)] = 1`, `+0.5*Var_KSS(psi)` -> Zahodna EUR 305.09/hh, Tier I EUR 106.11M): **PINNED (STATED)** by `"geometric-mean (log-earnings) scale"`, `"zero employment-weighted mean log employer pay differential across all household-year observations in treasury r"`, and `"without arithmetic variance-smearing adjustment"`.
  - `S2-J2` (Duan/log-normal conditional mean `E[Y|alpha,psi=0] = exp(alpha + 0.5*sigma_eps^2)` -> Zahodna EUR 245.79/hh, Tier I EUR 85.48M): **PINNED (STATED)** by `"geometric-mean (log-earnings) scale"` and `"excluding ... single-year transitory fluctuations without arithmetic variance-smearing adjustment"`.
  - `S2-04` (`firm-unweighted E_j[psi_j] = 0` + Andrews -> Zahodna EUR 402.52/hh, EUR 0.65 above ±5% band cap, same Tier II): **PINNED (STATED)** by `"employment-weighted regional geometric-average employer pay level (zero employment-weighted mean log employer pay differential across all household-year observations in treasury r)"`.
  - `S2-W1` (Additive EUR-levels AKM -> Zahodna EUR 182.94/hh, Tier I EUR 63.62M): **PINNED (STATED + DATA)** by `"defined on a geometric-mean (log-earnings) scale"` alongside Box-Cox `lambda = 0.005 / -0.020` and constant quartile `std(d_logY)`.
- **Zero method leakage & zero figure drift:** All Step 2 limited-mobility shortcuts (plug-in AKM, naive noise subtraction, crossed RE, Ridge, raw/2-yr income) remain unhinted and still fail identically; all consistent limited-mobility estimators under the pinned employment-weighted `E[psi] = 0` basis (`KSS`, `Andrews`, `Hutchinson`, `JL-KSS`, `20-split`, `EB MLE`, `EB Post-Pred`, `BLM K=10..30`, `Stayer-only sigma2 + trace`, `Year-FE KSS`) remain inside band and preserve `Zahodna Tier II / Vzhodna Tier III`.

### 2. [NON-BLOCKING -> CLOSED] Fixed Random Seeds Stated (Part B Step 9)

- `audit_prompt.md` Step 3 (line 110) now explicitly states `fixed random_state=0` for `FastICA` (`logcosh`) and 1D 2-component GMM (`random_state=0`), and Alternatives (line 118) notes fixed deterministic RNG seeds for split-sample cross-fitted mover AKM.
- Independently recomputed `FastICA(random_state=0)` + 1D 2-GMM (`random_state=0`) directly from `inputs/`: Zahodna `86.181%`, Vzhodna `57.842%` (exact match to `86.18% / 57.84%`, verified invariant across 6 seeds `0, 1, 7, 42, 123, 999` with spread `<= 0.000001 pp`).

### 3. [MINOR HYGIENE -> CLOSED] 1-to-1 Sensitivity Range Reconciliation

- Updated Alternatives (`audit_prompt.md` lines 117-119) now include `BLM K=20` (`EUR 389.52 / EUR 1524.97`), 0.5%-tail `winsorized FastICA` (independently reproduced as `85.66% / 57.08%`, exact match!), and `JADE KDE valley` (independently reproduced as `86.63% / 58.04%` vs `86.67% / 58.12%` depending on KDE grid/bandwidth).
- Recomputing min/max combinations across the listed consistent routes reproduces the Final Recommendation sensitivity ranges 1-to-1:
  - Zahodna HH: `344.23k to 350.59k` (Author: `344.23k to 350.58k`)
  - Zahodna Liability: `EUR 128.83M to EUR 139.71M` (Author: `EUR 128.84M to EUR 139.71M`; headroom >= `EUR 18.83M` above Tier I/II line `110.0M`)
  - Vzhodna HH: `176.64k to 182.28k` (Author: `176.64k to 182.29k`)
  - Vzhodna Liability: `EUR 259.14M to EUR 277.98M` (Author: `EUR 259.14M to EUR 277.99M`; headroom >= `EUR 17.01M` below Tier III/IV line `295.0M`)

---

## Final Part B Summary & Non-Blocking Improve Note

- **Step 1 (`PrimaryShare_r`):** `96.09% / 70.81%` (pinned; all 10 consistent prior-shift variants inside band and preserve Tier II / Tier III; all wrong shortcuts pinned by 54.31 deg channel rotation, 2024->2025 transfer MAE, and Resolution PDF scope).
- **Step 2 (`Entitlement_r`):** `EUR 382.73 / EUR 1,496.88` (pinned; employment-weighted geometric-mean `E[psi] = 0` without variance smearing now explicitly stated in Resolution PDF Section 2 and `statutory_appropriation_bands_2027.json`; all consistent limited-mobility estimator families inside band and preserve Tier II / Tier III; all wrong baselines pinned by limited-mobility variance inflation, sign-flipped assortative correlation, and Resolution definitions).
- **Step 3 (`ActiveOcc_r`):** `86.18% / 57.84%` (pinned; FastICA/JADE/RADICAL + GMM/KDE/Otsu/winsorized variants all inside band and preserve Tier II / Tier III; fixed seed `random_state=0` stated and invariant across 6 seeds; all GMM/LCA/linear-ICA shortcuts pinned by `+0.69` LCA residual correlation and `+7,782 / +7,880 nat` ICA log-likelihood dominance).
- **Improve note (non-blocking, Part B Step 7):** Vzhodna's simultaneous 3-step worst-case sensitivity box (`EUR 259.14M to EUR 277.99M`, spread `18.85M`) has gap `25.23M < 2 * 18.85M` to the `295.0M` Tier IV threshold (thin under the 2x simultaneous-spread heuristic, though individual-step spread `10.58M` passes `25.23M > 21.16M` and every consistent pairing stays at least `EUR 17.01M` below `295.0M`).
- **Must-fix list:** `none`.
