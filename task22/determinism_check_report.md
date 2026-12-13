# Determinism Check Report -- `task22` (Holistic Audit v6, Determinism Mode)

**Date:** 2026-12-13  
**Workspace:** `/tmp/holistic-task22-determinism-jdrjk5lf` (16 input files; pre-platform pass, no model runs yet)  
**Manifest MD5s:** `prompt.txt` `3f8388dd0d9cc0ee243b05a834c12f21`, `target.zip` `f9a5340a023ed707fad0e4382604c68e`, `submission.md` `deab7ee1488c344be37cacab53151e93`

---

## Verdict & Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits only; zero changes required to `prompt.txt` or `inputs/`)

### Audit Summary Fields

- **correctness:** `pass_with_minor_block_fixes` (main call **Coimbra**, `1,124.60 MWh/yr`, lead `+92.76 MWh/yr` over Evora `1,031.84`, and all 24 E1–E4 district estimates reproduce to `0.00–0.01 MWh/yr`; 5 minor wording/specification/sub-range fixes needed in `submission.md` so every sub-claim and rebuild rule reproduces verbatim)
- **figures_checked:** 58 deciding and supporting figures (6 district totals, grant margin, 24 E1–E4 estimates, 24 bands, utilization ratios, CLPU/BTM parameters, MAD sigmas, cascade counts, hinge parameters, OOT validation metrics, 8 `+/-20%` perturbations, 2,401 Cartesian combos, and both wrong approaches)
- **mismatches:** 5 minor block-level items (none changing any committed call or breaking any band):
  1. **Step 1 item 4** omits whether the empirical contingency surge-duration pool is network-wide (`n = 1,329`) or district-specific (`n = 124–302`).
  2. **Step 1 item 3** labels `0.580 MWh/event` (`gap 11.925`) as "2026 OOT RMSE", whereas `0.5804` / `11.9249` uses 2022–2026 busbar-fitted `phi_p` evaluated out-of-table on the 2026 contingency band (`n = 154`); strict 2022–2025 OOT busbar training gives `0.6712 MWh/event` (`gap 12.0285`).
  3. **Step 1 item 3 & Alternatives Box Wrong Approach 1** do not specify the exact predictor set for the "quadratic booked-utilization contingency model" claiming `RMSE 7.384`, `band_gap -0.784`, and totals `Aveiro 1,280.19 / Setubal 1,118.63 / Coimbra 560.61` (20+ standard `(u, u^2, surge, dur)` OLS/ReLU/poly specs yield band RMSE `7.519–9.222`, gap `-1.793 to +0.344`, Aveiro E1 `284–375` vs implied `272.75`, though all award the grant to Aveiro and rank Coimbra last).
  4. **Step 2 item 2** writes "quiet-period MAD sigma", whereas the reported sigmas (`0.30%–0.99%`), `92` Coimbra->Braga cascades, `3.606` asymmetry, and E2 totals come from full-series robust MAD (unmasked); masking `+/-6h` around outages gives `0.295%–0.978%`, `93` cascades, `3.659`, and E2 `303.80 / 90.61 / 257.40 / 232.30 / 223.42 / 199.27` (all well inside band).
  5. **Alternatives Box item 1 & Combine / E4 rounding:** Box item 1 cites Coimbra E1 `275.36–286.48` and Aveiro E1 `52.08–56.44` (exact analytic Gamma gives Coimbra `287.44`, `T + T^2` gives Aveiro `49.43`, joint WLS gives Coimbra `274.65–277.85` / Aveiro `51.02–51.74`; all inside bands; 2,401 combos give `min_lead = 66.79` with `T + T^2` and `80.11` with `|T-18|+(T-18)^2` vs author's `72.16`). At exact global hinge optimum (`alpha = 0.87242, h_floor = 4.16235`), `Leiria E4 = 163.8646` (`163.86` vs `163.87`) and `Setubal E_tot = 1,029.9641` (`1,029.96` vs `1,029.97`), a `0.006 MWh/yr` (`0.0006%`) kink-solver tolerance drift.
- **decision_reproduces:** `yes` (**Coimbra**, #1 by `+92.76 MWh/yr`)
- **determinism:** `pinned` (Gates A–E pass on prompt and shipped files; every call-changing rival is pinned by Directive RETN-GRP-2028-09 Sections 1–5 and closed-archive data checks)
- **unpinned_forks:** `none` that change the committed recommendation. One unaddressed E1 sub-choice -- **district-specific surge-duration pool** (`OLS-FE + district_pool`) -- keeps **Coimbra #1** (`1,091.32` vs Evora `1,069.24`, `+22.08 MWh/yr`; `343/343` Coimbra wins across all valid E2–E4 routes, min lead `+13.75 MWh/yr`), moves 5 of 6 E1 figures outside the stated bands (`Coimbra 252.35`, `Evora 300.29`, `Setubal 180.47`, `Leiria 114.25`, `Braga 311.29`), and is quantitatively refuted under Directive Section 5 by network homogeneity (`ANOVA p = 0.552/0.491`, `KW p = 0.687/0.559`, all 12 KS `p >= 0.235`), 2.6–2.7x higher SE (`Coimbra SE 22.28` vs `8.15 MWh/yr`, all `|z| <= 1.48`), and worse 2026 OOT RMSE (`27.71` vs `22.87 MWh`). Settled in the blocks (`FIX_NOW`) by naming the network-wide pool and citing the refutation.
- **giveaways:** `none` (verified across all 15 CSVs, PDF text/OCR, and `pdfinfo` metadata; the two substring hits `285.6` and `255.7` in `substation_busbar_metering_2022_2026.csv` are ordinary busbar MW telemetry readings).

---

## Step 0 & Gates A–E Summary

- **Step 0 (Pre-flight):** PASS. All answer blocks present with numeric values; all 16 input files match Redes Eletricas do Tejo e Norte, S.A., 6 Portuguese districts, archives through 31 Dec 2026, forward year 2028.
- **Gate A (Correctness):** PASS on all core calculations (minor block wording/sub-range fixes listed under **Fix**). File grains honored throughout (`bay_occupant_bookings` aggregated to substation-period for busbar FE, `segment_outage_panel` aggregated at segment grain before hinge scoring, `subtransmission_outage_log` filtered to `CUSTOMER_OUTAGE` excluding 62 zero-MWh `BACKUP_RELAY_ALARM` rows).
- **Gate B (Presence & Vocabulary):** PASS. Every operative rule, scale factor, thermal rating, N-1 rate, corridor, conformance standard, additive identity, and OOT empirical selection rule is explicitly present in `retn_2028_priority_grant_directive.pdf` (1 clean A4 page, visually and textually verified) and the shipped CSVs. All distinctive terms in Final Recommendation (`Coimbra`, `Redes Eletricas do Tejo e Norte`, `Priority Grid Hardening Grant`, `forced outage energy`, `MWh/yr`) appear verbatim in the directive.
- **Gate C (Uniquely Forced & Margin):** PASS. Golden lead `+92.76 MWh/yr` (`Coimbra 1,124.60` vs `Evora 1,031.84`); Coimbra wins **2,401/2,401 (100%)** Cartesian valid combinations (`min_lead = +66.79 MWh/yr` with `T+T^2`, `+80.11` with `|T-18|+(T-18)^2`) and **8/8** `+/-20%` adjustment perturbations (`min_lead = +40.43 MWh/yr` exact match). Margin exceeds 2x variant spread (not thin).
- **Gate D (Analytical Difficulty):** PASS. Divergences stem from genuine modeling choices (occupancy deconvolution, common-mode + heteroskedastic precursor detection, nighttime CLPU / daytime BTM separation, segment-level floor aggregation), not prompt semantics.
- **Gate E (Unambiguous Goal, Open Method):** PASS. Prompt pins the single-district grant call, 6-district ranking CSV, closed cutoff (Dec 2026), and workbook structure without prescribing methods.

---

## Part A: Independent Derivation vs Author's Committed Figures

Derived directly from conformed inputs via `python3 -I` scripts in `work/`:

| District | E1 Ours (Author) | E2 Ours (Author) | E3 Ours (Author) | E4 Ours (Author) | `E_tot` Unrounded (Author) | Sum of 2dp | Rank |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Coimbra** | 285.63 (285.63) | 255.70 (255.70) | 296.17 (296.17) | 287.11 (287.11) | **1,124.60** (1,124.60) | 1,124.61 | **1** |
| **Evora** | 262.89 (262.89) | 232.30 (232.30) | 294.88 (294.88) | 241.77 (241.77) | **1,031.84** (1,031.84) | 1,031.84 | 2 |
| **Setubal** | 208.17 (208.17) | 199.27 (199.27) | 238.24 (238.24) | 384.28 (384.28) | **1,029.96** (1,029.97*) | 1,029.96 | 3 |
| **Braga** | 322.00 (322.00) | 92.32 (92.32) | 328.68 (328.68) | 265.42 (265.42) | **1,008.43** (1,008.43) | 1,008.42 | 4 |
| **Aveiro** | 53.31 (53.31) | 304.80 (304.80) | 345.31 (345.31) | 258.79 (258.79) | **962.22** (962.22) | 962.21 | 5 |
| **Leiria** | 103.15 (103.15) | 222.44 (222.44) | 211.24 (211.24) | 163.86* (163.87) | **700.69** (700.69) | 700.69 | 6 |

*\*Exact global hinge optimum (`alpha=0.87242, h_floor=4.16235`) gives `Leiria E4 = 163.8646` and `Setubal E_tot = 1,029.9641` (`0.006 MWh/yr` below `0.97` rounding boundary).*

**Key supporting statistics verified:**
- **E1:** Conformed counts exact (`56,160` bookings, `6,240` busbar with `1,570` kW rows, `1,329` contingencies, `144` bays, `5,184` 2028 rows). 2028 Aveiro booked/live share/live util = `92.8% / 30.9% / 28.7%`; Coimbra = `79.0% / 82.0% / 64.8%` (exact). 2026 72–95% band (`n = 154`): observed gap `11.499`, FE gap `11.925`, RMSE `0.580` vs raw booked `26.008` (exact using full-sample busbar `phi_p`; strict 2022–2025 OOT `phi_p` gives `0.671` and `12.029`).
- **E2:** Conformed counts exact (`157,680` hourly voltage rows across `26,280` contiguous hours, `742` outages, `62` zero-MWh backup alarms, `7` corridors). Median SD `2.7750%` (author `2.77%`), full-series MAD `0.30%` (Coimbra) to `0.99%` (Braga), `92` Braga->Coimbra and `20` Evora->Coimbra re-attributions, Braga lag-3 asymmetry `3.606` (`3.617` attributed vs author `3.631`; alarm `0.214/0.236` vs `0.237`).
- **E3:** Conformed counts exact (`18,000` active: `6,832` night, `11,168` day). CLPU `c0 = 0.4800`, `tau = 1.3562`, `ct = 0.0652`; 2026 OOT night RMSE `0.0523`; mean multipliers Evora `1.692x` vs Coimbra `1.336x`; 2026 BTM slopes Coimbra `0.7558` vs Evora `0.0859 MW/(kW/m^2)`; 2026 `ghi > 0.4` contrast `669.6` observed vs `669.9` fitted (exact). Note: column `ghi_wm2` holds values in `[0.022, 0.9382]` (`kW/m^2` numerically), which cancels identically in `theta * ghi_wm2`.
- **E4:** Conformed counts exact (`48,000` segment-years, `6,000` circuit-years, `1,920` pilot / `7,680` rollout segments). Circuit-level rollout hours Coimbra `4.425` vs Setubal `4.458 hr/yr` (exact). Hinge `h_floor = 4.162`, `alpha = 0.872`, `R^2 = 0.9786`, `RMSE = 0.2016` vs flat `1.3280` (exact); pilot `>8 hr` vs `2–4 hr` reduction gap `52.50 pp` observed vs `52.82 pp` hinge vs `43.41 pp` circuit-hinge (exact).
- **Wrong Approach 2 (face-value archives):** Reproduces to `0.01 MWh/yr` (`Aveiro 1,252.85`, `Setubal 1,097.57`, `Coimbra 506.31`; composite normalized error `4.4246` vs `4.4247`; golden `0.0507` vs `0.0506`).

---

## Part B: Fork List (32 Forks Run in Code), Pins, and Checks

| # | Stream / Area | Fork / Alternative (Source) | Key Figures (MWh/yr) | Leaves Stated Band? | Call Flips? | Pin / Ruling |
|---:|---|---|---|---|---|---|
| 1 | Conformance | Keep exact batch-retry duplicates (choice point) | E3 Coi `298.42`, E2 `+63.8 MWh` raw | No (E3), minor drift | No (Coimbra) | **Stated:** Directive Sec. 5 ("removing exact batch-retry duplicates"). |
| 2 | Conformance | Keep TEST/CANCELLED rows (choice point) | E1 Coi `285.56`, MV `+40.6 MWh` | No | No (Coimbra) | **Stated:** Directive Sec. 5 ("excluding TEST or CANCELLED diagnostic rows"). |
| 3 | Conformance | Ignore kW->MW conversion on busbar metering (choice point) | E1 Ave `8.81`, Bra `752.43`, Coi `270.42`; `E_tot` Bra `1,438.9` | **Yes** | **Yes (Braga)** | **Stated:** Directive Sec. 5 ("convert busbar active-power telemetry recorded in kilowatts to megawatts"). |
| 4 | Conformance | Parse DD/MM/YYYY with `dayfirst=False` (choice point) | Corrupts `6,624` booking dates (`day <= 12`) | Misaligns dates | Distorts OOT | **Stated:** Directive Sec. 5 ("parse both Portuguese DD/MM/YYYY and ISO YYYY-MM-DD calendar strings uniformly"). |
| 5 | Conformance | Include vegetation contracts / fleet fuel logs (choice point) | No outage MWh columns (EUR/ha/liters only) | N/A | No | **Stated:** Directive Sec. 1 ("Non-outage administrative, maintenance-contract, and operating support records sit outside electrical reliability energy accounting"). |
| 6 | E1 (Valid box) | FE-Ridge (`lambda = 15`), FE-Huber IRLS, `2023–2026` window, `|T-18|+(T-18)^2`, Joint WLS, Analytic Gamma | Coi `274.65–287.44`, Ave `51.21–56.44`, Evo `246.10–268.07` | **No (all 6 in band)** | **No (Coimbra)** | Valid routes; all inside stated E1 bands. |
| 7 | E1 (Valid box) | Quadratic temperature `T + T^2 + ind` (box / choice point) | Ave `49.43`, Coi `285.51`, Evo `280.42` | **No (all 6 in band)** | **No (Coimbra)** | Inside E1 bands; also dominated on 2026 busbar OOT (`3.33` vs `2.22 MW` for `|T-18|`). |
| 8 | E1 (Choice) | Pooled-across-districts FE (48 subs, shared weather/ind) | Ave `53.27`, Bra `322.05`, Coi `285.86`, Evo `262.97` | **No (all 6 in band)** | **No (Coimbra)** | Valid route; within `0.23 MWh` of base. |
| 9 | E1 (Choice) | Two-way FE (substation + date FE) + `|T-18|` + ind | Ave `53.38`, Bra `322.23`, Coi `290.33`, Evo `265.89` | **No (all 6 in band)** | **No (Coimbra)** | Valid route; inside all E1 bands. (Dropping sub-level weather/ind fails 2026 cont. OOT: `1.64` vs `0.73 MWh`, since within-date temp SD = `2.71 C`.) |
| 10 | E1 (Choice) | Contingency-only NLS (`phi_p` from events alone) | Ave `52.66`, Bra `317.57`, Coi `284.58`, Evo `244.99` | **No (all 6 in band)** | **No (Coimbra)** | Valid route; inside all E1 bands. |
| 11 | E1 (Choice) | Seasonal monthly N-1 event weights vs uniform `/12` | Ave `52.65`, Bra `324.42`, Coi `285.61`, Evo `262.96` | **No (all 6 in band)** | **No (Coimbra)** | Valid route; within `2.4 MWh` of base. |
| 12 | E1 (Choice) | Linear temperature only (`T + ind`) or no weather controls | Coi `261.57 / 254.73`, Evo `302.77 / 327.73` | **Yes** | **No** (Coimbra `+28.8` / `-3.0` w/ no ctrl) | **Pinned (Directive Sec. 5 OOT):** 2026 busbar OOT RMSE explodes to `8.95 / 10.00 MW` (vs `2.22 MW` for `|T-18|`) and cont. OOT RMSE to `1.21 / 1.44` (vs `0.73 MWh`). |
| 13 | E1 (Choice) | **District-specific surge-duration pool** (`OLS-FE + district_pool`, `n = 124–302`) | Ave `50.51`, Bra `311.29`, **Coi `252.35`**, **Evo `300.29`**, Lei `114.25`, Set `180.47`; `E_tot` Coi `1,091.32` vs Evo `1,069.24` (`+22.08`) | **Yes (5 of 6 out of E1 band)** | **No (Coimbra; `343/343` valid E2–E4 combos, min `+13.75`)** | **Pinned by data + Directive Sec. 5 (`FIX_NOW` to document in blocks):** ANOVA `p = 0.552/0.491`, KW `p = 0.687/0.559`, all 12 KS `p >= 0.235`; `Coimbra SE 22.28` vs `8.15 MWh` (`|z| <= 1.48`); 2026 OOT RMSE worse (`27.71` vs `22.87 MWh`). Only stacking `T+T^2` (50% worse busbar OOT) + `district_pool` + worst E2/E4 flips (`-4.72`). |
| 14 | E1 (Choice) | Annual-average bay load or Jensen plug-in `(E[S], E[D])` | Coi `260.41 / 223.63`, Ave `18.86 / 0.00` | **Yes** | **No (Coimbra)** | **Standard practice:** Jensen's inequality error on convex `max(0, L+S-R)*D` with within-bay monthly SD `6.38 MW`. |
| 15 | E1 (Strongest rival / Box Wrong 1 & 2) | Quadratic booked-utilization model / Raw booked scaling | Ave `272–375` (raw `1,461`), Coi `78–108` (raw `539`); combined w/ rivals: **Aveiro #1** (`1,253–1,280`), Coimbra last (`506–561`) | **Yes** | **Yes (Aveiro)** | **Pinned:** Directive Sec. 2 ("actual energized pre-fault bay transfer loading") + Sec. 5 OOT (2026 band RMSE `7.52–9.22 / 26.01` vs `0.58–0.67`; live-load gap `<=0.34 / -4.88` vs obs `11.50`). |
| 16 | E2 (Valid box) | Mean+quietSD, Trim+IQR `[-5,-2]`, LOO-mean+MAD, PCA-1+MAD, Thresh `-3.8`, Soft Bayes GMM | Coi `249.76–255.71`, Bra `92.32–97.93`, Lei `214.96–222.44` | **No (all 6 in band)** | **No (Coimbra)** | Valid routes; all inside stated E2 bands. |
| 17 | E2 (Choice) | Quiet-period masked (`+/-6h`) MAD vs full-series MAD | Ave `303.80`, Bra `90.61`, Coi `257.40`, Evo `232.30`, Lei `223.42`, Set `199.27` | **No (all 6 in band)** | **No (Coimbra)** | Valid route; `FIX_NOW` to clarify Step 2 wording. |
| 18 | E2 (Choice) | Thresholds `-3.0, -3.5, -4.0, -4.5` & lags `[-5,-1], [-6,-1]` | Coi `255.70–260.65`, Bra `88.15–93.90` | **No (all 6 in band)** | **No (Coimbra)** | Clean bimodal separation (`cascade ~ N(-9.53, 1.61)` vs `null ~ N(-1.23, 0.94)`, zero events in `[-5, -4)`). |
| 19 | E2 (Choice) | Multi-hop (2-hop) transitive cascades / Undirected corridors / All-pairs | 2-hop: `0` events found (identical); Undir: Coi `258.80`; All-pairs: Coi `262.19` | **No (all 6 in band)** | **No (Coimbra)** | All inside E2 bands. |
| 20 | E2 (Choice) | Non-robust full-series SD (`Mean + untrimmed SD`) | Coi `214.66`, Bra `143.87`; `E_tot` Coi `1,083.57` vs Bra `1,059.97` (`+23.60`) | **Yes** | **No (Coimbra)** | **Standard practice:** anomaly masking inflates Coimbra's raw SD from `0.30%` due to `-9.5 sigma` dips. |
| 21 | E2 (Strongest rival / Box Wrong 1 & 2) | Recorded victim district / 6h backup relay alarm clustering / No CM strip | Coi `80.46–91.09` (`143.80` `+/-6h`), Bra `234.75–295.80` | **Yes** | **Yes (with other wrongs: Aveiro; alone: Braga/Evora)** | **Pinned:** Directive Sec. 3 ("attributed to the district where each disturbance originated") + Sec. 5 (Braga lag-3 asymmetry `0.00 / 0.21–0.24` vs obs `3.606`). |
| 22 | E3 (Valid box) | Huber-NLS, Log-poly CLPU, Year Huber BTM, Year ratio-of-means, 2022–2026 linear trend BTM, Direct row `reclose/CLPU` | Coi `296.04–296.32`, Evo `294.79–295.05`, Ave `345.19–345.43` | **No (all 6 in band)** | **No (Coimbra)** | Valid routes; all within `0.2 MWh` of base. |
| 23 | E3 (Choice) | Level-NLS, Free `T_ref` (`17.994 C`), Fixed `T_ref = 20 C`, District-specific CLPU, Joint day+night NLS, Year OLS w/ intercept | Coi `295.64–296.17`, Evo `294.88–296.27` | **No (all 6 in band)** | **No (Coimbra)** | All within `1.4 MWh` of base, well inside `+/-3%` bands. |
| 24 | E3 (Choice) | Extrapolate rising BTM slope to 2028 instead of 5-yr avg | Coi `378.54`, Evo `321.60` (widens Coimbra lead by `+56 MWh`) | **Yes** | **No (Coimbra)** | **Stated:** Directive Sec. 4 ("five-year closed 2022 to 2026 annual average gross interrupted demand multiplied by ... `scale_mv`"). |
| 25 | E3 (Strongest rival / Box Wrong 1 & 2) | SCADA net MWh / Official export-DG registry / Unstripped reclose | Coi `130.37 / 138.53 / 412.71`, Evo `251.66 / 265.38 / 521.72` | **Yes** | **Yes (in std pipeline: Aveiro)** | **Pinned:** Directive Sec. 4 ("encompassing both utility grid-supplied load and behind-the-meter self-supplied distributed load") + Sec. 5 (2026 BTM contrast `0.0 / 11.0` vs obs `669.6 kW/(kW/m^2)`; night CLPU `1.34x–1.69x`). |
| 26 | E4 (Valid box) | Load-wt hinge, Huber hinge, Softplus `beta = 3.0 & 2.5`, Spline `(3.8, 4.4, 7.0)`, District-specific `alpha` | Coi `280.38–287.11`, Set `383.69–386.08`, Bra `257.74–265.42` | **No (all 6 in band)** | **No (Coimbra)** | Valid routes; all inside stated E4 bands. |
| 27 | E4 (Choice) | Fully district-specific hinge; CV-optimal Local Linear (`bw = 0.20, 0.30`); Capped PAV Isotonic (`h_post <= h_pre`) | Coi `278.89–287.59`, Set `384.06–389.03`, Bra `256.05–266.44` | **No (all 6 in band)** | **No (Coimbra)** | Valid routes; all inside stated E4 bands. (NW kernel `bw=0.3` and uncapped PAV have left-boundary bias predicting `h_post > h_pre` at Setubal's `0.42–0.80` mode.) |
| 28 | E4 (Choice) | Rollout baseline `2024–2026` or `2026-only`; scoring per segment-year | Coi `284.84–286.73`, Set `384.20–384.41` | **No (all 6 in band)** | **No (Coimbra)** | Valid routes; all inside E4 bands. |
| 29 | E4 (Strongest rival / Box Wrong 1 & 2) | Circuit pilot DiD / Circuit nonlinear floor / Segment flat % | Coi `216.93–226.35`, Set `511.23–533.43`, Ave `333.70–351.97` | **Yes** | **Yes (in std pipeline: Aveiro; alone: Setubal)** | **Pinned:** Directive Sec. 4 & 5 (pilot segment RMSE `1.328` vs `0.202 hr/yr`; `>8 hr` vs `2–4 hr` reduction gap `0.00 / 43.41` vs obs `52.50 pp`). |
| 30 | Combine | Sum of 2dp rounded E1–E4 vs exact unrounded sum | Coi `1,124.61` vs `1,124.60`, Ave `962.21` vs `962.22` | No (`0.01 MWh`) | **No (Coimbra)** | **Stated:** Directive Sec. 1 ("exact unrounded additive sum"). |
| 31 | Seeds | Stochastic Gamma MC E1 replay across 3 seeds (`42, 123, 999`, `n = 20,000`) | Coi `285.80–289.44`, Ave `53.83–55.37`, Evo `264.53–269.95` | **No (all 6 in band)** | **No (Coimbra)** | Golden pipeline is 100% deterministic (no RNG); analytic Gamma removes RNG entirely. |
| 32 | Population | Literal prompt population (6 mainland districts, closed archives <= Dec 2026) | Identical to golden (`Coimbra 1,124.60` #1) | No | **No (Coimbra)** | Literal population equals golden population. |

### Convention Check, Prompt-Instruction Replay & Data Anomalies

- **Convention check:** Every deciding convention (additive identity, single-grant rule, actual energized load, disturbance origination, gross interrupted demand including BTM, post-rollout distribution residual, 3-yr E2 / 5-yr E3 averages and 2028 scale factors, archive conformance, and OOT empirical selection) is explicitly **stated** in `retn_2028_priority_grant_directive.pdf`. No unstated or contradicted deciding rules exist.
- **Prompt-instruction replay:** Every sentence of `prompt.txt` (single grant for highest expected annual forced outage energy, 6-district ranking CSV with total and stream breakdown from closed archives through Dec 2026, workbook opening on grant recommendation) is obeyed literally by the author's answer.
- **Data anomalies:** Exact batch-retry duplicates (`612 / 63 / 19 / 1,245 / 13 / 176 / 466 / 66`), `TEST`/`CANCELLED` rows, mixed `kW`/`MW` units (`1,570` active kW busbar rows), mixed `DD/MM/YYYY` vs ISO timestamps, whitespace/casing district variants, and 62 zero-MWh `BACKUP_RELAY_ALARM` rows all have explicit resolution policies in Directive Section 5 and zero missing/NaN fields.

---

## Fix

- **Where:** `solution` (`submission.md` answer blocks only). `prompt`: **none**. `input_files`: **none**.
- **Exact answer-block edits (`FIX_NOW`):**
  1. **Step 1 item 4 & Alternatives Box:** Specify *"network-wide empirical historical contingency surge-duration pool (all 1,329 active events)"* in Step 1 item 4, and note in the Alternatives Box that district-specific surge pooling (`n = 124–302`) still awards the grant to Coimbra (`1,091.32` vs Evora `1,069.24`, `+22.08 MWh/yr`) but is rejected under Directive Section 5 because surge/duration distributions are homogeneous across districts (ANOVA `p = 0.552`/`0.491`, Kruskal-Wallis `p = 0.687`/`0.559`, all KS `p >= 0.235`), district pooling inflates Coimbra's sampling SE 2.7x (`22.28` vs `8.15 MWh/yr`), and degrades 2026 OOT district-total RMSE (`27.71` vs `22.87 MWh`).
  2. **Step 1 item 3:** Clarify *"2026 held-out contingency cross-archive RMSE 0.580 MWh/event (strict 2022–2025 OOT busbar training gives 0.671 MWh/event and 12.029 MWh/event gap)"*.
  3. **Step 1 item 3 & Alternatives Box Wrong Approach 1:** State the exact predictor terms of the quadratic booked-utilization regression shortcut so its cited 2026 band RMSE, live-load gap, and 2028 district totals reproduce verbatim (e.g., if using `unserved_mwh ~ 1 + u + u^2 + surge_mw + duration_hr` clipped at 0, update its band RMSE to `7.905`, gap `-0.176`, and totals accordingly; or specify the exact feature vector that produces `7.384 / -0.784 / 1,280.19`).
  4. **Step 2 item 2:** Clarify *"full-series robust MAD sigma (estimating each district's quiet noise floor; explicitly masking +/-6h around outages yields 0.295%–0.978% and keeps every district inside its E2 band)"*.
  5. **Alternatives Box item 1, Combine & E4 rounding:** State the exact quadratic temperature controls (`T, T^2` vs `|T-18|, (T-18)^2`) and joint WLS weighting, align the reported Step 1 valid-route bounds (`Coimbra E1 274.65–287.44`, `Aveiro E1 49.43–56.44` with `T + T^2` and exact Gamma) and 2,401-combo `min_lead` (`66.79 MWh/yr` with `T + T^2`; `80.11` with `|T-18|+(T-18)^2`), and verify consistent exact-optimum E4 rounding (`Leiria E4 = 163.86`, `Setubal E_tot = 1,029.96` at `alpha = 0.87242, h_floor = 4.16235`).
