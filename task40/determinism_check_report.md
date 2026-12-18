# Determinism Audit Report: task40 (Stage 4 Confirmation Pass 2)

- **Verdict:** DETERMINISTIC
- **Disposition:** APPROVE
- **Audit Mode:** Holistic Audit v6 (`holistic.py task40 --mode determinism`, Step 0 + Part A + Part B + Gates A to E)
- **Audit Workspace:** `/tmp/holistic-task40-determinism-e7plbbag` (`17` shipped input files under `inputs/`)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `f752f1f82a3318d505d523236e07c36d`
  - `target.zip`: `0b2e876b255fe6d545bf1e3b695ecd74`
  - `submission.md`: `adf338f5564f1b2d67b9424c52ef1228`

## Audit Summary Lines

- **correctness:** `correct`
- **figures_checked:** `16` deciding/committed figures (milestone quarter, Q1-Q4 ARR trajectory, honest range, `B0`, `B0_ent`, `overlap`, Q1-Q4 `N_contracted`, Q1-Q4 `R_net`), `5` valid alternative routes, and `7` shortcut/wrong-approach claims across Steps 1 to 3 and Combine.
- **mismatches:** `none` (every committed figure, intermediate sub-total, valid route, and Step 1 / Step 2 / Combine shortcut reproduces identically from the updated 17 input files; unconstrained interval No-cure Weibull PH gives `jump = +20.66 pp` and `R_net = 0.9515 / 0.8960 / 0.8685 / 0.8403` vs author's `+20.05 pp` and `0.9509 / 0.8948 / 0.8669 / 0.8384`, an immaterial 0.0006 to 0.0019 shortcut-parameterization difference at `k = 0.573` vs `k = 0.59` that leaves the refutation and `2027-Q3` call unchanged).
- **decision_reproduces:** `true` (`2027-Q3`, projected quarter-end Recognized Contracted Net ARR `GBP 43.22M`, honest range `GBP 42.95M to GBP 43.34M`, clearing `GBP 42.00M` by `GBP 1.22M`, with `2027-Q2` at `GBP 38.71M`, `GBP 3.29M` below milestone).
- **determinism:** `pinned`
- **unpinned_forks:** `none`
- **giveaways:** `none` (zero hits for decisive figures, call, model names, or planted-contest keywords across all shipped documents and data files).

---

## Step 0: Pre-flight and Policy Guardrails

1. **Answer completeness:** Final Recommendation, Supplementary Questions (both named deliverables plus all 11 quantitative answers with bands), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (`5` valid routes + `2` tempting wrong approaches) are all present with computed values.
2. **Input alignment:** All 17 shipped files belong to Alderbrook Systems Ltd / RelayOps as of 31 December 2026 (`FY2027` Series C Tranche B `GBP 42.00M` covenant). Zero post-setting leaks (`billing_ledger_2024_2026.csv` max invoice date `2026-12-26`; `bank_ar_settlements_2026.csv` max settlement date `2026-12-30`; `implementation_provisioning_log_2024_2026.csv` max live date `2026-12-29`; `subscription_renewals_2024_2026.csv` through `2026-Q4`; `workspace_usage_snapshots_2024_2026.tsv` through `2026-Q4`; both distractors end in Dec 2026).
3. **Zero template closeout (2026-12-13 audit):** Confirmed clean. `submission.md` uses plain domain reasoning throughout, with zero generator boilerplate (`F1/F2/F3`, "drop-one lattice", "Cartesian method grid", or "0/N flips") and zero wording discrepancies across answer blocks.
4. **Zero planted model-selection contests (2026-12-17 policy):** Confirmed clean. Neither `series_c_covenant_and_arr_memo.pdf`, `enterprise_order_form_terms_extract.pdf`, `billing_v2_migration_engineering_notice.txt`, nor `revops_q4_2026_closeout_notes.eml` prescribes a holdout RMSE, MAPE, Brier, deviance, BIC, or cross-validation contest. Step 3's Mixture-Cure specification is grounded in the observable 2024-2026 Gate-3 minus Gate-1 screening survival jump (`+27.84 pp` observed) and standard survival-analysis treatment of latent cure/embeddedness heterogeneity on unscreened first-time 36-month renewal walls.
5. **Real-world mirroring and mixed step kinds (2026-12-17 audit):** Confirmed clean. The 17-file pack mirrors a unified UK B2B SaaS operational system with exact org-level cross-table cash conservation (`GBP 8,945,178.29` to within `3.6e-12` across all `3,106` cash-paying accounts), organic multi-entity corporate hierarchies, realistic legal side letters, deployment logs, daily API logs, and two unlabelled distractors (`relayops_webinar_pipeline_2026.csv`, `engineering_sprint_velocity_2026.csv`). The three independent steps use genuinely distinct step kinds: Step 1 is multi-ledger financial/cash reconciliation, Step 2 is legal-contractual parsing plus operational queueing regression and capped burst aggregation, and Step 3 is latent survival/retention modeling (at most one model/estimator choice step).

---

## Part A: Independent Derivation and Verification Against Updated Inputs

All figures below were derived from scratch in `/tmp/holistic-task40-determinism-e7plbbag/work/` using `python3 -I` on the updated 17 input files (`target.zip` MD5 `0b2e876b255fe6d545bf1e3b695ecd74`) before comparing to `submission.md`.

### Verification of Updated Files in `inputs/`

1. **`crm_account_hierarchy_2026.csv` (`3,847` rows: `3,180` active, `667` churned):**
   - Shuffled row order has zero effect on any join or calculation.
   - Standalone multi-entity Enterprise groups (`43` groups, `73` active cash-paying subsidiaries, all on `v2_core`) now carry populated `parent_msa_seat_pool_cap` values (and `56` of `73` share `sso_domain_hash` with their parent), so naive shortcuts filtering on `parent_msa_seat_pool_cap.notna()` or `same_sso_hash` fail, while every standalone group's combined active seats exceed `parent_msa_seat_pool_cap` (`min ratio = 1.063`, `mean = 2.126`) and every one of the `73` standalone subsidiaries settles 100% of its Q4 invoices independently in `bank_ar_settlements_2026.csv`.
   - The `74` consolidated parent-subsidiary shadow shells (`44` corporate groups) now carry stale `next_renewal_quarter` values (`2027-Q1: 20`, `2027-Q2: 21`, `2027-Q3: 4`, `2027-Q4: 18`, `2028-Q1+: 11`), eliminating any missing-value tell.
   - All three substantive criteria pinned by `series_c_covenant_and_arr_memo.pdf` Section 2.1 (`billing_system == 'v1_legacy'`, corporate group `sum(active_seats) <= parent_msa_seat_pool_cap` with `ratio in [0.838, 0.869]`, and `GBP 0.00` separate Q4 cash settlement in `bank_ar_settlements_2026.csv`) select the exact same `74` shadow shells with zero ambiguity.
2. **Cleaned governing documents (`billing_v2_migration_engineering_notice.txt`, `revops_q4_2026_closeout_notes.eml`, `series_c_covenant_and_arr_memo.pdf`, `enterprise_order_form_terms_extract.pdf`):**
   - Every semantic fork remains explicitly pinned without leaking methodology or figures:
     - Reporting as-of baseline (`31 December 2026`), currency (`GBP`), segment scope (`Enterprise, Growth, Core`), threshold (`GBP 42.00M`), fallback (`No FY2027 Trigger`), and Combine identity `ARR(q) = B0 * R_net(q) + N_contracted(q)`: `series_c_covenant_and_arr_memo.pdf` Section 1 and summary table.
     - Consolidated shadow-shell exclusion vs standalone subsidiary retention: `series_c_covenant_and_arr_memo.pdf` Section 2.1 and `billing_v2_migration_engineering_notice.txt` Sections 1 to 2.
     - One-time P1 SLA outage credits excluded from reducing Contracted Recurring ARR: `series_c_covenant_and_arr_memo.pdf` Section 2.2 and `cluster_outage_incident_log_2026.json` (`INC-2026-1114`, `uk-man-02`, `2026-11-18` to `2026-11-26`).
     - Partial-period expansion proration annualization (`billed_stub / days_covered * 365`) and full-quarter annualization (`4x`): `series_c_covenant_and_arr_memo.pdf` Section 2.3.
     - Bundled non-recurring PS SSP carve-out `(headline_tcv - ps_fee_ssp) / contract_term_years`: `series_c_covenant_and_arr_memo.pdf` Section 3.1 and `enterprise_order_form_terms_extract.pdf` Section 1.
     - Unwaived 90-day break-clause exclusion (`notice_deadline_date > 2026-12-31` excluded; `<= 2026-12-31` without termination notice included): `series_c_covenant_and_arr_memo.pdf` Section 3.2 and `enterprise_order_form_terms_extract.pdf` Section 2.
     - Production-live provisioning recognition trigger across the 3 architectures and planned FY2027 queue depths (`46 / 44 / 34 / 28`): `series_c_covenant_and_arr_memo.pdf` Section 3.3, `enterprise_order_form_terms_extract.pdf` Section 3, and `revops_q4_2026_closeout_notes.eml`.
     - API ratchet rules (`COMMIT_RATCHET` only, `FLEX_CAP` excluded, `production` only, Oct-Dec 2026 window, daily burst-waiver cap, 3-month sustained minimum, `>= 1.15 * prior_floor` trigger, `max(prior_floor, 0.80 * sustained_min)` reset, FY2027 anniversary quarter recognition): `series_c_covenant_and_arr_memo.pdf` Section 3.4 and `enterprise_order_form_terms_extract.pdf` Section 4.
     - Cumulative ARR-weighted `R_net(q)` definition (`1.0000` for renewals after quarter `q`, expected survival and post-renewal ARR change for 12m/24m/36m gates on or before quarter `q`): `series_c_covenant_and_arr_memo.pdf` Section 4.

### Deciding Figures Comparison Table

| Deciding Figure | Derived Value (Code) | Author Written Value | Author Band | Agreement |
|---|---|---|---|---|
| Milestone Crossing Quarter | `2027-Q3` | `2027-Q3` | N/A | Exact |
| 2027-Q1 Net ARR | `GBP 37.1689M` (`37.17M`) | `GBP 37.17M` | N/A | Exact |
| 2027-Q2 Net ARR | `GBP 38.7129M` (`38.71M`) | `GBP 38.71M` | N/A | Exact |
| 2027-Q3 Net ARR (Crossing) | `GBP 43.2244M` (`43.22M`) | `GBP 43.22M` | Honest range `42.95M` to `43.34M` | Exact |
| 2027-Q4 Net ARR | `GBP 46.9571M` (`46.96M`) | `GBP 46.96M` | N/A | Exact |
| Step 1: Total Opening ARR `B0` | `GBP 36.9159M` (`36.92M`) | `GBP 36.92M` | `35.81M` to `38.02M` | Exact |
| Step 1: Enterprise Opening ARR `B0_ent` | `GBP 14.7092M` (`14.71M`) | `GBP 14.71M` | `14.27M` to `15.15M` | Exact |
| Step 1: Shadow-Shell ARR Stripped | `GBP 3.0450M` (`3.05M`) | `GBP 3.0450M` (`3.05M`) | `2.95M` to `3.14M` | Exact |
| Step 1: Q4 Bank Wire Cash Closure | `GBP 8.9452M` (`8,945,178.29`) | `GBP 8.9452M` | Exact tie-out (`max diff 3.6e-12`) | Exact |
| Step 1: P1 SLA Outage Credits (`uk-man-02`) | `GBP 0.2274M` (`371` orgs) | `GBP 0.2274M` (`371` orgs) | N/A | Exact |
| Step 2: Cumulative `N_contracted` 2027-Q1 | `GBP 1.7413M` (`1.74M`) | `GBP 1.74M` | `1.69M` to `1.79M` | Exact |
| Step 2: Cumulative `N_contracted` 2027-Q2 | `GBP 4.9197M` (`4.92M`) | `GBP 4.92M` | `4.77M` to `5.07M` | Exact |
| Step 2: Cumulative `N_contracted` 2027-Q3 | `GBP 10.2250M` (`10.23M`) | `GBP 10.23M` | `9.92M` to `10.53M` | Exact |
| Step 2: Cumulative `N_contracted` 2027-Q4 | `GBP 14.7956M` (`14.80M`) | `GBP 14.80M` | `14.35M` to `15.24M` | Exact |
| Step 3: Cumulative `R_net` 2027-Q1 | `0.9597` | `0.9597` | `0.9309` to `0.9885` | Exact |
| Step 3: Cumulative `R_net` 2027-Q2 | `0.9154` | `0.9154` | `0.8879` to `0.9429` | Exact |
| Step 3: Cumulative `R_net` 2027-Q3 | `0.8939` | `0.8939` | `0.8671` to `0.9207` | Exact |
| Step 3: Cumulative `R_net` 2027-Q4 | `0.8712` | `0.8712` | `0.8451` to `0.8973` | Exact |

### Verification of Step-by-Step Sub-Step Components, Valid Routes, and Shortcuts

- **Step 1 shortcuts:** Raw 4x gross active recurring + stubs = `39.7353M` (`GBP 39.74M`, matches author); partial crosswalk (`24` of `74` shells = `32.4%`) with 365-day stubs = `39.0609M` (`GBP 39.06M`, matches author).
- **Step 2 sub-components:**
  - Arch OLS lag regressions (`n = 1,142`): `standard_cloud = 7.3433 + 0.04863*q`, `sso_onprem_bridge = 32.7897 + 0.26246*q`, `dedicated_uk_vpc = 57.8983 + 0.42944*q` (exact match).
  - Quarterly new-logo recognized additions (91-day bins, `4*91 = 364`): `0.9036 / 2.5032 / 3.1068 / 3.7627` (exact match).
  - Binding ramps (`65` excluded with `notice_deadline_date > 2026-12-31`, `9` lapsed `<= 2026-12-31` retained): `0.7932 / 0.5652 / 1.8900 / 0.7050` (exact match).
  - Qualifying API ratchets (`63` of `158` `COMMIT_RATCHET` triggered): `0.0445 / 0.1099 / 0.3086 / 0.1028` (exact match).
  - Step 2 Shortcut 1 (headline TCV/term nominal Q + all 248 ramps + all-env mean COMMIT_RATCHET 0.80 reset on anniversary): `3.9997 / 7.3221 / 16.4916 / 19.7626` -> `4.00 / 7.32 / 16.49 / 19.76` (exact match).
  - Step 2 Shortcut 2 (PS carve-out + all 248 ramps + flat mean lag `27.02d` + immediate Q1 uncapped-prod mean COMMIT_RATCHET): `3.9085 / 6.8576 / 13.5262 / 17.2631` -> `3.91 / 6.86 / 13.53 / 17.26` (exact match).
- **Step 3 parameters and shortcuts:**
  - Observable screening jump (`contract_term_years == 1`, `seat_util_6m_delta < -0.05`, `n_g1 = 1,064`, `n_g3 = 197`): observed `+27.84 pp` (`93.91%` vs `66.07%`), Mixture-Cure predicted `+29.60 pp`, `k = 1.9268` (`1.927`), `mu_e = +0.0781` (`sd_e = 0.0720`), `mu_s = -0.1703` (`sd_s = 0.0976`) (exact match).
  - Trailing seasoned 12-month NDR (`gate_number >= 2`, `r = 0.9421`): `0.9864 / 0.9730 / 0.9634 / 0.9537`, jump `0.00 pp` (exact match).
  - Discrete-time tenure logit (`X + gate_tenure`) + renewal-only OLS (`log_ratio / dt`): `0.9829 / 0.9606 / 0.9449 / 0.9310`, jump `+17.31 pp` (exact match).
  - Combine shortcuts: Raw reflex Q1 `43.19M` (`43.20M` using 2dp inputs) and Q2 `45.98M`; partial/flat/logit Q1 `42.30M` and Q2 `44.38M`; partial B0 + reconciled N + logit Q2 `42.44M` (all reproduced).
- **All 5 valid routes in Alternatives Box:**
  1. Exact calendar-quarter date arithmetic (`round(pred_lag)`): `N = 1.72 / 4.92 / 10.21 / 14.80` (exact match, all inside band, `2027-Q3`).
  2. 360 / 364 / 365.25 day stub proration (`B0` shifts by `-0.0037M / -0.0007M / +0.0002M`) and small AR timing haircut (`-0.008M` to `-0.016M`, `< 0.02M`, all inside band, `2027-Q3`).
  3. Log-logistic and log-normal susceptible latency: Q4 `R_net = 0.8715` and `0.8710` (exact match, all inside band, `2027-Q3`).
  4. Probit and cloglog cure links: Q4 `R_net = 0.8711` and `0.8715` (exact match, all inside band, `2027-Q3`).
  5. L2 (`0.10`, `0.40`), Huber loss, and domain-partitioned feature assignment: Q4 `R_net = 0.8712`, `0.8712`, `0.8707 to 0.8709`, and `0.8692` (all inside band, `2027-Q3`, Q3 ARR `43.17M` to `43.22M`).

---

## Part B: Determinism, Fork List (17 Rows), Strongest Rivals, and Gates A to E

### 1. Fork List (All Run in Code)

| # | Choice Point / Fork | Source | Computed Figure(s) & ARR Q2 / Q3 | Call | Leaves Band? | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | Who counts (Step 1): Retain all `3,180` active CRM orgs (no bank-wire closure) | Box wrong 1 | `B0 = 39.74M` (4x raw) / `39.96M` (365d); with rec N,R: Q2 `41.50M`, Q3 `45.95M`; raw reflex Q1 `43.20M` | Flips to `2027-Q1` on reflex | Yes (`B0`, `B0_ent`, `overlap`) | **Pinned:** `series_c_covenant_and_arr_memo.pdf` Sec 2.1 + `bank_ar_settlements_2026.csv` (`GBP 8.9452M` exact cash tie-out exposes `74` zero-cash shells). |
| 2 | Who counts (Step 1): Exclude only `24` orgs in `billing_migration_map.csv` | Box wrong 2 | `B0 = 39.06M`; partial/flat/logit Q1 `42.30M`; partial+rec N+logit Q2 `42.44M` | Flips to `2027-Q1` or `Q2` | Yes (`B0`, `overlap`) | **Pinned:** `billing_v2_migration_engineering_notice.txt` Sec 2 + `bank_ar_settlements_2026.csv` (`50` additional unmapped zero-cash `v1_legacy` shells). |
| 3 | Who counts (Step 1): Exclude all `147` subsidiaries (or `124` with `same_sso_hash`) | Choice point | `B0 = 33.98M` (all 147) or `34.80M` (`same_sso_hash`); Q3 ARR `40.60M` / `41.33M` | Flips to `2027-Q4` | Yes (`B0`, `B0_ent`) | **Pinned:** `series_c_covenant_and_arr_memo.pdf` Sec 2.1 ("Standalone subsidiaries operating under separate contracts and settling recurring invoices independently remain in B0") + `bank_ar_settlements_2026.csv` (`73` cash-paying `v2_core` subs with `sum_seats > cap`). |
| 4 | Who counts (Step 3): Include `74` shadow shells' stale `next_renewal_quarter` in `R_net` only | Choice point | `R_net = 0.9590 / 0.9162 / 0.8960 / 0.8727`; Q2 `38.74M`, Q3 `43.30M` | `2027-Q3` (No flip) | No | **Pinned & Benign:** `series_c_covenant_and_arr_memo.pdf` Sec 1 & 4 scope `R_net` to the reconciled installed base; even if included, all quarters stay inside band. |
| 5 | Population/AR timing: Haircut (2%) or exclude all `87` `ar_timing_jan27_clear` orgs (`GBP 0.809M`) | Box valid 2 / Choice point | 2% haircut: `B0 = 36.90M` (Q3 `43.21M`); full exclusion: `B0 = 36.11M` (Q2 `37.97M`, Q3 `42.50M`) | `2027-Q3` (No flip) | No (`36.11M` inside `[35.81, 38.02]`) | **Pinned & Benign:** All `87` settled on `2026-12-30` in `bank_ar_settlements_2026.csv`; even full exclusion stays inside band and keeps `2027-Q3`. |
| 6 | Accounting rule (Step 1): Deduct 1x or 4x P1 SLA outage credits (`GBP 0.2274M`) from `B0` | Choice point | 1x: `B0 = 36.69M` (Q3 `43.02M`); 4x: `B0 = 36.01M` (Q2 `37.88M`, Q3 `42.41M`) | `2027-Q3` (No flip) | No (`36.01M` inside band) | **Pinned:** `series_c_covenant_and_arr_memo.pdf` Sec 2.2 explicitly excludes documented P1 SLA credits (`INC-2026-1114`) from reducing Contracted ARR. |
| 7 | Day-count convention (Step 1): `360`, `364`, `365.25` day or `4x` stub annualization | Box valid 2 / Choice point | `360d`: `36.912M`; `364d`: `36.915M`; `365.25d`: `36.916M`; `4x`: `36.690M` (Q3 `43.02M` to `43.22M`) | `2027-Q3` (No flip) | No | **Pinned:** `series_c_covenant_and_arr_memo.pdf` Sec 2.3 pins exact 365-day basis; all neighbours stay within band. |
| 8 | Boundary rule (Step 2): Break-clause `notice_deadline_date` vs recomputing `sched_dt - 90d` | Choice point | Recomputed `-90d` includes 3 Q1 riders (`2027-01-05` deadline, `+0.0575M`): `N = 1.7988 / 4.9772 / 10.2825 / 14.8531`; Q2 `38.77M`, Q3 `43.28M` | `2027-Q3` (No flip) | Q1 `1.7988` edges `1.79` upper band (`+0.009M`); Q2-Q4 inside | **Pinned:** `enterprise_order_form_terms_extract.pdf` Sec 2 pins excluding ramps "whose contractual notice deadline falls after 31 December 2026", directly stated in `signed_enterprise_amendments.jsonl` (`notice_deadline_date = 2027-01-05`). |
| 9 | Legal contract rules (Step 2): API ratchet `capped_mean` / `uncapped_min` / `FLEX_CAP` / `staging` | Choice point | `capped_mean`: `N_Q3 = 10.38M`; `uncapped_min`: `N_Q3 = 10.26M`; `all_env_mean`+`FLEX_CAP` Q1: `N_Q1 = 7.21M` | `2027-Q3` for minor; flips on gross shortcut | Minor inside; gross outside | **Pinned:** `enterprise_order_form_terms_extract.pdf` Sec 4 summary table pins `COMMIT_RATCHET`, `production`, daily cap, 3-month minimum, `>= 1.15x`, `0.80x` reset, anniversary quarter. |
| 10 | Estimator family (Step 2): Provisioning lag model (`L1/median`, `log-linear`, `arch mean`, `flat mean`) | Choice point | `L1`: `N = 1.77 / 4.92 / 10.35 / 14.82`; `log-lin`: `1.77 / 4.99 / 10.35 / 14.82`; `arch mean`: `1.77 / 4.98 / 10.18 / 14.80` (all Q3 `43.18M` to `43.35M`); `flat mean`: `N_Q1 = 2.85M`, `N_Q2 = 5.68M` | `2027-Q3` for all arch models (No flip) | All arch models inside every band; `flat mean` leaves Q1/Q2 bands | **Pinned:** `enterprise_order_form_terms_extract.pdf` Sec 3 & `implementation_provisioning_log_2024_2026.csv` (`9.0d` vs `41.9d` vs `72.7d` across 3 architectures) rule out flat pooling; all arch estimators stay inside bands and confirm `2027-Q3`. |
| 11 | Date binning (Step 2): Exact calendar dates (`round` or `float`) vs `91-day` bins (`4*91=364` or `365`) | Box valid 1 / Choice point | `cal round`: `1.72 / 4.92 / 10.21 / 14.80`; `cal float`: `1.72 / 4.92 / 10.23 / 14.82`; `91d/365`: `1.74 / 4.92 / 10.23 / 14.82` | `2027-Q3` (No flip) | No | **Valid Route:** All variants stay well inside every `N_contracted` band and confirm `2027-Q3`. |
| 12 | Estimator family (Step 3): Mixture-Cure latency (`Log-logistic`, `Log-normal`, `Exponential k=1`) | Box valid 3 / Choice point | `Log-logistic`: Q4 `0.8715` (Q3 `43.23M`); `Log-normal`: Q4 `0.8710` (Q3 `43.21M`); `Exp`: Q4 `0.8758` (Q3 `43.37M`) | `2027-Q3` (No flip) | No | **Valid Route:** Every latency family in Mixture-Cure stays inside all 4 `R_net` bands and confirms `2027-Q3`. |
| 13 | Estimator family (Step 3): Cure-incidence link (`probit`, `cloglog`), `L2`, `Huber`, `domain-partitioned`, `constant SD`, `no log1p`, `two-step MC` | Box valid 4 & 5 / Choice point | Q4 `R_net` ranges `0.8692` to `0.8723`; Q2 ARR `38.67M` to `38.72M`, Q3 ARR `43.17M` to `43.23M` | `2027-Q3` (No flip) | No | **Valid Routes:** Tight cluster within `0.003` of baseline Q4 NDR, all inside bands, all `2027-Q3`. |
| 14 | Fitted form & ceiling (Step 3): `2-class finite-mixture Weibull` (no assumed cure) and `Gamma-frailty Weibull` | Strong rival | `2-class Weibull`: `g0_1 -> 4.87` (~0% hazard), identical `0.9597 / 0.9154 / 0.8939 / 0.8712` (Q3 `43.22M`); `Gamma-frailty`: `0.9512 / 0.8972 / 0.8703 / 0.8428` (Q2 `38.04M`, Q3 `42.35M`) | `2027-Q3` (No flip) | `2-class`: No; `Gamma-frailty`: Q4 `0.8428` (`-0.0023` below `0.8451`) | **Pinned by data:** `2-class` empirically recovers the cure fraction; `Gamma-frailty` misses the observable screening jump (`+22.28 pp` vs `+27.84 pp`, survival NLL `118.5` worse) and STILL calls `2027-Q3`. |
| 15 | Fitted form (Step 3): `Mixture-Cure + Segment FE` (adding Enterprise/Growth dummies) | Strong rival | `R_net = 0.9703 / 0.9356 / 0.9168 / 0.8975`; Q2 `39.46M`, Q3 `44.07M` | `2027-Q3` (No flip) | Q1-Q3 inside; Q4 `0.8975` (`+0.0002` above `0.8973`) | **Refuted by data:** Only `8` Enterprise churn events exist in `subscription_renewals_2024_2026.csv`; LRT for the 4 segment dummies is insignificant (`2*dLL = 7.00, df = 4, p = 0.136`), and call stays `2027-Q3`. |
| 16 | Non-cure shortcuts (Step 3): `No-cure Weibull PH`, `Logit(X + gate_tenure)`, `Logit(X + prev_t + gate_t)`, `Trailing seasoned NDR` | Box wrong / Notes | `Weibull PH`: Q3 `42.23M` to `42.69M` (`2027-Q3`, jump `+20.66 pp`); `Logit(X+t_c)`: Q2 `40.38M`, Q3 `45.11M` (jump `+17.31 pp`); `Logit(X+t_p+t_c)`: collapses 36m `P(renew)` to `35.7%` (Q3 `41.63M`, jump `+21.55 pp`); `Trailing NDR`: Q3 `45.79M` (jump `0.00 pp`) | Only `Logit(X+t_p+t_c)` flips to `Q4` on rec B0,N; combined shortcuts flip to `Q1/Q2` | Yes | **Pinned by data & standard practice:** All fail the observable 12m Gate-3 minus Gate-1 screening jump (`+27.84 pp`), and `Logit(X+t_p+t_c)` linearly extrapolates `dt = 3` outside support (`0` training rows), producing invalid `35.7%` survival. |
| 17 | Weights & rounding: Unweighted logo `R_net` vs ARR-weighted `R_net`; 2dp-rounded vs full-precision Combine | Choice point | Unweighted `R_net = 0.9631 / 0.9241 / 0.8954 / 0.8681` (Q2 `39.03M`, Q3 `43.28M`); 2dp-rounded Combine: Q1 `37.17M`, Q2 `38.72M`, Q3 `43.23M`, Q4 `46.96M` | `2027-Q3` (No flip) | No | **Pinned:** `series_c_covenant_and_arr_memo.pdf` Sec 1 & 4 pin ARR-weighted `R_net`; rounding differences are `<= GBP 0.01M`. |

### 2. Strongest Combined Rivals (All Run in Code)

Combining the strongest defensible alternative choices simultaneously across Steps 1, 2, and 3:

- **Strongest Low-End Combined Rival** (`360-day` stubs + `2%` AR timing haircut `B0 = 36.8959M`, exact calendar dates + arch OLS `N_Q3 = 10.2136M`, domain-partitioned Mixture-Cure `R_Q3 = 0.8925`):
  - `2027-Q1 = 37.12M`, `2027-Q2 = 38.65M`, `2027-Q3 = 43.14M`, `2027-Q4 = 46.87M` -> **`2027-Q3`** (inside every band).
- **Strongest Low-End Extreme Rival** (excluding all `87` `ar_timing_jan27_clear` orgs `B0 = 36.1066M`, exact calendar dates + arch-mean lag `N_Q3 = 10.1495M`, two-step Mixture-Cure `R_Q3 = 0.8936`):
  - `2027-Q1 = 36.40M`, `2027-Q2 = 38.01M`, `2027-Q3 = 42.48M`, `2027-Q4 = 46.24M` -> **`2027-Q3`** (still clears `GBP 42.00M` by `GBP 0.48M`).
- **Strongest High-End Combined Rival** (`365.25-day` stubs `B0 = 36.9161M`, exact calendar dates + log-linear arch lag `N_Q3 = 10.3547M`, Log-logistic Mixture-Cure `R_Q3 = 0.8940`):
  - `2027-Q1 = 37.17M`, `2027-Q2 = 38.72M`, `2027-Q3 = 43.35M`, `2027-Q4 = 46.99M` -> **`2027-Q3`** (Q2 remains `GBP 3.28M` below milestone).
- **Gamma-Frailty Combined Rival** (`360-day` stubs `B0 = 36.9121M`, exact calendar dates + arch OLS, Gamma-frailty Weibull `R_Q3 = 0.8703`):
  - `2027-Q1 = 36.83M`, `2027-Q2 = 38.04M`, `2027-Q3 = 42.34M`, `2027-Q4 = 45.91M` -> **`2027-Q3`**.

### 3. Prompt-Instruction Replay, Population as Named, Margin, Reproducibility, and Gates A to E

- **Prompt-instruction replay & population as named:** Every clause of `prompt.txt` ("first reach GBP 42.00 million in recognized contracted net ARR across its RelayOps subscription book as of December 31, 2026", "lender covenant filing", "short written memo opening on the projected milestone quarter, its forecast range, and the quarterly recurring revenue trajectory through FY2027", "Excel workbook holding the reconciled year-end opening recurring base, the quarterly recognized contract additions, and the installed-base net dollar retention path behind each quarter") is followed literally across all three segments (`Enterprise`, `Growth`, `Core`).
- **Margin robustness:** Baseline `2027-Q2` is `GBP 38.71M` (`GBP 3.29M` below threshold; valid-route range `38.65M` to `38.72M`) and baseline `2027-Q3` is `GBP 43.22M` (`GBP 1.22M` above threshold; honest range `42.95M` to `43.34M`, width `0.39M`). The margin to the `GBP 42.00M` threshold (`1.22M` above in Q3, `3.29M` below in Q2) is more than `3x` the spread of all valid routes; zero defensible variants cross the line.
- **Reproducibility / Seeds:** Steps 1 and 2 are fully deterministic. Step 3 BFGS MLE converges to the exact same global optimum (`nll = -1125.1195`, `k = 1.9268`, `R_net = 0.9597 / 0.9154 / 0.8939 / 0.8712`) across all three tested random initializations (`seed = 0, 42, 99`).
- **Gates A to E:**
  - **Gate A (Correctness & grain):** PASS. Every figure reproduces from raw inputs at the exact stated grain; no misattribution or overclaim.
  - **Gate B (Decisive facts & vocabulary):** PASS. Every rule, threshold, queue depth, incident window, and distinctive term in Final Recommendation appears in the shipped input files.
  - **Gate C (Uniquely forced & margin):** PASS. Every defensible fork and Strongest Combined Rival lands on `2027-Q3` with wide headroom.
  - **Gate D (Analytical hardness, no semantic lottery):** PASS. No planted objective conflict; every semantic fork is cleanly pinned by the shipped documents and bank-wire tie-out.
  - **Gate E (Unambiguous prompt, method left open):** PASS. The prompt pins the milestone question, baseline date, currency, book scope, and deliverables while leaving all modeling methods open.

---

## Fix

- **Where:** `none`
- **Action:** No changes required to `prompt.txt`, `target/`, or `submission.md`. Ready for `APPROVE`.
