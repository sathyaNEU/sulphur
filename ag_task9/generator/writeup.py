#!/usr/bin/env python3
"""Write ag_task9/submission.md (all platform paste blocks; zero em/en dashes; exact figures.json matches)."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUBMISSION_PATH = os.path.join(TASK_DIR, "submission.md")


def write_submission() -> None:
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    bs = fig["basins"]
    req = fig["req_basins"]
    rtn = fig["rtn_basins"]
    order = req + rtn
    p1 = fig["params"]["s1"]
    p2 = fig["params"]["s2"]
    p3 = fig["params"]["s3"]
    fal = fig["falsification"]
    ctrl = fig["controls"]
    cart = fig["cartesian"]
    rt = fig["routes"]
    ar = fig["alt_ranges"]
    sc = fig["summary_scalars"]

    def _fmt_ask(field: str, bfield: str) -> str:
        lines = []
        for idx, code in enumerate(order):
            b = bs[code]
            lo, hi = b[bfield]
            lbl = chr(ord("a") + idx)
            lines.append(f"   {lbl}. {code} ({b['basin_name']}): {b[field]:.2f} cm (band {lo:.2f} to {hi:.2f}).")
        return "\n".join(lines)

    def _fmt_res(field: str, bfield: str) -> str:
        parts = []
        for code in order:
            b = bs[code]
            lo, hi = b[bfield]
            parts.append(f"{code} {b[field]:.2f} cm (band {lo:.2f} to {hi:.2f})")
        return "; ".join(parts)

    combine_str = "; ".join(
        f"{code} {bs[code]['total_cm']:.2f} cm ({bs[code]['margin_cm']:+.2f} cm, {bs[code]['tier']})"
        for code in order
    )

    thom = bs["THOM-KAM"]
    peac = bs["PEAC-FSJ"]
    skee = bs["SKEE-TER"]
    colu = bs["COLU-REV"]
    nech = bs["NECH-PRG"]
    fras = bs["FRAS-LOW"]

    b1_m = fig["step1_mean_band"]
    b2_m = fig["step2_mean_band"]
    b3_m = fig["step3_mean_band"]

    body = f"""## Final Recommendation

Mandate **Levee Crest Reinforcement** (`LEVEE_REINFORCEMENT_REQUIRED`, inclusive `>= 320 cm` Projected 2027 Freshet Peak Flood Stage Index per `BCRBFA_Freshet_Levee_Standard_2027.pdf` Section 1.1) for four active British Columbia sub-basins: **`{req[0]}`** ({bs[req[0]]['total_cm']:.2f} cm), **`{req[1]}`** ({bs[req[1]]['total_cm']:.2f} cm), **`{req[2]}`** ({bs[req[2]]['total_cm']:.2f} cm), and **`{req[3]}`** ({bs[req[3]]['total_cm']:.2f} cm). Retain **`{rtn[0]}`** ({bs[rtn[0]]['total_cm']:.2f} cm) and **`{rtn[1]}`** ({bs[rtn[1]]['total_cm']:.2f} cm) on **Routine Surveillance** (`ROUTINE_SURVEILLANCE`, `< 320 cm`).

Three independent hydraulic adjustments separate the true statutory compliance schedule from standard hydrometric shortcuts: (1) historical storm gauge stages already embed endogenous emergency bypass drawdowns (`THOM-KAM` bypassed {sc['thom_hist_bypass_mean']:.2f} m3/s on average), so naturalizing gauge stages via off-storm calibration tests before applying 2027 habitat bypass caps raises `THOM-KAM` `H1` to {thom['s1_h1']:.2f} cm (versus {rt['rigorous']['s1']['THOM-KAM']:.2f} cm on recorded-stage rating curves); (2) iterating the daily catchment storage recursion across `SKEE-TER`'s 6-day 2027 atmospheric river builds Day-6 storage to {skee['s6_27']:.2f} mm and lifts `H2` to {skee['s2_h2']:.2f} cm (versus {rt['rigorous']['s2']['SKEE-TER']:.2f} cm holding Day-0 storage fixed); and (3) estimating the post-bankfull mobilized woody-debris bridge-pier interaction past the `100` m3/s floodplain plateau places high-debris `COLU-REV` `H3` at {colu['s3_h3']:.2f} cm (versus {rt['rigorous']['s3']['COLU-REV']:.2f} cm under an additive-debris plateau curve) while keeping clean high-flow `NECH-PRG` at {nech['s3_h3']:.2f} cm.

### bcrbfa_2027_freshet_stage_model.xlsx

Linked seven-tab engineering hydrology workbook connecting independent models for naturalized storm-bypass stage (`H1`), dynamic 6-day catchment storage routing (`H2`), and overbank floodplain plus woody-debris pier backwater (`H3`) into the 2027 levee reinforcement decision table, stacked component chart, {fig['n_step_variants']}-variant sensitivity audit, and 2026 out-of-time falsification schedule.

### bcrbfa_2027_levee_mandates.json

Machine-readable six-basin 2027 flood-dispatch mandate register carrying each active sub-basin's `H1`, `H2`, `H3`, combined projected peak stage (`cm`), margin relative to `320 cm`, statutory classification, dispatch action, and component tolerance bands.

## Supplementary Questions

1. **Naturalized design-storm runoff surge net of approved 2027 bypass relief `H1` (cm) across all six active sub-basins (six-basin mean {fig['step1_mean']:.2f} cm, band {b1_m[0]:.2f} to {b1_m[1]:.2f}):**
{_fmt_ask('s1_h1', 's1_band')}

2. **Dynamic 6-day antecedent catchment storage peak stage `H2` (cm) across all six active sub-basins (six-basin mean {fig['step2_mean']:.2f} cm, band {b2_m[0]:.2f} to {b2_m[1]:.2f}):**
{_fmt_ask('s2_h2', 's2_band')}

3. **Overbank floodplain and woody-debris bridge-pier backwater stage `H3` (cm) across all six active sub-basins (six-basin mean {fig['step3_mean']:.2f} cm, band {b3_m[0]:.2f} to {b3_m[1]:.2f}):**
{_fmt_ask('s3_h3', 's3_band')}

## Step-by-Step

### Independent step 1: Naturalized design-storm runoff surge net of 2027 bypass relief (H1)

1. Load `basin_levee_roster_2027.xlsx` (`Basin_Roster_2027`) and `design_storm_bypass_plan_2027.xlsx` (`Design_Storm_Plan_2027`), filtering strictly on `status = ACTIVE_2027` to retain the {ctrl['active_basins']} active BC sub-basins while excluding {ctrl['drafts_dropped_roster']} roster and {ctrl['drafts_dropped_s1']} design-plan `DRAFT_2026` rows per `BCRBFA_Freshet_Levee_Standard_2027.pdf` Section 1.1; exclude the three non-hydrometric administrative files (`bcrbfa_vehicle_fleet_review_2026.pdf`, `depot_fuel_invoices_2026.csv`, and `station_office_utilities_2026.xlsx`) per Section 1.2.
2. Load `daily_storm_gauge_bypass_2024_2026.csv` ({ctrl['s1_raw_rows']:,} raw rows) and `bypass_channel_rating_log_2024_2026.csv` ({ctrl['gt_raw_rows']:,} raw rows), drop {ctrl['s1_dups_dropped']} daily and {ctrl['gt_dups_dropped']} gate-test exact primary-ID replays to keep {ctrl['s1_clean_rows']:,} daily records and {ctrl['gt_clean_rows']} off-storm calibration releases, standardize mixed ISO and Canadian slash dates ({ctrl['s1_slash_dates']:,} daily and {ctrl['gt_slash_dates']} test slash strings), and map pre-2025 legacy station codes (`BC-B1` to `BC-B6`) via `basin_code_crosswalk.csv`.
3. Calibrate bypass relief gain from the {ctrl['gt_clean_rows']} off-storm gate tests (`gamma = {p1['gamma_gt_ols']:.4f}` cm per m3/s bypassed; confirmed by joint daily storm-bypass OLS at `{p1['gamma_joint']:.4f}`), reconstruct daily naturalized storm stage (`Y_nat = recorded_stage_cm + gamma * bypass_diversion_m3s`), and fit basin-specific unregulated storm rating slopes (`THOM-KAM` naturalized slope `{sc['thom_nat_slope']:.4f}` cm per m3/s versus attenuated recorded-stage slope `{sc['thom_naive_slope']:.4f}`). Evaluating at each basin's approved 2027 design inflow and permitted bypass cap (`H1_b = alpha_b + beta_b * Q_2027 - gamma * D_2027`) places `THOM-KAM` (`Q = {thom['q27']:.1f}`, `D = {thom['d27']:.1f}`) at `H1 = {thom['s1_h1']:.2f}` cm (versus {rt['rigorous']['s1']['THOM-KAM']:.2f} cm under recorded-stage rating curves and {rt['ofs_S1']['s1']['THOM-KAM']:.2f} cm adjusting only mean historical bypass) and keeps high-allowance `PEAC-FSJ` (`D = {peac['d27']:.1f}`) at `H1 = {peac['s1_h1']:.2f}` cm (versus {rt['over_S1']['s1']['PEAC-FSJ']:.2f} cm ignoring 2027 bypass relief).
4. Validate chronologically by training on 2024-2025 and scoring held-out 2026 `GATE_MAINTENANCE` storm days (`FRAS-LOW`, `NECH-PRG`) plus high-bypass days (`THOM-KAM`, `PEAC-FSJ`, {fal['f1']['n_eval']} evaluation days): naturalized storm-bypass modeling achieves F1 RMSE {fal['f1']['golden']:.2f} cm versus {fal['f1']['rigorous']:.2f} cm recorded-stage rating, {fal['f1']['ofs']:.2f} cm mean-bypass adjustment, and {fal['f1']['over']:.2f} cm unregulated projection.

Result: Naturalized design-storm runoff surge `H1` is {_fmt_res('s1_h1', 's1_band')} (six-basin mean {fig['step1_mean']:.2f} cm, band {b1_m[0]:.2f} to {b1_m[1]:.2f}).

### Independent step 2: Dynamic 6-day antecedent catchment storage peak stage (H2)

1. Load `daily_catchment_storage_2024_2026.csv` ({ctrl['s2_raw_rows']:,} raw rows), drop {ctrl['s2_dups_dropped']} exact `storage_obs_id` replays to retain {ctrl['s2_clean_rows']:,} unique daily basin observations ({ctrl['s2_lag_pairs']:,} consecutive daily lag pairs after chronological sorting), standardize {ctrl['s2_slash_dates']:,} slash dates, and map {ctrl['s2_legacy_mapped']:,} pre-2025 legacy codes. Load `freshet_inflow_scenario_2027.xlsx` (`Freshet_Scenario_2027`), keeping the 6 `ACTIVE_2027` schedules while dropping {ctrl['drafts_dropped_s2']} `DRAFT_2026` rows.
2. Estimate the coupled daily state-space system: first fit catchment storage evolution `S_t = rho * S_{{t-1}} + eta * I_t` (`rho = {p2['rho']:.4f}`, `eta = {p2['eta']:.4f}`), then fit detention stage `H2_t = mu2_b + kappa * S_t + phi * I_t` (`kappa = {p2['kappa']:.4f}`, `phi = {p2['phi']:.4f}`).
3. Propagate each basin's Day-0 antecedent storage recursively through all 6 approved 2027 daily freshet inflows (`S_1` through `S_6`) and evaluate Day-6 detention stage `H2_b = mu2_b + kappa * S_6 + phi * I_6`: `SKEE-TER`'s sustained 6-day atmospheric river drives storage from `{skee['s0_27']:.1f}` mm to `{skee['s6_27']:.2f}` mm (`H2 = {skee['s2_h2']:.2f}` cm versus {rt['rigorous']['s2']['SKEE-TER']:.2f} cm holding Day-0 storage fixed and {rt['ofs_S2']['s2']['SKEE-TER']:.2f} cm with a 1-day lag), while dry-antecedent `PEAC-FSJ` holds `H2 = {peac['s2_h2']:.2f}` cm and steady-rain `NECH-PRG` drains to `H2 = {nech['s2_h2']:.2f}` cm (versus {rt['over_S2']['s2']['NECH-PRG']:.2f} cm under zero-drainage cumulative storage).
4. Validate chronologically by training on 2024-2025 and forecasting Day-6 stage across held-out 2026 6-day wet freshet bursts ({fal['f2']['n_eval']} multi-day sequences): recursive storage routing achieves F2 RMSE {fal['f2']['golden']:.2f} cm versus {fal['f2']['rigorous']:.2f} cm fixed Day-0 storage, {fal['f2']['direct']:.2f} cm static same-day inflow, {fal['f2']['ofs']:.2f} cm 1-day lag, and {fal['f2']['over']:.2f} cm zero-drainage accumulation.

Result: Dynamic 6-day catchment storage peak stage `H2` is {_fmt_res('s2_h2', 's2_band')} (six-basin mean {fig['step2_mean']:.2f} cm, band {b2_m[0]:.2f} to {b2_m[1]:.2f}).

### Independent step 3: Overbank floodplain and woody-debris bridge-pier backwater stage (H3)

1. Load `bridge_pier_backwater_log_2024_2026.csv` ({ctrl['s3_raw_rows']:,} raw rows), drop {ctrl['s3_dups_dropped']} exact `survey_event_id` replays to keep {ctrl['s3_clean_rows']:,} hydraulic survey observations, standardize {ctrl['s3_slash_dates']:,} slash dates, and map {ctrl['s3_legacy_mapped']:,} pre-2025 legacy codes. Load `watershed_debris_outlook_2027.xlsx` (`Debris_Outlook_2027`), retaining the 6 `ACTIVE_2027` outlooks while dropping {ctrl['drafts_dropped_s3']} `DRAFT_2026` drafts.
2. Inspect overbank fixed-flow slices above the `100` m3/s bankfull inflection (confirmed blindly by profile-knot search at `{p3['profile_knot']:.1f}` m3/s) and fit the compound-channel hydraulic model `H3 = mu3_b + c1 * min(F, 100) + c2 * max(0, F - 100) + theta3 * W * max(0, F - 100)`, recovering steep in-channel rise (`c1 = {p3['c1']:.4f}` cm per m3/s), flat floodplain plateau (`c2 = {p3['c2']:.4f}` cm per m3/s), and strong post-bankfull woody-debris pier backwater (`theta3 = {p3['theta3']:.4f}` cm per m3/s per debris unit).
3. Evaluate at each basin's active 2027 peak flow and watershed woody-debris index: burn-scar `COLU-REV` (`F = {colu['f27']:.1f}` m3/s, `W = {colu['w27']:.2f}`) reaches `H3 = {colu['s3_h3']:.2f}` cm (versus {rt['rigorous']['s3']['COLU-REV']:.2f} cm under additive debris and {rt['direct']['s3']['COLU-REV']:.2f} cm under a plateau-only curve), while clean high-flow `NECH-PRG` (`F = {nech['f27']:.1f}` m3/s, `W = {nech['w27']:.2f}`) remains on the floodplain plateau at `H3 = {nech['s3_h3']:.2f}` cm (versus {rt['ofs_S3']['s3']['NECH-PRG']:.2f} cm under linear overbank extrapolation and {rt['over_S3']['s3']['NECH-PRG']:.2f} cm under uniform high-debris loading).
4. Validate chronologically by training on 2024-2025 and scoring held-out 2026 overbank survey events (`F >= 120` m3/s, {fal['f3']['n_eval']} events): compound bankfull plus overbank-debris modeling achieves F3 RMSE {fal['f3']['golden']:.2f} cm versus {fal['f3']['rigorous']:.2f} cm additive debris, {fal['f3']['direct']:.2f} cm plateau-only, {fal['f3']['ofs']:.2f} cm linear flow, and {fal['f3']['over']:.2f} cm uniform max-debris.

Result: Overbank floodplain and woody-debris bridge-pier backwater stage `H3` is {_fmt_res('s3_h3', 's3_band')} (six-basin mean {fig['step3_mean']:.2f} cm, band {b3_m[0]:.2f} to {b3_m[1]:.2f}).

### Combine

Sum each active sub-basin's three mutually exclusive hydraulic stage components at full precision per `BCRBFA_Freshet_Levee_Standard_2027.pdf` Section 2 (`Total = H1 + H2 + H3`) and classify against the inclusive `320 cm` statutory line: {combine_str}. Six-basin unweighted mean equals {fig['network_mean_cm']:.2f} cm (flagged four-basin mean {fig['req_mean_cm']:.2f} cm; routine two-basin mean {fig['rtn_mean_cm']:.2f} cm), with minimum clearance {fig['min_clearance_cm']:.2f} cm (`{fig['min_clearance_basin']}`). Across all {cart['n_combos']:,} Cartesian combinations of the {fig['n_s1_variants']} Step 1, {fig['n_s2_variants']} Step 2, and {fig['n_s3_variants']} Step 3 blind estimators, {cart['n_flips']} flip any basin's statutory classification (minimum Cartesian margin {cart['min_margin']:.2f} cm).

## Alternative Answers / Paths

Valid routes:
- Step 1 two-stage off-storm gate calibration using intercept-free OLS, intercept-included OLS, median ratio, Huber-robust regression, and inflow-weighted WLS: place `THOM-KAM` at {ar['s1_2st_thom'][0]:.2f} to {ar['s1_2st_thom'][1]:.2f} cm and `PEAC-FSJ` at {ar['s1_2st_peac'][0]:.2f} to {ar['s1_2st_peac'][1]:.2f} cm, keeping all six classifications unchanged.
- Step 1 joint storm-bypass panel OLS, Huber-robust joint estimation, basin-specific bypass gains, and 2025-2026 sub-window naturalized fits: place `THOM-KAM` at {ar['s1_jnt_thom'][0]:.2f} to {ar['s1_jnt_thom'][1]:.2f} cm and `PEAC-FSJ` at {ar['s1_jnt_peac'][0]:.2f} to {ar['s1_jnt_peac'][1]:.2f} cm, keeping all six classifications unchanged.
- Step 2 coupled storage-recursion Huber-robust regression, storage-weighted WLS, ridge-regularized stage fits, and basin-specific recession dynamics: place `SKEE-TER` at {ar['s2_ssm_skee'][0]:.2f} to {ar['s2_ssm_skee'][1]:.2f} cm and `PEAC-FSJ` at {ar['s2_ssm_peac'][0]:.2f} to {ar['s2_ssm_peac'][1]:.2f} cm, keeping all six classifications unchanged.
- Step 2 reduced-form 12-day Koyck distributed-lag profile estimation, 2025-2026 sub-window routing, and leave-`SKEE-TER`-out shared catchment dynamics: place `SKEE-TER` at {ar['s2_alt_skee'][0]:.2f} to {ar['s2_alt_skee'][1]:.2f} cm and `PEAC-FSJ` at {ar['s2_alt_peac'][0]:.2f} to {ar['s2_alt_peac'][1]:.2f} cm, keeping all six classifications unchanged.
- Step 3 profile-estimated bankfull knot (`{p3['profile_knot']:.1f}` m3/s), Huber-robust and flow-weighted bankfull-hinge fits, and smooth softplus overbank transition models: place `COLU-REV` at {ar['s3_hng_colu'][0]:.2f} to {ar['s3_hng_colu'][1]:.2f} cm and `NECH-PRG` at {ar['s3_hng_nech'][0]:.2f} to {ar['s3_hng_nech'][1]:.2f} cm, keeping all six classifications unchanged.
- Step 3 strictly overbank-slice regression (`F >= 105` m3/s), additive-plus-interaction debris hinge, and 2025-2026 sub-window estimation: place `COLU-REV` at {ar['s3_slc_colu'][0]:.2f} to {ar['s3_slc_colu'][1]:.2f} cm and `NECH-PRG` at {ar['s3_slc_nech'][0]:.2f} to {ar['s3_slc_nech'][1]:.2f} cm, filing identical levee mandates across all {cart['n_combos']:,} Cartesian combinations.

Tempting wrong approaches:
- Standard rigorous hydrology workflow using recorded-stage rating curves without bypass naturalization (Step 1), fixed Day-0 antecedent storage (Step 2), and floodplain plateau with additive debris (Step 3): wrongly clears `THOM-KAM` ({rt['rigorous']['tot']['THOM-KAM']:.2f} cm), `SKEE-TER` ({rt['rigorous']['tot']['SKEE-TER']:.2f} cm), and `COLU-REV` ({rt['rigorous']['tot']['COLU-REV']:.2f} cm), leaving only `FRAS-LOW` ({rt['rigorous']['tot']['FRAS-LOW']:.2f} cm) flagged, ruled out by composite 2026 out-of-time falsification F1-F3 ({fal['composite']['rigorous']:.2f} times versus 1.00 golden; `F1` {fal['f1']['rigorous']:.2f} vs {fal['f1']['golden']:.2f}, `F2` {fal['f2']['rigorous']:.2f} vs {fal['f2']['golden']:.2f}, `F3` {fal['f3']['rigorous']:.2f} vs {fal['f3']['golden']:.2f}).
- Over-simplified uniform corrections ignoring approved 2027 bypass relief (Step 1), assuming zero catchment drainage `rho = 1` (Step 2), and applying uniform maximum watershed debris across every basin (Step 3): wrongly flag `PEAC-FSJ` ({rt['over_S1']['tot']['PEAC-FSJ']:.2f} cm under Step 1 over-correction and {rt['over_S3']['tot']['PEAC-FSJ']:.2f} cm under Step 3 over-correction) and `NECH-PRG` ({rt['over_S2']['tot']['NECH-PRG']:.2f} cm under Step 2 over-correction and {rt['over_S3']['tot']['NECH-PRG']:.2f} cm under Step 3 over-correction), ruled out by composite falsification F1-F3 ({fal['composite']['over']:.2f} times versus 1.00 golden).
"""
    assert "\u2014" not in body and "\u2013" not in body, "Em/en dash found in submission.md!"
    with open(SUBMISSION_PATH, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"Wrote {SUBMISSION_PATH} ({len(body):,} bytes).")


if __name__ == "__main__":
    write_submission()
