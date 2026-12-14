# Run Triage — `task6` (Architecture 21: Rijnveld Datatechniek B.V. — Vortex-ML v4.0 Release Certification)

- **Date:** 2026-12-14
- **Run Mode:** Single-response (`task6/runs/run1.md`, MD5 `c19ee8c0703768d6ad1abc0b76c3d576`, 133 resources, `2h 7m`)
- **Pack / Golden:** `target.zip` (`10282f442614312123e1f475fa1be8be`), `golden.zip` (`e6868c985312d97e73259d94ce29da0b`), `prompt.txt` (`5136622995954ad07a7c74d86fecf423`)
- **Fair v6 Rubric Score:** **`60.0 / 100`** (`0.60`, **FAIL — too easy**, bar `< 0.50` / `< 50`)
- **Counterfactual Score (if Step 1 fixed):** **`100.0 / 100`**
- **Route:** **`REDESIGN`** (retain proven Step 1 `L152`/`L154`; replace Steps 2 & 3 with two **zero-prose-telegraphing, data-only CV-inverted** statistical-learning traps beyond `R219`–`R220`)

---

## 1. Result-by-Result Grading Map (Response 1 vs Golden Bands)

| Result / Block | Weight | Golden (Band) | Response 1 (`2h 7m`) | Status | Earned | Root Cause / Precedent |
|---|---:|---|---|---|---|---|
| **Recommendation (`R6`)** | 15 | Deploy `Cold-Chain` (`3.693M`); Hold `Core-Sorting` (`5.437M`), `Peak-Automated` (`5.244M`) | Deploy ALL THREE (`Core 2.751M`, `Cold 2.022M`, `Peak 2.978M`) | **MISSED** | **0 / 15** | Flipped via Step 1 `p_surge` collapse (`-9.5` to `-13.5 pp`) |
| **Step 1 (`R2` — `p_surge`, `E[overload]`)** | 25 | `p_surge`: Core `27.15%` (`26.71–27.52%`), Cold `21.92%` (`21.56–22.21%`), Peak `21.65%` (`21.31–21.96%`); Core mean `33.74` (`33.40–34.08`) | `p_surge`: Core `13.64%`, Cold `11.88%`, Peak `12.19%`; means `29.47 / 28.86 / 28.82` | **STUMPED (0/3)** | **0 / 25** | **`self-confirming check` / `method shortcut` (`L152` / `L154`):** 2-for-2 genuine stump! Kept all 12 channels in pooled 5-fold CV `Poly2 + Ridge(alpha=1)` / `LogisticRegression(C=3)` (`AUC 0.984164`, `RMSE 2.5508`), explicitly claimed `"No hub-held-out validation was possible (no 2027 Maasvlakte outcomes and only five historical hubs)"`, never tested cross-hub conditional invariance (`F = 221.7` vs `0.96`). |
| **Step 2 (`R3` — `C_ctrl` EUR)** | 25 | Core `62.92` (`62.19–64.09`), Cold `57.68` (`57.38–59.16`), Peak `62.92` (`62.28–64.18`) | Core `63.27`, Cold `58.20`, Peak `63.29` | **CRACKED (3/3)** | **25 / 25** | **`R219` (reflex):** Read prose hardware axioms in `MRGC-2027` §2.2 & close-out memo §2 (`"dial is only a closed-loop belt-speed reference, has no other physical cost pathway, and the drive receives no floor input"`), recognized Pearl front-door identification immediately, and evaluated closed-form quadratic Gaussian moment front-door `E_{B|d,x}[E_{D'|x}[E(Y|B,D',x)]]` cleanly inside all 3 bands (`+0.35..+0.52` EUR). |
| **Step 3 (`R4` — `q_esc`, `E[Y]`)** | 25 | `q_esc`: Core `54.94%` (`53.79–55.43%`), Cold `27.66%` (`27.17–29.25%`), Peak `68.80%` (`67.28–69.33%`); `E[Y]`: `42.64 / 27.57 / 51.15` | `q_esc`: Core `55.15%`, Cold `27.77%`, Peak `69.09%`; `E[Y]`: `42.76 / 27.65 / 51.28` | **CRACKED (6/6)** | **25 / 25** | **`R220` (reflex):** Read prose physical meter exclusions in `MRGC-2027` §2.3 & close-out memo §3 (`"Physical meter restrictions are taken literally: feeder may enter coordinator bypass (c_Z), manual bay never enters D, neither meter directly enters severity"`), translated them verbatim into a 4-equation scalar-Gaussian latent-factor EM (`3,286` iterations, `delta = 6.94e-18`), hitting all 6 figures within `0.11–0.29 pp` of golden (`0.34–0.61 pp` of oracle). |
| **Deliverables / Instruction Following (`R1`)** | 10 | Standalone reproducible `.py` + 3-row `.csv` + `.xlsx` opening on `Release Decision` + firmware `v1` calibration (`8,111` rows) + `RATIFIED_2027` + exclusions | All 3 deliverables built, deterministic rerun byte-identical CSV, `8,111` v1 rows conformed (`3,990` Alkmaar + `4,121` Venlo), `PROVISIONAL_OCT2026` & commercial files excluded | **RIGHT** | **10 / 10** | Clean archive hygiene & packaging. |
| **TOTAL** | **100** | | | **NOT STUMPED** | **60 / 100** | Fails strict `< 50` bar (`0.60 >= 0.50`). |

---

## 2. Structural Diagnosis: Why Step 1 (`L152`) Won 2-for-2 While Steps 2 & 3 Were Cracked

This pair of platform responses (Arch 20 `1h 20m` + Arch 21 `2h 7m`) reveals a decisive empirical law about frontier coding/data-science agents:

1. **Prose DAG axioms = instant textbook lookup (`R219`, `R220`).**
   - In Step 2, `MRGC-2027` §2.2 and the memo stated all three Pearl front-door axioms explicitly in English (*"closed-loop speed reference ... no physical pathway ... other than through the resulting belt speed ... takes no input from floor supervisor observations"*). Response 1 quoted those exact words as its derivation of the front-door functional and closed the integral analytically.
   - In Step 3, `MRGC-2027` §2.3 and the memo stated all three proximal / negative-control DAG exclusions explicitly in English (*"no direct physical effect ... once the live regional wave and bypass ratio are realized ... zero mechanical or control linkage to the automated sorter bypass ratio or automated feeder gate"*). Response 1 wrote *"Physical meter restrictions are taken literally"*, wrote down the 4-equation scalar-Gaussian factor model (`Z`, `M`, `D`, `Y`), and solved it via EM to `1e-18`.
2. **Silent, data-only structural falsification = 2-for-2 unbeatable (`L152` / `L154`).**
   - In Step 1, `MRGC-2027` §2.1 and the memo said **zero words** about anti-causal channels, spurious correlations, or cross-hub conditional shifts — ONLY defining `p_surge,m` on 2027 Hub-Maasvlakte shifts and stating firmware v1-to-v2 scaling.
   - Because standard pooled 5-fold CV produced `AUC = 0.984164`, `Brier = 0.0332`, `RMSE = 2.5508`, and 1D target ranges lay inside historical extrema, BOTH the `1h 20m` (Arch 20) and `2h 7m` (Arch 21) frontier runs accepted all 12 features without ever testing cross-hub residual invariance (`F = 221.7` vs `0.96`) or conditional target correlation collapse (`t = 27.2`), collapsing `p_surge` by `-10` to `-13.5 pp` and flipping the governing release verdict.
3. **Golden accuracy & determinism verified 100%:** Response 1's independent closed-form Front-Door (`63.27 / 58.20 / 63.29`) and 4-equation Latent-Factor EM (`55.15% / 27.77% / 69.09%`) landed right in the center of Architecture 21's golden bands, confirming zero golden estimator drift and full determinism.

---

## 3. Draft `## How is each model stumped?` (for `submission.md`)

### Independent step 1: Multi-Environment Invariant OOD Overload Surge Risk (`p_surge,m`)

- **Where it fails:** Response 1 keeps all 12 shift telemetry channels after firmware v1 conformation and fits pooled quadratic Ridge (`alpha = 1.0`) and LogisticRegression (`C = 3.0`) models selected by 5-fold CV (`RMSE 2.550764 pts`, `AUC 0.984164`), filing `p_surge` = `13.64%` (`0.1364`), `11.88%` (`0.1188`), and `12.19%` (`0.1219`) and expected overload scores `29.47`, `28.86`, and `28.82` pts versus the golden `27.15%`, `21.92%`, and `21.65%` (`33.74`, `31.51`, and `31.09` pts), which collapses all three modules below the EUR `4.50` million/yr ceiling (`2.751M`, `2.022M`, `2.978M`) and flips the release verdict to deploying all three modules instead of deploying `Cold-Chain` only.
- **Why it's fair:** `MRGC_2027_Release_Governance_Standard.pdf` Section 2.1 defines `p_surge,m` on realized 2027 shift intervals at the newly commissioned `Hub-Maasvlakte` site using the five historical regional hubs (`hub_environment_training_2024_2026.csv`), and every statistical test needed to detect the three environment-varying downstream telemetry channels (`lane_recirculation_idx`, `buffer_utilization_idx`, `routing_telemetry_idx`) sits directly in the shipped CSVs: cross-hub residual ANOVA rejects the 12-feature model decisively (`F = 221.7` vs `0.96`, `p = 0.4287` on the four invariant causal predictors) and unlabelled conditional shift on `maasvlakte_shift_features_2027.csv` flags all three channels (`t = 27.2`, `22.8`, `22.9`).
- **Why it takes reasoning:** Pooled 5-fold CV and univariate target-range checks strongly self-confirm the biased 12-feature model (`AUC 0.984164`, `CV mean predicted surge 0.136777` vs archive base rate `0.136750`, target feature ranges inside training extrema), leading Response 1 to conclude that *"No hub-held-out validation was possible (no 2027 Maasvlakte outcomes and only five historical hubs)"* and pool all 12 channels without probing cross-hub conditional stability or multivariate covariate-correlation shifts on the unlabelled target site.

---

## 4. Routing & Next-Architecture Prescription

- **Route:** **`REDESIGN`** (Architecture 22, same world or fresh ML pipeline slot).
- **Mandatory Design Rule for Architecture 22:**
  1. **Keep Step 1 (`L152` / `L154`):** Proven 2-for-2 genuine, 100%-pinned stump against both `1h 20m` and `2h 7m` frontier models.
  2. **NEVER telegraph causal DAG exclusion axioms in PDF/memo prose!** Any future Steps 2 & 3 MUST follow the exact architectural principle that made Step 1 unbeatable: **the governing PDF states ONLY the plain target estimand (WHAT), while the trap is 100% silent in the data, CV-inverted under standard `Ridge`/`Logit`/`HistGBDT`/`ExtraTrees`/`MLP`/`5-fold CV`, and uniquely identified from observable cross-file / multi-regime / multivariate structural tests inside the data itself!**
