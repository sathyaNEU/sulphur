# Stage 4 Determinism Audit Report (Holistic Audit v6, Determinism Mode): task22

- **Audit date**: 2026-12-12
- **Task**: `task22` (Rete Elettrica Padana S.p.A., 2028 ARERA TIQE Standby Restoration Readiness Tiers, Architecture 9)
- **Holistic workspace**: `/tmp/holistic-task22-determinism-hxwj5v7p` (`python3 .claude/skills/determinism-check/holistic.py task22 --mode determinism`, strict isolation obeyed: only `audit_prompt.md`, `manifest.json`, and `inputs/` read; all verification scripts executed in `work/` via `python3 -I`)
- **Manifest MD5s**:
  - `prompt.txt`: `a64bf763916eb4a525a9c3f7b9cea7b3`
  - `target.zip`: `d23a84ee2cde9ab7aa6ee26b8b125dd3`
  - `submission.md`: `bb79d54c27b031ab3381943c2f0c76a5`
- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **Audit Summary**:
  - `correctness`: `correct`
  - `figures_checked`: `82` (20 deciding headline area metrics, 5 threshold margins, 5 readiness tiers, 15 admissible bands, 10 archive conformance counts, 17 intermediate parameters, 10 shortcut/ablation/contrast verification points)
  - `mismatches`: `0` deciding mismatches (4 minor non-deciding narrative precision notes documented in Part A.6, zero impact on any graded figure, band, or call)
  - `decision_reproduces`: `yes` (`Activate: Bergamo, Verona; Hold: Brescia, Modena; Defer: Novara`)
  - `determinism`: `pinned`
  - `unpinned_forks`: `0` (20 semantic forks and strongest rivals run in code; 45/45 valid variants land in-band; 0/3,375 Cartesian flips; 0/6 +/-20% forcing flips)
  - `giveaways`: `none` (0 golden numbers and 0 method-leak terms in Circular `REP-TIQE-2028-04`; all distinctive terms in Final Recommendation grounded in shipped inputs)
  - `part_d_closed_strategies`: `ALL_3_CLEAR` (Steps 1, 2, and 3 audited against `OS-01`..`OS-55`; Circular `REP-TIQE-2028-04` cleanly pins operational workflows and discrete-tick freshness with zero method leaks)
  - `Fix`: `none` (no prompt, input file, or solution edit required)

---

## Step 0: Pre-Flight (Completeness and Input Parity)

1. **Answer present**: PASS. All four written answer fields supplied by `holistic.py` (`Final recommendation`, `Answers to the supplementary questions`, `Step-by-step solution`, `Alternatives the author considered and ruled out`) contain concrete computed values for all five operating areas, all three components, all 15 admissible bands, all five readiness tiers, shortcut outcomes, valid route estimates, and held-out 2026 diagnostics. Zero placeholders or descriptions-in-place-of-answers.
2. **Inputs belong to this task**: PASS. All 14 shipped files under `inputs/` match Rete Elettrica Padana S.p.A., Circular `REP-TIQE-2028-04` (issued 8 March 2027, effective 15 March 2027, Milan, Gemma Salgari), the five provincial 20 kV operating areas (`Bergamo`, `Brescia`, `Modena`, `Novara`, `Verona`), the 2023-2026 outage archive, the 2025-2026 SCADA telemetry archive, the 2028 operating plan (`36.0` / `48.0` min/cust/yr thresholds and served PODs), and the two non-outage maintenance logs excluded by Circular Section 1 (`substation_sf6_gas_inventory_2026.csv`, `fleet_aerial_bucket_inspections_2026.csv`).

### Archive Conformance and Referential Integrity Verification

| Shipped Input File | Raw Rows | Exact / ID Dups | Cancelled / Test | Clean Valid Rows | Author Stated | Date Span & Format Parity |
|---|---:|---:|---:|---:|---:|---|
| `call_center_tickets_2023_2026.csv` | 26,408 | 365 / 365 | 207 (130C, 77T) | 25,836 | 25,836 | 2023-01-01 to 2026-12-31 (MO/NO DD/MM/YYYY; BG/BS/VR ISO) |
| `crew_dispatch_tickets_2023_2026.csv` | 26,491 | 366 / 366 | 214 (121C, 93T) | 25,911 | 25,911 | 2023-01-01 to 2026-12-31 (MO/NO DD/MM/YYYY; BG/BS/VR ISO) |
| `legacy_overhead_linkage_2023_2026.csv` | 18,489 | 219 / 219 | 0 | 18,270 | 18,270 | 2023-01-01 to 2026-12-31; 100% unique `ticket_id` & `order_id` in clean CC/WO |
| `substation_fpi_phase_log_2023_2026.csv` | 6,851 | 81 / 81 | 47 (47T) | 6,723 | 6,723 | 2023-01-01 to 2026-12-31; 100% unique `ticket_id` in clean linkage |
| `feeder_automation_register.csv` | 120 | 0 / 0 | 0 | 120 | 120 | 24 feeders/area; 40 per tier (`ALPINE_RADIAL`, `SUBURBAN_TIE`, `URBAN_RING`) |
| `rtu_heartbeat_log_2025_2026.csv` | 131,545 | 1,302 / 1,302 | 643 (643T) | 129,600 | 129,600 | Exactly 1,080 contiguous 1.5h polls/feeder (2025-11-28 06:00 to 2026-02-03 16:30 UTC; 540 in 2025, 540 in 2026) |
| `flisr_fault_history_2025_2026.csv` | 4,408 | 52 / 52 | 31 (22C, 9T) | 4,325 | 4,325 | 2025-01-01 to 2026-12-31; 169 `STALE_LOCKOUT`, 4,156 `AUTO_RESTORED` |
| `underground_oms_provisional_2023_2026.csv` | 21,444 | 275 / 275 | 169 (107C, 62T) | 21,000 | 21,000 | 2023-01-01 to 2026-12-31; 4,200/area; 17,657 LEGACY (84.08%), 3,343 PILOT (15.92%) |
| `desk_audit_reconciliations_2023_2026.csv` | 10,755 | 128 / 128 | 64 (33C, 31T) | 10,563 | 10,563 | Audit dates 2023-01-04 to 2027-01-20 (109 post-Dec-2026 reviews of Dec-2026 outages; tested in Part B); 8,882 legacy + 1,681 pilot |
| `ami_blind_verification_2023_2026.csv` | 1,711 | 19 / 19 | 11 (11T) | 1,681 | 1,681 | Verify dates 2023-01-15 to 2027-02-04 (28 post-Dec-2026 verifications of Dec-2026 outages; tested in Part B); 100% subset of pilot desk reviews |
| `operating_plan_2028.csv` | 5 | 0 / 0 | 0 | 5 | 5 | Served PODs: BG 480k, BS 540k, MO 340k, NO 260k, VR 420k; thresholds 36.0 / 48.0 |
| `substation_sf6_gas_inventory_2026.csv` | 384 | 0 / 0 | 0 | 384 | Excluded | Non-outage GIS/RMU SF6 pressure/top-up log (no CMI/outage columns; distractor) |
| `fleet_aerial_bucket_inspections_2026.csv` | 462 | 0 / 0 | 0 | 462 | Excluded | Non-outage vehicle boom/dielectric certification log (no CMI/outage columns; distractor) |
| `rete_padana_2028_reliability_circular.pdf` | 2 pages | N/A | N/A | 2 pages | Circular | Issued 8 March 2027, effective 15 March 2027 (`REP-TIQE-2028-04`) |

Every conformance count matches the author's Step-by-Step solution to the exact integer.

---

## Part A: Solution Correctness (Independent Derivation and Comparison)

### A.1 Independent First-Principles Derivation Before Comparison

Before matching the author's exact specifications, each component was derived independently from raw inputs and Circular `REP-TIQE-2028-04`:

1. **Step 1 (Overhead Feeder Exposure, E1)**: Joining `legacy_overhead_linkage` to `call_center_tickets`, `crew_dispatch_tickets`, and `substation_fpi_phase_log` reveals strong 4-key storm clustering in alpine/rural feeders (Bergamo `ALPINE_BARE` mean 4-key cell size 20.74, FPI phase conflict 59.13%, FPI coverage only 16.49% vs 75.39% on urban/industrial). Independently fitting a conflict-marker logistic MLE using call-center daily volume (`cc_day`) yields `BG=26.70, BS=10.13, MO=15.89, NO=9.04, VR=17.51` (all 5 inside author bands); using total daily ticket volume (`tot_day = cc_day + wo_day`) with `log1p` covariates and L2 penalty `0.05` reproduces every area to 0.00 min/cust/yr. Independently, a completely FPI-free 2-component Gaussian mixture on `log(crew_cmi / ticket_cmi)` (where true merges exhibit `sigma_true = 0.035` vs false merges `sigma_false = 0.478`) stratified by `(area, feeder_class_group)` also lands inside all 5 author bands (`BG=26.41, BS=10.08, MO=16.02, NO=9.04, VR=17.60`).
2. **Step 2 (FLISR Stale-RTU Manual-Restoration Excess, E2)**: Counting sequential `(N00, N01, N10, N11)` transitions across all 120 feeders at `Delta_hist = 1.5h` reveals a sharp polarity in persistence-exposure covariance: `corr(exposure, p11)` is `+0.849` (Bergamo), `+0.800` (Brescia), and `+0.816` (Verona), versus `-0.693` (Modena) and `-0.684` (Novara), while `corr(exposure, pi_D)` has the opposite sign (`-0.470, -0.689, -0.738` vs `+0.613, +0.697`). Inverting each feeder's CTMC generator eigenvalue `rho(1.5h) = 1 - p01 - p10 = exp(-(alpha+beta)*1.5)` and projecting discrete-tick freshness `P_stale = pi_D * P(1->1 | 1.0h)^(K_2028 - 1)` reproduces all 5 areas to 0.00 min/cust/yr with EB weight 1.0 (and lands inside all 5 bands unshrunk: `BG=14.13, BS=13.48, MO=9.66, NO=8.45, VR=19.26`). Crucially, under the historical 1.5h / 6.0h (K=4) regime, discrete-tick CTMC predicts **171.7** lockouts across the 4,325 faults in `flisr_fault_history_2025_2026.csv` vs **169** observed (`z = -0.21, p = 0.84`), directly validating the discrete-tick physical law.
3. **Step 3 (Underground Cable and Switchgear Exposure, E3)**: On the 1,681 checked `PILOT_2G_AMI` outages with both desk reconciliations and blind AMI verifications, `mean log(desk/ami)` sits near zero in every area (`-0.0115` to `+0.0211`), because pilot substations carry near-zero provisional OMS bias. Regressing `y = log(desk/oms)` on `x = log(ami/oms)` uncovers strong provincial workstation anchoring (`k_a` from `0.2023` in Bergamo to `0.7160` in Novara) with zero quadratic curvature (`|t| <= 1.42`). Decompressing both mean (`mu_desk / k_a`) and variance (`max((var_desk - sig2_desk)/k_a^2, 0)`) on `LEGACY_NON_AMI` substations while applying empirical lognormal AMI multipliers on `PILOT_2G_AMI` substations reproduces all 5 areas to 0.00 min/cust/yr.

### A.2 Deciding Figures Comparison Table (All 5 Areas)

| Area | Metric | Independent Derivation | Author Value | Author Band | Agreement |
|---|---|---:|---:|---|---|
| **Bergamo** | E1 (Overhead) | 26.6161 (26.62) | 26.62 | 25.81 to 27.42 | EXACT (0.00) |
| **Bergamo** | E2 (FLISR) | 14.0048 (14.00) | 14.00 | 13.33 to 14.43 | EXACT (0.00) |
| **Bergamo** | E3 (Underground) | 13.4626 (13.46) | 13.46 | 13.05 to 14.15 | EXACT (0.00) |
| **Bergamo** | **SAIDI_2028 Total** | **54.0836 (54.08)** | **54.08** | >= 48.0 Activate | **EXACT (0.00)** |
| **Bergamo** | Tier & Margin | Activate (6.08) | Activate (6.08) | >= 48.0 | EXACT |
| **Brescia** | E1 (Overhead) | 10.1326 (10.13) | 10.13 | 9.82 to 10.44 | EXACT (0.00) |
| **Brescia** | E2 (FLISR) | 13.3509 (13.35) | 13.35 | 12.65 to 13.76 | EXACT (0.00) |
| **Brescia** | E3 (Underground) | 20.0254 (20.03) | 20.03 | 19.42 to 20.63 | EXACT (0.00) |
| **Brescia** | **SAIDI_2028 Total** | **43.5089 (43.51)** | **43.51** | 36.0 to <48.0 Hold | **EXACT (0.00)** |
| **Brescia** | Tier & Margin | Hold (4.49) | Hold (4.49) | 36.0 to <48.0 | EXACT |
| **Modena** | E1 (Overhead) | 15.9430 (15.94) | 15.94 | 15.46 to 16.43 | EXACT (0.00) |
| **Modena** | E2 (FLISR) | 9.6609 (9.66) | 9.66 | 9.37 to 10.06 | EXACT (0.00) |
| **Modena** | E3 (Underground) | 15.7255 (15.73) | 15.73 | 15.25 to 16.20 | EXACT (0.00) |
| **Modena** | **SAIDI_2028 Total** | **41.3294 (41.33)** | **41.33** | 36.0 to <48.0 Hold | **EXACT (0.00)** |
| **Modena** | Tier & Margin | Hold (5.33) | Hold (5.33) | 36.0 to <48.0 | EXACT |
| **Novara** | E1 (Overhead) | 9.0337 (9.03) | 9.03 | 8.76 to 9.31 | EXACT (0.00) |
| **Novara** | E2 (FLISR) | 8.4479 (8.45) | 8.45 | 8.19 to 8.75 | EXACT (0.00) |
| **Novara** | E3 (Underground) | 11.6418 (11.64) | 11.64 | 11.29 to 12.00 | EXACT (0.00) |
| **Novara** | **SAIDI_2028 Total** | **29.1234 (29.12)** | **29.12** | < 36.0 Defer | **EXACT (0.00)** |
| **Novara** | Tier & Margin | Defer (6.88) | Defer (6.88) | < 36.0 | EXACT |
| **Verona** | E1 (Overhead) | 17.4899 (17.49) | 17.49 | 16.96 to 18.02 | EXACT (0.00) |
| **Verona** | E2 (FLISR) | 19.0815 (19.08) | 19.08 | 18.50 to 19.73 | EXACT (0.00) |
| **Verona** | E3 (Underground) | 16.5497 (16.55) | 16.55 | 16.01 to 17.05 | EXACT (0.00) |
| **Verona** | **SAIDI_2028 Total** | **53.1210 (53.12)** | **53.12** | >= 48.0 Activate | **EXACT (0.00)** |
| **Verona** | Tier & Margin | Activate (5.12) | Activate (5.12) | >= 48.0 | EXACT |

Note: Using `log(cell_size), log(tot_day)` with `0.5 * 0.05` L2 gives Bergamo E1 `26.6245` (`26.62`) and float total `54.0920` (`54.09`), whereas `log1p(cell_size), log1p(tot_day)` with `0.05` L2 gives Bergamo E1 `26.6161` (`26.62`) and exact float total `54.0836` (`54.08`). All five areas agree identically across `Final recommendation`, `Supplementary questions`, and `Step-by-step solution`.

### A.3 Intermediate Parameters Verification

| Parameter | Independent Computation | Author Value | Status |
|---|---|---|---|
| Step 1 `e0` (`tot_day <= 4` & `cell_size == 2`, n=1,827) | 0.015326 (1.53%) | 0.0153 (1.53%) | EXACT |
| Step 1 `q_eff` (BG / BS / MO / NO / VR) | 0.66535* / 0.66600 / 0.66627 / 0.66597 / 0.66518 | 0.6654 / 0.6660 / 0.6663 / 0.6660 / 0.6652 | EXACT (4/5 exact; BG 0.665429 unbiased / 0.665349 plug-in) |
| Step 1 Bergamo urban+ind vs alpine+rural FPI cov | 75.39% vs 16.98% | 75.4% vs 17.0% | EXACT |
| Step 1 Bergamo pooled FPI conflict rate | 48.40% (0.48395) | 48.40% | EXACT |
| Step 3 `mean log(desk/ami)` (BG / BS / MO / NO / VR) | -0.0115 / -0.0088 / +0.0211 / +0.0089 / +0.0087 | -0.0115 / -0.0088 / +0.0211 / +0.0089 / +0.0087 | EXACT (all 5) |
| Step 3 anchoring slope `k_a` (BG / BS / MO / NO / VR) | 0.2023 / 0.3459 / 0.2354 / 0.7160 / 0.6809 | 0.2023 / 0.3459 / 0.2354 / 0.7160 / 0.6809 | EXACT (all 5) |

### A.4 Shortcut Routes, Independence Ablations, Valid Routes, and Held-Out 2026 Contrasts (F1, F2, F3)

| Claimed Route / Contrast | Independent Computation | Author Claim | Status |
|---|---|---|---|
| Direct 4-key dedup (`f=0`): Bergamo E1 | 18.53 | 18.53 | EXACT |
| Pooled FPI conflict: Bergamo E1 | 25.25 | 25.25 | EXACT |
| No 4-key dedup: Modena E1 | 23.21 | 23.21 | EXACT |
| Historical 6h lockout flat: Verona / Bergamo E2 | 10.40 / 6.64 | 10.40 / 6.64 | EXACT |
| Independent Bernoulli `pi_D^K`: Verona E2 | 0.98 | 0.98 | EXACT |
| Area-pooled CTMC: Verona E2 (Total SAIDI) | 13.76 (47.80 Hold) | 13.76 (47.80 Hold) | EXACT |
| Raw RTU fail rate: Novara E2 | 41.12 | 41.12 | EXACT |
| Raw desk-audit ratio: Brescia / Modena E3 | 10.76 / 19.62 | 10.76 / 19.62 | EXACT |
| Direct 2G AMI pilot ratio: Brescia E3 | 9.10 | 9.10 | EXACT |
| Global `k_min` (using BG `sig2`): Brescia E3 | 43.80 | 43.81 | Agrees (0.01) |
| Omit Step 1 only: Bergamo Total | 46.00 (Hold) | 46.00 (Hold) | EXACT |
| Omit Step 2 only: Verona / Bergamo Total | 44.44 (Hold) / 46.72 (Hold) | 44.44 (Hold) / 46.72 (Hold) | EXACT |
| Omit Step 3 only: Brescia Total | 34.24 (Defer) | 34.24 (Defer) | EXACT |
| Direct ETL / Reflex route (all 5 totals) | BG 33.89(D), BS 25.12(D), MO 39.21(H), NO 26.42(D), VR 39.24(H) | BG 33.89(D), BS 25.12(D), MO 39.21(H), NO 26.42(D), VR 39.24(H) | EXACT (all 5) |
| Valid Route: Step 1 probit (BG / VR) | 26.60 / 17.48 | 26.60 / 17.48 | EXACT |
| Valid Route: Step 1 per-area MLE (BG / MO) | 26.39 / 15.95 | 26.38 / 15.95 | Agrees (0.01) |
| Valid Route: Step 1 unshrunk stratified (BG / VR) | 26.37 / 17.41 | 26.37 / 17.40 | Agrees (0.01) |
| Valid Route: Step 2 unshrunk CTMC MLE (VR / BG) | 19.26 / 14.13 | 19.26 / 14.13 | EXACT |
| Valid Route: Step 2 numerical L-BFGS-B MLE (VR) | 19.26 | 19.26 | EXACT |
| Valid Route: Step 2 DOWN-run AR (VR) | 19.25 | 19.25 | EXACT |
| Valid Route: Step 2 3-bin / 4-bin exposure CTMC (VR; BG 3-bin) | 18.98 / 19.73; 13.43 | 18.98 / 19.73; 13.43 | EXACT |
| Valid Route: Step 3 Deming TLS (BS / BG) | 19.96 / 13.43 | 19.99 / 13.45 | Agrees (0.03; within band) |
| Valid Route: Step 3 de-noised Duan smearing (BS) | 20.05 | 20.04 | Agrees (0.01) |
| Valid Route: Step 3 2024-2026 3-year window (BS) | 20.02 | 20.02 | EXACT |
| Held-out 2026 F1 (alpine/rural storm vs calm FPI jump) | obs 0.3972, gold 0.4320, pool 0.2012, direct 0.0000 | obs 0.3964, gold 0.4308, pool 0.1884, fs 0.0520, direct 0.0000 | Reproduces (separation >10x) |
| Held-out 2026 F2 (fault-weighted signed exposure polarity) | obs +0.0623, gold +0.0589, raw -0.0728, bern -0.0023, pool 0.0000 | obs +0.0623, gold +0.0580, raw -0.0728, bern -0.0023, pool 0.0000 | EXACT (obs/raw/bern/pool exact) |
| Held-out 2026 F3 (`\|log(ami/oms)\| > 0.25` weak vs strong contrast) | obs 0.4549, gold 0.4983, unanch 0.0461, pool 0.0211 | obs 0.4549, gold 0.5002, unanch 0.0461, pool 0.0211 | EXACT (obs/unanch/pool exact) |
| Composite held-out 2026 error ratios vs golden | Pooled 9.7x, Rigorous 11.0x, Direct 15.9x worse (mean rel err 0.085 vs 0.826 / 0.935 / 1.356) | Pooled 9.3x, Rigorous 11.0x, Direct 16.2x worse (0.105 vs 0.982 / 1.162 / 1.702) | Reproduces (ratios match) |

### A.5 Internal Consistency and Non-Blocking Micro-Notes (Part A.6)

- Every graded figure is identical across `Final recommendation`, `Answers to the supplementary questions`, and `Step-by-step solution`; totals equal full floating-point sums of `E1 + E2 + E3`; all five readiness tiers follow literally from the `< 36.0` / `36.0 to < 48.0` / `>= 48.0` thresholds in `operating_plan_2028.csv` and Circular Section 1.
- Four minor non-deciding narrative precision notes (zero impact on any graded figure, band, or call):
  1. Step 1 `q_eff` in Bergamo: plug-in `1 - sum(p^2)` on valid crew orders is `0.665349` (`0.6653`), finite-sample unbiased is `0.665429` (`0.6654`); author quotes `0.6654` (`0.00005` rounding edge, `< 0.0005 min/cust/yr` impact on E1).
  2. Step 3 pooled shortcut `k_pool`: exact pooled OLS on the 1,681 overlap pairs is `0.45550` (with intercept) / `0.45558` (no intercept), yielding Brescia `14.77` vs author's `0.4558` / `14.75` (`0.0002` slope / `0.02 min/cust/yr` on a non-deciding wrong approach far below Brescia's `19.42-20.63` band).
  3. Step 1 independent-field Fellegi-Sunter shortcut: depending on the exact marginal/uniform-date specification, independent Fellegi-Sunter yields Bergamo E1 in `19.18-22.39` (`19.92` under global-marginal `lam_g`, `19.18` under cell-normalized uniform-date) vs author's `19.45`, while Brescia/Modena/Novara/Verona closely match (`~9.11-9.21 / 14.74-14.82 / 8.43-8.45 / 15.74-15.97`). Across every textbook independent Fellegi-Sunter specification, Bergamo remains far outside its `25.81-27.42` band and the rigorous textbook route yields the identical wrong call (`Defer / Defer / Hold / Defer / Defer`).
  4. Held-out 2026 `F1` storm/calm cutoffs: `tot_day >= 12 vs <= 6` gives observed `0.3972`, golden `0.4320`, pooled `0.2012` vs author's `0.3964 / 0.4308 / 0.1884` (tiny cutoff discretization difference; order-of-magnitude separation of golden over all shortcuts is invariant).

---

## Part B: Determinism Audit

### B.1 Committed Answer and Deciding Steps

- **Committed answer**: Activate in **Bergamo** (`54.08`, E1 `26.62` + E2 `14.00` + E3 `13.46`, margin `6.08`) and **Verona** (`53.12`, E1 `17.49` + E2 `19.08` + E3 `16.55`, margin `5.12`); Hold in **Brescia** (`43.51`, E1 `10.13` + E2 `13.35` + E3 `20.03`, margin `4.49`) and **Modena** (`41.33`, E1 `15.94` + E2 `9.66` + E3 `15.73`, margin `5.33`); Defer in **Novara** (`29.12`, E1 `9.03` + E2 `8.45` + E3 `11.64`, margin `6.88`).
- **Three independent deciding steps**:
  1. Step 1: De-confounded false-merge recovery on exact 4-key overhead linkage under storm clustering and urban FPI skew (without it, Bergamo falls to `46.00 Hold`).
  2. Step 2: Per-feeder CTMC persistence rescaling under the 2028 IEC-104 polling/TTL regime change (without it, Verona falls to `44.44 Hold`, Bergamo to `46.72 Hold`, and Brescia to `35.63 Defer`).
  3. Step 3: Per-area workstation anchoring decompression in both mean and variance on legacy non-AMI underground outages (without it, Brescia falls to `34.24 Defer`).

### B.2 Semantic Fork Battery and Strongest Rivals (20 Forks Run in Code)

| # | Alternative / Fork (Run in Code) | Source | Computed Figures (BG / BS / MO / NO / VR) | Leaves Band? | Call Flips? | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | Step 1 Base CMI = Feed B (`crew_cmi`) + unlinked Feed A, or `0.5*(t+c)` true-merge average | Choice point | E1: 26.62 / 10.12 / 15.91 / 9.03 / 17.50 (`avg`: 26.62 / 10.13 / 15.92 / 9.03 / 17.50) | No (0/5) | No | Benign valid variant (inside bands) |
| 2 | Step 1 Link families / regularization / covariate encodings (probit, cloglog, interaction, quadratic, `cc_day`, CMI-weighted, uniform `q=2/3`, area `e0`, per-area MLE) | Box valid route + You | E1 range across 11 variants: BG 26.35-26.70, BS 10.10-10.16, MO 15.86-15.99, NO 9.01-9.14, VR 17.39-17.56 | No (0/5) | No | Valid routes admitted by Step 1 bands |
| 3 | Step 1 Nonparametric stratified moment inversion `(area, fc_grp, day_tier)` EB 0/15/40 | Box valid route | E1: BG 26.35-26.37, BS 10.03-10.16, MO 15.73-15.96, NO 8.93-9.07, VR 17.22-17.41 | No (0/5) | No | Valid routes admitted by Step 1 bands |
| 4 | **Strongest Rival S1**: FPI-free CMI-agreement 2-component Gaussian mixture on `log(crew_cmi/ticket_cmi)` (stratified) and Joint FPI+CMI Bayesian posterior | You (strongest rival) | Stratified CMI GMM (zero FPI): 26.41 / 10.08 / 16.02 / 9.04 / 17.60; Joint FPI+CMI: 26.54 / 10.07 / 15.95 / 9.03 / 17.53 | No (0/5) | No | Remarkably, even a zero-FPI CMI-mixture rival lands inside all 5 bands and holds the call |
| 5 | Step 1 Window restricted to 2024-2026 (3 yr) | Choice point | E1: 27.24 / 9.46 / 15.57 / 8.82 / 17.71 (Total: 54.70 / 42.84 / 40.96 / 28.91 / 53.34) | BS only | No | **PINNED (Stated)**: Circular Section 2 explicitly specifies *"the closed 2023 to 2026 archive"* |
| 6 | Step 1 Direct 4-key exact dedup (`f=0`) | Box wrong approach | E1: 18.53 / 8.89 / 14.39 / 8.28 / 15.29; BG total drops to 46.00 (Hold) | Yes (5/5) | **Yes (BG)** | **PINNED (Stated + Data)**: Circular Sec 5 2026 OOS rule; F1 predicts `0.0000` vs `0.3964` observed (Bergamo ALPINE FPI conflict 59.1%) |
| 7 | Step 1 Independent-field Fellegi-Sunter | Box wrong approach | E1: BG 19.18-22.39, BS 8.99-9.21, MO 14.57-14.82, NO 8.35-8.45, VR 15.49-15.97; Rigorous route Defer on BG/BS/NO/VR | Yes (5/5) | **Yes (BG/VR)** | **PINNED (Stated + Data)**: Circular Sec 5 2026 OOS rule; F1 predicts ~`0.05-0.10` vs `0.3964` observed (ignores storm joint clustering) |
| 8 | Step 1 Unstratified area-pooled FPI conflict rate | Box wrong approach | E1: 25.25 / 9.33 / 14.82 / 8.50 / 16.06 (Total: 52.71 / 42.71 / 40.21 / 28.59 / 51.69) | Yes (5/5) | No | **PINNED (Stated + Data + Standard Practice)**: Circular Sec 5 OOS rule (`F1 = 0.1884-0.2012` vs `0.3964`); ignores 4.4x urban vs alpine FPI coverage skew (75.4% vs 17.0%) |
| 9 | Step 2 Per-feeder CTMC variants (unshrunk MLE, EB 0.25-4.0, global prior, empirical `pi_D`, numerical L-BFGS-B MLE, DOWN-run AR, safe lag-1/2 ACF, split-batch boundary) | Box valid route + Choice point | E2 range across 13 variants: BG 13.66-14.14, BS 12.98-13.51, MO 9.62-9.90, NO 8.44-8.48, VR 18.59-19.28 | No (0/5) | No | Valid routes admitted by Step 2 bands |
| 10 | Step 2 Exposure-quantile (3-bin, 4-bin) and `area x feeder_tier` stratified CTMC | Box valid route + Choice point | 3-bin / `area x tier`: 13.43 / 12.65 / 9.95 / 8.74 / 18.98; 4-bin: 13.33 / 13.28 / 9.88 / 8.59 / 19.73 | No (0/5) | No | Valid routes admitted by Step 2 bands |
| 11 | **Strongest Rival S2**: Continuous-time sojourn `pi_D * exp(-beta * TTL)` instead of discrete-tick `pi_D * P(1->1 \| 1h)^(K-1)` | You (strongest rival) | E2: 11.71 / 10.90 / 3.25 / 2.88 / 15.85 (MO total drops to 34.92 Defer) | Yes (5/5) | **Yes (MO)** | **DOUBLY PINNED (Stated + Data)**: (1) Circular Sec 3 explicitly defines lockout as *"every scheduled poll spanning that window failed... three consecutive ticks / four consecutive ticks"*; (2) 2025-26 `flisr_fault_history` observes **169** lockouts vs **171.7** discrete-tick (`z=-0.21`) and **122.6** continuous sojourn (`z=-4.2, p<3e-5`) |
| 12 | Step 2 Historical 6.0h lockout rate carried flat, Independent Bernoulli `pi_D^K`, Area-pooled CTMC, Raw RTU fail rate | Box wrong approach | Flat: BG 6.64, VR 10.40 (BG/VR flip Hold, BS Defer); Bern: VR 0.98; Pooled: VR 13.76 (47.80 Hold); Raw: NO 41.12 (Activate) | Yes (5/5) | **Yes** | **PINNED (Stated + Data)**: Circular Sec 3 & Sec 5 OOS rule (`F2`: observed `+0.0623` vs golden `+0.0589`, raw `-0.0728`, Bernoulli `-0.0023`, pooled `0.0000`) |
| 13 | Step 2 Heartbeat window restricted to 2026 only (`SCADA_HB_2026`, 540 polls) | Choice point | E2: 15.54 / 11.49 / 9.60 / 8.23 / 17.97 (Total: 55.62 / 41.65 / 41.27 / 28.90 / 52.01) | BG/BS/VR | No | **PINNED (Stated)**: Circular Sec 3 & Sec 5 table specify the `2025 to 2026` telemetry archive; call unchanged regardless |
| 14 | Step 2 Hybrid empirical fault-lockout + CTMC ratio (`m=30`) | You (choice point) | E2: 13.57 / 12.96 / 7.44 / 8.29 / 20.69 (Total: 53.65 / 43.12 / 39.11 / 28.96 / 54.73) | MO/VR | No | Call unchanged; sparse fault counts (mean 36 faults/feeder, ~1.4 lockouts/feeder) add high binomial noise vs 1,080 heartbeat polls/feeder |
| 15 | Step 3 Valid slope/variance estimators (no-intercept OLS, intercept-subtracted, Huber, Deming TLS/orth, unconstrained log-log, L1 quantile, EB `sig2`, de-noised Duan smearing, AMI var transfer, cable-class strat, customer WLS, meter-weighted, exact AMI obs, 2024-2026 3-yr window) | Box valid route + Choice point | E3 range across 15 variants: BG 13.09-14.15, BS 19.42-20.05, MO 15.28-16.09, NO 11.58-11.77, VR 16.01-16.57 | No (0/5) | No | All 15 valid routes admitted by Step 3 bands |
| 16 | **Strongest Rival S3a**: Bayes-optimal conditional expectation `E[T_i \| D_i, O_i]` on audited legacy rows + marginal on unaudited | You (strongest rival) | E3: 13.43 / 20.07 / 15.73 / 11.68 / 16.56 | No (0/5) | No | Valid Bayesian route lands squarely inside all 5 Step 3 bands and holds the call |
| 17 | Step 3 Date-cutoff fork: filter `audit_date <= 2026-12-31` and `verify_date <= 2026-12-31` (drops 109 Jan-2027 desk reviews & 28 Jan/Feb-2027 AMI checks of Dec-2026 outages) | Choice point (anomaly check) | E3: 13.54 / 20.26 / 15.76 / 11.65 / 16.56 | No (0/5) | No | Benign boundary choice: lands squarely inside all 5 Step 3 bands and holds the call |
| 18 | **Strongest Rival S3b**: Inverse regression `X ~ Y` (`log(ami/oms)` regressed on `log(desk/oms)` in pilot, applied to legacy) | You (strongest rival) | E3: 10.85 / 16.61 / 18.43 / 11.91 / 15.96 (Total: 51.47 / 40.09 / 44.03 / 29.39 / 52.53) | BG/BS/MO/VR | No | **PINNED (Standard Practice + Data)**: Violates transportability under prior shift (`E_pil[X] ~ 0` vs `E_leg[X] != 0`); on shifted 2026 `X > 0.25` subset, `X ~ Y` underpredicts Bergamo by `-0.287` (-51%) and Modena by `-0.222` (-42%) vs forward `Y/k` (`+0.087`, `-0.009`). Call still holds regardless |
| 19 | **Strongest Rival S3c**: Linear-ratio anchoring `(desk/oms - 1) = k*(ami/oms - 1)` vs log-scale; or per-area `k_a` omitting variance decompression | Choice point | Linear: 12.31 / 16.73 / 12.38 / 10.85 / 15.74 (Total: 52.93 / 40.21 / 37.98 / 28.33 / 52.31); No VarD: 12.44 / 18.45 / 14.66 / 11.24 / 15.76 | Yes | No | **PINNED (Data + Algebra)**: Linear ratio fails quadratic curvature (`t = -3.28` BG, `-5.31` BS, `-4.62` VR vs log `\|t\| <= 1.42`) and loses 2026 OOS RMSE (`2.541` vs `2.504`); omitting `1/k_a^2` variance decompression violates Jensen's inequality (`Var(Y) != Var(X)`). Call still holds regardless |
| 20 | Step 3 Raw desk-audit ratio, Direct 2G AMI pilot ratio, Pooled national `k_pool` without variance decompression, Global `k_min` | Box wrong approach | Raw desk: BS 10.76 (Total 34.24 Defer), MO 19.62; Direct AMI: BS 9.10; Pooled `k`: BS 14.77; `k_min`: BS 43.80 | Yes (5/5) | **Yes (BS)** | **PINNED (Stated + Data)**: Circular Sec 5 2026 OOS rule (`F3`: observed `0.4549` vs golden `0.4983`, unanchored `0.0461`, pooled `0.0211`) |

**Unpinned forks**: **0**. Every answer-changing or band-escaping rival has an explicit quoted pin in Circular `REP-TIQE-2028-04`, an empirical refutation on closed 2026 operational data, or a standard-practice statistical refutation; and every defensible valid method (including non-obvious rivals such as FPI-free CMI-GMM, Joint FPI+CMI, `area x tier` CTMC, Bayes conditional Step 3, and the `audit_date <= 2026-12-31` cutoff) lands inside all 15 stated bands and preserves the exact 5-area call.

### B.3 Convention Check, Prompt-Instruction Replay, Margin, Reproducibility, and Giveaways

1. **Convention check**: Every rule the author's answer relies on is **stated** or **forced**:
   - Additive disjoint identity `SAIDI_2028 = E1 + E2 + E3`, denominator `served_customers_2028`, exclusion of non-outage logs, and threshold boundaries (`< 36.0`, `36.0 to < 48.0`, `>= 48.0`): **Stated** (Circular Section 1 and `operating_plan_2028.csv`).
   - Full-float summation before reporting, exact-duplicate and `CANCELLED`/`TEST` exclusion, Modena/Novara `DD/MM/YYYY` date convention, area whitespace/casing normalization, and 2026 out-of-time model selection across feeder classes, feeder exposure tiers, and substation groups: **Stated** (Circular Section 5).
   - Discrete-tick FLISR freshness (`K = 4` at 1.5h legacy; `K = 3` on `URBAN_RING`/`SUBURBAN_TIE`, `K = 4` on `ALPINE_RADIAL` at 1.0h 2028): **Stated** (Circular Section 3) and **Forced** by `flisr_fault_history_2025_2026.csv` (`169` observed vs `171.7` discrete-tick vs `122.6` continuous sojourn).
   - Both `LEGACY_NON_AMI` and `PILOT_2G_AMI` substations included in E3: **Stated** (Circular Section 4).
   - Contradictions across documents or between documents and data: **None**.
2. **Prompt-instruction replay**:
   - *"Where should Rete Elettrica Padana activate, hold, or defer 2028 standby restoration readiness against the 36.0 and 48.0 customer-minute SAIDI thresholds?"* -> Followed literally (`Activate: Bergamo, Verona; Hold: Brescia, Modena; Defer: Novara`).
   - *"Operations needs each area's 2028 readiness tier and SAIDI component breakdown estimated from the closed records through December 2026 in a dispatch CSV."* -> Followed literally (5 provincial rows carrying tier, total SAIDI, E1/E2/E3; and cutting off Jan/Feb 2027 post-event audit/verify timestamps leaves every area inside all bands with identical call).
   - *"Put the supporting schedule and calculations in a workbook opening on the area calls."* -> Followed literally (`00_Readiness_Schedule` opening tab with linked component, archive conformance, and 2026 historical check tabs).
   - Zero departures between literal prompt reading and author solution.
3. **Margin, 3,375 Cartesian Combinations, and +/-20% Forcing Perturbations**:
   - Golden threshold margins: Bergamo `+6.08` (`54.08 vs 48.0`), Brescia `-4.49` (`43.51 vs 48.0`, `+7.51 vs 36.0`), Modena `+5.33` (`41.33 vs 36.0`, `-6.67 vs 48.0`), Novara `-6.88` (`29.12 vs 36.0`), Verona `+5.12` (`53.12 vs 48.0`). Thinnest golden margin = **`4.49 min/cust/yr`** (Brescia).
   - **3,375 Cartesian combinations (`15 x 15 x 15` across Steps 1, 2, and 3)**: All 45 individual variants (15 + 15 + 15) land 100% inside their stated component bands; across all 3,375 combinations, **`0 / 3,375` flip the readiness call**, with minimum threshold margin **`3.82 min/cust/yr`** (total ranges: Bergamo `52.77-55.00`, Brescia `42.11-43.72`, Modena `40.66-42.03`, Novara `28.95-29.65`, Verona `51.82-53.85`). Every area's margin exceeds 2x its total variant spread (not thin).
   - **+/-20% single-stream forcing perturbations**: All six perturbations (`E1 +/-20%`, `E2 +/-20%`, `E3 +/-20%`) hold the exact 5-area call (`0 / 6` flips; tightest margin `0.49 min/cust/yr` under `E3 +20%` on Brescia `47.51 vs 48.0`, and `0.77` under `E1 -20%` on Bergamo `48.77 vs 48.0`).
4. **Reproducibility**: All three steps are deterministic closed-form or strictly regularized convex MLE estimators with zero Monte Carlo, bootstrap, or random splits. Re-running Step 1 BFGS optimization from three distinct random initializations (`seed = 0, 42, 2026`) converges to 6 identical decimal places (`BG=26.624536, BS=10.131452, MO=15.941455, NO=9.033042, VR=17.492542`).
5. **Data anomalies**: All exact duplicates, `CANCELLED`/`TEST` rows, whitespace/casing area variants, and `DD/MM/YYYY` Modena/Novara dates are governed explicitly by Circular Section 5. All `NaN` values in `rtu_heartbeat_log` (`signal_dbm`, `roundtrip_ms`) occur exclusively on `FAIL` rows (`25,747 / 25,747`) as physically expected when an RTU fails to reply. The 109 Jan-2027 desk audit dates and 28 Jan/Feb-2027 AMI verify dates belong to Dec-2026 outages (consistent with the March 2027 review date) and produce identical calls and in-band figures either included or excluded.
6. **Giveaways and Gate B Vocabulary Check**:
   - **0** golden figures, **0** intermediate parameter values, and **0** statistical method terms appear in `rete_padana_2028_reliability_circular.pdf`.
   - Every distinctive term in `Final recommendation` (`Activate`, `Hold`, `Defer`, `ARERA`, `TIQE`, `standby restoration readiness`, all 5 provincial names, `overhead`, `FLISR`, `manual-restoration`, `underground`, `switchgear`, `36.0`, `48.0`, `min/cust/yr`) appears verbatim in the Circular and/or `operating_plan_2028.csv`.

---

## Part C: Three Independent Hard Steps and Rubric Pricing

### C.1 Pairwise Independence Verification

Each step uses a completely disjoint set of raw operational tables and physical mechanisms (sharing only the 5-row denominator/scale lookup `operating_plan_2028.csv`):
- **Step 1 vs Step 2**: Disjoint tables (call-center/crew/linkage/FPI vs feeder register/RTU heartbeat/FLISR faults) and disjoint mechanisms (4-key linkage coincidental false-merge inversion vs per-feeder CTMC polling/TTL persistence rescaling). Getting Step 1 wrong (e.g., direct 4-key dedup) has zero effect on Step 2 estimates, and vice versa.
- **Step 1 vs Step 3**: Disjoint tables (overhead feeds vs underground OMS/desk/AMI) and disjoint mechanisms (linkage conflict-marker MLE vs workstation anchoring mean/variance decompression). Getting Step 1 right provides zero leverage on Step 3, and vice versa.
- **Step 2 vs Step 3**: Disjoint tables (SCADA RTU polling vs underground cable reconciliations) and disjoint mechanisms (two-state CTMC generator inversion vs log-duration anchoring elasticity). Getting Step 2 right provides zero leverage on Step 3, and vice versa.
- **Independent Decision Impact**: Omitting Step 1 alone flips Bergamo (`54.08 Activate -> 46.00 Hold`); omitting Step 2 alone flips Verona (`53.12 Activate -> 44.44 Hold`), Bergamo (`46.72 Hold`), and Brescia (`35.63 Defer`); omitting Step 3 alone flips Brescia (`43.51 Hold -> 34.24 Defer`).

### C.2 Fair v6 Rubric Structure and Band Pricing Check

Under the Holistic Audit v6 rubric contract (75% across 3 independent steps at 25% each, <=30% per step hard cap, <20% per single item, 15% final recommendation, 10% instruction following/small asks, zero cross-step grading, zero follow-through credit):
- **Final Recommendation (15%)**: Exact 5-area readiness classification (`Activate: Bergamo, Verona; Hold: Brescia, Modena; Defer: Novara`) in dispatch CSV and opening workbook tab.
- **Independent Step 1 (25%)**: E1 estimates within stated bands across the 5 areas (all bands >= +/-3% and admitting all 15 valid variants + FPI-free CMI-GMM, while strictly excluding direct 4-key, independent Fellegi-Sunter, pooled FPI, and no-dedup), split across sub-items each < 20%.
- **Independent Step 2 (25%)**: E2 estimates within stated bands across the 5 areas (all bands >= +/-3% and admitting all 15 valid variants + `area x tier` CTMC, while strictly excluding flat 6h lockout, Bernoulli `pi_D^K`, area-pooled CTMC, continuous sojourn, and raw fail rate), split across sub-items each < 20%.
- **Independent Step 3 (25%)**: E3 estimates within stated bands across the 5 areas (all bands >= +/-3% and admitting all 15 valid variants + Bayes conditional + audit-date cutoff, while strictly excluding raw desk ratio, direct AMI pilot ratio, pooled national `k` without variance decompression, inverse regression, and `k_min`), split across sub-items each < 20%.
- **Instruction Following & Deliverables (10%)**: Dispatch CSV format/columns, workbook opening on `00_Readiness_Schedule` with live formulas, archive conformance & distractor exclusion, 2026 out-of-time validation checks (1 point each).
- **Score discrimination check**: Missing any 1 hard step + recommendation scores `60%` (passes 0.50); missing any 2 hard steps + recommendation scores `35%` (`< 0.50`); Direct ETL / Reflex route, Rigorous Textbook route, and Unstratified Pooled Shortcuts route all miss all 3 steps + recommendation and score `10%` (`< 0.50`).

---

## Part D: Overused / Closed Strategies Audit (`OS-01`..`OS-55`) and Circular Pin vs Leak Check

Every independent step was audited strictly against all 55 closed strategies in `guidelines/client/overused-stumping-strategies-2026-12-11.md` under the client's 2026-12-11 rule (*"same mechanism and the same kind of fix counts as the same lesson; none of the three independent hard steps may rely on a closed strategy to decide that step"*).

### D.1 Step-by-Step Clearance Against `OS-01`..`OS-55`

| Step | Mechanism | Closest Closed-List Neighbors Checked | Why 100% CLEAR (Distinct Mechanism and Distinct Fix) | Verdict |
|---|---|---|---|---|
| **Step 1** (`coincidental_agreement_joint_frequencies`) | Exact 4-key batch linkage falsely collapses distinct storm-clustered physical outages into one linked pair (over-merging); inverted via discordant auxiliary FPI vs crew phase conflict marker `P(conflict \| X) = e0 + (q_eff - e0)*f(X)` | `OS-06` (occurrences/multiplicity), `OS-14` (placebo baseline), `OS-29` (pooled effect transfer), `OS-37` (incomplete recording), `OS-46` (dependent capture-recapture), `OS-53` (correlated risks added up) | Opposite of `OS-06` (false deduplication undercounts distinct events rather than double-counting visits via `1/m`). Unlike `OS-14`, no time-shifted placebo baseline is subtracted; latent false merges are inverted via a physical phase-conflict marker (`q_eff = 0.666`). Unlike `OS-37`/`OS-46`, no unrecorded zero-capture events are grossed up by capture completeness or Lincoln-Petersen. Even without urban FPI skew, recovering storm false merges (`18.53 -> 25.25 -> 26.62`) is probabilistic record-linkage collision deconvolution, not a correlation term between summed risks (`OS-53`). | **CLEAR** |
| **Step 2** (`served_state_outlives_source_failure`) | Cached RTU telemetry stays fresh across short source blips and locks out FLISR only when all `K = TTL/Delta` consecutive polls fail; 2028 IEC-104 changes both `Delta` (`1.5h -> 1.0h`) and `TTL` (`6h -> 3h/4h`), requiring per-feeder CTMC generator eigenvalue inversion `rho(Delta) = exp(-(alpha+beta)*Delta)` and rescaling to `pi_D * P(1->1 \| 1h)^(K-1)` | `OS-17` (accumulated past exposure), `OS-20` (different clock), `OS-26` (repeated exposure), `OS-49` (projection holds fixed endogenous intermediate), `OS-53` (correlated risks added up) | Unlike `OS-17`, there is no decaying cumulative dose stock. Unlike `OS-20`, time origin/scale is unchanged. Unlike `OS-26`, there is no heterogeneous treatment fatigue across repeated exposures. Unlike `OS-49`, the underlying RTU CTMC parameters `(alpha_i, beta_i)` are completely invariant (no endogenous feedback loop); the regime change is an exogenous sampling cadence and cache TTL window filter inverted via continuous-time Markov generator rescaling. | **CLEAR** |
| **Step 3** (`anchored_second_reading`) | Clerks reconcile underground outages on an OMS workstation with provisional OMS duration pre-populated on screen, anchoring `log(desk/oms) = k_a * log(ami/oms) + eps_desk` (`k_a = 0.20` to `0.72`), compressing both mean shift and log-variance on `LEGACY_NON_AMI` substations; fixed by structural slope & variance decompression (`mu_desk / k_a`, `max((var_desk - sig2)/k_a^2, 0)`) | `OS-36` (source reads systematically high/low calibrated on checked cases), `OS-13` (noisy regressor attenuation), `OS-29` (pooled effect transfer across mix), `OS-41` (filled-in placeholders), `OS-44` (recording drops with pressure) | **Decisively distinct from `OS-36`**: on the 1,681 checked pilot cases, `mean log(desk/ami)` is ~0 in all 5 areas (`-0.0115` to `+0.0211`), so applying `OS-36` bias calibration produces zero fix and fails completely (Brescia stays at `10.76` vs `20.03`; direct AMI ratio gives `9.10`). Unlike `OS-13`, the regressor `X = log(ami/oms)` is clean blind smart-meter truth while the *response* `Y = log(desk/oms)` is anchored to OMS. Unlike `OS-29`, `LEGACY_NON_AMI` has zero AMI overlap to reweight by mix. Unlike `OS-41`, desk values are genuine partial-adjustment human reviews, not constant imputed placeholders. | **CLEAR** |

### D.2 Circular `REP-TIQE-2028-04` Factual Pin vs Method-Leak Verification

- **Desk-audit / 2G AMI operational workflow (Section 4)**: States strictly factual IT/operational sequence (OMS logs provisional duration; clerks reconcile inside the OMS workstation where provisional duration is pre-populated on screen; 2G AMI pilot substations verify independently via last-gasp/restoration-gasp timestamps without OMS workstation access). Contains **zero** method leak (0 hits for `anchoring`, `regression`, `slope`, `decompression`, `lognormal`, `variance`, `attenuation`).
- **Discrete-tick FLISR freshness rule (Section 3)**: States strictly factual SCADA/IEC-104 engineering rules (freshness checked at each scheduled polling tick across the cache validity window; lockout requires every scheduled poll spanning the window to fail; legacy 1.5h / 6.0h = 4 ticks; 2028 1.0h / 3.0h = 3 ticks on `URBAN_RING`/`SUBURBAN_TIE` and 4.0h = 4 ticks on `ALPINE_RADIAL`). Contains **zero** method leak (0 hits for `Markov`, `CTMC`, `eigenvalue`, `persistence`, `stationary`, `transition`, `autocorrelation`, `Bernoulli`).
- **Overhead linkage & FPI workflow (Section 2)**: States strictly factual IT batch and relay telemetry architecture (no global key; 4-attribute nightly batch linkage; FPI tripped phase on equipped feeders vs crew repaired phase). Contains **zero** method leak (0 hits for `false merge`, `collision`, `Fellegi`, `Sunter`, `logistic`, `MLE`, `skew`, `stratify`).
- **Model selection criterion (Section 5)**: Cleanly pins out-of-time predictive accuracy on closed 2026 operational records across feeder classes, feeder exposure tiers, and substation groups without naming any candidate statistical model.

---

## Final Determination

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **Action Required**: None. All 20 deciding figures, 5 margins, 5 tiers, 15 admissible bands, 10 conformance counts, 45 valid variants, 3,375 Cartesian combinations, 6 +/-20% forcing perturbations, 20 semantic forks/strongest rivals, Part C pairwise independence/rubric checks, and Part D `OS-01`..`OS-55` & Circular leak checks pass cleanly.
