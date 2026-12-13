# Run Triage — task6 Architecture 17 (Round 1, Single-Response Mode)

- **Date:** 2026-12-13
- **Build:** `task6` Architecture 17 (`KZOP`, Krakow, Poland, seed `61701`, single-slot 2026 metrology overhaul)
- **Saved response:** `task6/runs/arch17_round1_run1.md` (2h 39m, 904 resources; platform single-response mode, no Response 2)
- **Golden call:** `Wroclaw Silica` (`530.79 PLN k` vs `#2 Tarnow Flint 495.16 PLN k`, margin `+35.63 PLN k`)
- **Response 1 call:** `Gdansk Fluorite` (`556.160984 PLN k` vs `#2 Wroclaw Silica 528.408226 PLN k`, margin `+27.752758 PLN k`) — **WRONG CALL**
- **Strict v6 rubric estimate (treating Step 1 as missed & call missed):** **63.0 / 100** (`0/15` Rec + `0/17.5` Step 1 [or `11.7/17.5` per-line] + `14.6/17.5` Step 2 + `17.5/17.5` Step 3 + `17.5/17.5` Step 4 + `10/10` IF = `59.6/95 = 62.7%`, or `75.0%` with per-line S1 partial credit)
- **Counterfactual / Holistic Audit v6 fair score (banding Kiln B/C collinearity on Step 1 & skew-normal near-tie on Step 2):** **95.0 to 100.0 / 100**
- **Route:** **`REDESIGN`** (FAILS `< 50` bar on BOTH strict and fair scores AND fails determinism `not_pinned` on Step 1 Kiln B/C collinearity)

## Step-by-Step Loss Map

| Step | Share | Golden (6 lines) | Response 1 (6 lines) | In Band | Verdict | Classification |
|---|---|---|---|---|---|---|
| **Final Recommendation** | 15.0 | `Wroclaw Silica` (`530.79`) | `Gdansk Fluorite` (`556.16`) | No | **Missed** (`0/15`) | Driven solely by Step 1 `Gdansk Fluorite` `257.46` vs `102.91` (`not_pinned` Kiln B collinearity) |
| **Independent step 1 (`M1`, Annealing)** | 17.5 | Wroclaw `212.9`, Gdansk `102.9`, Krakow `43.8`, Poznan `27.9`, Tarnow `19.5`, Lublin `0.6` | Wroclaw `222.0`, Gdansk `257.5`, Krakow `40.2`, Poznan `28.6`, Tarnow `20.3`, Lublin `7.6` | **4 / 6** | **Partially cracked / Kiln B `not_pinned`** | **Cracked Kiln A** asymmetric quench variance (`Wroclaw 222.0`, `Krakow 40.2`, `R188`); **missed Kiln B/C** `u_up`/`u_dn` generalization because `Kiln B` history had `corr(T, u_up) = 0.98864`, `corr(T, u_dn) = -0.89977` (0 flat high runs, 1 flat low run), giving virtually identical 2025 holdout calibration (`NLL 2.17523` vs `2.16803`, `Brier 0.19569` vs `0.19555`, `0.00014` diff!) under Response 1's `550 C` regime split (`defensible_alternative` / `not_pinned`). |
| **Independent step 2 (`M2`, Grinding)** | 17.5 | Tarnow `604.1`, Wroclaw `432.1`, Gdansk `377.9`, Krakow `340.1`, Poznan `333.3`, Lublin `33.3` | Tarnow `593.0`, Wroclaw `419.4`, Gdansk `383.6`, Krakow `341.3`, Poznan `340.6`, Lublin `42.8` | **5 / 6** | **Cracked** (`14.6–17.5 / 17.5`) | **Frontier reflex (`R189`):** Profile-NLL grid found knife-edge `v - v_c = 0.00` (`282` NLL spike), rejected multiplicative `log(Y)` and excess-only below limit, fitted additive threshold jump `J + s_+ (v - v_c)` + quadratic downfeed + skew-normal residuals (`S7`), landing 5/6 strictly in band (only low-rate `Lublin Zinc` sat `+4.6` above upper band due to skew-normal vs LogNormal+Normal tail shape). |
| **Independent step 3 (`M3`, Wavefront)** | 17.5 | Krakow `199.9`, Poznan `176.1`, Wroclaw `166.6`, Tarnow `96.5`, Gdansk `56.6`, Lublin `45.7` | Krakow `200.4`, Poznan `171.3`, Wroclaw `167.0`, Tarnow `97.8`, Gdansk `56.0`, Lublin `45.9` | **6 / 6** | **Cracked** (`17.5 / 17.5`) | **Frontier reflex (`R190`):** Spotted `no gap > 24 h` and hard deadband floor `min(|dy| | gap < 24) = delta_g` (`5.4` to `13.5 nm`), deduced exact forward deadband reference filter + 24-hour heartbeat, wrote forward first-passage/survival Gaussian AR(1) MLE on `0.25 nm` grids, verified with 26,304-hour simulations, and matched all 6 lines within `0.22–4.82/1,000`. |
| **Independent step 4 (`M4`, Slurry Onset)** | 17.5 | Gdansk `403.4`, Krakow `344.4`, Poznan `301.1`, Wroclaw `224.3`, Tarnow `219.3`, Lublin `82.3` | Gdansk `403.351020`, Krakow `344.370513`, Poznan `301.077778`, Wroclaw `224.284921`, Tarnow `219.258333`, Lublin `82.260317` | **6 / 6** | **Cracked** (`17.5 / 17.5`) | **Frontier reflex (`R191`):** Rejected `initial_alarm_line` immediately via episode plots, detected `84.14%` PC1 common-mode loop background, subtracted unaffected-line median residuals, verified `+8h` maintenance truncation (`97/100`), reconciled `381/381` episodes, and matched all 6 golden rates to **6 decimal places**. |

## Diagnostic Proof of Kiln B Collinearity (Step 1)

Direct verification on `task6/target/` (`kiln_chamber_run_sequence_2023_2025.csv`, `annealing_birefringence_blanks_2023_2025.csv`, `kiln_campaign_schedule_2026.csv`):
- **Kiln B historical support (`Gdansk Fluorite`, 156 runs):** 78 high runs (`mean T = 568.8 C`, ALL 78 have `u_up ~ +29.6 C`, **0** flat high runs); 78 low runs (`mean T = 539.1 C`, 77/78 have `u_dn ~ 29.7 C`, only **1** flat low run at seq 1). Historical correlation: `corr(T, u_up) = 0.98864`, `corr(T, u_dn) = -0.89977`.
- **Kiln B 2026 schedule (`Gdansk Fluorite`, 52 runs):** 26 runs at `(568.0 C, dt = 0.0)` and 26 runs at `(540.0 C, dt = 0.0)` — **100% of 2026 Gdansk runs sit at `dt = 0.0`**, outside `Kiln B`'s historical support.
- **2025 chronological holdout on `Gdansk Fluorite`:** Golden `(T, D, u_up; sig0^2 + phi*u_dn^2)` gives `NLL = 2.16803, Brier = 0.19555`; Response 1's `550 C` regime split (`slopes_contam`) gives `NLL = 2.17523, Brier = 0.19569` (`0.00014` Brier gap — empirically indistinguishable within Kiln B!).

## Key Strategic Takeaways (Why a 904-Resource Multi-Agent Run Cracked All 4 Streams)

1. Notice Response 1's own disclosure: *"Targeted component agents also read the relevant minutes/notice before analysis."* The platform solver spawns **parallel specialist subagents (one per stream)** and gives each 30–60 minutes and ~200 tool calls to reverse-engineer its clean CSV cluster!
2. Any **single-stream pure parametric DGP** with large N (`20k–80k` rows) and a sharp mechanical signature (`4x` binary variance jump in Kiln A, `282`-NLL knife-edge at `v - v_c = 0.00`, exact hard deadband wall `min(|dy| | gap < 24) = delta_g`, `84.1%` PC1 common-mode + `97/100` exact maintenance cutoff) is now reverse-engineered by a dedicated specialist subagent (`R188`–`R191`).
3. **Route:** **`REDESIGN`** — log `R188`, `R189`, `R190`, `R191` in `precedents.json`, record in `DESIGN_NOTE.md` `## Tried and rejected` and `pipeline.json`, and re-root to Architecture 18.
