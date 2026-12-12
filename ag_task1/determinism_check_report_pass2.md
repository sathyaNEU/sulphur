# Determinism Audit Report Pass 2 (Holistic Audit v6 - Determinism Mode): ag_task1

Audited from isolated `holistic.py --mode determinism` Pass 2 workspace (`/tmp/holistic-ag_task1-determinism-sjyyjgzd`), 2026-12-12.
Inputs manifest MD5s (`manifest.json`):
- `prompt.txt`: `6c0dee4eb01b4437bf95100838bb2dea`
- `target.zip`: `58d135bfb016c560e586a58a4a34fafa`
- `submission.md`: `2546ff07fb8bca721c726d5e6f3326bc`

Written beside `determinism_check_report.md` per `.agents/agents/determinism-judge.md` Contract Rule 4 (never overwriting an earlier pass). Strict isolation observed throughout: only `/tmp/holistic-ag_task1-determinism-sjyyjgzd` was read.

---

## Executive Verdict and Audit Output Lines (Pass 2)

- **Verdict:** DETERMINISTIC
- **Disposition:** FIX_NOW (1 single remaining shortcut-claim line in `submission.md` Alternatives Box; 3 of 4 Pass 1 must-fixes and updated `target.zip` fully verified)
- **correctness:** correct on every committed figure, ranking, band, equation, and referee; 1 secondary wrong-approach shortcut pair (`7.13M vs 13.73M`) in the Alternatives Box does not reproduce under the named specification (`HAR-RV+ISO-week + per-sleeve no-gamma + RCT-only`)
- **figures_checked:** 42 committed/supporting figures plus 35+ implementations of the named `HAR-RV+ISO-week + per-sleeve no-gamma + RCT-only` shortcut route independently computed in `work/` with `python3 -I` on the updated `target.zip`
- **mismatches:** 1 remaining mismatch in `submission.md` (Alternatives Box, Tempting wrong approaches, bullet 2):
  - Author states `HAR-RV+ISO-week + per-sleeve no-gamma + RCT-only` gives `Equatorial SGD 7.13 million vs Harbour #5 SGD 13.73 million`.
  - Code reproduction on `target.zip` (`58d135bfb016c560e586a58a4a34fafa`) across all standard specifications gives:
    - Joint OLS iterated `HAR-RV(1,5,22)+ISO-week` + `per-sleeve(S, V, |S|)` + `RCT-only`: **Equatorial `7.195M` (`7.20M`) vs Harbour #5 `14.078M` (`14.08M`)**
    - Deseasonalized `HAR-RV(1,5,22)+ISO-week` + `per-sleeve(S, V, |S|)` + `RCT-only`: **Equatorial `7.237M` (`7.24M`) vs Harbour #5 `14.092M` (`14.09M`)**
    - Joint OLS iterated `HAR-RV(1,5,22)+ISO-week` + `per-sleeve(S, V)` (omitting `|S|`) + `RCT-only`: **Equatorial `6.836M` (`6.84M`) vs Harbour #5 `13.718M` (`13.72M`)**
    - Deseasonalized `HAR-RV(1,5,22)+ISO-week` + `per-sleeve(S, V)` + `RCT-only`: **Equatorial `6.878M` (`6.88M`) vs Harbour #5 `13.732M` (`13.73M`)**
    - `HAR-RV(BPV)+ISO-week(Jump)` + `per-sleeve(S, V, |S|)` + `RCT-only`: **Equatorial `7.272M` (`7.27M`) vs Harbour #5 `14.097M` (`14.10M`)**
    - `Fourier K=8` + `pooled FE` + `RCT-only`: **Equatorial `7.369M` (`7.37M`) vs Harbour #5 `12.979M` (`12.98M`)**
    - Note: the primary reflex route (`ISO-week + pooled FE + RCT-only`) reproduces exactly (`7.255M -> 7.26M` vs `14.114M -> 14.11M`), and every wrong-approach implementation produces the exact same wrong call (`Equatorial #1`, `Harbour #5`).
- **decision_reproduces:** yes (`Harbour Dispersion Overlay`, Rank #1 at `SGD 10.03 million`, `209.1 bps` of NAV, beating #2 `Equatorial Dynamic Corridor` at `SGD 11.58 million` by `+SGD 1.55 million`)
- **determinism:** pinned (0 call flips across all 2,744 defensible and 6,336 extended adversarial Cartesian combinations; all pins in `prompt.txt`, `IC_Mandate_Selection_Brief.pdf`, and updated `Trading_Desk_Architecture_Note.pdf` verified intact)
- **unpinned_forks:** none (the two Pass 1 non-call-flipping band-only rivals -- Step 2 omitting `|S|`/`S^2` and Step 3 `LIVE`-only outage hours -- are now explicitly refuted with exact data statistics in `submission.md`)
- **giveaway_check:** clean

---

## Pass 2 Verification Checklist

### 1. Updated `target.zip` (`58d135bfb016c560e586a58a4a34fafa`) Numerical & Pin Check

- **Numerical invariance verified (to 4 decimal places):**
  - `Harbour Dispersion Overlay`: Fix `4.95` + S1 `2.1030` + S2 `0.8604` + S3 `2.1213` = **`SGD 10.0347M`** (`10.03M`, `209.1 bps`) -- **Rank #1**
  - `Equatorial Dynamic Corridor`: Fix `0.40` + S1 `1.5478` + S2 `1.0622` + S3 `8.5752` = **`SGD 11.5852M`** (`11.5849M` dropping unlagged `2024-01-02`, `11.5834M` session-summed R2 -> `11.58M`, `241.3 bps`, `+1.55M`) -- **Rank #2**
  - `Shenton Tail Protector`: Fix `4.85` + S1 `2.6685` + S2 `3.6902` + S3 `0.7306` = **`SGD 11.9392M`** (`11.94M`, `248.7 bps`, `+1.90M`) -- **Rank #3**
  - `Straits Calendar Collar`: Fix `1.00` + S1 `5.6891` + S2 `3.8523` + S3 `2.1213` = **`SGD 12.6627M`** (`12.66M`, `263.8 bps`, `+2.63M`) -- **Rank #4**
  - `Marina Variance Shield`: Fix `2.45` + S1 `2.6896` + S2 `7.0448` + S3 `0.7306` = **`SGD 12.9150M`** (`12.91M`, `269.1 bps`, `+2.88M`) -- **Rank #5**
- **Updated PDF pin review:**
  - `IC_Mandate_Selection_Brief.pdf` (`TAEF-IC-1218`, 18 December 2026): all four additive cost definitions, exclusion of withdrawn October RFP and corporate/grant/utility overhead, Q4 2026 positioning + 31 Dec 2026 forward strip, deduplication, date conformance, and bps alignment pins remain verbatim intact.
  - `Trading_Desk_Architecture_Note.pdf` (`TAEF-OPS-1231`, updated date 31 December 2026): Section 1 (three operational consumers on shared live bus; 4 feed tiers; monthly live rotation with continuous uptime telemetry across all 4 tiers), Section 2 (400-window collar-roll shadow pilot), and Section 3 (intraday delta-hedging 8 sleeves x 4 sessions; 3 CCP clearing accounts settling T+1 morning against prior-day valuation snapshots) remain verbatim intact. Section 4 tightened to high-level archive governance without dropping any operational pin.
  - `trustee_grant_committee_summary_2026.pdf` (`TAEF-GR-2026`, 4 December 2026): clearly non-derivatives philanthropic/office summary; zero effect on pins.

### 2. Status of Pass 1 Must-Fix Items

| Pass 1 Item | Pass 2 Verification Result | Status |
|---|---|---|
| 1. Step-by-Step Step 2 `beta_gamma` sign | Explicitly writes `skew_bps = alpha_s - 0.7219 * g * S_t + 3.3943 * (V_t - 17.5) + 0.1075 * |S_t|` (slope `-0.7219 bps/(g*bps)`). Independently recomputed centered OLS: `gS = -0.721870`, `(V - 17.5) = +3.394255`, `|S| = +0.107520`. Exact match. | **RESOLVED** |
| 2. Alternatives Box secondary wrong route (`7.13M vs 13.73M`) | Now labelled `HAR-RV+ISO-week + per-sleeve no-gamma + RCT-only`, but still cites `7.13M vs 13.73M`, which does not reproduce under any standard OLS implementation of that route (iterated joint OLS with `|S|`: `7.20M vs 14.08M`; deseasonalized HAR+ISO with `|S|`: `7.24M vs 14.09M`; omitting `|S|`: `6.84M vs 13.72M` / `6.88M vs 13.73M`). | **REMAINING FIX_NOW** |
| 3. F2 held-out high-`|S|` threshold | Explicitly stated as `(|S| >= 60 bps, n = 4,320)` in Supplementary Answer 4, Step-by-Step Step 2, and Alternatives Box. Exact match (`14.494 vs 56.846 bps`, `3.92x`). | **RESOLVED** |
| 4. Data refutations for Step 2 (omitting `|S|`/`S^2`) and Step 3 (`LIVE`-only outage hours) | Both one-sentence data refutations (`t = 44.56`, `delta-AIC = 1,903`, uniform `-0.33M` shift, Harbour `0.53M`, Marina `6.72M`, Harbour #1 by `+1.55M`; `LIVE`-vs-`STANDBY` homogeneity `p = 0.083 to 0.739`, `LIVE`-only Direct SGX `n=1` incident, Harbour #1 by `+1.66M`) are present and code-verified in Step-by-Step Steps 2 and 3. | **RESOLVED** |

---

## Remaining Fix (1 Line in `submission.md` Only)

- **Where:** `solution` (`submission.md` only; `prompt`: none; `input_files`: none).
- **Exact change required (Alternatives Box, Tempting wrong approaches, bullet 2):**
  Replace `combining HAR-RV+ISO-week + per-sleeve no-gamma + RCT-only puts Equatorial at SGD 7.13 million vs Harbour #5 at SGD 13.73 million` with an exact code-reproduced specification and pair on the shipped `target.zip`, e.g.:
  - `combining iterated HAR-RV(1,5,22)+ISO-week + per-sleeve no-gamma (S, V, |S|) + RCT-only puts Equatorial at SGD 7.20 million vs Harbour #5 at SGD 14.08 million`, OR
  - `combining Fourier K=8 + pooled FE no-gamma + RCT-only puts Equatorial at SGD 7.37 million vs Harbour #5 at SGD 12.98 million`, OR
  - state the exact regression specification if a different non-standard HAR-RV+ISO-week variant generated `7.13 / 13.73` (or simply drop the unverified second pair and retain the exact verified reflex pair `ISO-week + pooled FE + RCT-only`: `Equatorial SGD 7.26 million vs Harbour #5 SGD 14.11 million`).

Once this single shortcut-claim line in `submission.md` reproduces cleanly in code, `ag_task1` meets every Gate A-E and Holistic Audit v6 Determinism Mode requirement for `APPROVE`.
