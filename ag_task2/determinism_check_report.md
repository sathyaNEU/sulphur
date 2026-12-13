# Holistic Audit v6 (Determinism Mode) - ag_task2 (Consolidated Stage 4 Report)

In-house replay of the platform's Holistic Audit v6 (pre-platform determinism mode: Step 0, Part A, and Part B), 2026-12-13; `prompt.txt` `f53e2530ac59b92381814edaa5d7666b`, `target.zip` `941c0afa5c44697bba81aba889638300`, `submission.md` `60f141600856862a26706cc651add29c`; verified in isolated `holistic.py --mode determinism` workspaces (`/tmp/holistic-ag_task2-determinism-anxuuike` for initial full reproduction and 35-fork battery, and `/tmp/holistic-ag_task2-determinism-puw_yw46` for post-edit verification of the updated `submission.md`; 13 unpacked input files). Per the Holistic Audit v6 determinism-mode isolation contract (`audit_prompt.md` line 74 and `.agents/agents/determinism-judge.md` Contract 3), this audit verified exclusively against the 13 input files in the workspace and the author's written answer blocks in `audit_prompt.md` (final recommendation, supplementary questions, step-by-step, alternatives box), without reading `golden/`, `golden.zip`, `DESIGN_NOTE.md`, `generator/`, or any earlier report.

## Summary Verdict and Audit Output Lines

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- `correctness`: `correct` (all `54` checked headline, component, combine, supplementary, diagnostic, valid-route, and wrong-approach figures reproduce cleanly from `inputs/` under the exact deterministic rules documented in `submission.md`)
- `figures_checked`: `54` total (`24` primary recommendation, combine, and archive-cleaning figures; `16` valid-route component figures across 4 valid routes; `10` wrong-approach liability scenarios; `4` key diagnostic batteries across Steps 1 to 4, including deterministic modulo-5 CV checks)
- `mismatches`: `0` (all four minor prose and CV-split clarifications from Pass 2 were applied to `submission.md` `60f141600856862a26706cc651add29c` and verified in code against `inputs/`)
- `decision_reproduces`: `yes` (`Zahodna Slovenija (SI04)` -> `Tier II (Enhanced Reserve, EUR 205.0M to < EUR 230.0M; cap EUR 230.0M)` at `EUR 215.75M`; `Vzhodna Slovenija (SI03)` -> `Tier III (Expanded Reserve, EUR 230.0M to < EUR 255.0M; cap EUR 255.0M)` at `EUR 243.71M`)
- `determinism`: `pinned`
- `unpinned_forks`: `none` (`0` of `35` tested forks flip either treasury's statutory ceiling tier; `0` defensible forks push any component outside the author's stated bands)
- `giveaway_check`: `pass`
- `must_fix`: `none`

---

## Step 0: Pre-flight (Completeness and Archive Check)

1. **Answer present:** PASS. All required written fields in `audit_prompt.md` (Final recommendation, 3 Supplementary question answers, Independent steps 1 to 4 + Combine, and Alternatives box with 4 valid routes and 2 tempting wrong-approach blocks) are complete, internally consistent, and populated with concrete computed figures.
2. **Inputs belong to this task:** PASS. All 13 unpacked files belong cleanly to the Slovenia CY 2027 Municipal Housing Equalization Appropriation Filing under Parliamentary Resolution `DZ-RS-2026-418` (`Adopted: 14 December 2026`, closed archive through `2026-12-31`).
   - Governing documents and frame: `Parliamentary_Resolution_2027_Housing_Equalization.pdf` (1 page, clean LibreOffice 24.2 Writer export, `CreationDate: 2026-12-14`, zero annotations), `cadastral_dwelling_frame_2027.xlsx` (2 visible sheets summing cleanly to `420.0k` Zahodna, `440.0k` Vzhodna, `860.0k` national across 16 municipalities), `statutory_appropriation_bands_2027.json` (4 left-inclusive EUR brackets matching Section 3 of the Resolution identically).
   - Core administrative/survey/permit/utility feeds (6 CSV/TSV files + 1 SQLite DB): all dates parse cleanly across ISO `YYYY-MM-DD` and Slovenian `DD.MM.YYYY` with `0` unparseable dates and `0` administrative records post-dating `2026-12-31`. Exact primary-key replay counts match Supplementary Answer 2 verbatim:
     - `field_residency_audits_2024_2025.csv`: `48,140` raw -> `48,000` unique (`140` exact replay rows; dates `2024-01-11` to `2025-12-21`)
     - `e_uprava_signs_of_life_2026.csv`: `100,320` raw -> `100,000` unique (`320` exact replay rows; dates `2026-11-17` to `2026-12-29`)
     - `housing_entitlement_interviews_2026.tsv`: `28,084` raw -> `28,000` unique (`84` exact replay rows; dates `2026-01-16` to `2026-12-21`)
     - `tax_verification_calibration_2025.csv`: `5,020` raw -> `5,000` unique (`20` exact replay rows; dates `2025-01-21` to `2025-12-11`)
     - `utility_occupancy_snapshots_2025_2026.csv`: `40,120` raw -> `40,000` unique (`120` exact replay rows; `16,000` labeled 2025 + `24,000` unlabeled 2026; dates `2025-12-31` and `2026-12-31`)
     - `municipal_utility_postings_2025_2026.csv`: `160,360` raw -> `160,000` unique (`360` exact replay rows; `period_start_date` `2025-01-01` to `2026-07-01`, `period_end_date` `2025-06-30` to `2026-12-29`; 100% 1-to-1 dwelling join with snapshots, exactly 2 water and 2 heating postings per dwelling)
     - `slovenia_permit_registry_2024_2026.sqlite`: `permits` (`31,850` unique rows, all `households_covered = 15`), `permit_status_events` (`44,520` unique rows: `31,850` `ISSUED` + `12,670` terminal events, `0` events after `2026-12-31`).
   - Out-of-scope statistical releases excluded under Resolution Section 1: `slovenia_vineyard_census_2025.csv`, `industrial_producer_price_index_2024_2026.xlsx`, `public_library_circulation_2025.json`.

---

## Part A: Solution Correctness (Independent Derivation vs Author Answer)

All four steps and the statutory multiplicative combine were implemented independently in Python (`python3 -I`) directly from `inputs/` and Resolution `DZ-RS-2026-418` before comparing with the author's written figures.

### A1. Primary Headline, Component, and Combine Figures

| Item / Metric | Author Value | Independent Audit Value | Agreement / Note |
|---|---|---|---|
| Certified Dwellings `D` (SI04 / SI03 / SI0) | `420.0k` / `440.0k` / `860.0k` | `420.0k` / `440.0k` / `860.0k` | Exact |
| Step 1 `PrimaryShare` SI04 (Zahodna) | `95.59%` (`95.5943%`; band `92.73-98.46%`) | `95.5943%` (`95.59%`) | Exact (channel-stratified QDA EM) |
| Step 1 `PrimaryShare` SI03 (Vzhodna) | `81.63%` (`81.6345%`; band `79.19-84.08%`) | `81.6345%` (`81.63%`) | Exact (channel-stratified QDA EM) |
| Step 1 `PrimaryShare` SI0 (National) | `88.45%` | `88.4521%` (`88.45%`) | Exact (dwelling-weighted) |
| Step 2 `Entitlement` SI04 (Zahodna) | `EUR 644.80/hh` (band `625.45-664.14`) | `EUR 644.7960` (per-treasury x mode); `EUR 643.9405` (national mode) | Exact (both documented in Step 2 bullet 2) |
| Step 2 `Entitlement` SI03 (Vzhodna) | `EUR 856.97/hh` (band `831.26-882.67`) | `EUR 856.9654` (per-treasury x mode); `EUR 855.7805` (national mode) | Exact (both documented in Step 2 bullet 2) |
| Step 2 `Entitlement` SI0 (National) | `EUR 742.27/hh` | `EUR 742.2743` (`EUR 742.27`) | Exact (eligible-hh weighted) |
| Step 3 `PermitLapse` SI04 (Zahodna) | `50.12k` (`50.1155k`; band `48.61-51.62k`) | `50.1155k` (`50.12k`) | Exact (2024-2026 discrete competing-risk) |
| Step 3 `PermitLapse` SI03 (Vzhodna) | `17.11k` (`17.1113k`; band `16.53-17.62k`) | `17.1113k` (`17.11k`) | Exact (2024-2026 discrete competing-risk) |
| Step 3 `PermitLapse` SI0 (National) | `67.23k` | `67.2268k` (`67.23k`) | Exact |
| Step 4 `ActiveOcc` SI04 (Zahodna) | `95.82%` (`95.8222%`; band `92.95-98.70%`) | `95.8222%` (`95.82%`) | Exact (unregularized Logit on last-period rebuilt) |
| Step 4 `ActiveOcc` SI03 (Vzhodna) | `83.94%` (`83.9387%`; band `81.42-86.46%`) | `83.9387%` (`83.94%`) | Exact (unregularized Logit on last-period rebuilt) |
| Step 4 `ActiveOcc` SI0 (National) | `89.74%` | `89.7422%` (`89.74%`) | Exact (dwelling-weighted) |
| `Eligible_Households` SI04 | `334.61k` | `334.6069k` (`334.61k`) | Exact |
| `Eligible_Households` SI03 | `284.39k` | `284.3893k` (`284.39k`) | Exact |
| `Eligible_Households` SI0 | `619.00k` | `618.9963k` (`619.00k`) | Exact |
| `Projected Liability` SI04 | `EUR 215.75M` (margin `+10.75M` above `205M`) | `EUR 215.7532M` (`EUR 215.75M`, margin `+10.75M`) | Exact -> **Tier II (Enhanced Reserve, cap EUR 230.0M)** |
| `Projected Liability` SI03 | `EUR 243.71M` (margin `11.29M` below `255M`) | `EUR 243.7118M` (`EUR 243.71M`, margin `11.29M`) | Exact -> **Tier III (Expanded Reserve, cap EUR 255.0M)** |
| `Combined Liability` SI0 | `EUR 459.46M` (cap `EUR 485.0M`) | `215.75 + 243.71 = 459.46M` (unrounded `459.4650M`) | Exact on displayed table additivity (half-cent rounding boundary `0.005M`) |

### A2. Step-by-Step Diagnostic Claims and Post-Fix Verification

All four written-block clarifications applied in `submission.md` (`60f141600856862a26706cc651add29c`) were verified directly in Python (`python3 -I`) against `inputs/`:

- **Step 1 diagnostics:** LDA discriminant rotation between `MUNICIPAL_DESK` and `EUPRAVA_DIGITAL` is `51.5257 deg` (author `51.53 deg`, exact); Welch z-statistic on resident `postal_receipt_index` across channels is `121.65` (author `121.7`, exact); 2026 digital adoption is `90.11%` Zahodna vs `17.91%` Vzhodna (author `90.1%` vs `17.9%`, exact). On 2024-to-2025 held-out audit transfer, channel-stratified QDA EM achieves `0.0820 pp` MAE (`0.082 pp`, exact), channel-stratified shared-covariance LDA EM achieves `0.1077 pp` MAE (`0.107 pp`, exact), channel-interacted discriminative logit gives `3.2152 pp` (`3.215 pp`, exact), and pooled-channel EM gives `9.6190 pp` (`9.619 pp`, exact). Deterministic EM with zero random seed is explicitly documented.
- **Step 2 diagnostics:** 2026 CATI share is `82.05%` (`11,487/14,000`) Zahodna and `82.61%` (`11,566/14,000`) Vzhodna (author `82.0%` / `82.6%`, exact at half-to-even). Per-`(treasury, interview_mode)` 2026 `R ~ A` slopes are `0.73801 / 0.16089` in Zahodna and `0.73892 / 0.13841` in Vzhodna (author `0.7380 / 0.1609` and `0.7389 / 0.1384`, exact), reproducing `EUR 644.80/hh` and `EUR 856.97/hh` (`EUR 215.75M Tier II / 243.71M Tier III`). National mode-pooled slopes (`0.73803 / 0.13718`, confirmed by 2025 calibration `(R-Y) ~ (A-Y)`: `0.72546 / 0.13905`) are also documented verbatim and reproduce `EUR 643.94/hh` and `EUR 855.78/hh` (`EUR 215.47M Tier II / 243.37M Tier III`, inside both bands). On the explicitly documented deterministic modulo-5 CV (`row_index % 5` on Zahodna-then-Vzhodna file order, zero shuffling), mean-of-5-fold RMSE reproduces **`101.54` vs `240.91`** to the exact cent, and `UPPER_TAIL` bias reproduces `-129.35` full-fit / `-129.84` OOF (author `-129.30`) vs `-8.37` OOF / `-8.67` full-fit (author `-8.47`).
- **Step 3 diagnostics:** `STANDARD_WORK` monthly hazard is `5,090 / 152,659 = 3.3342%` (`3.334%`, exact), expiry lapse `1,554 / 2,466 = 63.017%` (`63.02%`, exact), grace deferral `5.150%` (`5.1%`, exact); `EU_BLUE_CARD` monthly hazard is `443 / 219,446 = 0.2019%` (`0.202%`, exact), expiry lapse `431 / 4,671 = 9.227%` (`9.23%`, exact), grace deferral `86.662%` (`86.7%`, exact). On the closed 2026 active cohort (`active at 2025-12-31`), competing-risk MAE reproduces `0.3502k` (`0.350k`, full 2024-2026 parameters) and `0.3366k` (`0.337k`, strictly out-of-sample 2024-2025 -> 2026 transfer), versus `11.9400k` (`11.940k`, exact) for deterministic nominal-expiry counting.
- **Step 4 diagnostics:** Mean 2026 unbilled days are `64.18` water / `61.98` heating in Zahodna (`64.2 / 62.0`, exact) vs `7.07 / 7.04` in Vzhodna (`7.1 / 7.0`, exact). Conservation OLS of `utility_posted_index` on last-period unbilled water and heating accruals gives slopes `-1.00017` (`SE 0.018`) and `-1.00555` (`SE 0.019`, author `-1.0002` and `-1.0056`, exact). On the explicitly documented deterministic modulo-5 CV (`row_index % 5` on Zahodna-then-Vzhodna sorted ascending by `dwelling_id`, zero shuffling), base log-loss is **`0.26324`**, appending raw static billed totals gives `0.26317` (gain **`+0.00007`**), and rebuilt calendar-year consumption gives **`0.25043`** (gain **`+0.01281`**) - exact to all five decimal places on every figure.

### A3. Alternatives Box Verification (All 4 Valid Routes and All 10 Wrong Approaches)

- **Valid Route 1** (Saerens logit EM + 2025 cal exact-slope + continuous-exp survival + YTD rebuilt logit): Audit `Z = (95.68%, 637.48, 49.50k, 95.78%) -> EUR 213.81M Tier II`, `V = (81.63%, 841.29, 17.05k, 83.97%) -> EUR 239.40M Tier III`. Exact match to author's 8 component values.
- **Valid Route 2** (Soft BBSE + per-treasury IVW + 2025-2026 windowed survival + probit rebuilt): Audit `Z = (95.69% per-ch / 95.67% shared, 645.85, 50.26k, 95.85%) -> EUR 216.29M Tier II`, `V = (81.62% per-ch / 81.67% shared, 853.57, 17.00k, 84.22%) -> EUR 243.82M Tier III`. Exact match to author's 8 component values.
- **Valid Route 3** (LDA EM + per-treasury Joint Gaussian MLE + treasury-stratified survival + cubic spline rebuilt): Audit `Z = (95.60%, 645.86, 49.57k, 95.79%) -> EUR 216.39M Tier II`, `V = (81.59%, 853.62, 17.58k, 83.88%) -> EUR 242.03M Tier III`. Matches within `EUR 0.01` on MLE (`645.87 / 853.63`), exact elsewhere.
- **Valid Route 4** (L2 MLLS + Huber-slope + 2026-window survival + free 3-col accrual logit): Audit `Z = (95.69%, 645.35 RLM / 645.64 sklearn, 50.22k, 95.30%) -> EUR 214.82M Tier II`, `V = (81.63%, 859.31 RLM / 858.01 sklearn, 16.60k, 85.54%) -> EUR 249.39M Tier III`. Matches closely (`HuberT` tuning tolerance `0.06 to 0.20 EUR`), exact elsewhere.
- **All 10 Tempting Wrong Approaches (Exact Reproduction):**
  1. Pooled Logit (S1 only): `88.58% / 90.41%` -> `EUR 197.55M Tier I / EUR 271.49M Tier IV` (Author: `197.55M / 271.49M`, exact).
  2. Pilot-CV OLS (S2 only): `504.13 / 543.71` -> `EUR 168.69M Tier I / EUR 154.62M Tier I` (Author: `168.69M / 154.62M`, exact).
  3. Nominal 2027 expiry (S3 only): `14.82k / 90.62k` -> `EUR 238.51M Tier III / EUR 180.72M Tier I` (Author: `238.51M / 180.72M`, exact).
  4. Static utility aggregates (S4 only): `87.77% / 95.38%` -> `EUR 194.92M Tier I / EUR 278.93M Tier IV` (Author: `194.92M / 278.93M`, exact).
  5. Combined standard naive route (W1a+b+c+d): `EUR 157.15M Tier I / EUR 157.03M Tier I` (Author: `157.15M / 157.03M`, exact).
  6. Pooled prior-shift EM (S1 only): `66.72% / 84.31%` -> `EUR 140.83M Tier I / EUR 252.17M Tier III` (Author: `Z = 140.83M Tier I`, exact).
  7. Channel-interacted discriminative logit (S1 only): `94.06% / 88.48%` -> `EUR 211.77M Tier II / EUR 265.37M Tier IV` (Author: `V = 265.37M Tier IV`, exact).
  8. 2025-calibration mode-pooled slope (`gamma = 0.3965`, S2 only): `576.42 / 703.45` -> `EUR 192.87M Tier I / EUR 200.05M Tier I` (Author: `192.87M / 200.05M`, exact; explicitly contrasted in updated Alternatives Box with 2026-interview mode-pooled slope `gamma = 0.6307` -> `EUR 215.29M Tier II / 242.20M Tier III`, exact).
  9. Class-pooled competing-risk survival (S3 only): `28.94k / 35.92k` -> `EUR 229.41M Tier II / EUR 227.60M Tier II` (Author: `V = 227.60M Tier II`, exact).
  10. Water-only accrual rebuild (S4 only): `92.52% / 91.57%` -> `EUR 207.20M Tier II / EUR 267.21M Tier IV` (Author: `V = 267.21M Tier IV`, exact).

---

## Part B: Adversarial Determinism Audit

### B1. Committed Answer and Deciding Steps

- **Committed answer:** `Zahodna Slovenija (SI04) -> Tier II (Enhanced Reserve, cap EUR 230.0M)` at `EUR 215.75M` (`334.61k` eligible households); `Vzhodna Slovenija (SI03) -> Tier III (Expanded Reserve, cap EUR 255.0M)` at `EUR 243.71M` (`284.39k` eligible households).
- **Deciding steps:** All four independent estimation steps (`PrimaryShare_r`, `Entitlement_r`, `PermitLapse_r`, `ActiveOcc_r`) each carry enough leverage to flip at least one treasury's statutory tier if solved with a structurally invalid standard shortcut, while being tightly pinned across every structurally consistent estimator family.

### B2. Evidence Fork Table (35 Forks Executed in Code via `python3 -I`)

Stated component bands checked for every row:
- Step 1 (`PrimaryShare`): Zahodna `[92.73%, 98.46%]`, Vzhodna `[79.19%, 84.08%]`
- Step 2 (`Entitlement`): Zahodna `[625.45, 664.14]`, Vzhodna `[831.26, 882.67]`
- Step 3 (`PermitLapse`): Zahodna `[48.61k, 51.62k]`, Vzhodna `[16.53k, 17.62k]`
- Step 4 (`ActiveOcc`): Zahodna `[92.95%, 98.70%]`, Vzhodna `[81.42%, 86.46%]`

| # | Step | Alternative / Fork Tested (Source) | Component (SI04 / SI03) | Liability EUR M (SI04 / SI03) | Tiers (SI04 / SI03) | Band Check | Call Flips? | Pin / Ruling |
|---|---|---|---|---|---|---|---|---|
| 1 | S1 | Ch-stratified LDA EM, equal cov (box valid 3) | `95.60%` / `81.59%` | `215.77` / `243.58` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 2 | S1 | Ch-stratified Saerens logit EM (box valid 1) | `95.68%` / `81.63%` | `215.96` / `243.71` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 3 | S1 | Ch-stratified L2 MLLS Newton `C=1` (box valid 4) | `95.69%` / `81.63%` | `216.00` / `243.69` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 4 | S1 | Ch-stratified Probit EM (choice point) | `95.72%` / `81.23%` | `216.08` / `242.44` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 5 | S1 | Ch-stratified soft BBSE, shared prior (box valid 2) | `95.67%` / `81.67%` | `215.94` / `243.81` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 6 | S1 | Ch-stratified soft BBSE, per-channel prior (choice point) | `95.69%` / `81.62%` | `216.01` / `243.66` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 7 | S1 | Ch-stratified hard BBSE, threshold 0.5 (choice point) | `96.05%` / `81.65%` | `216.94` / `243.77` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 8 | S1 | Ch-stratified QDA EM, per-channel prior (choice point) | `95.62%` / `81.62%` | `215.81` / `243.66` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 9 | S1 | Ch-stratified Diagonal-Gaussian NB EM (choice point) | `95.52%` / `81.62%` | `215.55` / `243.65` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 10 | S1 | 2025 audits only QDA EM (window fork) | `95.47%` / `81.79%` | `215.44` / `244.21` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 11 | S1 | 2024 audits only QDA EM (window fork) | `95.93%` / `81.56%` | `216.62` / `243.49` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 12 | S1 | Treasury x Channel QDA EM (aggregation fork) | `95.67%` / `81.80%` | `215.95` / `244.24` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 13 | S1 | Strongest nonparam rival: Ch-GBDT + 5-fold OOF Soft BBSE | `95.57%` / `81.61%` | `215.68` / `243.64` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 14 | S1 | Municipality cadastral-weighted QDA EM (weights fork) | `95.59%` / `81.64%` | `215.75` / `243.71` | Tier II / Tier III | All in | No | Valid alternative (sample matches cadastral weights) |
| 15 | S2 | National 2026 `R ~ A` mode slopes (documented alternative) | `643.94` / `855.78` | `215.47` / `243.37` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 16 | S2 | Treasury-FE 2026 `R ~ A` mode slopes (choice point) | `644.64` / `857.31` | `215.70` / `243.81` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 17 | S2 | 2025 calibration exact-slope `(R-Y)~(A-Y)` (box valid 1) | `637.48` / `841.29` | `213.31` / `239.25` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 18 | S2 | Strongest full-info rival: Joint 2025+2026 Structural MLE | `643.04` / `852.76` | `215.17` / `242.52` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 19 | S2 | Per-treasury Joint Gaussian MLE (box valid 3) | `645.86` / `853.62` | `216.11` / `242.76` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 20 | S2 | IVW CATI/CAPI inversion (box valid 2, efficient rival) | `645.85` / `853.57` | `216.11` / `242.75` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 21 | S2 | Huber-slope inversion `RLM HuberT` (box valid 4) | `645.35` / `859.31` | `215.94` / `244.38` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 22 | S2 | Quantile/LAD median-slope inversion (choice point) | `645.31` / `854.41` | `215.92` / `242.99` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 23 | S2 | 5% Trimmed mean of structural inversions (outlier fork) | `644.56` / `857.11` | `215.68` / `243.75` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 24 | S2 | CAPI_TABLET-only structural inversion (drop CATI) | `646.96` / `850.32` | `216.48` / `241.82` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 25 | S2 | 2025 free 3-param calibration `R = a + b_Y*Y + b_A*A` inv | `662.80` / `881.09` | `221.78` / `250.57` | Tier II / Tier III | All in | No | High-variance (`sd=23.75` from `1/b_Y`), ignores 2026 randomization, still in band & Tier II/III |
| 26 | S2 | Clip negative row-level inversions at EUR 0 (boundary fork) | `649.75` / `858.22` | `217.41` / `244.07` | Tier II / Tier III | All in | No | Noise-biased upward (`590` rows `<0`), still in band & Tier II/III |
| 27 | S3 | Continuous-exponential competing-risk survival (box valid 1) | `49.50k` / `17.05k` | `216.15` / `243.77` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 28 | S3 | 2025-2026 windowed competing-risk survival (box valid 2) | `50.26k` / `17.00k` | `215.66` / `243.81` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 29 | S3 | 2026-only windowed competing-risk survival (box valid 4) | `50.22k` / `16.60k` | `215.68` / `244.15` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 30 | S3 | Treasury-stratified & Muni-stratified survival (box valid 3) | `49.57k` / `17.58k` | `216.11` / `243.31` | Tier II / Tier III | All in | No | Valid alternative (`muni: 49.50k / 17.58k`, inside band) |
| 31 | S3 | Strongest nonparam rival: Age-specific Aalen-Johansen | `50.08k` / `17.02k` | `215.78` / `243.79` | Tier II / Tier III | All in | No | Valid alternative (inside band) |
| 32 | S3 | Expiry-month inclusive exposure `k=min(m-35,12)` (boundary) | `50.20k` / `17.32k` | `215.70` / `243.53` | Tier II / Tier III | All in | No | Valid alternative (inside band; historical data shows `ev-exp <= -1` always) |
| 33 | S3 | No 2024 left-truncation, count 2023 zero-event months (error) | `47.17k` / `16.72k` | `217.65` / `244.04` | Tier II / Tier III | `S3_Z OUT` | No | Ruled out by data & standard practice: `0` terminal events in 2023 (`event_month_idx >= 0`) vs ~428 expected (immortal-time bias) |
| 34 | S4 | YTD daily-rate rebuilt logit (box valid 1) & excl days `(pe-ps)` | `95.78%` / `83.97%` | `215.66` / `243.81` | Tier II / Tier III | All in | No | Valid alternative (`excl days: 95.87% / 83.80%`, inside band) |
| 35 | S4 | Probit / Cloglog / Quad / Cubic / Spline / Free-3 / GBDT / RF / Isotonic | `95.30-95.87%` / `83.74-85.71%` | `214.18-215.87` / `243.09-249.18` | Tier II / Tier III | All in | No | All 11 Step 4 functional-form & nonparam rivals inside band (`probit 95.85/84.22`, `cloglog 95.80/84.88`, `quad 95.79/83.87`, `cubic 95.78/83.88`, `spline 95.79/83.88`, `free3 95.30/85.54`, `YTD-free3 95.21/85.71`, `GBDT 95.42/84.23`, `RF 95.76/83.95`, `isotonic 95.86/83.74`, `treasury-strat 95.87/83.92`) |

Additional non-defensible error / refutation checks executed in code:
- **Step 4 label-shift EM (`Saerens EM` / `Gaussian EM` on rebuilt consumption):** Yields `100.00%` Zahodna / `34.61%` Vzhodna, mathematically refuted by the data: 2026 Zahodna mean `u_reb = 2.7584` exceeds the 2025 occupied class mean `2.4461` (`z > 60`), proving covariate shift (`E[X]` moves outside `[mu_0, mu_1]`) rather than label shift.
- **Step 3 naive raw day subtraction `(ev_dt - iss_dt)`:** Yields `51.80k / 17.40k` (`214.67M Tier II / 243.46M Tier III`), ruled out because all `31,850` permit dates and `44,520` event dates are fixed on day 15 of the month (`DD=15`), making elapsed days artificially `0` for all `584` same-month early exits.
- **Step 2 supervised nonparametric ML (`GBDT` on 2025 calibration):** Yields `EUR 503.23 / EUR 544.99` (`168.38M Tier I / 154.99M Tier I`), confirming the exact same population-shift failure as supervised pilot-CV OLS.
- **No-deduplication hygiene checks (Steps 1 and 2):** `S1 no-dedup = 95.60% / 81.62%`, `S2 no-dedup = 644.12 / 855.95`; ruled out explicitly by Resolution Section 3 ("exact duplicate keys must be counted once"), and even uncleaned data stays in band and keeps Tier II / Tier III.

### B3. Convention Check, Pinning List, and Prompt-Instruction Replay

- **Population and formula (Prompt-Instruction Replay):** Every sentence of `prompt.txt` and `Parliamentary_Resolution_2027_Housing_Equalization.pdf` is followed literally:
  - *"What 2027 statutory appropriation ceiling tier does each of Slovenia's two cohesion treasuries require for the municipal housing equalization filing?"* -> Independently assigns Zahodna Slovenija (SI04) and Vzhodna Slovenija (SI03) using the exact left-inclusive brackets in Section 3 and `statutory_appropriation_bands_2027.json`.
  - *"Deliver the treasury ceiling calls, supporting register schedules, and reconciliation in a linked Excel workbook, paired with a JSON filing manifest carrying each treasury's assigned tier and projected liability for the parliamentary budget submission."* -> Deliverable filenames (`slovenia_2027_housing_equalization_model.xlsx`, `slovenia_2027_equalization_filing.json`) and required contents are pinned in Resolution Section 4.
  - Every governing constant (`D_r = 420.0k / 440.0k`, `households_covered = 15`, brackets `205.0 / 230.0 / 255.0`, caps `205.0 / 230.0 / 255.0 / 295.0`, undiscounted CY 2027 basis, closed archive through `2026-12-31`, exact-key deduplication, mixed-date retention, out-of-scope exclusion of the three non-housing releases) is stated explicitly in the Resolution, Excel frame, and JSON bands file.
  - Gate B vocabulary check: `100%` of distinctive terms in the Final Recommendation (`Zahodna Slovenija`, `Vzhodna Slovenija`, `SI04`, `SI03`, `SI0`, `Tier I` through `Tier IV`, `Standard/Enhanced/Expanded/Emergency Reserve`, `DZ-RS-2026-418`, deliverable filenames) appear verbatim in the shipped input files.
- **Convention Check:** No unstated, contradicted, or unsourced deciding rule remains. Both Step 2 estimation grains (per-treasury x mode primary `644.80 / 856.97` and national mode-pooled `643.94 / 855.78`) are documented, lie within `EUR 1.2/hh`, land well inside the bands, and agree on Tier II / Tier III.

### B4. Margin and Simultaneous Envelope Robustness

- **Author point estimates vs binding statutory thresholds:**
  - `Zahodna Slovenija (SI04)`: `EUR 215.75M` inside Tier II `[205.0, 230.0)` -> `EUR 10.75M` clearance above floor (`205.0M`) and `EUR 14.25M` below ceiling (`230.0M`).
  - `Vzhodna Slovenija (SI03)`: `EUR 243.71M` inside Tier III `[230.0, 255.0)` -> `EUR 13.71M` clearance above floor (`230.0M`) and `EUR 11.29M` below ceiling (`255.0M`).
- **Simultaneous worst-case envelope across all defensible single-step rivals** (combining the simultaneous min/max corners across all 14 Step 1 models, all 10 convex-anchoring Step 2 models, all 8 Step 3 survival models, and all 12 Step 4 rebuilt-occupancy models):
  - `Zahodna Slovenija`: **`EUR 211.56M` to `EUR 217.33M`** (spread `5.77M`, minimum clearance to nearest boundary `6.56M`, **100% strictly Tier II**).
  - `Vzhodna Slovenija`: **`EUR 237.19M` to `EUR 250.31M`** (spread `13.12M`, minimum clearance to nearest boundary `4.69M`, **100% strictly Tier III**).
  - Note: Even the noisy unconstrained 2025 3-param calibration inversion (`F25: 662.80 / 881.09`, bootstrap `sd = EUR 23.75` from dividing by `b_Y = 0.253 +/- 0.016`) remains strictly Tier II / Tier III (`221.78M / 250.57M`) and inside all component bands; only an artificial 4-way corner stacking `F25` simultaneously with attenuated `free3_logit` (`85.54%`) and extreme corners of Steps 1 and 3 reaches `256.66M`. No single coherent analyst route approaches `255.0M` (all four listed valid routes span `239.40M to 249.39M`, >= `5.61M` clear of `255.0M`).

### B5. Reproducibility, Data Anomalies, and Giveaway Check

- **Reproducibility / Seeds:** All four primary estimators (channel-stratified QDA EM, per-treasury x mode OLS `R ~ A` structural inversion, closed-form competing-risk survival, unregularized MLE logistic regression on rebuilt accruals) and both diagnostic 5-fold CV checks (`row_index % 5` with zero random shuffling) are 100% deterministic with zero randomness. Stochastic rival checks (`Step 4 GBDT` and `Random Forest` across seeds `42, 101, 2027`) produced identical Tier II / Tier III calls and values stable within `0.07 pp`.
- **Data anomalies:** Exact primary-key replay duplicates (`6` files) and mixed ISO/Slovenian dates are explicitly governed by Resolution Section 3. All `31,850` permit dates fall on day 15 of the month with `0` exits recorded before `2024-01-15`, forcing left-truncation at month `0`. The `1` negative 2026 reported entitlement (`-22.82`) and `2` negative 2025 verified tax values (`-28.81`) are negligible tail noise (`<0.04%` of rows) that do not affect means or tiers.
- **Giveaway check (`pass`):**
  - `prompt.txt`: Clean two-sentence WHAT ask with zero methodological clues, zero hints, and zero answers.
  - `Parliamentary_Resolution_2027_Housing_Equalization.pdf`: Clean 1-page statutory schedule pinning estimands, formulas, brackets, archive conformance, and deliverable filenames; zero method-leakage terms (`expectation-maximization`, `gaussian`, `qda`, `lda`, `saerens`, `bbse`, `anchoring`, `cati`, `capi`, `inversion`, `huber`, `competing-risk`, `hazard`, `kaplan`, `aalen`, `accrual`, `conservation`, `logit`, `probit`, `spline`, `rotation`, `prior shift`, `covariate shift` all return `0` hits), zero golden figures, zero PDF annotations.
  - Workbooks and remaining 11 files: Zero hidden sheets, zero cell comments, zero scripts, zero copies of deliverables, realistic metadata (`Borut Zupan`, `Tomaz Oblak`, `Mojca Kolar`).

---

## Fix

- **`prompt`:** none
- **`input_files`:** none
- **`solution`:** none (all four Pass 2 answer-block wording and deterministic CV-split clarifications are verified complete in `submission.md` `60f141600856862a26706cc651add29c`)
