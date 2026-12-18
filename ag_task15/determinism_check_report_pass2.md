# Holistic Audit v6 — Determinism Mode Report (Pass 2): `ag_task15`

## Audit Metadata & Manifest
- **Task:** `ag_task15` (Klangwerk Audio GmbH — FY2027 Product Roadmap Sizing)
- **Mode:** `determinism` (Pre-platform pass: Step 0, Part A, Part B, Gates A–E, Rules 8–10; Part C/D and difficulty pricing excluded)
- **Audit date:** 2026-12-18
- **Staged workspace:** `/tmp/holistic-ag_task15-determinism-ewng203f` (15 input files; strict workspace isolation maintained; temporary directory removed after audit)
- **Client specification:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `2202bdc81fff16469c9105a2b941199b`
  - `target.zip`: `ac5d4bac6019881e0eea3a72a57c79fe`
  - `submission.md`: `250d5a263c566feb39be71e5efe71a7d`

---

## Executive Verdict & Audit Summary Lines

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `correct` (all 10 committed items—main recommendation + 9 graded figures—and all 5 option P&Ls reproduce from raw inputs; two tiny non-blocking prose-precision notes recorded under `Improve`)
- **figures_checked:** `39` (1 main call, 9 graded supplementary figures, 5 option P&Ls / 20 P&L cells, 6 valid-route sets, 2 tempting wrong-approach sets, plus statement reconciliation RMSEs, Slot-2 ratio, and Fano/FIFO diagnostics)
- **mismatches:** `0` material mismatches (all 9 graded figures reproduce within rounding or exact match; minor 0.01% EUR 86 gap between monthly `EUR 800.92k` and 6-month pooled `EUR 801.00k` on Figure 1a sits deep inside the ±3% `EUR 776.9k–825.0k` band)
- **decision_reproduces:** `true` (`Fund Commuter_Audio_Companion` at +EUR 341.9k net incremental contribution, 74.93% GM >= 42.0% floor, EUR 165.0k <= EUR 240.0k cap; runner-up `Podcast_AdFree_Club` at +EUR 290.4k)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 unpinned answer-changing or band-escaping forks across 22 coded alternatives)
- **giveaways:** `none`
- **Rules 8 / 9 / 10:** `PASS` / `PASS` / `PASS`

---

## Step 0: Pre-Flight

1. **Answer present:** **PASS.** `Final recommendation`, `Answers to the supplementary questions` (all 3 deliverable descriptions + 9 concrete figures with bands), `Step-by-step solution` (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and `Alternatives the author considered and ruled out` (6 valid routes + 2 tempting wrong approaches) are all populated with explicit computed values.
2. **Inputs belong to this task:** **PASS.** All 15 staged input files belong to Klangwerk Audio GmbH (Austria, Wien/Graz, Austrian 10.0% VAT, `STANDARD_AT` and `PLUS_AT` subscriptions, FY2025–FY2026 operational extracts closed 2026-09-30, FY2027 product roadmap candidates).

---

## Part A: Solution Correctness (Independent Derivation First, Then Comparison)

### A.1 Completeness & Deciding Figures Comparison

All deciding figures were independently derived in Python (`python3 -I`) directly from the raw staged `inputs/` files before comparison against the author's written blocks.

| ID | Deciding Figure / Call | Independent Derivation (Raw Inputs) | Author Written Value | Stated Band | Status |
|---|---|---|---|---|---|
| **Call** | FY2027 Product Option to Fund | **Fund `Commuter_Audio_Companion`** (+EUR 341.90k, 74.93% GM); reject `Podcast_AdFree_Club` (+290.40k), `Rollover_Credit_Plus` (+254.28k), `Frontlist_Spotlight_Shelf` (+164.10k), `Unlimited_Backlist_Pass` (disqualified at 40.23% < 42.0%) | Fund `Commuter_Audio_Companion`, reject other 4 | Single call | **EXACT MATCH** |
| **1a** | FY2026 post-transfer annualized `Major_Frontlist` royalty run-rate | Monthly Apr–Sep 2026 settled individually × 2: **EUR 800.92k** (`EUR 800.9k`); pooled 6m-avg matrix × 12: **EUR 801.00k** (`EUR 801.0k`); audited/close statements × 2: **EUR 799.67k** | EUR 801.0k | EUR 776.9k – 825.0k | **AGREE** (0.01% gap between monthly and pooled 6m-avg; both dead-center in band) |
| **1b** | `Unlimited_Backlist_Pass` FY2027 incremental publisher royalty cost | Exact 65/35 expected-value settlement, Apr–Sep 2026 monthly: **EUR 547.83k** (pooled 6m-avg: **EUR 547.82k**) | EUR 547.8k | EUR 531.4k – 566.4k | **EXACT MATCH** |
| **1c** | `Unlimited_Backlist_Pass` FY2027 incremental gross contribution margin | `(916.507k - 547.827k) / 916.507k` = **40.23%** (< 42.0% board floor) | 40.23% (disqualified) | 38.65% – 41.44% | **EXACT MATCH** |
| **2a** | `Commuter_Audio_Companion` Home-Shelf incremental start lift vs baseline | 5-param Pure Cascade Binomial MLE (`s = 1`, `q = 0.77001`): **+8.64 pp** (`59.09% - 50.45%`) | +8.64 pp | +8.38 pp – +8.90 pp | **EXACT MATCH** |
| **2b** | `Frontlist_Spotlight_Shelf` Home-Shelf incremental start lift vs baseline | 5-param Pure Cascade Binomial MLE: **+17.74 pp** (`68.19% - 50.45%`) | +17.74 pp | +17.20 pp – +18.28 pp | **EXACT MATCH** |
| **2c** | `Frontlist_Spotlight_Shelf` share of starts captured by `Major_Frontlist` | 5-param Pure Cascade Binomial MLE: **87.66%** (`59.77% / 68.19%`) | 87.66% | 85.03% – 90.29% | **EXACT MATCH** |
| **3a** | Periodic steady-state 9-month cap credit expiry rate | Circular periodic steady-state FIFO replay (72m burn-in: `24.3252%`, 96m–240m exact `dBal=0`: `24.3255%`): **24.33%** | 24.33% | 23.32% – 27.39% | **EXACT MATCH** |
| **3b** | Annualized additional paid credits unlocked across active `STANDARD_AT` base | Exact periodic steady-state FIFO replay (14,857 subscribers, 178,284 annual grants): **45.0730k credits/yr** (`45.07k`) | 45.07k/yr | 39.40k – 46.43k/yr | **EXACT MATCH** |
| **3c** | `Rollover_Credit_Plus` annualized incremental publisher credit royalty | `45,073.0 × EUR 6.45` = **EUR 290.721k** (`EUR 290.7k`) | EUR 290.7k | EUR 254.2k – 299.4k | **EXACT MATCH** |

### A.2 Combine P&L Verification (All 5 Candidates)

| FY2027 Option | Gross Ex-VAT Rev (EUR k) | Inc. Royalties / Creator Share (EUR k) | Inc. Gross Margin | Upfront CapEx (EUR k) | 12m Net Inc. Contrib. (EUR k) | Eligible (≤240k & ≥42.0%) | Author Match? |
|---|---:|---:|---:|---:|---:|---|---|
| **Commuter_Audio_Companion** | **676.47** (`264.45` shelf + `412.02` retained) | **169.58** (`46.71` shelf + `122.86` retained credit @ `50.39%`) | **74.93%** | 165.0 | **+341.90** | **YES (Rank 1 — FUND)** | **EXACT** (`676.5`, `169.6`, `74.9%`, `+341.9`) |
| Podcast_AdFree_Club | 540.00 | 129.60 (24.0%) | 76.00% | 120.0 | +290.40 | YES (Rank 2, -51.50k) | **EXACT** (`540.0`, `129.6`, `76.0%`, `+290.4`) |
| Rollover_Credit_Plus | 680.00 | 290.72 | 57.25% | 135.0 | +254.28 | YES (Rank 3, -87.62k) | **EXACT** (`680.0`, `290.7`, `57.2%`, `+254.3`) |
| Frontlist_Spotlight_Shelf | 542.92 | 233.82 | 56.93% | 145.0 | +164.10 | YES (Rank 4, -177.80k) | **EXACT** (`542.9`, `233.8`, `56.9%`, `+164.1`) |
| Unlimited_Backlist_Pass | 916.51 (`670.00` + `246.51` add-on) | 547.83 | **40.23%** | 150.0 | +218.68 | **NO (< 42.0% floor)** | **EXACT** (`916.5`, `547.8`, `40.23%`, `+218.7`) |

### A.3 Step-by-Step Sub-Claims, Valid Routes, & Wrong Approaches Verification

- **Step 1 raw counts & reconciliation:** `1,411,332` raw rows, `59,315` duplicate offline-sync `session_id` retries (100% identical on all fields except `sync_batch_id`), `18,427` preview skips `< 30s`, `18,420` active paid accounts (`14,857 STANDARD_AT` + `3,563 PLUS_AT`), `2,400` catalog titles, `28` transferred imprints (`520` `Indie_Audio` titles reassigned to `Major_Frontlist` effective `2026-04-01`). Qualifying hours reconcile against `reported_qualifying_hours` across all 12 months (`2025-10`–`2026-09`) to `<= 0.0047 hrs` (exact 2-decimal rounding). Monthly User-Centric + Greater-Of settlement closes against the 3 external publishers' remitted invoices to **EUR 0.3113k/mo RMSE** post-transfer (`2026-04`–`2026-09`) and **EUR 0.3193k/mo RMSE** pre-transfer (`2025-10`–`2026-03`), matching the author's `EUR 0.31k`. Pro-rata without floors misses by **EUR 17.31k/mo RMSE** (`EUR 490.7k` MF, `EUR 218.4k` backlist royalty, `76.17%` GM, `+EUR 548.1k` net; author cites `17.32k`), and ignoring imprint transfers misses by **EUR 12.89k/mo RMSE** vs remitted invoices (`12.99k` vs UC settlement; author cites `13.00k`).
- **Step 2 raw counts & diagnostics:** `30,437` weekly layout-slot-title rows collapsing to `58,195` organic sessions across `14` historical layouts (`10` unboosted + `4` promo-boosted) and `84` layout-slot cells (exact uniform session counts across Slots 1–6 within every layout; `0` post-transfer title-to-slot mismatches). Unboosted Slot-2 `Original_Studio` CTR falls from `14.942%` (`524/3,507` under `Indie_Audio`, `LYT-08`) to `12.057%` (`840/6,967` under `Major_Frontlist`, `LYT-02`) — ratio **0.8069** (`0.807`, `-19.31%` drop; exact match). Global identifiability verified via 25/25 multi-starts (`max_param_diff = 3.57e-08` for 5p Pure Cascade, `2.95e-07` for 6p Shared-s DBN converging identically to `s = 1.00000`, `8.27e-05` for 9p Full DBN) and exact Fisher Information rank: `9/9` (`min_eig = 3.7703`) across all 14 layouts vs rank-deficient `8/9` (`min_eig = 0`) on the 10 unboosted layouts alone. Poisson Fixed-Position PBM reproduces the author's hurried shortcut to the digit: weighted `R^2 = 0.98549` (`0.9855`), Spotlight `+32.65 pp` (`82.44%` MF share, `+EUR 548.43k` net), Companion `+13.63 pp`. Raw all-14 weighted group CTR reproduces Spotlight `+EUR 755.11k` (`+EUR 755.1k` exact).
- **Step 3 raw counts & diagnostics:** `356,568` rows (`14,857 STANDARD_AT` × `24` months, `178,284` annual grants), `278,728` rows in `catalog_entitlement_log_2024_2026.csv` (`GRANTED_CREDIT == credits_redeemed` with `0` mismatches; `0` `DENIED_ZERO_BALANCE` events while `ending_balance > 0`; `PLUS_AT` rows are exclusively `GRANTED_INCLUDED_CATALOG`). FIFO mechanics (`expire -> grant 1 -> FIFO redeem`) reproduce the historical ledger with `0` mismatches on `credits_redeemed`, `credits_expired`, and `ending_balance` across all `14,857` users from month 12 through month 23. Observed 24-month historical expiry is `49.8138%` (`49.81%`), exact periodic steady-state cap=3 expiry is `49.6071%` (`49.61%`, redemption `50.3929%` = `50.39%` used in Combine), and median user Fano factor (`ddof=1`, `>=2` unlocks) is `4.1159` (`4.12`; `4.1100` across all `mean > 0`). Censored-only FIFO replay reproduces `0.6735k` (`0.67k`) unlocked credits, `EUR 4.34k` (`4.3k`) royalty, `49.81%` cap=9 expiry, and Rollover net `+EUR 540.7k`. Stationary per-user Poisson FIFO reproduces `23.35%–23.37%` cap=3 expiry (`23.33%`), `6.62k–6.68k` unlocked credits (`6.70k`), `EUR 42.7k–43.1k` royalty (`43.2k`), Rollover net `+EUR 501.8k`, and wrong-approach Commuter net `+EUR 420.9k` (`+421.0k`).
- **All 6 Author Valid Routes verified in code:**
  1. Blended-user 65% uptake: `MF 800.9k/801.0k`, Backlist royalty `EUR 545.69k` (`545.7k`), GM `40.46%` — **EXACT** (in band, keeps Commuter).
  2. 99.5p winsorized monthly hours: `MF 800.9k/801.0k`, Backlist royalty `EUR 545.89k` (`545.9k`), GM `40.44%` — **EXACT** (in band, keeps Commuter).
  3. 5p Cascading Home-Shelf via WNLS: `+8.70 pp`, `+17.82 pp`, `87.66%` — **EXACT** (in band, keeps Commuter).
  4. Unrestricted 9p DBN Cascade via Binomial MLE: `+8.78 pp`, `+17.94 pp`, `87.60%` — **EXACT** (in band, keeps Commuter).
  5. Periodic FIFO burn-in extended to 96 months: `24.33%`, `45.07k`, `EUR 290.7k` (`dBal = 0` exact integer) — **EXACT** (in band, keeps Commuter).
  6. 12-month seasonal moving block-bootstrap (`{0..12}`, 72m burn-in, 10 blocks): `26.72%–26.83%`, `40.51k–40.63k`, `EUR 261.3k–262.0k` across 3 seeds (author: `26.71%`, `40.57k`, `EUR 261.7k`) — **MATCHES WITHIN MC NOISE** (in band, keeps Commuter).

### A.4 Internal Consistency Notes (Non-Blocking Minor Precision Observations)
1. **Step 1 bullet 2 (`EUR 801.0k` vs `EUR 800.92k`):** Step 1 bullet 2 describes settling each post-transfer month individually (`2026-04`..`2026-09`), which sums to `EUR 400,457.88 × 2 = EUR 800.916k` (`EUR 800.9k`), whereas settling the pooled 6-month average user-by-publisher matrix once × 12 yields `EUR 801.002k` (`EUR 801.0k`). The EUR 86 (`0.01%`) difference does not affect Backlist Pass (`547.83k` vs `547.82k`, `40.23%` vs `40.23%`), sits 280× inside the ±3% band, and has zero impact on determinism.
2. **Step 3 bullet 2 (`49.81%` phrasing) and bullet 4 (`0.00` balance drift at 72m):** Step 3 bullet 2 refers to `49.81%` as *"observed periodic 3-month cap expiry"*; strictly, `49.81%` (`49.8138%`) is the observed 24-month historical ledger expiry rate, whereas exact periodic steady-state cap=3 expiry is `49.61%` (`49.6071%`, pairing with Combine's `50.39%` = `50.3929%` periodic cap=3 redemption rate so `red + exp = 100.00%`). Likewise, at 72-month circular burn-in, 14,856 of 14,857 subscribers reach `dBal = 0` and 1 subscriber (`sum(D)=23`) drifts by 1 credit (`0.0003%`, rounding to `0.00k`; `dRed = 45.0730k` vs `dExp = 45.0735k`, both `45.07k`); exact integer `dBal = 0` across all 14,857 users is achieved at 96 months. Both are optional wording polishes only.

---

## Part B: Determinism Audit

### B.1 Committed Answer & Deciding Steps
- **Committed answer:** Fund `Commuter_Audio_Companion` (+EUR 341.9k net incremental contribution, 74.93% GM) over `Podcast_AdFree_Club` (+EUR 290.4k), `Rollover_Credit_Plus` (+EUR 254.3k), `Frontlist_Spotlight_Shelf` (+EUR 164.1k), and disqualified `Unlimited_Backlist_Pass` (40.23% GM < 42.0% floor).
- **Three independent deciding steps:**
  1. **Step 1 (Royalty settlement & eligibility):** Separates `Unlimited_Backlist_Pass` (76.17% GM / +548.1k under pro-rata shortcut vs disqualified 40.23% GM under User-Centric + Greater-Of).
  2. **Step 2 (Cascading shelf attribution):** Separates `Frontlist_Spotlight_Shelf` (+32.65 pp / +548.4k under Fixed-Position PBM vs +17.74 pp / +164.1k under Cascading examination).
  3. **Step 3 (Stockout-reconstructed bursty FIFO wallet replay):** Separates `Rollover_Credit_Plus` (+540.7k censored-only or +501.8k stationary Poisson vs +254.3k under uncensored bursty periodic steady-state FIFO replay).

### B.2 Coded Fork Battery & Alternatives Table (22 Rows Across All Steps & Combine)

| # | Step / Axis | Alternative / Rival | Source | Computed Figures & Call (from Python) | Leaves Band? | Call Flips? | Pin (Quoted File/Line or Data Refutation) |
|---|---|---|---|---|---|---|---|
| 1 | Step 1 (Uptake) | Blended-user 65% scaling inside subscriber matrix | Box valid #1 | MF `800.9k`/`801.0k`, IncRoy `545.7k`, GM `40.46%`; **Commuter #1** | No | No | Valid route; covered by bands (`531.4k–566.4k`, `38.65%–41.44%`). Exact 65/35 also stated in `fy2027_product_proposals_email.txt:18`. |
| 2 | Step 1 (Outliers) | Winsorize monthly user listening hours at 99.5p (and 99.0p) | Box valid #2 + choice point | 99.5p: IncRoy `545.9k`, GM `40.44%`; 99.0p: IncRoy `543.4k`, GM `40.71%`; **Commuter #1** | No | No | Valid route; both 99.5p and 99.0p sit cleanly inside bands. |
| 3 | Step 1 (Window & Elig.) | 12-month FY26 restated under post-transfer ownership (12m avg `>=12h` elig) | Choice point (window) | MF `800.9k`, Rev `921.6k`, IncRoy `561.3k` (blended `559.1k`), GM `39.10%` (`39.33%`); **Commuter #1** | No | No | Covered by bands (`531.4k–566.4k`, `38.65%–41.44%`); keeps Backlist `<42.0%`. |
| 4 | Step 1 (Elig. grain) | Monthly eligibility (`>=12.0h` in each post-transfer month) & 5m `AUDITED_FINAL` only (`Apr–Aug`) | Choice point (grain/status) | Monthly elig: IncRoy `547.7k`, GM `40.23%`; 5m Audited: MF `800.9k`, IncRoy `547.9k`, GM `40.23%`; **Commuter #1** | No | No | Identical to 0.01 pp; inside bands. |
| 5 | Step 1 (Boundary & VAT) | Strict `duration_sec > 30` (excl. 128 boundary rows) & PDF rounded VAT (`15.4455` / `15.45`) | Choice point (boundary/rounding) | `>30s`: MF `800.92k`; PDF `15.4455`: MF `800.92k`, IncRoy `547.83k`, GM `40.23%`; `15.45`: MF `800.96k`; **Commuter #1** | No | No | Negligible (`<= EUR 46`); `>= 30s` pinned in `publisher_licensing_agreement.pdf` §2.1 (`"lasting at least 30 seconds"`). |
| 6 | Step 1 (Estimator) | Platform-aggregate pro-rata pooling (no floors / with floors) | Box wrong #1 + choice point | No floors: MF `490.7k`, IncRoy `218.4k`, GM `76.17%` (**Flips to Backlist `+548.1k` / Spotlight**). With floors: MF `526.2k`, IncRoy `512.1k`, GM `44.13%`, Net `+254.4k` (Commuter #1) | **YES** | **YES** (no floors) | **PINNED:** `publisher_licensing_agreement.pdf` §3.1–3.2 explicitly mandates subscriber-level User-Centric allocation & Greater-Of per-hour minimums; pro-rata misses Apr–Sep 2026 statements by `EUR 17.31k/mo` RMSE (with floors `15.91k`) vs `EUR 0.31k/mo`. |
| 7 | Step 1 (Scope/Denom.) | Exclude `Original_Studio` from denominator OR ignore 28 imprint transfers OR skip dedup/`<30s` | Notes + choice point | Excl. Orig: MF `890.0k`, GM `43.21%` (Net `246.0k`, Commuter #1); No transfer: MF `610.0k`, GM `39.01%`; Raw no-dedup: GM `37.74%` | **YES** (1a/1b/1c) | No | **PINNED:** `publisher_licensing_agreement.pdf` §2.1 (dedup + `>=30s`), §3.1 (`"including Original_Studio hours in the subscriber's denominator"`), §5.1 (imprint transfers); statement RMSE rises from `0.31k` to `4.75k` (excl. Orig), `12.89k` (no transfer), `0.93k` (raw). |
| 8 | Step 2 (Estimator) | 5p Pure Cascade via WNLS (impression-weighted) & unweighted NLS | Box valid #3 + choice point | WNLS: `+8.70 pp`, `+17.82 pp`, `87.66%`; NLS: `+8.64 pp`, `+17.81 pp`, `87.69%`; **Commuter #1** | No | No | Valid routes; all figures cleanly inside bands (`+8.38..+8.90`, `+17.20..+18.28`, `85.03%..90.29%`). |
| 9 | Step 2 (Strongest Rival) | 6p Shared-`s` DBN (MLE), 9p Unrestricted DBN (MLE, both `q*(1-a*s)` & `(1-a)*q+a*(1-s)`), & 9p Cascade with free position decay `q_k` (MLE) | Box valid #4 + strongest rival | 6p Shared-`s`: converges to `s=1.000`, exact `+8.64/+17.74/87.66%`; 9p Full DBN MLE: `+8.78 pp`, `+17.94 pp`, `87.60%`; 9p free `q_k` MLE: `+8.60 pp`, `+17.68 pp`, `87.63%`; **Commuter #1** | No | No | Every single richer cascade/DBN MLE specification lands cleanly inside all three bands and keeps Commuter #1! |
| 10 | Step 2 (Data scope) | 10 unboosted layouts only; Exclude `CarPlay_Browse`; Post-transfer weeks only (`>=2026-04`); Pre-transfer weeks only (`<2026-04`) | Choice point (population/window) | 10 unb: `+8.65/+17.52/87.52%`; Excl CarPlay: `+8.60/+17.70/87.67%`; Post-tx wks: `+8.81/+17.79/87.51%`; Pre-tx wks: `+8.48/+17.69/87.82%`; **Commuter #1** | No | No | Completely invariant: every sub-population/window lands inside all bands and keeps Commuter #1. |
| 11 | Step 2 (Functional form) | 5p Pure Cascade with logit-scale boost (`sigmoid(logit(a)+log(b))`) | Choice point (functional form) | `+7.22 pp`, `+15.60 pp`, `86.90%`; Commuter net `+298.4k` vs Podcast `+290.4k` (**Commuter #1**) | **YES** (2a, 2b) | No | **PINNED:** `fy2027_product_proposals_email.txt:45` explicitly defines boost as `"a direct multiplicative scaling on each slot's baseline group appeal (capped at 0.95)"`; logit boost also worsens deviance by `+10.39` (`84.40` vs `74.01`) at equal df. |
| 12 | Step 2 (Sub-optimal loss) | 9p Unrestricted DBN via WNLS (instead of Binomial MLE) | Choice point (loss × free `s_g`) | `+9.03 pp`, `+18.38 pp`, `87.52%`; Commuter `+353.3k` (**Commuter #1**) | Slight (2a/2b by 0.10–0.13 pp) | No | **PINNED:** `fy2027_product_proposals_email.txt:45` (`"tapping Start on any Home-Shelf card launches the full-screen audiobook player directly"`) pins `s = 1`; moreover, for Binomial counts `K ~ Bin(N,p)`, variance-unweighted WNLS underweights low-CTR tail slots identifying `s_g` (proper IRLS/MLE gives `+8.78/+17.94`, inside bands). |
| 13 | Step 2 (Wrong family) | Fixed-Position PBM (Poisson/Binomial MLE/WNLS) & Raw unadjusted group CTR | Box wrong #1 & #2 | Poisson PBM: `+13.63 pp`, `+32.65 pp`, `82.44%`, Spotlight **`+548.4k` (FLIPS CALL)**; Raw CTR: Spotlight **`+755.1k` (FLIPS CALL)** | **YES** | **YES** | **PINNED:** Refuted by unboosted Slot-2 `Original_Studio` drop ratio `0.807` (`12.06%` under `Major_Frontlist` vs `14.94%` under `Indie_Audio`, vs PBM invariance `1.000`), deviance `389.5` vs `74.0`, and email line 45 player-launch stopping. |
| 14 | Step 3 (Burn-in) | Periodic steady-state FIFO burn-in 48m / 72m / 96m / 120m / 240m | Box valid #5 + choice point | 48m: `24.32%/45.07k/290.7k`; 72m: `24.33%/45.07k/290.7k`; 96m–240m: `24.33%/45.07k/290.7k` (`dBal=0`); **Commuter #1** | No | No | Exact steady-state convergence; all horizons `>=24m` agree to 0.01% on `dRed` and `Roy`. |
| 15 | Step 3 (Resampling) | 12m seasonal block-bootstraps: moving non-circ `{0..12}`, non-overlapping `{0,12}`, moving circular `{0..23}`, calendar-month seasonal, & user-level bootstrap (3 seeds each) | Box valid #6 + choice point | Moving `{0..12}`: `26.72–26.83%`, `40.51–40.63k`, `261.3–262.0k`; Non-overlap `{0,12}`: `25.58–25.72%`, `42.55–42.60k`, `274.5–274.8k`; Circ `{0..23}`: `26.36%`, `41.20k`, `265.7k`; User-boot: `24.11–24.37%`, `45.06–45.30k`, `290.6–292.2k`; **Commuter #1** | No | No | All 5 resampling designs across all seeds land strictly inside bands (`23.32–27.39%`, `39.40–46.43k`, `254.2–299.4k`) and keep Commuter #1. |
| 16 | Step 3 (Strongest Parametric Rival) | Seasonal Empirical-Bayes 2-state Markov burst-drought model + per-user empirical burst draws (2 seeds) | Strongest rival (you) | `seed=20260930`: cap3 `49.09%`, cap9 `26.39%`, `dRed 40.46k`, `Roy 261.0k` (Rollover net `+284.0k`); `seed=42`: `26.33%`, `40.50k`, `261.2k`; **Commuter #1** | No | No | Strongest parametric/semi-parametric rival preserving heterogeneity, persistence, seasonality, and burst tails lands **strictly inside all three Step 3 bands** and leaves Commuter #1 by +EUR 57.9k! |
| 17 | Step 3 (Short-block / i.i.d. shuffle) | 6m / 3m block-bootstraps & 1m within-user i.i.d. shuffle & Hurdle-Poisson i.i.d. | Choice point (temporal dependence) | 6m: cap3 `49.1%`, `38.8k`, `250.3k` (RollNet `+294.7k`); 3m: cap3 `48.7%`, `37.3k`, `240.6k` (`+304.4k`); 1m shuffle: cap3 `47.1%`, `36.8k`, `237.3k` (`+307.7k`); Hurdle-Poisson i.i.d.: cap3 `44.4%`, `34.3k`, `221.5k` (`+323.5k`); **Commuter #1** | **YES** (3b/3c) | No | **PINNED (standard practice + data check):** Rollover cap is 9 months and demand has 12-month seasonality (Dec–Jan/Jul–Aug ~1.30 vs Mar–May ~0.95) and positive drought persistence (`P(0->0)=0.771`, lag-1 `r=+0.100`). Block lengths `<9m` or i.i.d. shuffling break both the carry horizon and seasonal/drought structure, progressively failing the historical cap=3 expiry validation (`49.81%` observed -> `49.0%` -> `48.7%` -> `47.1%` -> `44.4%`). |
| 18 | Step 3 (Parametric misspec.) | Per-user i.i.d. Negative Binomial (matching each user's mean & variance) | Choice point (model family) | cap3 `40.1%`, cap9 `25.4%`, `dRed 26.2k`, `Roy 169.1k`, Rollover net **`+375.9k` (FLIPS CALL)** | **YES** | **YES** | **PINNED BY DATA REFUTATION:** Even matching user-level mean and variance, i.i.d. NegBin predicts `40.07%–40.22%` cap=3 expiry against **49.81%** observed in `credit_wallet_monthly_2024_2026.csv` (a `-9.7 pp` / `~20%` baseline error), because empirical demand is bimodal zero-inflated (`72.4%` zeros; conditional burst mean `4.09`) with multi-month drought streaks (mean drought `3.84m`). |
| 19 | Step 3 (Wrong shortcuts) | Stationary per-user Poisson FIFO & Censored-only FIFO (dropping `DENIED_ZERO_BALANCE`) | Box wrong #1 & #2 | Poisson: cap3 `23.35%`, `6.68k`, `43.1k`, RollNet **`+501.8k` (FLIPS)**; Censored-only: `0.67k`, `4.3k`, cap9 `49.81%`, RollNet **`+540.7k` (FLIPS)** | **YES** | **YES** | **PINNED:** Poisson predicts `23.35%` cap=3 expiry vs `49.81%` observed (`Fano 4.12` vs `1.00`); censored-only omits `224,099` logged `DENIED_ZERO_BALANCE` requests in `catalog_entitlement_log_2024_2026.csv` (`wallet_rollover_addendum.txt:15`). |
| 20 | Step 3 (Order / Transient) | LIFO redemption; off-by-one age (`cap+1`); 12m FY25 burn -> FY26 eval (non-SS transient) | Choice point (rules/horizon) | LIFO: cap3 `51.5%`, `37.8k`, `243.6k`; `cap+1`: cap3 `42.3%`; FY25->FY26 transient: cap9 `22.14%`, `dRed 43.6k != dExp 49.7k`; **Commuter #1** | **YES** | No | **PINNED:** `wallet_rollover_addendum.txt:9-12` explicitly specifies `(a) expire -> (b) grant 1 -> (c) FIFO` (verified with 0 mismatches on historical ledger); `email:28` & `addendum:17` require `"long-run"` steady-state operation (`dBal=0`, `dRed=dExp`). |
| 21 | Combine (Shelf & Wallet rates) | Floor each non-Frontlist group separately (vs combined bucket); use observed 24m `50.17%` cap=3 rate (vs periodic `50.39%`) | Choice point (Combine rules) | Per-group floor: Comp shelf roy `60.8k` (vs `46.7k`), Comp net `+327.8k`; Observed `50.17%`: Comp ret roy `122.3k` (vs `122.9k`), Comp net `+342.4k`; **Commuter #1** | No (graded figures unchanged) | No | **PINNED:** `email:14,24` explicitly pins `"combined non-Frontlist start (floored at zero for each of the two buckets)"`; `addendum:17` pins `"long-run periodic 3-month cap credit redemption rate"`. Neither flips Commuter #1. |
| 22 | Combine (Retained base pool) | Charge 62.0% streaming pool against retained base subscription revenue | Choice point (accounting basis) | Comp net `+86.5k` (37.2% GM), Rollover `-167.3k`, Backlist `-5.1%` GM -> **FLIPS TO `Podcast_AdFree_Club` (`+290.4k`)** | **YES** | **YES** | **PINNED EXPLICITLY:** `fy2027_product_proposals_email.txt:46` (`"baseline 62.0% streaming pool allocations on existing active subscribers are already funded in the base FY2027 operating budget and are not re-charged against retained base revenue"`). |

### B.3 Convention Check (Part B #5)
Every deciding rule used by the author was checked both ways across all shipped documents and data:
- **Ex-10% Austrian VAT (`Gross / 1.10`):** **STATED** (`publisher_licensing_agreement.pdf` §1.1; `fy2027_product_proposals_email.txt:18,45`).
- **Deduplication (`session_id`) & `>= 30s` threshold:** **STATED & FORCED** (`publisher_licensing_agreement.pdf` §2.1; exact match to `reported_qualifying_hours` across all 12 months).
- **Post-April-2026 imprint transfer ownership (28 imprints):** **STATED & FORCED** (`publisher_licensing_agreement.pdf` §5.1, `imprint_transfers_2026.tsv`, `email:20,45`; `0` post-transfer shelf mismatches; statement RMSE `0.31k` vs `12.89k`).
- **User-Centric 62% pool (incl. `Original_Studio` in denominator) + Greater-Of per-hour minimums (`0.52`/`0.36`/`0.00`):** **STATED & FORCED** (`publisher_licensing_agreement.pdf` §3.1–3.2; statement RMSE `0.31k` vs `17.31k` pro-rata / `4.75k` excl. Orig / `2.25k` no floors).
- **Exact 65/35 expected-value settlement for `Unlimited_Backlist_Pass`:** **STATED** (`fy2027_product_proposals_email.txt:18`).
- **Multiplicative boost capped at `0.95` & full-screen player launch upon Start (`s=1`):** **STATED & FORCED** (`fy2027_product_proposals_email.txt:45`; Slot-2 ratio `0.807`; 6p DBN converges to `s=1.000`).
- **FIFO monthly sequence `(a) expire -> (b) grant 1 -> (c) FIFO redeem` & long-run periodic steady state:** **STATED & FORCED** (`wallet_rollover_addendum.txt:9-12,17`; `email:28`; `0` historical ledger mismatches months 12–23).
- **Combined non-Frontlist shelf royalty bucket & no double-charge of base 62% streaming pool on retained base revenue:** **STATED** (`fy2027_product_proposals_email.txt:14,24,46`).
- **Zero unstated, contradicted, or unsourced deciding rules found.**

### B.4 Prompt-Instruction Replay & Population-as-Named Check (Part B #6 & Rule 4)
1. *"What FY2027 product option should Klangwerk Audio fund to maximize 12-month net incremental contribution within its upfront cash cap and gross margin floor?"* — Literal solver evaluates all 5 proposals in `fy2027_product_proposals_email.txt`, enforces EUR 240,000 cap and binding 42.0% gross margin floor, and selects the single eligible maximizer (`Commuter_Audio_Companion`, +EUR 341.9k). **Author matches literally.**
2. *"Product planning needs an Excel workbook sizing every candidate's FY2027 contribution alongside a CSV of the underlying publisher-royalty, home-shelf, and credit-wallet economics before locking Q1 roadmap spend."* — Literal solver outputs an Excel workbook sizing all 5 candidates plus a CSV of the underlying 3-stream economics. **Author matches literally.**
3. *"Summarize the recommendation and commercial trade-offs in a concise HTML executive brief for leadership's FY2027 review."* — Literal solver outputs an HTML executive brief summarizing the call and commercial trade-offs. **Author matches literally.**
4. **Population as named (Rule 4):** Every active paid account (`18,420` total; `14,857 STANDARD_AT`, `3,563 PLUS_AT`), every `>=12.0h/mo` eligible subscriber (`7,023` on 6m post-transfer mean; `7,169` on 12m FY26 mean—both inside bands), all `58,195` Home-Shelf sessions across all 14 layouts (and all sub-slices inside bands), and all `14,857` active `STANDARD_AT` credit wallets are priced literally as named.

### B.5 Margin Analysis (Part B #7)
- **Primary Ranking Margin (`Commuter_Audio_Companion` vs Runner-up `Podcast_AdFree_Club`):**
  - Point estimate: `+EUR 341.9k` vs `+EUR 290.4k` → gap = **+EUR 51.5k**.
  - Range of `Commuter_Audio_Companion` across all defensible variants: `+EUR 340.5k` (9p free-`q_k` / excl. CarPlay) to `+EUR 346.0k` (9p Full DBN MLE) — spread `EUR 5.5k`. Gap is **9.4×** the variant spread.
- **Secondary Ranking Margin (`Commuter_Audio_Companion` vs #3 `Rollover_Credit_Plus`):**
  - Point estimate: `+EUR 341.9k` vs `+EUR 254.3k` → gap = **+EUR 87.6k**.
  - Across all defensible Step 3 variants (`+EUR 254.3k` periodic SS up to `+EUR 284.0k` Seasonal EB-Markov+EmpBurst; spread `EUR 29.7k`), gap is **2.95×** spread (worst-case margin `+EUR 57.9k`).
- **Covenant Margin (`Unlimited_Backlist_Pass` vs 42.0% Gross Margin Floor):**
  - Point estimate: `40.23%` vs `42.00%` → gap = **-1.77 pp**.
  - Across all defensible Step 1 variants (`39.10%` 12m restated to `40.46%` blended-user; spread `1.36 pp`), every defensible variant sits cleanly below `42.00%` (worst-case `-1.54 pp` below floor). Note: `1.77 / 1.36 = 1.30x < 2x` (noted under `Improve` as a thin covenant margin relative to 2× variant spread, though **doubly insulated** because even if Backlist Pass were eligible, its net contribution `+EUR 218.7k` still trails Commuter `+EUR 341.9k` by EUR 123.2k).

### B.6 Reproducibility & Seed Stability (Part B #9)
- Core estimates in all three steps are **100% deterministic**: Step 1 exact 65/35 expected-value settlement, Step 2 Binomial MLE (identical across 25/25 random multi-starts to `3.57e-08`), and Step 3 exact circular periodic steady-state FIFO replay.
- Stochastic checks (`seed 20260930` explicitly stated in Step 3 bullet 4) were rerun across 3 distinct seeds (`20260930`, `42`, `777`/`999`) for moving 12m block-bootstrap (`26.72%–26.83%`, `40.51k–40.63k`, `261.3k–262.0k`), non-overlapping 12m block-bootstrap (`25.58%–25.72%`, `42.55k–42.60k`, `274.5k–274.8k`), user-level bootstrap (`24.11%–24.37%`, `45.06k–45.30k`, `290.6k–292.2k`), and Seasonal EB-Markov+EmpBurst (`26.33%–26.39%`, `40.46k–40.50k`, `261.0k–261.2k`). Every seed stays strictly inside all bands and keeps `Commuter_Audio_Companion` Rank #1.

### B.7 Data Anomalies & Giveaways (Part B #10–11)
- **Anomalies:** `59,315` duplicate offline-sync `session_id` retries (pinned by PDF §2.1 & email line 58), `18,427` `<30s` preview skips (pinned by PDF §2.1), `28` imprint transfers effective `2026-04-01` (pinned by PDF §5.1 & `imprint_transfers_2026.tsv`), `2026-09` statement `MONTH_END_CLOSE` status (pinned by PDF §6.1 & email line 58; `Apr–Aug` audited subset gives identical results), `PLUS_AT` included-catalog rows in `catalog_entitlement_log_2024_2026.csv` (cleanly non-credit-gated per PDF §3.2). Zero nulls, zero orphan keys, zero negative durations or starts > impressions.
- **Giveaways:** **NONE.** Full scan of all text/JSON/TSV/CSV files and extracted PDF text found zero leakage of the recommendation, decisive figures, or scripts. (Substring hits in `voice_narrator_bookings_2026.tsv` were verified to be incidental title IDs / engineer fee digits such as `TT-801072` and `578.64`.)

---

## Gates A–E & Rules 8–10 Checklist

| Check | Result | Evidence |
|---|---|---|
| **Gate A** (Correctness, grain, attribution) | **PASS** | All 9 graded figures, main call, 5 P&Ls, 6 valid routes, and 2 wrong approaches independently reproduced honoring exact file grains. |
| **Gate B** (All decisive facts & vocabulary in shipped files) | **PASS** | Every rate, threshold, rule, and vocabulary term in `Final recommendation` verified present in `publisher_licensing_agreement.pdf` (incl. table), `fy2027_product_proposals_email.txt`, `wallet_rollover_addendum.txt`, `home_shelf_layouts_2026.tsv`, and `imprint_transfers_2026.tsv`. |
| **Gate C** (Uniquely forced + margin robustness) | **PASS** | 0 unpinned forks across 22 coded alternatives; every defensible variant (incl. strongest rivals) stays inside bands and keeps `Commuter_Audio_Companion` Rank #1. |
| **Gate D** (Analytical hardness, not semantics) | **PASS** | Every wrong approach fails on concrete empirical data checks in the shipped tables, not prompt wording. |
| **Gate E** (Unambiguous goal/deliverables, open method) | **PASS** | One committed call, clear objective & guardrails, 3 deliverables specified; method left open. |
| **Rule 8** (Zero template closeout in answer blocks) | **PASS** | Zero internal boilerplate (`F1/F2/F3`, drop-one lattice, Cartesian grid, `0/N flips`); plain domain prose throughout. |
| **Rule 9** (Zero planted model-selection contests) | **PASS** | Zero holdout RMSE/MAPE/Brier/deviance/BIC/CV contests in any governing document or Step-by-Step; all three steps rest on contractual accounting reconciliation, direct Slot-2 behavioral falsification, and ledger/conservation verification. |
| **Rule 10** (Real-world mirroring & mixed step kinds) | **PASS** | Genuine mixed step kinds: Step 1 = telemetry cleaning + effective-date linkage + contractual settlement; Step 2 = structural behavioral attribution (sole model-choice step); Step 3 = zero-balance censoring linkage + stateful FIFO inventory replay. Realistic non-round Austrian subscriber panel (`18,420`, realistic Bundesland & postcode shares), cross-table behavioral coupling (`r = +0.3773` between `STANDARD_AT` listening hours and 24m credit demand; `0` post-transfer title-slot mismatches in shelf telemetry; `100%` `Original_Studio` narrator bookings), realistic seasonal patterns, and 3 authentic distractors (`app_store_reviews_2026.ndjson`, `podcast_ad_sponsorships_2026.json`, `voice_narrator_bookings_2026.tsv`). |

---

## Fix / Improve

- **Must-fix (`FIX_NOW` / `SEND_BACK`):** **None.** Ready for `/approve` and platform runs.
- **Optional non-blocking polish notes (`Improve`):**
  1. *Step 1 bullet 2 / Figure 1a (`EUR 800.9k` vs `EUR 801.0k`):* Settling each of the six post-transfer months (`2026-04`..`2026-09`) individually × 2 gives `EUR 800.92k` (`800.9k`), whereas settling the pooled 6-month average user matrix × 12 gives `EUR 801.00k` (`801.0k`). If touching `submission.md` again, optionally clarify that `801.0k` is the 6-month average matrix (or write `800.9k` monthly; both are 0.01% apart inside `776.9k–825.0k`).
  2. *Step 3 bullet 2 & bullet 4 wording:* Clarify `49.81%` as the *observed 24-month historical* cap=3 expiry rate (distinct from the `49.61%` periodic steady-state cap=3 expiry rate complementing Combine's `50.39%` periodic cap=3 redemption rate), and note that `96-month` circular burn-in reaches exact integer `dBal = 0` across all `14,857` subscribers (72m leaves a 1-credit = `0.0003%` drift on 1 subscriber while yielding identical rounded figures).
  3. *Covenant margin note:* `Unlimited_Backlist_Pass` gross margin (`40.23%`) sits `1.77 pp` below the `42.0%` floor against a `1.36 pp` variant spread (`1.30× < 2×`), noted purely per Part B #7 (every defensible variant remains `< 40.5%`, and Backlist Pass would still lose to Commuter by EUR 123.2k on net contribution even without the floor).
