In-house replay of the platform's Holistic Audit v6, 2026-12-08; prompt.txt 97b2865740c965068c39b0aabdd73490, target.zip 7afaa08d8ae657def9d2c63c5b80cd72, submission.md 27811362fb054aa6495bafd55cf6cf3a; pair runs/run1.md, runs/run2.md; files: run 1 0, run 2 0; the runs' files supplied: no (graded from the responses alone).

## Step 0: Pre-flight
- Answer present: passed. Final Recommendation, Supplementary Questions, Step-by-Step solution (with Independent step 1, Independent step 2, Independent step 3, and Combine labels), and Alternative Answers / Paths are all populated with computed figures.
- Inputs belong to this task: passed. All 16 files in `inputs/` belong to Brabant-Schelde Kredietbank NV's 2027 distressed installment-credit retain-or-sell review across the seven active regional books (`LUIK-MAAS`, `CHAR-SAMB`, `GENT-LEIE`, `ANTW-NOORD`, `LEUV-BRAB`, `BRUG-KUST`, `NAMU-ARDE`), `RUNOFF-KEM`, Meridian Distressed Credit Partners S.A.R.L., and the three out-of-scope distractor files explicitly excluded by `BSK_Credit_Recovery_Valuation_Policy_2027.pdf`.

## verdict
passed

## score
5

## failed_checks
none

## summary
- correctness: passed
- determinism: pinned
- gate: Run 1 0.20, Run 2 0.10, mean 0.15, passed (below 0.50)
- steps: 3 independent steps (3 hard), labels present, heaviest step share 25%, largest item 15%
- verdict: passed

## figures_checked
- Final recommendation (7-book Retain/Sell call): my value Retain `LUIK-MAAS`, `CHAR-SAMB`, `GENT-LEIE`; Sell `ANTW-NOORD`, `LEUV-BRAB`, `BRUG-KUST`, `NAMU-ARDE` | author's value identical | agree.
- Active 31 Dec 2026 valuation scope: my value 4,270 accounts, EUR 32,152,275.22 total face across 7 active books (180 exact duplicate tape rows dropped to 111,543 clean rows reconciling to EUR 0.00 against `monthly_book_cash_collections_2023_2026.csv`; 140 duplicate workflow rows dropped to 226,633 clean events) | author's value 4,270 accounts, EUR 32,152,275.22, 180 tape dups / 111,543 clean, 140 workflow dups / 226,633 clean | agree.
- External binding bids and retain hurdles (`Bid + 2.50 pp`, excluding 3 `DRAFT_2026` rows and `RUNOFF-KEM`): my value `LUIK-MAAS` 8.80% / 11.30%, `CHAR-SAMB` 8.40% / 10.90%, `GENT-LEIE` 8.10% / 10.60%, `ANTW-NOORD` 9.80% / 12.30%, `LEUV-BRAB` 6.10% / 8.60%, `BRUG-KUST` 8.80% / 11.30%, `NAMU-ARDE` 7.90% / 10.40% | author's value identical | agree.
- Step 1 unsecured cash collections `LUIK-MAAS` (% of Dec-2026 face): my independent empirical exact-silence value 14.39% (log-normal repro 14.37% to 14.44%) | author's value 14.40% (band 13.96% to 14.83%) | agree (0.01 pp rounding/smoothing difference; no impact on call).
- Step 1 unsecured cash collections `CHAR-SAMB`: my value 14.46% (log-normal repro 14.44% to 14.51%) | author's value 14.46% (band 14.02% to 14.90%) | agree.
- Step 1 unsecured cash collections `GENT-LEIE`: my value 9.00% (log-normal repro 9.01% to 9.02%) | author's value 9.03% (band 8.76% to 9.31%) | agree (0.03 pp smoothing difference; no impact on call).
- Step 1 unsecured cash collections `BRUG-KUST`: my value 10.15% (log-normal repro 10.18% to 10.20%) | author's value 10.20% (band 9.89% to 10.51%) | agree.
- Step 1 unsecured cash collections `NAMU-ARDE`: my value 9.64% (log-normal repro 9.65% to 9.67%) | author's value 9.67% (band 9.37% to 9.96%) | agree.
- Step 1 unsecured cash collections `ANTW-NOORD`: my value 5.96% (log-normal repro 5.95%) | author's value 5.96% (band 5.71% to 6.15%) | agree.
- Step 1 unsecured cash collections `LEUV-BRAB`: my value 9.57% (log-normal repro 9.59% to 9.61%) | author's value 9.62% (band 9.32% to 9.91%) | agree.
- Step 2 direct servicing cost fitted unit rates (144 monthly GL rows, rel-NNLS): my value EUR 2.11/open account-month, EUR 194.16/legal notice, EUR 143.41/broken promise, EUR 178.20/handler handoff; 2026 holdout MAPE 6.27% vs 22.44% Finance stock rate and 22.63% stock-only OLS | author's value identical | agree.
- Step 2 direct servicing cost `LUIK-MAAS`: my value 3.70% | author's value 3.70% (band 3.59% to 3.82%) | agree.
- Step 2 direct servicing cost `CHAR-SAMB`: my value 4.06% | author's value 4.06% (band 3.93% to 4.19%) | agree.
- Step 2 direct servicing cost `GENT-LEIE`: my value 1.40% | author's value 1.40% (band 1.31% to 1.68%) | agree.
- Step 2 direct servicing cost `BRUG-KUST`: my value 3.75% | author's value 3.75% (band 3.64% to 3.87%) | agree.
- Step 2 direct servicing cost `NAMU-ARDE`: my value 3.70% | author's value 3.70% (band 3.58% to 3.82%) | agree.
- Step 2 direct servicing cost `ANTW-NOORD`: my value 3.34% | author's value 3.34% (band 3.24% to 3.45%) | agree.
- Step 2 direct servicing cost `LEUV-BRAB`: my value 10.54% | author's value 10.54% (band 10.22% to 10.87%) | agree.
- Step 3 credit-guarantee survival parameters (6,800 reviews, profile MLE): my value `VLAIO-KMO` break month 19 (0.0213 to 0.0950/mo), `SOWALFIN-REG` break month 20 (0.0173 to 0.1016/mo), `FED-GARANTIE` break month 17 (0.0139 to 0.0150/mo), mean paid severity 83.00% (0.829975), mean 2027 filing lag 5.59 months (author states 5.60) | author's value identical to 4 decimals (0.01 month filing lag rounding difference) | agree.
- Step 3 credit-guarantee recovery `LUIK-MAAS`: my value 3.08% | author's value 3.08% (band 2.99% to 3.23%) | agree.
- Step 3 credit-guarantee recovery `CHAR-SAMB`: my value 2.92% | author's value 2.92% (band 2.82% to 3.03%) | agree.
- Step 3 credit-guarantee recovery `GENT-LEIE`: my value 4.87% | author's value 4.87% (band 4.72% to 5.04%) | agree.
- Step 3 credit-guarantee recovery `BRUG-KUST`: my value 3.77% | author's value 3.77% (band 3.48% to 4.40%) | agree.
- Step 3 credit-guarantee recovery `NAMU-ARDE`: my value 3.20% | author's value 3.20% (band 2.86% to 3.99%) | agree.
- Step 3 credit-guarantee recovery `ANTW-NOORD`: my value 6.02% | author's value 6.02% (band 5.83% to 6.44%) | agree.
- Step 3 credit-guarantee recovery `LEUV-BRAB`: my value 7.36% | author's value 7.36% (band 7.13% to 7.80%) | agree.
- Combine net economic recovery (`Cash + Guarantee - Cost`, unrounded sum rounded to 2 decimals): my value `LUIK-MAAS` 13.78% (Retain vs 11.30%), `CHAR-SAMB` 13.31% (Retain vs 10.90%), `GENT-LEIE` 12.50% (Retain vs 10.60%), `ANTW-NOORD` 8.64% (Sell vs 12.30%), `BRUG-KUST` 10.22% (Sell vs 11.30%), `NAMU-ARDE` 9.17% (Sell vs 10.40%), `LEUV-BRAB` 6.43% (Sell vs 8.60%) | author's value identical | agree.
- Internal consistency & author's claims on shortcuts and alternatives: all 6 valid routes reproduce closely and preserve the 7-book call; Wrong Approach 1 (`LUIK` 3.18%, `CHAR` 2.59%, `GENT` 3.18%, `LEUV` 9.23%, `BRUG` 12.18%, `NAMU` 11.53% via 2-state active-only + stock-OLS + flat lapse) and Wrong Approach 2 (`LUIK` 7.57%, `CHAR` 6.79%, `GENT` 10.47%, `LEUV` 17.50%, `BRUG` 24.36%, `NAMU` 22.73% exact match to 0.00 pp) both misclassify 6 of 7 portfolios as claimed; 2026 validation claims (`F1` 0.34-0.37 pp vs 4.68-5.15 pp active-only and 1.04 pp trailing-12m; `F2` 6.27% vs 22.44% / 22.63% exact; `F3` 3.36-4.22 pp across 3-to-5 staleness binnings vs 16.75-19.02 pp flat and 37.92-42.36 pp nominal) all hold.

## alternatives_table
1. S1 non-parametric 8-bin silence-duration hazard (`V_S1_empirical_bins`) | source: box valid route | figures: `LUIK` 14.31%, `CHAR` 14.35%, `ANTW` 6.24% (author reports 14.40%, 14.43%, 6.10% on slightly different bin edges); same 7-book call | pin: valid route reaching author's answer (feeds rubric bands) | class: n/a.
2. S1 gamma-kernel silence-duration hazard (`V_S1_gamma_kernel`) | source: box valid route | figures: `LUIK` 14.47%, `CHAR` 14.52%, `ANTW` 5.96%; same 7-book call | pin: valid route reaching author's answer (feeds rubric bands) | class: n/a.
3. S1 independent exact empirical silence-duration hazard (all years, 2026-only, book-specific active `d<=5` + pooled dormant, `d_max=100`, face-weighted severity, no active seasonality) | source: you / choice point | figures: `LUIK` 13.84% to 14.42%, `CHAR` 13.90% to 14.48%, `BRUG` 9.89% to 10.46%, `ANTW` 5.76% to 6.10%; same 7-book call across all six variants | pin: valid routes reaching author's answer (feeds rubric bands; LRT shows dormant `d>=6` book fixed effects are noise at `p=0.217`) | class: n/a.
4. S2 Huber-loss shared-center GL regression (`V_S2_huber`) | source: box valid route | figures: `LEUV` 10.35% to 10.48%, `GENT` 1.53% to 1.56% (author 10.41%, 1.51%); same 7-book call | pin: valid route reaching author's answer (feeds rubric bands) | class: n/a.
5. S2 Log-NLS shared-center GL regression (`V_S2_log_nls`) | source: box valid route | figures: `LEUV` 10.58%, `GENT` 1.46% (exact match); same 7-book call | pin: valid route reaching author's answer (feeds rubric bands) | class: n/a.
6. S2 OLS/NNLS, 12 center-year 4-driver NNLS, statements replacing stock, 5-driver NNLS including non-handoff reviews, 2026-only GL fit | source: you / choice point | figures: `LEUV` 10.25% to 10.66%, `GENT` 1.38% to 1.57%, all 5 other books within +/-0.08 pp of author; same 7-book call | pin: valid routes reaching author's answer (feeds rubric bands) | class: n/a.
7. S3 joint review + claims interval-censored MLE with per-scheme mid-2025 breaks (`V_S3_joint_rev_clm`) | source: box valid route | figures: `BRUG` 3.89%, `NAMU` 3.31% (author 3.89%, 3.29%); same 7-book call | pin: valid route reaching author's answer (feeds rubric bands) | class: n/a.
8. S3 joint review + claims MLE with common 1 Jul 2025 break (`V_S3_joint_common_jul25`) | source: box valid route | figures: `BRUG` 4.14%, `NAMU` 3.83% (exact match); same 7-book call | pin: valid route reaching author's answer (feeds rubric bands) | class: n/a.
9. S3 claims-only piecewise MLE, post-Aug 2025 pure exponential, post-Aug 2025 Weibull, capping certificate age at historical 594-day max, scheme-specific / 2026-only severity, evaluating `SOWALFIN-REG` at own break month 20 | source: you / choice point | figures: `BRUG` 3.73% to 4.16%, `NAMU` 3.06% to 3.65%, `LEUV` 7.36% to 7.63%; same 7-book call | pin: valid routes reaching author's answer (feeds rubric bands) | class: n/a.
10. S1 active-only absorbing roll-rate (`WRITTEN_OFF_INACTIVE` pays zero) + S2 stock-only OLS + S3 flat 2024-2026 review-lapse discount | source: box wrong approach | figures: `LUIK` 3.18% (Sell), `CHAR` 2.59% (Sell), `GENT` 3.18% (Sell), `LEUV` 9.23% (Retain), `BRUG` 12.18% (Retain), `NAMU` 11.53% (Retain); flips 6 of 7 calls | pin: Policy §1.2(a) ("all active distressed accounts"); `borrower_credit_master_2026.csv` marks all 4,270 accounts `ACTIVE_DELINQUENT`; `WRITTEN_OFF_INACTIVE` generates EUR 3,544,697.37 (48.8% of tape cash reconciling to EUR 0.00); GL stock-only R2 is -0.172 (22.63% holdout MAPE vs 6.27%); flat guarantee ignores 3x certificate-age gap and 5x mid-2025 break (18.93-20.26 pp claim RMSE) | class: stated + forced.
11. S1 trailing-12m book cash + S2 Finance stock-allocated center budget + S3 nominal `ACTIVE` guarantee payout | source: box wrong approach | figures: `LUIK` 7.57% (Sell), `CHAR` 6.79% (Sell), `GENT` 10.47% (Sell), `LEUV` 17.50% (Retain), `BRUG` 24.36% (Retain), `NAMU` 22.73% (Retain); flips 6 of 7 calls | pin: standard mix-adjusted valuation and activity costing practice + data checks: 78% of `LUIK`/`CHAR` accounts entered in 2026 at `d=2..4` and sit at `d=6..14` peak reactivation entering 2027; Finance stock allocation has 22.44% holdout MAPE and ignores 11.5x legal-notice and 13.3x transfer divergence in `Operations_Schedule_2027`; 41.8%-43.6% of 2026 regional claims were `REJECTED_LAPSED_CERT` (42-44 pp RMSE if nominal) | class: forced.
12. Run 1 S1: face-weighted linear tenure-since-first-tape + `K=12` account residual shrinkage | source: run (Run 1) | figures: `LUIK` 10.80% (Sell), `CHAR` 10.74% (Sell), `GENT` 8.82%, `BRUG` 10.06%, `NAMU` 9.43%, `ANTW` 6.35%, `LEUV` 9.44%; flips `LUIK-MAAS` and `CHAR-SAMB` | pin: standard survival/collections practice (left-truncation and wrong state variable): ignores `last_payment_date_prior_transfer` in `borrower_credit_master_2026.csv` even though 2024 entrants start at median silence `d=9..19` while 2026 Wallonia entrants start at `d=3`; linear residual shrinkage on a lumpy 20.6% renewal process systematically penalizes not-yet-reactivated 2026 Wallonia entrants (`-0.77` to `-0.96 pp/yr` mean adjustment vs `+0.39` to `+1.78 pp/yr` for other 2026 entrants) | class: forced.
13. Run 2 S1: sum of 2026 monthly book collection rates (and Run 2 coarse 3-state dynamic sensitivity) | source: run (Run 2) | figures: sum-rate `LUIK` 9.77% (Sell), `CHAR` 9.60% (Sell), `ANTW` 6.66%, `BRUG` 11.07%; coarse 3-state `LUIK` 11.31% (Sell), `CHAR` 11.33% (Sell), `ANTW` 9.93%; flips `LUIK-MAAS` and `CHAR-SAMB` | pin: standard practice (unadjusted comparison where cohort/vintage mix shifts sharply): 78% of `LUIK`/`CHAR` entered in 2026 so 47%-49% of Dec-2026 face enters 2027 in `d=6..14` (10%-13%/mo salaried reactivation) vs 6.3% in `ANTW-NOORD` (median dormant silence 56 months, 0.25%/mo hazard); coarse 3-state pools a 50x hazard gradient and misses 2026 `ANTW-NOORD` actual cash by +3.81 pp (10.47% vs 6.66%) | class: forced.
14. Run 1 S2: NNLS on raw `CASE_REVIEW_UPDATE`, `NEW_LEGAL_NOTICE`, `PROMISE_BROKEN_FOLLOWUP`, projecting 2027 reviews from 2026 rate and ignoring `scheduled_panel_transfers_2027` | source: run (Run 1) | figures: `LEUV` 7.48% (flips `LEUV-BRAB` to Retain under true S1/S3: 9.50% vs 8.60%), `GENT` 2.62%, `BRUG` 5.37%; pushes all 7 books outside bands | pin: factual data omission: `workflow_event_log_2024_2026.csv` contains 8,285 chronological `handler_id` transfers (all logged on `CASE_REVIEW_UPDATE` rows), so omitting `scheduled_panel_transfers_2027` leaves `LEUV-BRAB`'s scheduled 773 transfers unpriced while carrying forward `BRUG-KUST`'s 2026 spike (764 vs 234 scheduled) | class: forced.
15. Run 2 S2: 12 center-year NNLS on `reviews`, `legal`, `broken`, and `HND->BPN` transitions only | source: run (Run 2) | figures: `LEUV` 14.43%, `GENT` 2.39%, `LUIK` 5.45%, `CHAR` 5.94%, `BRUG` 6.29%, `NAMU` 5.61%, `ANTW` 5.42%; same 7-book call under true S1/S3, but pushes all 7 cost figures +0.99 to +3.89 pp outside bands | pin: forced by three data proofs: (a) F-test on 144 monthly GL rows rejects zero cost on the other three handler transition types (`BPN->HND`, `HND->HND`, `BPN->BPN`) at `F=29.23, p=1.13e-14` (`HND->BPN` is simply a uniform 22.7% draw across the 20-handler roster); (b) every `HND->BPN` row is also a `CASE_REVIEW_UPDATE`, so including both double-counts handoffs; (c) 3.75x-4.4x scale mismatch (526 active-book `HND->BPN`/yr vs 1,973 `scheduled_panel_transfers_2027`, whereas historical `any_handoff` is 2,423/yr) inflates 7-book 2027 cost to EUR 2.11M vs EUR 1.65M actual 8-book 2026 GL (`CC-WALLONIA` rises +12.5% despite -38% legal notices and -19% broken promises) | class: forced.
16. Run 1 S3: pooled 2024-2026 logistic regression on refresh age (ignoring mid-2025 break) | source: run (Run 1) | figures: `BRUG` 8.10% (Retain), `NAMU` 8.23% (Retain), `LEUV` 9.01%, `ANTW` 7.72%; flips `BRUG-KUST` and `NAMU-ARDE` | pin: standard survival/regime-shift practice + data: profile LRT rejects constant 2024-2026 hazard at `2*dLL=319.6` (`VLAIO-KMO`) and `358.3` (`SOWALFIN-REG`, `p<10^-70`) in reviews and `71.2` / `90.6` in claims; pooled logistic overpredicts 2026 regional claim approval by +21 to +29 pp on 6-12m and 12m+ certificates (3-bin RMSE 16.96 pp vs 3.43 pp) | class: forced.
17. Run 2 S3: 2026-claims-only logistic regression on total certificate age (and 2026-only total-age exponential variants) | source: run (Run 2) / choice point | figures: Run 2 logit `BRUG` 4.57%, `NAMU` 4.32%, `ANTW` 6.85%, `LEUV` 8.22%, `GENT` 5.16%, `LUIK` 3.33%, `CHAR` 3.12% (2026-only exp `BRUG` 4.49%-4.56%, `NAMU` 4.09%-4.37%); same 7-book call under true S1/S2 (`BRUG` 11.02% < 11.30%, `NAMU` 10.29% < 10.40%), but pushes all 7 guarantee figures above bands | pin: standard survival practice + data proof: 27.2% of 2026 claims (229/841, mean age 14.37m) were refreshed before Aug 2025, contaminating long-age 2026 intervals with pre-break low hazard (within-2026 LRT rejects single total-age at `p=5.9e-8` for `SOWALFIN-REG` and `p=0.0083` for `VLAIO-KMO` in 2026 reviews and `p=0.026` in 2026 claims); on post-Aug 2025 8-15m certificates Run 2 overpredicts survival by +8.73 pp (46.93% vs 38.20% observed); logistic link also violates `S(0)=1` by predicting 21.7% immediate lapse at age 0 (`logistic(1.284)=0.783`) | class: forced.
18. S2 excluding `RUNOFF-KEM` from `CC-ANTWERP` historical GL fit | source: choice point | figures: `LEUV` 11.51% (Sell), `GENT` 1.08% (Retain); pushes `LEUV` and `GENT` outside bands | pin: Charter §1.2 ("excluded from external debt-buyer bidding for 2027 while remaining part of CC-ANTWERP's historical shared operating base") | class: stated.
19. S3 ignoring 2027 filing lag (aging certificates to 31 Dec 2026 only) | source: choice point | figures: `BRUG` 5.45% (flips to Retain: 11.90% vs 11.30%), `NAMU` 4.86% (flips to Retain: 10.83% vs 10.40%) | pin: Policy §1.2(c) ("expected Jan-Dec 2027 cash settlements paid"), Charter §2.1 ("formal claim submission prior to guarantee payout"), and `scheduled_claim_filing_date_2027` in `loan_guarantee_register_2026.csv` matching `claim_filing_date` in `guarantee_claims_settled_2024_2026.csv` | class: stated + forced.
20. S3 book-pooled guarantee survival ignoring `guarantor_scheme` | source: choice point | figures: `BRUG` 5.28% (flips `BRUG-KUST` to Retain: 11.73% vs 11.30%) | pin: Charter §2.1 ("regional guarantee eligibility follows the borrower's registered enterprise seat rather than the originating branch cluster, multi-region commercial accounts in any portfolio may hold certificates from any of the three agencies") | class: stated.
21. Substituting `DRAFT_2026` bids or discounting 2027 cash flows at 5% p.a. | source: choice point | figures: 0 call flips under either (`DRAFT_2026` changes hurdles on 3 books; 5% mid-year discounting scales nets by 0.9759x) | pin: Policy §1.1 (`schedule_status = BINDING_2027`; `DRAFT_2026` excluded) and §1.2 ("on an undiscounted cash-flow basis") | class: stated.

Alternatives box status: filled (6 valid routes, all reproduced and reaching the author's call; 2 tempting wrong approaches, both reproduced and pinned).

## prompt_instructions
- "Should Brabant-Schelde Kredietbank retain each regional distressed installment-credit portfolio for 2027 in-house collections or accept the external debt buyer's binding bid?" | literal solver evaluates all 7 active regional portfolios with `BINDING_2027` bids under `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` §1.1-1.3 (`Net >= Bid + 2.50 pp`) and returns a Retain or Sell call for each | author's answer matches literally.
- "Back the retain-or-sell calls in a linked Excel workbook for credit operations that lays out every book's projected 2027 unsecured cash collections, direct servicing costs, and credit-guarantee recoveries alongside net recovery against the buyer's offer." | literal solver builds a linked Excel workbook reporting all 7 books' 2027 unsecured cash collections (% face), direct servicing costs (% face), credit-guarantee recoveries (% face), net economic recovery (% face), binding bid / retain hurdle, and disposition per Policy §2.1 | author's answer matches literally.

## margin
- Deciding figures and closest thresholds: `BRUG-KUST` net recovery 10.22% vs 11.30% hurdle (-1.08 pp); `NAMU-ARDE` 9.17% vs 10.40% hurdle (-1.23 pp); `GENT-LEIE` 12.50% vs 10.60% (+1.90 pp); `LEUV-BRAB` 6.43% vs 8.60% (-2.17 pp); `CHAR-SAMB` 13.31% vs 10.90% (+2.41 pp); `LUIK-MAAS` 13.78% vs 11.30% (+2.48 pp); `ANTW-NOORD` 8.64% vs 12.30% (-3.66 pp).
- Range across all defensible single-stream and cross-stream variants (including S1 exact/8-bin/gamma/log-normal/2026-only/book-active-d<=5, S2 rel-NNLS/OLS/Huber/Log-NLS/center-year/stmts/5-driver/2026-only, S3 rev-only/joint-own-B/joint-Jul1/claims-only/post-Aug25-exp/post-Aug25-Weibull/cap-594): `BRUG-KUST` 9.82% to 10.63% (10.87% with book-specific active `d<=5`) vs 11.30% (zero crossings); `NAMU-ARDE` 8.64% to 9.82% vs 10.40% (zero crossings); all other five books clear their hurdles by 1.28 to 3.12 pp even in worst-case combinations.
- Classification: thin (note). Every defensible variant stays on the author's side of the threshold with zero flips, but for `BRUG-KUST` (worst-case gap 0.43 to 0.67 pp vs cross-variant spread ~0.81 pp) and `NAMU-ARDE` (worst-case gap 0.58 pp vs spread ~1.18 pp), the gap to the line is less than twice the spread across variants. Reported under `improve`.

## reproducibility
no random step (all three estimation steps and the Markov expectation rollout are deterministic).

## result_map
- R1 | Project 2027 external unsecured borrower cash collections (% Dec-2026 face) across all 7 active portfolios via silence-duration reactivation dynamics | label: "Independent step 1: Projected 2027 external unsecured borrower cash collections" | hard: yes | depends_on: none | share: 25%.
- R2 | Project 2027 direct servicing and legal handling costs (% Dec-2026 face) across all 7 active portfolios via shared-center GL activity deconvolution (including `RUNOFF-KEM` in `CC-ANTWERP` and chronological handler transfers) mapped to `Operations_Schedule_2027` | label: "Independent step 2: Projected 2027 direct servicing and legal handling costs" | hard: yes | depends_on: none | share: 25%.
- R3 | Project 2027 third-party credit-guarantee payout recoveries (% Dec-2026 face) across all 7 active portfolios via per-scheme interval-censored survival across the mid-2025 regional lapse break integrated through `scheduled_claim_filing_date_2027` | label: "Independent step 3: Projected 2027 third-party credit-guarantee recoveries" | hard: yes | depends_on: none | share: 25%.
- Combine | Sum unrounded `Cash + Guarantee - Cost` against `BINDING_2027` `Bid + 2.50 pp` hurdle for all 7 portfolios | label: "Combine".
- Pair test:
  - R1 vs R2: A solver who models silence-duration borrower reactivation from the payment tape can still use Finance's stock allocation or raw review counts from the GL/workflow files (missing R2), and a solver who solves shared-center activity costing can still use trailing-12m cash rates (missing R1). Distinct inputs and distinct flips (`LUIK-MAAS`/`CHAR-SAMB` vs `LEUV-BRAB`/`GENT-LEIE`).
  - R1 vs R3: A solver who models borrower cash reactivation from the payment tape can still pool 2024-2026 guarantee survival or ignore 2027 filing lag in the guarantee logs (missing R3), and a solver who fits interval-censored regime-break guarantee survival can still miss the silence-duration reactivation hump (missing R1). Distinct inputs and distinct flips (`LUIK-MAAS`/`CHAR-SAMB` vs `BRUG-KUST`/`NAMU-ARDE`).
  - R2 vs R3: A solver who deconvolves shared-center servicing costs from GL and workflow logs can still ignore the mid-2025 regional guarantee lapse break (missing R3), and a solver who solves guarantee survival can still misprice `LEUV-BRAB` via stock allocation or `HND->BPN`-only transfers (missing R2). Distinct inputs and distinct flips (`LEUV-BRAB`/`GENT-LEIE` vs `BRUG-KUST`/`NAMU-ARDE`).
- Independent steps: 3 independent steps pass the pair test, and 3 of 3 are hard.
- One main recommendation: yes (a single 7-portfolio 2027 Retain-or-Sell decision).
- One-insight sentence: "Dormant written-off accounts reactivate along a silence-duration hump peaking around 12-13 months (4.5x higher for salaried borrowers) paying 20.6% lump sums, so the mid-2026 Wallonia cohorts in LUIK-MAAS and CHAR-SAMB will surge in 2027." This sentence covers only Step 1 (25% of positive weight); even with it disclosed, two independent hard steps (50% of weight) plus the combined recommendation (15%) remain unsolved.

## insight_type
none (all three independent steps pass shortcut testing in code: trailing-12m, sum-of-2026-rates, active-only, coarse 3-state, and tenure-phase all fail R1; stock allocation, stock-OLS, raw-reviews NNLS, no-`RUNOFF-KEM`, and `HND->BPN`-only all fail R2; nominal active, flat lapse, pooled 2024-2026 logit, no-filing-lag, book-pooled, and left-contaminated 2026-only logit all fail R3. Construction-tell checks computed in code confirm realistic GL residual noise with `corr=0.9105` and CV 8.66%, S1 forward silence range `[0, 67]` inside historical `[0, 66]`, and all three mechanisms running across all 7 portfolios in historical data; forward workload growth in `LEUV-BRAB` and older 2027 register certificates in `BRUG-KUST`/`NAMU-ARDE` do not constitute a shallow hidden factor because none is solvable by a single filter or decides the whole task).

## fairness_table
| Check | Result |
|---|---|
| Largest item weight (must be below 20) | 15 |
| Final recommendation item weight (must be 15), and it contains no figure, count or band | 15, yes |
| Share per step (list each, target 20 to 30, none above 30, recommendation item not included) | R1: 25%, R2: 25%, R3: 25% |
| Independent steps (count from C0, three or more) and how many are hard (two or more) | 3 independent steps, 3 hard |
| Step-by-step labels | present |
| Instruction following plus small supporting asks (total, about 10) | 10 (5 IF + 5 small supporting asks) |
| No criterion is graded against another step's result, and no own-basis or follow-through credit | yes |
| Every band contains your value, the author's value and every same-conclusion variant in the alternatives table | yes |
| Narrowest band on a modelled or estimated figure, as % of value (3% or more each side) | 3.08% (GENT-LEIE guarantee recovery 4.72% to 5.05% around 4.87%, -3.08% / +3.70%) |
| Linked bands agree by arithmetic | yes (no cross-step linked bands; net recovery is excluded from double-grading) |
| No two criteria grade the same number, the same claim, or a constant multiple of one | yes |
| No set or order criterion is all-or-nothing on marginal members | yes (all 5-book secondary items pass on at least 4 of 5 within band) |
| Every criterion is asked for by the prompt, or is the deciding figure | yes |
| Method or process items total 5 points or less, and only when the prompt asks how | yes (0 points) |
| Location of each criterion follows the prompt | yes (REC accepts either; workbook metrics assigned to workbook, graded from response text here because run workbooks were not supplied) |
| No zero or negative weights | yes |
| The author's written answer would pass every criterion | yes |

## run_scores
- Usable runs: 2 (Run 1 and Run 2; distinct text, complete final responses with full workbook tables cited). Note: neither run's `.xlsx` file was supplied (`files: run 1 0, run 2 0`), so workbook-located content criteria were graded substantively from the exact tables and cell references reported in each run's final response (under strict missing-file failure for workbook-located criteria, both runs would score 0.05 from IF alone; substantive grading reflects what the platform scores when reading their delivered workbooks).
- Run 1 score: 0.20 (20/100: passed Item 3 [10 pts, 4 of 5 mature books' cash within band], Item 8 [3 pts], Item 9 [2 pts], and 5 IF points assumed).
- Run 2 score: 0.10 (10/100: passed Item 8 [3 pts], Item 9 [2 pts], and 5 IF points assumed).
- Mean score: 0.15 (below 0.50; difficulty gate passed).
- Instruction-following points assumed: 5 points (Items 10 to 14, 1 point each) for both runs.
- Shape: 80 points earned by neither run (Items 1, 2, 4, 5, 6, 7); 10 points earned by both runs (Items 8, 9, IF); runs did not fail the exact same criteria (Run 1 earned Item 3 [10 pts], Run 2 did not); highest run score 0.20.
- Criteria graded from files: none (run deliverable files not supplied; all content items graded from saved responses).
- Run 1 first-break label: `method_shortcut` | evidence: cleaned the inputs properly and retained `WRITTEN_OFF_INACTIVE` cash and `RUNOFF-KEM` history, then modeled cash on tenure-since-first-tape plus `K=12` account residuals (`LUIK-MAAS` 10.80%, `CHAR-SAMB` 10.74% vs 14.40%, 14.46%), modeled cost on raw `CASE_REVIEW_UPDATE` counts omitting chronological handler transfers (`LEUV-BRAB` 7.48% vs 10.54%), and pooled 2024-2026 review logistic regression ignoring the mid-2025 lapse jump (`BRUG-KUST` 8.10%, `NAMU-ARDE` 8.23% vs 3.77%, 3.20%) | noticed deciding issue: no (missed all three core mechanisms).
- Run 2 first-break label: `method_shortcut` | evidence: cleaned inputs properly and kept `WRITTEN_OFF_INACTIVE` cash, then projected cash by summing 2026 monthly book rates (`LUIK-MAAS` 9.77%, `CHAR-SAMB` 9.60% vs 14.40%, 14.46%), fit 12 center-year NNLS using `reviews` plus `HND->BPN` only (double-counting handoffs and mismatching the 4.4x scale of `scheduled_panel_transfers_2027`, inflating `LEUV-BRAB` to 14.43% and all 7 books by +40% to +70%), and fit 2026-claims-only logistic regression on total age without splitting pre-break vs post-break exposure (`BRUG-KUST` 4.57%, `NAMU-ARDE` 4.32%, all 7 books above band) | noticed deciding issue: no on Step 1 (partially noticed transfers in Step 2 and 2026 lapse shift in Step 3, but used biased estimators on both).

## lost_points
### Run 1 (failed 80 points)
- Item 1 (15 pts, REC): recommended Retain `BRUG-KUST`, `GENT-LEIE`, `LEUV-BRAB`, `NAMU-ARDE` and Sell `ANTW-NOORD`, `CHAR-SAMB`, `LUIK-MAAS` (wrong on 5 of 7 books; response Recommendation and `01 Portfolio Decision` rows 7-13).
- Item 2 (15 pts, R1): reported `LUIK-MAAS` 10.80% and `CHAR-SAMB` 10.74% (K=24 sensitivity 10.97% and 11.01%), both far below [13.80%, 14.90%] and [13.85%, 14.95%] (`01 Portfolio Decision` rows 7-8).
- Item 4 (15 pts, R2): reported `LEUV-BRAB` cost 7.48% (below [10.15%, 10.90%]) and `GENT-LEIE` cost 2.62% (above [1.30%, 1.70%]) (`01 Portfolio Decision` rows 9, 11).
- Item 5 (10 pts, R2): 0 of 5 remaining books' servicing costs within band (`LUIK` 4.03%, `CHAR` 4.27%, `BRUG` 5.37%, `NAMU` 4.31%, `ANTW` 4.56%, all above upper bounds; `01 Portfolio Decision` rows 7-13).
- Item 6 (15 pts, R3): reported `BRUG-KUST` guarantee 8.10% (claims sensitivity 7.44%) and `NAMU-ARDE` 8.23%, both far above [3.48%, 4.40%] and [2.86%, 3.99%] (`01 Portfolio Decision` rows 12-13).
- Item 7 (10 pts, R3): 0 of 5 remaining books' guarantee recoveries within band (`LUIK` 3.49%, `CHAR` 3.17%, `GENT` 5.19%, `ANTW` 7.72%, `LEUV` 9.01%, all above upper bounds; `01 Portfolio Decision` rows 7-11).

### Run 2 (failed 90 points)
- Item 1 (15 pts, REC): recommended Retain `GENT-LEIE` only and Sell the other six books (wrong on `LUIK-MAAS` and `CHAR-SAMB`; response Recommendation and `05 Decision Model` rows 9-15).
- Item 2 (15 pts, R1): reported `LUIK-MAAS` 9.766% and `CHAR-SAMB` 9.596% (dynamic state sensitivity 11.129% and 11.915%), all below [13.80%, 14.90%] and [13.85%, 14.95%] (`05 Decision Model` rows 11, 14).
- Item 3 (10 pts, R1): 0 of 5 remaining books' unsecured cash within band (`ANTW` 6.656%, `GENT` 9.703%, `BRUG` 11.071%, `NAMU` 10.690%, `LEUV` 10.488%, all above upper bounds; `05 Decision Model` rows 9-15).
- Item 4 (15 pts, R2): reported `LEUV-BRAB` cost 14.431% (above [10.15%, 10.90%]) and `GENT-LEIE` cost 2.387% (above [1.30%, 1.70%]) (`05 Decision Model` rows 12-13).
- Item 5 (10 pts, R2): 0 of 5 remaining books' servicing costs within band (`LUIK` 5.449%, `CHAR` 5.936%, `BRUG` 6.285%, `NAMU` 5.615%, `ANTW` 5.421%, all far above upper bounds; `05 Decision Model` rows 9-15).
- Item 6 (15 pts, R3): reported `BRUG-KUST` guarantee 4.570% (above [3.48%, 4.40%]) and `NAMU-ARDE` 4.323% (above [2.86%, 3.99%]) (`05 Decision Model` rows 10, 15).
- Item 7 (10 pts, R3): 0 of 5 remaining books' guarantee recoveries within band (`LUIK` 3.331%, `CHAR` 3.123%, `GENT` 5.164%, `ANTW` 6.845%, `LEUV` 8.218%, all above upper bounds; `05 Decision Model` rows 9-14).

## must_fix
none

## improve
1. Thin cross-variant margin note on `BRUG-KUST` and `NAMU-ARDE`: every defensible variant keeps both portfolios on the Sell side of their hurdles (11.30% and 10.40%), but the worst-case cross-stream defensible combinations reach 10.63% to 10.87% on `BRUG-KUST` and 9.82% on `NAMU-ARDE`, leaving a gap smaller than twice the variant spread. Optional to note in the sensitivity sheet; not a blocker since zero defensible variants cross the hurdle.
2. Slightly widen the written bands in Supplementary Questions for `LUIK-MAAS` cash (down to 13.80%), `CHAR-SAMB` cash (down to 13.85%), and `ANTW-NOORD` cash (up to 6.25%) so a 2026-only empirical silence-duration fit (`13.84%` / `13.90%`) and alternative 8-bin edges (`6.24%`) sit squarely inside the written ranges too.
3. Optional clarity note in the Step-by-Step or Alternatives block explaining why `HND->BPN`-only transfers fail the GL driver F-test (`p=1.13e-14`) and schedule volume scale check (526 vs 1,973), and why 2026-only total-age guarantee logistic fits suffer pre-break exposure contamination (`p=5.9e-8`).

## reasoning
Every deciding figure, valid route, wrong approach, and 2026 validation metric in the author's written answer reproduces cleanly from the 16 shipped input files, with exact internal consistency across the seven portfolios and zero random steps. Determinism is pinned: all 21 alternatives tested in code (including all six methods used by Run 1 and Run 2, plus choice-point forks across scope, discounting, `RUNOFF-KEM`, filing lag, and agency pooling) either preserve the exact 7-book Retain/Sell call inside fair bands or are ruled out by explicit clauses in `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` and `BSK_Collections_Operations_Charter_2026.pdf`, data identities, or standard credit-risk, cost-accounting, and survival-analysis practice. The task rests on three genuinely independent, hard analytical steps feeding one unified Retain/Sell recommendation, with each step carrying 25% of the frozen rubric and no single item above 15%; both usable runs failed all three hard steps' deciding items via methodological shortcuts, scoring 0.20 (Run 1) and 0.10 (Run 2) for a mean of 0.15, well below the 0.50 difficulty bar.

## feedback
Your answer reproduces cleanly across all seven portfolios, every valid methodological variant preserves the same three-Retain, four-Sell recommendation, and all three independent analytical steps (silence-duration cash reactivation, shared-center activity cost deconvolution, and interval-censored credit-guarantee survival across the mid-2025 break) genuinely stumped both runs (mean score 0.15, with Run 1 at 0.20 and Run 2 at 0.10). There are no blocking issues; the optional notes under improve flag a thin cross-variant margin on BRUG-KUST and NAMU-ARDE (zero crossings) and minor band widening for 2026-only silence-duration variants.

**How your task was graded**

| # | Criterion | Points | Step | Run 1 | Run 2 |
|---|---|---|---|---|---|
| 1 | Recommends retaining LUIK-MAAS, CHAR-SAMB, and GENT-LEIE and selling ANTW-NOORD, LEUV-BRAB, BRUG-KUST, and NAMU-ARDE. | 15 | Rec | Fail | Fail |
| 2 | Reports 2027 unsecured cash collections for LUIK-MAAS (13.80% to 14.90% face) and CHAR-SAMB (13.85% to 14.95% face). | 15 | 1 | Fail | Fail |
| 3 | Reports at least 4 of 5 remaining books' 2027 unsecured cash within band (ANTW 5.70-6.25%, GENT 8.70-9.35%, BRUG 9.85-10.55%, NAMU 9.35-10.00%, LEUV 9.30-9.95%). | 10 | 1 | Pass | Fail |
| 4 | Reports 2027 direct servicing cost for LEUV-BRAB (10.15% to 10.90% face) and GENT-LEIE (1.30% to 1.70% face). | 15 | 2 | Fail | Fail |
| 5 | Reports at least 4 of 5 remaining books' 2027 servicing cost within band (LUIK 3.58-3.85%, CHAR 3.93-4.20%, BRUG 3.63-3.90%, NAMU 3.58-3.85%, ANTW 3.23-3.48%). | 10 | 2 | Fail | Fail |
| 6 | Reports 2027 credit-guarantee recovery for BRUG-KUST (3.48% to 4.40% face) and NAMU-ARDE (2.86% to 3.99% face). | 15 | 3 | Fail | Fail |
| 7 | Reports at least 4 of 5 remaining books' 2027 guarantee recovery within band (LUIK 2.98-3.24%, CHAR 2.82-3.04%, GENT 4.72-5.05%, ANTW 5.83-6.44%, LEUV 7.13-7.80%). | 10 | 3 | Fail | Fail |
| 8 | Uses the seven BINDING_2027 bids and Bid + 2.50 pp retain hurdles, excluding DRAFT_2026 bids and RUNOFF-KEM from 2027 sale scope. | 3 | Other | Pass | Pass |
| 9 | Reports the 31 Dec 2026 active valuation scope as 4,270 active accounts totaling EUR 32,152,275.22 face across seven regional portfolios. | 2 | Other | Pass | Pass |
| IF | Instruction following (5 items, 1 point each) | 5 | | 5/5 | 5/5 |
| | **Score** | 100 | | 0.20 | 0.10 |

Stumped both runs: items 1 (Rec), 2 (step 1), 4 and 5 (step 2), 6 and 7 (step 3).
Both runs got right: items 8 and 9 (Other), plus IF (5/5).

Routes: none (all checks passed; no must_fix items).
