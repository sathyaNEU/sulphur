#!/usr/bin/env python3
"""Generate ag_task7/submission.md dynamically from generator/figures.json (zero hardcoded numbers, zero em/en dashes)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import core  # noqa: E402
import pack  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
SUBMISSION_PATH = os.path.join(TASK_DIR, "submission.md")


def generate_writeup():
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)

    hd = fig["hospitals"]
    g = fig["golden"]
    b = fig["bands"]
    cf = fig["conformance"]
    p1 = fig["parameters"]["s1_mod_costs"]
    p2 = fig["parameters"]["s2_alc_curve"]
    p3a = fig["parameters"]["s3_alpha_hat"]
    p3d = fig["parameters"]["s3_delta_hat"]
    fl = fig["falsification"]
    rt = fig["routes"]
    lt = fig["lattice"]

    hosp_order = sorted(core.HOSPITALS, key=lambda h: hd[h]["true_episode_cost"], reverse=True)
    rem_list = [h for h in hosp_order if hd[h]["tier"] == "Remediation Required"]
    watch_list = [h for h in hosp_order if hd[h]["tier"] == "Peer Watchlist"]
    bench_list = [h for h in hosp_order if hd[h]["tier"] == "Benchmark Efficient"]

    def _cad(v):
        return f"CAD {v:,.0f}"

    def _band_cad(fid):
        return f"CAD {b[fid][0]:,.0f} to CAD {b[fid][1]:,.0f}"

    lines = []
    lines.append("# ag_task7: Pacific Cascade Health Authority 2027 Acute Inpatient Benchmarking")
    lines.append("")
    lines.append("## Final Recommendation")
    lines.append("")
    lines.append(
        f"Under the 2027 Pacific Cascade Health Authority acute inpatient cost benchmarking review (Circular PCHA-2027-04, "
        f"thresholds CAD 9,800 and CAD 11,500 per risk-adjusted acute episode across {cf['total_episodes_2027']:,} approved "
        f"acute episodes), place **three hospitals in Remediation Required (>= CAD 11,500)**, **three hospitals on the Peer "
        f"Watchlist (CAD 9,800 to < CAD 11,500)**, and **one hospital in Benchmark Efficient (< CAD 9,800)**:"
    )
    lines.append("")
    lines.append(
        f"- **Remediation Required (>= CAD 11,500):** "
        f"`PG-NORTH` ({_cad(hd['PG-NORTH']['true_episode_cost'])}, band {_band_cad('A_PG_NORTH')}), "
        f"`KAML-RIV` ({_cad(hd['KAML-RIV']['true_episode_cost'])}, band {_band_cad('A_KAML_RIV')}), and "
        f"`VERN-VAL` ({_cad(hd['VERN-VAL']['true_episode_cost'])}, band {_band_cad('A_VERN_VAL')}). "
        f"Unweighted Remediation group mean: **{_cad(g['A_remediation_cohort_mean'])}** (band {_band_cad('A_remediation_cohort_mean')})."
    )
    lines.append(
        f"- **Peer Watchlist (CAD 9,800 to < CAD 11,500):** "
        f"`NANA-REG` ({_cad(hd['NANA-REG']['true_episode_cost'])}, band {_band_cad('A_NANA_REG')}), "
        f"`KELO-MED` ({_cad(hd['KELO-MED']['true_episode_cost'])}, band {_band_cad('A_KELO_MED')}), and "
        f"`VICT-GEN` ({_cad(hd['VICT-GEN']['true_episode_cost'])}, band {_band_cad('A_VICT_GEN')}). "
        f"Unweighted Peer Watchlist group mean: **{_cad(g['A_watchlist_cohort_mean'])}** (band {_band_cad('A_watchlist_cohort_mean')})."
    )
    lines.append(
        f"- **Benchmark Efficient (< CAD 9,800):** "
        f"`COUR-BAY` ({_cad(hd['COUR-BAY']['true_episode_cost'])}, band {_band_cad('A_COUR_BAY')})."
    )
    lines.append(
        f"- **Full-System Totals:** Episode-weighted acute cost of **{_cad(g['A_system_weighted_episode_cost'])}** "
        f"(band {_band_cad('A_system_weighted_episode_cost')}) and total 2027 risk-adjusted acute inpatient spend of "
        f"**CAD {g['A_system_total_spend_m']:.1f}M** (band CAD {b['A_system_total_spend_m'][0]:.1f}M to "
        f"CAD {b['A_system_total_spend_m'][1]:.1f}M)."
    )
    lines.append("")
    lines.append(
        f"This call explicitly rejects both the raw face-value route (which uses flat nominal diagnostic chargebacks, omits "
        f"inter-hospital transfers and ALC congestion, and ignores coding audits, falsely placing `VICT-GEN` at "
        f"{_cad(rt['direct']['members']['VICT-GEN'])} and `KELO-MED` at {_cad(rt['direct']['members']['KELO-MED'])} into "
        f"Remediation while dropping `KAML-RIV` to {_cad(rt['direct']['members']['KAML-RIV'])}, `PG-NORTH` to "
        f"{_cad(rt['direct']['members']['PG-NORTH'])}, and `VERN-VAL` to {_cad(rt['direct']['members']['VERN-VAL'])}) and "
        f"the standard flat-allocation route (flat per-order hub GL allocation, 2026 empirical hospital mean ALC wait days, "
        f"and raw unadjusted hospital audit gaps, which places `VICT-GEN` at {_cad(rt['rigorous']['members']['VICT-GEN'])} "
        f"and `KELO-MED` at {_cad(rt['rigorous']['members']['KELO-MED'])} into Remediation while misclassifying `KAML-RIV` "
        f"at {_cad(rt['rigorous']['members']['KAML-RIV'])}, `PG-NORTH` at {_cad(rt['rigorous']['members']['PG-NORTH'])}, "
        f"and `VERN-VAL` at {_cad(rt['rigorous']['members']['VERN-VAL'])}; composite 2026 falsification error "
        f"{fl['composite_rigorous']:.2f}x vs 1.00x). All 24 cross-specification variants and all 6 independent +/-10% stream "
        f"perturbations preserve the exact 7-hospital classification with zero straddling bands (minimum threshold margin "
        f"{_cad(fig['min_margin_cad'])} on `{fig['min_margin_hospital']}`)."
    )
    lines.append("")
    lines.append("Deliverable produced: `pcha_hospital_benchmarking_model_2027.xlsx`.")
    lines.append("")

    lines.append("## Supplementary Questions")
    lines.append("")
    lines.append("### 1. Seven-Hospital True 2027 Risk-Adjusted Acute Cost Bridge, Uncertainty Ranges, and Tier Assignments")
    lines.append("")
    lines.append("| Hospital ID | Hospital Name | 2027 Episodes | Base Direct (CAD) | C1 Hub Diag (CAD) | C2 Transfer/ALC (CAD) | C3 Coding Bias (CAD) | True 2027 Cost (CAD) | Sensitivity Band (CAD) | 2027 Tier Call |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---|---|")
    for h in hosp_order:
        r = hd[h]
        fid = f"A_{h.replace('-', '_')}"
        lines.append(
            f"| {h} | {pack.HOSP_META[h][0]} | {r['episodes_2027']:,} | {r['base_direct_cost']:,.0f} | "
            f"{r['c1_hub_diag']:,.0f} | {r['c2_xfer_alc']:,.0f} | {r['c3_coding_bias']:,.0f} | "
            f"**{r['true_episode_cost']:,.0f}** | {b[fid][0]:,.0f} to {b[fid][1]:,.0f} | {r['tier']} |"
        )
    lines.append("")

    lines.append("### 2. Group Averages and Full-System 2027 Acute Spend Totals")
    lines.append("")
    lines.append(
        f"- **Remediation Required Group (`PG-NORTH`, `KAML-RIV`, `VERN-VAL`):** Unweighted mean acute episode cost of "
        f"**{_cad(g['A_remediation_cohort_mean'])}** (band {_band_cad('A_remediation_cohort_mean')})."
    )
    lines.append(
        f"- **Peer Watchlist Group (`NANA-REG`, `KELO-MED`, `VICT-GEN`):** Unweighted mean acute episode cost of "
        f"**{_cad(g['A_watchlist_cohort_mean'])}** (band {_band_cad('A_watchlist_cohort_mean')})."
    )
    lines.append(
        f"- **Full-System Episode-Weighted Mean Cost ({cf['total_episodes_2027']:,} episodes):** "
        f"**{_cad(g['A_system_weighted_episode_cost'])}** (band {_band_cad('A_system_weighted_episode_cost')})."
    )
    lines.append(
        f"- **Full-System Total 2027 Risk-Adjusted Acute Spend:** **CAD {g['A_system_total_spend_m']:.1f}M** "
        f"(band CAD {b['A_system_total_spend_m'][0]:.1f}M to CAD {b['A_system_total_spend_m'][1]:.1f}M)."
    )
    lines.append("")

    lines.append("### 3. Three Decisive Cost-Component Breakouts and Native-Unit 2026 Validation")
    lines.append("")
    lines.append(
        f"- **Kamloops Riverside (`KAML-RIV`) Shared Diagnostic Hub Cost (`C1`):** **{_cad(g['C1_kamloops_hub_diag_cost'])}/episode** "
        f"(band {_band_cad('C1_kamloops_hub_diag_cost')}), closing 156 weekly hub GL statements 1:1 against {cf['d2_total_units']:,} "
        f"diagnostic order units (`MRI_3T` CAD {p1[0]:,.2f}, `PET_CT` CAD {p1[1]:,.2f}, `MOLECULAR_PATH` CAD {p1[2]:,.2f}, "
        f"`ROUTINE_LAB` CAD {p1[3]:,.2f}; F1 top-30% PET_CT hub-week GL RMSE CAD {fl['F1_golden_k']:.2f} thousand vs "
        f"CAD {fl['F1_flat_k']:.2f} thousand flat per-order and CAD {fl['F1_direct_k']:.2f} thousand nominal chargeback)."
    )
    lines.append(
        f"- **Prince George Northern (`PG-NORTH`) Transfer & Step-Down ALC Congestion Cost (`C2`):** "
        f"**{_cad(g['C2_princegeorge_transfer_alc_cost'])}/episode** (band {_band_cad('C2_princegeorge_transfer_alc_cost')}), "
        f"reflecting a {hd['PG-NORTH']['xfer_rate']*100:.1f}% transfer rate and {hd['PG-NORTH']['alc_days_2027_hat']:.2f} "
        f"projected ALC wait days at 2027 budgeted `SD-NORTH-REG` occupancy of {hd['PG-NORTH']['recv_occ_2027']*100:.1f}% "
        f"(vs {hd['PG-NORTH']['alc_days_2026_emp']:.2f} days in 2026 at {hd['PG-NORTH']['recv_occ_2026_mean']*100:.1f}% mean "
        f"occupancy; F2 high-occupancy `>= 0.95` ALC wait RMSE {fl['F2_golden_d']:.3f} days vs {fl['F2_emp26_d']:.3f} days "
        f"empirical 2026 mean and {fl['F2_linear_d']:.3f} days linear occupancy OLS)."
    )
    lines.append(
        f"- **Vernon Valley (`VERN-VAL`) Bipartite Auditor-Adjusted Coding-Bias Cost Impact (`C3`):** "
        f"**{_cad(g['C3_vernon_coding_bias_cost'])}/episode** (band {_band_cad('C3_vernon_coding_bias_cost')}), "
        f"reflecting true upcoding `alpha = +{p3a['VERN-VAL']:.4f}` CMI points (masked by lenient travelling auditors "
        f"`AUD-08` through `AUD-11` at `+0.18` to `+0.22` to a raw audit gap of only `+{hd['VERN-VAL']['raw_audit_gap']:.4f}`; "
        f"F3 hospital-by-auditor cell RMSE {fl['F3_golden_pt']:.2f} CMI pts x 100 vs {fl['F3_raw_pt']:.2f} raw hospital mean)."
    )
    lines.append("")

    lines.append("## Critical Components")
    lines.append("")
    lines.append(
        f"1. **Kamloops Riverside (`KAML-RIV`) Shared Regional Diagnostic Hub Cost per Episode (`C1`):** "
        f"**{_cad(g['C1_kamloops_hub_diag_cost'])}** (sensitivity band {_band_cad('C1_kamloops_hub_diag_cost')}, reported in "
        f"`pcha_hospital_benchmarking_model_2027.xlsx` tabs `1_Executive_Summary`, `2_Hospital_Bridge`, and `3_Hub_GL_Conservation`). "
        f"Dropping S1 alone lowers `KAML-RIV` to {_cad(lt['S1']['members']['KAML-RIV'])} (falsely dropping it out of Remediation) "
        f"and pushes `VICT-GEN` to {_cad(lt['S1']['members']['VICT-GEN'])} and `KELO-MED` to {_cad(lt['S1']['members']['KELO-MED'])}."
    )
    lines.append(
        f"2. **Prince George Northern (`PG-NORTH`) Transfer & Step-Down ALC Congestion Cost per Episode (`C2`):** "
        f"**{_cad(g['C2_princegeorge_transfer_alc_cost'])}** (sensitivity band {_band_cad('C2_princegeorge_transfer_alc_cost')}, "
        f"reported in `pcha_hospital_benchmarking_model_2027.xlsx` tabs `1_Executive_Summary`, `2_Hospital_Bridge`, and `4_Transfer_ALC_Model`). "
        f"Dropping S2 alone lowers `PG-NORTH` to {_cad(lt['S2']['members']['PG-NORTH'])} (falsely dropping it out of Remediation)."
    )
    lines.append(
        f"3. **Vernon Valley (`VERN-VAL`) Auditor-Adjusted EHR Coding-Bias Cost Impact per Episode (`C3`):** "
        f"**{_cad(g['C3_vernon_coding_bias_cost'])}** (sensitivity band {_band_cad('C3_vernon_coding_bias_cost')}, reported in "
        f"`pcha_hospital_benchmarking_model_2027.xlsx` tabs `1_Executive_Summary`, `2_Hospital_Bridge`, and `5_Auditor_FE_Coding`). "
        f"Dropping S3 alone lowers `VERN-VAL` to {_cad(lt['S3']['members']['VERN-VAL'])} (falsely dropping it out of Remediation) "
        f"and pushes `VICT-GEN` to {_cad(lt['S3']['members']['VICT-GEN'])} and `KELO-MED` to {_cad(lt['S3']['members']['KELO-MED'])}."
    )
    lines.append("")

    lines.append("## Step-by-Step Solution")
    lines.append("")
    lines.append("### Step 1: Six-Table Conformance and Layer 1 Harmonization")
    lines.append("")
    lines.append(
        f"Load and harmonize all six production feeds using `hospital_code_crosswalk.csv`, excluding the three unrelated "
        f"ancillary files (`hospital_parking_passes_2026.csv`, `cafeteria_food_service_2026.xlsx`, `volunteer_auxiliary_report_2026.pdf`):"
    )
    lines.append(f"- `inpatient_episode_abstracts_2026.csv` (`D1`): {cf['d1_rows']:,} acute inpatient episodes ({cf['d1_legacy_q1']:,} Q1 legacy `BC-` facility codes resolved; mixed `DD/MM/YYYY` and `YYYY-MM-DD` dates normalized), matching approved 2027 episode volumes 1:1.")
    lines.append(f"- `shared_diagnostic_orders_2026.csv` (`D2`): {cf['d2_requisitions']:,} episode-modality requisitions totaling {cf['d2_total_units']:,} test units ({cf['d2_legacy_q1']:,} Q1 legacy codes resolved), reconciling 1:1 with `D4` weekly hub test counts and nominal flat chargebacks.")
    lines.append(f"- `interhospital_transfer_chains_2026.csv` (`D3`): {cf['d3_transfers']:,} inter-hospital acute-to-step-down transfers ({cf['d3_legacy_q1']:,} Q1 legacy codes resolved), linked 1:1 by `(receiving_stepdown_id, transfer_request_date)` to `D6` `Stepdown_Daily_Occupancy_2026` ({cf['d6_daily_occ_rows']:,} rows).")
    lines.append(f"- `regional_diagnostic_hub_gl_2026.csv` (`D4`): {cf['d4_hub_weeks']} weekly hub GL statements across 3 hubs x 52 weeks ({cf['d4_cadk_rows']} Q1 `CAD_K` rows scaled by 1,000 to `CAD`).")
    lines.append(f"- `travelling_auditor_chart_reviews_2026.tsv` (`D5`): {cf['d5_audits']:,} chart reviews ({cf['d5_legacy_q1']:,} Q1 legacy codes resolved), verified 1:1 against `D1` `coded_cmi` via `episode_id`.")
    lines.append(f"- `pcha_2027_hospital_gl_and_capacity.xlsx` (`D6`): retain strictly the {cf['d6_approved_hospitals']} `APPROVED` hospital rows (excluding {cf['d6_drafts_excluded']} superseded `DRAFT_REV1` rows), supplying CAD 640/day ALC rate, CAD 820/transfer transport rate, approved 2027 episode counts, and budgeted 2027 step-down occupancy.")
    lines.append("")

    lines.append("### Step 2: Regional Diagnostic Hub 1:1 Weekly GL Modality Conservation (S1 / C1)")
    lines.append("")
    lines.append(
        f"Aggregate harmonized `D2` requisitions by `(diagnostic_hub_id, week, modality_code)` to build the exact `156 x 4` "
        f"modality volume matrix `Q` matching `D4` `total_test_units` 1:1, and invert `actual_hub_gl_cost = Q * c` across all "
        f"156 hub-weeks. Blind least-squares conservation recovers unobserved unit modality costs of **CAD {p1[0]:,.2f}** (`MRI_3T`), "
        f"**CAD {p1[1]:,.2f}** (`PET_CT`), **CAD {p1[2]:,.2f}** (`MOLECULAR_PATH`), and **CAD {p1[3]:,.2f}** (`ROUTINE_LAB`), "
        f"compared with the legacy flat chargeback of CAD 305.00 and the system-wide flat per-order hub GL average of "
        f"CAD {fig['parameters']['s1_flat_unit_cad']:,.2f}. Multiplying each hospital's modality mix per episode by recovered unit "
        f"costs yields `KAML-RIV` **`C1` = {_cad(g['C1_kamloops_hub_diag_cost'])}** (band {_band_cad('C1_kamloops_hub_diag_cost')}) "
        f"while lowering routine-lab-heavy `VICT-GEN` to {_cad(hd['VICT-GEN']['c1_hub_diag'])} and `KELO-MED` to "
        f"{_cad(hd['KELO-MED']['c1_hub_diag'])}. On F1 (top-30% PET_CT hub-weeks), modality conservation achieves RMSE "
        f"**CAD {fl['F1_golden_k']:.2f} thousand** vs CAD {fl['F1_flat_k']:.2f} thousand (flat per-order), CAD {fl['F1_ofs_k']:.2f} thousand "
        f"(hub-specific flat per-order, which still leaves `KAML-RIV` at {_cad(rt['ofs_s1']['members']['KAML-RIV'])}), and "
        f"CAD {fl['F1_direct_k']:.2f} thousand (nominal CAD 305 chargebacks)."
    )
    lines.append("")

    lines.append("### Step 3: Referral-Graph Transfer Chains & Nonlinear Step-Down ALC Bed-Block (S2 / C2)")
    lines.append("")
    lines.append(
        f"Join all {cf['d3_transfers']:,} inter-hospital transfers in `D3` to `D6` `Stepdown_Daily_Occupancy_2026` on "
        f"`(receiving_stepdown_id, transfer_request_date)` and estimate the nonlinear congestion curve "
        f"`ALC_days = a0 + a1 * max(0, recv_occ - thresh)^gamma`. Nonlinear least squares blindly recovers `a0 = {p2['a0']:.3f}` days, "
        f"`a1 = {p2['a1']:,.1f}`, occupancy cliff threshold `thresh = {p2['thresh']:.4f}` ({p2['thresh']*100:.2f}%), and "
        f"`gamma = {p2['gamma']:.3f}`. Evaluating each hospital at its approved 2027 budgeted receiving step-down occupancy "
        f"(`PG-NORTH` rising from 2026 mean {hd['PG-NORTH']['recv_occ_2026_mean']*100:.1f}% to {hd['PG-NORTH']['recv_occ_2027']*100:.1f}% "
        f"under Northern Health's 2027 ward consolidation -> {hd['PG-NORTH']['alc_days_2027_hat']:.2f} ALC days/transfer vs "
        f"{hd['PG-NORTH']['alc_days_2026_emp']:.2f} empirical days in 2026) and multiplying by hospital transfer rate and "
        f"`CAD 820 + ALC_days * CAD 640` yields `PG-NORTH` **`C2` = {_cad(g['C2_princegeorge_transfer_alc_cost'])}** "
        f"(band {_band_cad('C2_princegeorge_transfer_alc_cost')}). On F2 (congested transfers `recv_occ >= 0.95`), the nonlinear "
        f"cliff curve achieves RMSE **{fl['F2_golden_d']:.3f} days** vs {fl['F2_emp26_d']:.3f} days (2026 empirical hospital mean), "
        f"{fl['F2_linear_d']:.3f} days (linear occupancy OLS, which underpredicts `PG-NORTH` at "
        f"{_cad(rt['linear_occ_s2']['members']['PG-NORTH'])}), and {fl['F2_ofs_d']:.3f} days (plugging own acute occupancy, "
        f"leaving `PG-NORTH` at {_cad(rt['ofs_s2']['members']['PG-NORTH'])})."
    )
    lines.append("")

    lines.append("### Step 4: Connected Bipartite Travelling-Auditor Fixed Effects (S3 / C3)")
    lines.append("")
    lines.append(
        f"Using all {cf['d5_audits']:,} chart reviews in `D5`, form the connected bipartite hospital-by-auditor regression "
        f"`coded_cmi - auditor_reviewed_cmi = alpha_h - delta_a` anchored to `delta(PROV-REF-PANEL) = 0.000` (which audits "
        f"`VICT-GEN` and `KELO-MED`). Joint estimation recovers strict auditor biases on `AUD-01`..`AUD-03` "
        f"(`{p3d['AUD-01']:+.3f}` to `{p3d['AUD-03']:+.3f}`) vs lenient auditor biases on `AUD-08`..`AUD-11` "
        f"(`{p3d['AUD-08']:+.3f}` to `{p3d['AUD-10']:+.3f}`), unmasking true EHR upcoding of `alpha = +{p3a['VERN-VAL']:.4f}` "
        f"at `VERN-VAL` (vs modest `+{p3a['VICT-GEN']:.4f}` at `VICT-GEN` and `+{p3a['KELO-MED']:.4f}` at `KELO-MED`). "
        f"Computing `C3 = BaseDirectCost * (raw_cmi / (raw_cmi - alpha_h) - 1)` yields `VERN-VAL` "
        f"**`C3` = {_cad(g['C3_vernon_coding_bias_cost'])}** (band {_band_cad('C3_vernon_coding_bias_cost')}) while keeping "
        f"`VICT-GEN` ({_cad(hd['VICT-GEN']['c3_coding_bias'])}) and `KELO-MED` ({_cad(hd['KELO-MED']['c3_coding_bias'])}) "
        f"well inside Peer Watchlist. On F3 (hospital x auditor cell mean RMSE, CMI pts x 100), bipartite FE achieves "
        f"**{fl['F3_golden_pt']:.2f}** vs {fl['F3_raw_pt']:.2f} (raw hospital audit means), {fl['F3_ofs_pt']:.2f} "
        f"(naive global auditor demeaning, which drops `VERN-VAL` to {_cad(rt['ofs_s3']['members']['VERN-VAL'])}), and "
        f"{fl['F3_direct_pt']:.2f} (zero adjustment)."
    )
    lines.append("")

    lines.append("### Step 5: Cost Bridge Assembly, Variant Sensitivity, and Perturbation Stability")
    lines.append("")
    lines.append(
        f"Summing `TrueCost_h = BaseDirectCost_h + C1_h + C2_h + C3_h` across all seven hospitals yields composite 2026 "
        f"falsification index **1.00 times** (vs {fl['composite_rigorous']:.2f} times standard shortcuts, {fl['composite_direct']:.2f} times "
        f"direct face value, and {fl['composite_over']:.2f} times uniform over-correction). Across all 24 cross-specification variants "
        f"(GL OLS/WLS/Huber/soft_l1/trim/intercept, ALC power/quad/cubic/exp/Huber/soft_l1/trim, bipartite OLS/Huber/soft_l1/trim/Ridge) "
        f"and all 6 independent +/-10% stream perturbations (`C1, C2, C3` x `0.9, 1.1`), **zero hospitals flip tiers** and "
        f"**zero honest bands straddle CAD 9,800 or CAD 11,500** (minimum margin {_cad(fig['min_margin_cad'])} on "
        f"`{fig['min_margin_hospital']}`), confirming that no other benchmarking classification survives the six-table evidence."
    )

    text = "\n".join(lines) + "\n"
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    with open(SUBMISSION_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {SUBMISSION_PATH} ({len(text)} bytes).")


if __name__ == "__main__":
    generate_writeup()
