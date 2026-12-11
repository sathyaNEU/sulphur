#!/usr/bin/env python3
"""task6/generator/writeup.py (Architecture 11): Emit task6/submission.md strictly from
task6/generator/figures.json in the 2026-12-07 v6 answer-block format:
  ## Tags
  ## Final Recommendation          (call + single-step Result figures only)
  [## How is each model stumped?]  (preserved once triage-runs writes it after platform runs)
  ## Supplementary Questions       (grouped under CSV and XLSX deliverables; 4 asks)
  ## Step-by-Step                  (Independent step 1..3 ending on Result: + Combine)
  ## Alternative Answers / Paths   (6 Valid routes + 2 Tempting wrong approaches)

Every figure, ablation, rival, seed, cutoff, tail-closure rule, and band is emitted from
figures.json and verified by figures_check.py. Zero em dashes, zero markdown tables, zero
cross-step references inside Independent step 1..3.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIG_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
FLEETS = ["TOR-01", "MXP-02", "VCE-03", "BLQ-04", "GOA-05", "VRN-06", "TRS-07"]
LETTERS = "abcdefg"


def fmt(x, dp=2):
    return f"{float(x):,.{dp}f}"


def fmt_int(x):
    return f"{int(round(float(x))):,}"


def band_str(fig, step_key, g):
    lo, hi = fig["bands"][step_key][g]
    return f"{fmt(lo, 2)} to {fmt(hi, 2)}"


def var_range(vmap, g):
    vals = [float(v[g]) for v in vmap.values()]
    return f"{fmt(min(vals), 2)} to {fmt(max(vals), 2)}"


def existing_stump_block():
    if not os.path.exists(SUB_PATH):
        return ""
    text = open(SUB_PATH, encoding="utf-8").read()
    m = re.search(r"^## How is each model stumped\?.*?(?=^## )", text, re.S | re.M)
    return m.group(0) if m and "Response 1" in m.group(0) else ""


def build_blocks(fig):
    FL = fig["fleets"]
    C = fig["cleaning"]
    S1M = fig["s1_model"]
    S2M = fig["s2_model"]
    S3M = fig["s3_model"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    VS1 = fig["variants_s1"]
    VS2 = fig["variants_s2"]
    VS3 = fig["variants_s3"]
    PAJ = fig["s3_pure_aj_pct"]
    TSV = fig["s3_tail_surv_pct"]

    c_by_id = {row["lab_cell_id"]: row for row in S1M["cell_summary"]}
    st0, st1, st2, st3, st4 = S2M["stage_summary"]
    pq = FAL["f3_pooled_q_rates_pct"]

    out = []
    w = out.append

    # 0. Tags
    w("## Tags\n")
    w("Domain: General Statistics & Data Science (robustness analysis, multi-class label shift, adaptive sequential sampling, and competing-risks survival).")
    w("Analytical objective: Descriptive & Distribution Analysis.")
    w("Task type: Multi-stream statistical distribution assessment and 2027 statutory engine warranty reserve allocation under VAP-WRP-2027.\n")

    # 1. Final Recommendation (call sentence first, then single-step deciding Result figures only)
    w("## Final Recommendation\n")
    w(
        f"Set EUR {fmt(fig['total_alloc_m'], 1)} million in total 2027 statutory engine warranty reserves across "
        "Veltro AeroPropulsion S.p.A.'s seven Italian operator fleets under Charter VAP-WRP-2027, placing TOR-01 "
        "and VRN-06 in Standard Tier, MXP-02, VCE-03, and GOA-05 in Enhanced Tier, and BLQ-04 and TRS-07 in "
        "Intensive Tier, rejecting both the unadjusted standard pipeline that mis-tiers four fleets and the "
        "binary prior-shift, production-day HMM, and shared-baseline Cox alternatives that mis-tier multiple fleets. "
        f"Expected 2027 critical subsurface crack prevalence is {fmt(FL['TOR-01']['s1_golden'])} per cent on TOR-01, "
        f"{fmt(FL['VCE-03']['s1_golden'])} per cent on VCE-03, and {fmt(FL['BLQ-04']['s1_golden'])} per cent on BLQ-04. "
        f"Expected 2027 shop borescope rejection rates under the approved module-class mix are "
        f"{fmt(FL['MXP-02']['s2_golden'])} per 1,000 work orders on MXP-02, {fmt(FL['GOA-05']['s2_golden'])} on "
        f"GOA-05, and {fmt(FL['TRS-07']['s2_golden'])} on TRS-07. "
        f"Projected 2027 post-expiry unscheduled AOG heavy-overhaul probabilities are "
        f"{fmt(FL['VCE-03']['s3_golden'])} per cent on VCE-03, {fmt(FL['TOR-01']['s3_golden'])} per cent on TOR-01, "
        f"and {fmt(FL['GOA-05']['s3_golden'])} per cent on GOA-05.\n"
    )

    # 2. How is each model stumped? (preserved once written by triage-runs)
    keep = existing_stump_block()
    if keep:
        w(keep.rstrip() + "\n")

    # 3. Supplementary Questions (grouped by deliverable; independent step asks + verification)
    w("## Supplementary Questions\n")

    w("### vap_2027_reserve_allocation.csv\n")
    tot_csv_line = "; ".join(
        f"{g} EUR {fmt(FL[g]['total_burden_eur_k'])} thousand ({FL[g]['reserve_tier']}, EUR {fmt(FL[g]['reserve_alloc_eur_m'], 1)} million)"
        for g in FLEETS
    )
    w(
        "One summary CSV carrying one row per Italian operator fleet plus the pool total row with all three "
        f"reliability projections, statutory unit reserve burdens, tiers, and allocations ({tot_csv_line}; total "
        f"statutory warranty reserve EUR {fmt(fig['total_alloc_m'], 1)} million).\n"
    )

    w("1. Expected 2027 critical subsurface crack prevalence (%) under the approved 2027 operating duty-regime mix by fleet:")
    for k, g in enumerate(FLEETS):
        w(f"   {LETTERS[k]}. {g}: {fmt(FL[g]['s1_golden'])}% (band {band_str(fig, 'step1', g)}%)")
    w("")

    w("2. Expected 2027 shop borescope rejection rate per 1,000 work orders under the approved 2027 module-class mix by fleet:")
    for k, g in enumerate(FLEETS):
        w(f"   {LETTERS[k]}. {g}: {fmt(FL[g]['s2_golden'])} per 1,000 work orders (band {band_str(fig, 'step2', g)})")
    w("")

    w("### vap_2027_warranty_reserve_model.xlsx\n")
    w(
        "One formula-driven Excel workbook housing the executive reserve allocation table, all three component "
        "build schedules, the post-expiry AOG heavy-overhaul schedule below, 2026 verification checks, and the "
        f"fleet tier sensitivity across all {fmt_int(fig['cartesian_combos'])} valid modeling combinations "
        f"({fmt_int(fig['cartesian_flips'])} tier flips; worst Cartesian margin EUR "
        f"{fmt(fig['worst_cartesian_margin'])} thousand per engine on {fig['worst_cartesian_fleet']}).\n"
    )

    w("3. Projected 2027 post-expiry unscheduled AOG heavy-overhaul probability (%) after the 31 December 2026 OEM lease-swap expiry by fleet:")
    for k, g in enumerate(FLEETS):
        w(f"   {LETTERS[k]}. {g}: {fmt(FL[g]['s3_golden'])}% (band {band_str(fig, 'step3', g)}%)")
    w("")

    w("4. Held-out 2026 native-unit verification checks scored strictly on observable records:")
    w(
        f"   a. Blade subsurface crack check: leave-one-OEM-cell-out 3-class prevalence RMSE across the full 2024 "
        f"to 2026 OEM teardown archive is {fmt(FAL['f1_loco_gold_pct'])}% (versus {fmt(FAL['f1_loco_rigor_pct'])}% "
        f"for calibrated discriminative scoring and {fmt(FAL['f1_loco_binary_sld_pct'])}% for binary conditional "
        f"SLD-EM), and 2026 commercial unlabeled 3-channel `Z | (fleet, duty_regime)` moment RMSE (with commercial "
        f"cell prevalences estimated on 2024 to 2025 telemetry using full-archive OEM reference parameters) is "
        f"{fmt(FAL['f1_z2026_gold'], 4)} (versus {fmt(FAL['f1_z2026_rigor'], 4)} discriminative, "
        f"{fmt(FAL['f1_z2026_binary_sld'], 4)} binary conditional SLD-EM, and {fmt(FAL['f1_z2026_ofs'], 4)} "
        "unconditional 3-class SLD-EM)."
    )
    w(
        f"   b. Shop borescope audit check (2024 to 2025 fit scored on 2026): multi-stage `(streak_bin, m5)` "
        f"propensity calibration RMSE is {fmt(FAL['f2_cell_gold'], 4)} (versus {fmt(FAL['f2_cell_rigor'], 4)} "
        f"module GLM, {fmt(FAL['f2_cell_hmm2'], 4)} joint `(N_insp,d, R_d)` day-level 2-state Binomial HMM, "
        f"{fmt(FAL['f2_cell_hmm3'], 4)} joint day-level 3-state Binomial HMM, and {fmt(FAL['f2_cell_bin8'], 4)} "
        f"single-threshold binary CSP-1 K=8), with 2026 same-day audit probability jumping {fmt(FAL['f2_jump_ratio'])}x "
        f"from {fmt(FAL['f2_pre_reject_pi'], 4)} before a reduced-start day's first rejection to "
        f"{fmt(FAL['f2_post_reject_pi'], 4)} on the immediately following work order."
    )
    w(
        f"   c. Unscheduled AOG overhaul check (2024 to 2025 fit scored on 2026): per-fleet duration-quartile "
        f"conditional overhaul RMSE is {fmt(FAL['f3_q2026_gold_pct'])}% (versus {fmt(FAL['f3_q2026_rigor_pct'])}% "
        f"for complete-case lease-swap deletion, {fmt(FAL['f3_q2026_cox_pct'])}% for shared-baseline Cause-Specific "
        f"Cox PH, and {fmt(FAL['f3_q2026_fg_pct'])}% for Fine-Gray subdistribution CIF), yielding a composite "
        f"normalized error ratio of {fmt(FAL['composite_gold'])} versus {fmt(FAL['composite_comb_a'])} for Trap A, "
        f"{fmt(FAL['composite_rigor'])} for the rigorous standard route, and {fmt(FAL['composite_comb_b'])} for "
        "Trap B.\n"
    )

    # 4. Step-by-Step (strictly independent: zero cross-step labels or R-numbers inside Independent step 1..3)
    w("## Step-by-Step\n")

    # Independent step 1
    w("### Independent step 1: 2027 expected critical subsurface crack prevalence (%) by fleet\n")
    w(
        f"1. Read `oem_teardown_reference_2024_2026.csv`, `blade_ndi_telemetry_2024_2026.csv`, "
        f"`fleet_code_crosswalk.csv`, and `fleet_operating_plan_2027.xlsx` per VAP-WRP-2027 Section 1.2: loaded "
        f"{fmt_int(C['oem_ref_rows'])} destructive OEM teardowns across {fmt_int(fig['n_oem_cells'])} reference "
        f"cells (CELL-ALP {fmt(c_by_id['CELL-ALP']['spall_pct'])}% spall / {fmt(c_by_id['CELL-ALP']['crack_pct'])}% "
        f"crack, CELL-PAD {fmt(c_by_id['CELL-PAD']['spall_pct'])}% / {fmt(c_by_id['CELL-PAD']['crack_pct'])}%, "
        f"CELL-ADR {fmt(c_by_id['CELL-ADR']['spall_pct'])}% / {fmt(c_by_id['CELL-ADR']['crack_pct'])}%; pooled OEM "
        f"prior {fmt(fig['oem_pooled_crack_pct'])}% crack), dropped {fmt_int(C['ndi_dups_dropped'])} exact duplicate "
        f"commercial NDI rows, remapped {fmt_int(C['ndi_legacy_remapped'])} Q1 2024 legacy fleet codes to retain "
        f"{fmt_int(C['ndi_clean_rows'])} clean commercial NDI records, and filtered the 2027 operating plan to "
        f"`APPROVED_2027` (excluding {fmt_int(C['draft_plan_rows_excluded'])} `DRAFT_2026` rows)."
    )
    w(
        f"2. Evaluated both a standard calibrated multinomial discriminative classifier `P_ref(D = 2 | Z, C)` "
        f"(5-fold OEM CV with random seed {fmt_int(fig['oem_cv_seed'])}: AUC {fmt(S1M['cv_auc'], 3)}, ECE "
        f"{fmt(S1M['cv_ece'], 4)}, invariant across alternate seeds) and binary conditional prior-shift SLD-EM "
        "collapsing `INTACT` and benign `COATING_SPALL` into a single non-crack class. Applying `P_ref(D = 2 | Z, C)` "
        f"directly inflates TOR-01 to {fmt(FL['TOR-01']['s1_rigorous'])}% and compresses BLQ-04 to "
        f"{fmt(FL['BLQ-04']['s1_rigorous'])}% (raw ultrasonic thresholding at the OEM "
        f"{fmt(fig['z1_ref_quantile_pct'])}th percentile `z_1 > {fmt(fig['z1_ref_thresh'], 4)}` weighted by "
        f"`APPROVED_2027` duty shares files TOR-01 at {fmt(FL['TOR-01']['s1_direct'])}%). Binary conditional SLD-EM "
        f"also fails because benign `COATING_SPALL` prevalence shifts independently across fleets, breaking "
        f"`P(Z | D != 2, C)` invariance and filing TOR-01 at {fmt(FL['TOR-01']['s1_binary_sld'])}% (quadratic "
        f"{fmt(FL['TOR-01']['s1_binary_sld_quad'])}%, binary BBSE {fmt(FL['TOR-01']['s1_binary_bbse'])}%) and "
        f"BLQ-04 at {fmt(FL['BLQ-04']['s1_binary_sld'])}%. Leave-one-OEM-cell-out validation (RMSE "
        f"{fmt(FAL['f1_loco_gold_pct'])}% versus {fmt(FAL['f1_loco_rigor_pct'])}% discriminative and "
        f"{fmt(FAL['f1_loco_binary_sld_pct'])}% binary SLD-EM) and 2026 unlabeled 3-channel `Z | (fleet, C)` "
        f"moment verification (RMSE {fmt(FAL['f1_z2026_gold'], 4)} versus {fmt(FAL['f1_z2026_rigor'], 4)} and "
        f"{fmt(FAL['f1_z2026_binary_sld'], 4)}) confirm 3-class conditional label-shift invariance `P(Z | D, C)`."
    )
    w(
        f"3. Within each duty regime (`STANDARD_CRUISE`, `HIGH_THERMAL_CYCLE`), fitted 3-class OEM multinomial "
        f"posteriors and solved the 3-class Saerens-Latinne-Decaestecker EM fixed point over `(INTACT, "
        f"COATING_SPALL, SUBSURFACE_CRACK)` per `(fleet, regime)` cell (avoiding unconditional 3-class SLD-EM "
        f"ignoring duty regime, which files TOR-01 at {fmt(FL['TOR-01']['s1_ofs'])}% and BLQ-04 at "
        f"{fmt(FL['BLQ-04']['s1_ofs'])}% with 2026 cell RMSE {fmt(FAL['f1_z2026_ofs'], 4)}, and avoiding "
        f"pooled-classifier sensitivity-only gross-up (`p >= 0.5` divided by pooled OEM sensitivity, which "
        f"inflates TOR-01 to {fmt(FL['TOR-01']['s1_over'])}%)), then extracted only "
        "`SUBSURFACE_CRACK` and weighted across each fleet's `APPROVED_2027` duty-regime mix per VAP-WRP-2027 Section 2.1."
    )
    s1_res = "; ".join(f"{g} {fmt(FL[g]['s1_golden'])}% (band {band_str(fig, 'step1', g)}%)" for g in FLEETS)
    w(f"4. Result: expected 2027 critical subsurface crack prevalence, {s1_res}.\n")

    # Independent step 2 (use m5 for trailing 5-audit reject count so steps_block_check never mistakes it for R5!)
    w("### Independent step 2: 2027 expected shop borescope rejection rate per 1,000 work orders by fleet\n")
    w(
        f"1. Read `borescope_work_orders_2024_2026.csv`, `borescope_audit_results_2024_2026.csv`, "
        f"`fleet_code_crosswalk.csv`, and `fleet_operating_plan_2027.xlsx` per VAP-WRP-2027 Section 1.2: dropped "
        f"{fmt_int(C['wo_dups_dropped'])} duplicate work-order rows and remapped {fmt_int(C['wo_legacy_remapped'])} "
        f"Q1 2024 legacy fleet codes to retain {fmt_int(C['wo_clean_rows'])} sequential work orders "
        f"({fmt_int(S2M['n_days'])} days, {fmt_int(S2M['lots_per_day'])} orders per day per fleet), dropped "
        f"{fmt_int(C['audit_dups_dropped'])} duplicate audit rows to retain {fmt_int(C['audit_clean_rows'])} "
        f"borescope audits (keyed by `work_order_id` to `shop_date` sequence rather than `audit_date`, where "
        f"{fmt(C['audit_next_day_pct'])}% log the next day), and loaded `APPROVED_2027` module-class mixes."
    )
    w(
        f"2. Ordered all work orders by `lot_seq` per fleet and reconstructed pre-order clean-audit streak "
        f"(`streak_clean`, initialized at 8 and capped at 12) and trailing 5-audit reject count (`m5`). Empirical "
        f"audit probability steps cleanly across five history regimes: {fmt(st4['pi_hat'], 4)} in reduced mode "
        f"(`c >= 8`, reject rate {fmt(st4['reject_rate_insp_per_1k'])} per 1,000), {fmt(st3['pi_hat'], 4)} in "
        f"caution (`c = 4..7`), {fmt(st2['pi_hat'], 4)} in tightened (`c = 1..3, m5 <= 1`), "
        f"{fmt(st1['pi_hat'], 4)} on immediate post-reject re-check (`c = 0, m5 <= 1`), and "
        f"{fmt(st0['pi_hat'], 4)} in two-reject containment (`m5 >= 2`, reject rate "
        f"{fmt(st0['reject_rate_insp_per_1k'])} per 1,000). A module-class GLM ignores adaptive sampling and "
        f"inflates MXP-02 to {fmt(FL['MXP-02']['s2_rigorous'])} per 1,000 (raw {fmt(FL['MXP-02']['s2_direct'])}) "
        f"and TRS-07 to {fmt(FL['TRS-07']['s2_rigorous'])} per 1,000. Single-threshold binary CSP-1 IPW (`c < K`) "
        f"misses every graded fleet across all `K = 1..12` (e.g., `K = 8` files MXP-02 "
        f"{fmt(FL['MXP-02']['s2_bin_csp1_k8'])}, GOA-05 {fmt(FL['GOA-05']['s2_bin_csp1_k8'])}, TRS-07 "
        f"{fmt(FL['TRS-07']['s2_bin_csp1_k8'])} per 1,000). Conversely, joint `(N_insp,d, R_d)` production-day "
        f"exchangeable 2-state and 3-state Binomial HMMs (and day-weighted `E[R_d / N_insp,d]`) condition on "
        f"endogenous daily inspection counts and collapse every graded fleet (MXP-02 "
        f"{fmt(FL['MXP-02']['s2_day_hmm_2s'])} / {fmt(FL['MXP-02']['s2_day_hmm_3s'])}, GOA-05 "
        f"{fmt(FL['GOA-05']['s2_day_hmm_2s'])} / {fmt(FL['GOA-05']['s2_day_hmm_3s'])}, TRS-07 "
        f"{fmt(FL['TRS-07']['s2_day_hmm_2s'])} / {fmt(FL['TRS-07']['s2_day_hmm_3s'])} per 1,000). Held-out 2026 "
        f"verification refutes all shortcuts: `(streak_bin, m5)` calibration RMSE is {fmt(FAL['f2_cell_gold'], 4)} "
        f"versus {fmt(FAL['f2_cell_rigor'], 4)} (GLM), {fmt(FAL['f2_cell_hmm2'], 4)} / {fmt(FAL['f2_cell_hmm3'], 4)} "
        f"(joint day-HMM 2s/3s), and {fmt(FAL['f2_cell_bin8'], 4)} (binary K=8), while same-day audit probability "
        f"jumps {fmt(FAL['f2_jump_ratio'])}x ({fmt(FAL['f2_pre_reject_pi'], 4)} to {fmt(FAL['f2_post_reject_pi'], 4)})."
    )
    w(
        f"3. Estimated sequential missing-at-random audit propensities across the 13 `(streak_bin, m5 >= 2)` history "
        f"cells per fleet (9 bins `streak_clean in {{0..7, 8+}}` when `m5 <= 1` plus 4 bins `streak_clean in {{0..3}}` "
        f"when `m5 >= 2`) and computed Hajek inverse-probability-weighted rejection rates per `(fleet, module_class)` "
        f"stratum (avoiding single-lag previous-reject weighting, which leaves MXP-02 at {fmt(FL['MXP-02']['s2_ofs'])} "
        f"and TRS-07 at {fmt(FL['TRS-07']['s2_ofs'])} per 1,000, and avoiding forward-gap weighting, which collapses "
        f"MXP-02 to {fmt(FL['MXP-02']['s2_over'])} per 1,000), then weighted `LP_COMPRESSOR_STD` and "
        "`HP_TURBINE_HOT` rates onto each fleet's `APPROVED_2027` module-class mix per VAP-WRP-2027 Section 2.2."
    )
    s2_res = "; ".join(f"{g} {fmt(FL[g]['s2_golden'])} (band {band_str(fig, 'step2', g)})" for g in FLEETS)
    w(f"4. Result: expected 2027 shop borescope rejection rate per 1,000 work orders, {s2_res}.\n")

    # Independent step 3
    w("### Independent step 3: 2027 expected post-expiry unscheduled AOG heavy-overhaul probability (%) by fleet\n")
    w(
        f"1. Read `aog_fault_resolution_2024_2026.csv` and `fleet_code_crosswalk.csv` per VAP-WRP-2027 Section 1.2 "
        f"and Section 2.3: remapped {fmt_int(C['ledger_legacy_remapped'])} Q1 2024 legacy fleet codes across the "
        f"ledger ({fmt_int(C['ledger_canonical_legacy_remapped'])} among retained canonical records) and excluded "
        f"{fmt_int(C['ledger_holds_excluded'])} interim `AOG_INSPECTION_HOLD` rows to retain "
        f"{fmt_int(C['ledger_canonical_rows'])} unique AOG fault episodes ({fmt_int(S3M['n_episodes_per_fleet'])} "
        f"per fleet), comprising `LINE_CLEARED`, `HEAVY_OVERHAUL`, temporary `OEM_LEASE_SWAP`, and "
        f"{fmt_int(C['ledger_open_at_freeze_rows'])} ({fmt(C['ledger_open_at_freeze_pct'])}%) active late-December "
        "2026 `OPEN_AT_FREEZE` administratively right-censored spells."
    )
    w(
        f"2. Audited baseline covariate balance between `OEM_LEASE_SWAP` and non-swapped resolved spells across "
        f"engine cycles, EGT margin, and install year: all {fmt_int(fig['n_balance_tests'])} fleet-level "
        f"KS and chi-square tests are non-significant (minimum p-value {fmt(fig['min_balance_p'], 3)}). Moreover, "
        f"pooling all seven fleets cancels opposite-signed fleet duration slopes into a nearly flat empirical "
        f"`P(HEAVY_OVERHAUL | exit in {{R, L}}, duration quartile)` curve ({fmt(pq[0])}%, {fmt(pq[1])}%, "
        f"{fmt(pq[2])}%, {fmt(pq[3])}%). Consequently, deleting expired `W` rows collapses Late-Overhaul VCE-03 "
        f"(fitted Weibull shapes k_CLR {fmt(S3M['fleet_detail']['VCE-03']['weibull_k_clear'])}, k_OVH "
        f"{fmt(S3M['fleet_detail']['VCE-03']['weibull_k_overhaul'])}) to {fmt(FL['VCE-03']['s3_rigorous'])}% "
        f"(raw `OVERHAUL / all` {fmt(FL['VCE-03']['s3_direct'])}%) while inflating Early-Overhaul GOA-05 (k_CLR "
        f"{fmt(S3M['fleet_detail']['GOA-05']['weibull_k_clear'])}, k_OVH "
        f"{fmt(S3M['fleet_detail']['GOA-05']['weibull_k_overhaul'])}) to {fmt(FL['GOA-05']['s3_rigorous'])}%. "
        f"Fine-Gray subdistribution CIF keeping `W` in the risk set severely understates every fleet (VCE-03 "
        f"{fmt(FL['VCE-03']['s3_fine_gray'])}%, GOA-05 {fmt(FL['GOA-05']['s3_fine_gray'])}%), and textbook "
        f"shared-baseline Cause-Specific Cox PH (`h_0,cause(t) * exp(beta_fleet)`) also fails in opposite directions "
        f"(VCE-03 {fmt(FL['VCE-03']['s3_cox_ph'])}%, TOR-01 {fmt(FL['TOR-01']['s3_cox_ph'])}%, GOA-05 "
        f"{fmt(FL['GOA-05']['s3_cox_ph'])}%). Held-out 2026 per-fleet duration-quartile verification refutes all "
        f"three at RMSE {fmt(FAL['f3_q2026_rigor_pct'])}% (deletion), {fmt(FAL['f3_q2026_cox_pct'])}% (shared Cox "
        f"PH), and {fmt(FAL['f3_q2026_fg_pct'])}% (Fine-Gray) versus {fmt(FAL['f3_q2026_gold_pct'])}% for per-fleet "
        "non-proportional cause-specific hazards."
    )
    tail_fleets = [g for g in FLEETS if float(TSV[g]) > 0.0]
    tail_txt = "; ".join(f"{g} residual S_noW {fmt(TSV[g])}% (unclosed AJ {fmt(PAJ[g])}%)" for g in tail_fleets)
    w(
        f"3. Treated both expired `OEM_LEASE_SWAP` and 31 December 2026 `OPEN_AT_FREEZE` spells as independent "
        f"right-censoring at observed elapsed duration and computed exact 0.1-day per-fleet Aalen-Johansen "
        f"cause-specific hazards `h_CLR(t)` and `h_OVH(t)`, integrating post-expiry heavy-overhaul probability "
        f"`sum S_noW(t^-) h_OVH(t)` with `h_W = 0` per VAP-WRP-2027 Section 2.3. Where a fleet's longest observed "
        f"episode is right-censored ({tail_txt}), residual survival `S_noW(t_max)` is closed using the empirical "
        f"`HEAVY_OVERHAUL` share over the last {fmt_int(fig['s3_tail_window_k'])} non-censored event times (all "
        f"unclosed AJ figures also lie inside band). This avoids coarse two-bin median-duration post-stratification "
        f"(VCE-03 {fmt(FL['VCE-03']['s3_ofs'])}%, GOA-05 {fmt(FL['GOA-05']['s3_ofs'])}%) and avoids the Manski "
        f"upper bound (GOA-05 {fmt(FL['GOA-05']['s3_over'])}%)."
    )
    s3_res = "; ".join(f"{g} {fmt(FL[g]['s3_golden'])}% (band {band_str(fig, 'step3', g)}%)" for g in FLEETS)
    w(f"4. Result: expected 2027 post-expiry unscheduled AOG heavy-overhaul probability, {s3_res}.\n")

    # Combine (ungraded)
    w("### Combine\n")
    tot_line = "; ".join(
        f"{g} EUR {fmt(FL[g]['total_burden_eur_k'])} thousand ({FL[g]['reserve_tier']}, EUR {fmt(FL[g]['reserve_alloc_eur_m'], 1)} million)"
        for g in FLEETS
    )
    w(
        f"Per VAP-WRP-2027 Section 1.3, each operator fleet's projected 2027 unit engine warranty reserve burden "
        f"sums the three independent streams using the statutory cost weights (`{fmt(fig['cost_s1_per_pct'], 1)} * "
        f"S1_% + {fmt(fig['cost_s2_per_1k'], 1)} * S2_per_1k + {fmt(fig['cost_s3_per_pct'], 1)} * S3_%` in EUR "
        f"thousands per engine) and assigns tiers unrounded against EUR {fmt(fig['tier_low_eur_k'])} thousand and "
        f"EUR {fmt(fig['tier_high_eur_k'])} thousand: {tot_line}. Summing the seven fleet allocations "
        f"({fmt_int(fig['n_standard_fleets'])} Standard at EUR {fmt(fig['alloc_standard_m'], 1)} million, "
        f"{fmt_int(fig['n_enhanced_fleets'])} Enhanced at EUR {fmt(fig['alloc_enhanced_m'], 1)} million, "
        f"{fmt_int(fig['n_intensive_fleets'])} Intensive at EUR {fmt(fig['alloc_intensive_m'], 1)} million) yields "
        f"total 2027 statutory engine warranty reserve funding of EUR {fmt(fig['total_alloc_m'], 1)} million."
    )
    w(
        f"The three steps rest on disjoint operational archives and are strictly independent. Dropping step 1 onto "
        f"calibrated `P_ref(D = 2 | Z, C)` alone flips TOR-01 up to EUR {fmt(RT['drop_S1']['totals']['TOR-01'])} "
        f"thousand (Enhanced) and BLQ-04 down to EUR {fmt(RT['drop_S1']['totals']['BLQ-04'])} thousand (Enhanced, "
        f"total EUR {fmt(RT['drop_S1']['total_alloc_m'], 1)} million), while binary conditional SLD-EM alone flips "
        f"TOR-01 to EUR {fmt(RT['frontier_s1_bin_only']['totals']['TOR-01'])} thousand and BLQ-04 to EUR "
        f"{fmt(RT['frontier_s1_bin_only']['totals']['BLQ-04'])} thousand (total EUR "
        f"{fmt(RT['frontier_s1_bin_only']['total_alloc_m'], 1)} million). Dropping step 2 onto a module GLM alone "
        f"flips MXP-02 up to EUR {fmt(RT['drop_S2']['totals']['MXP-02'])} thousand (Intensive) and GOA-05 up to EUR "
        f"{fmt(RT['drop_S2']['totals']['GOA-05'])} thousand (Intensive, total EUR "
        f"{fmt(RT['drop_S2']['total_alloc_m'], 1)} million), while joint `(N_insp,d, R_d)` day-level 2-state and "
        f"3-state Binomial HMMs alone flip BLQ-04 down to EUR {fmt(RT['frontier_s2_hmm2_only']['totals']['BLQ-04'])} "
        f"thousand and EUR {fmt(RT['frontier_s2_hmm3_only']['totals']['BLQ-04'])} thousand (Enhanced, total EUR "
        f"{fmt(RT['frontier_s2_hmm2_only']['total_alloc_m'], 1)} million). Dropping step 3 onto complete-case "
        f"deletion alone flips VCE-03 down to EUR {fmt(RT['drop_S3']['totals']['VCE-03'])} thousand (Standard) and "
        f"GOA-05 up to EUR {fmt(RT['drop_S3']['totals']['GOA-05'])} thousand (Intensive, total EUR "
        f"{fmt(RT['drop_S3']['total_alloc_m'], 1)} million), while shared-baseline Cox PH alone flips VCE-03, GOA-05, "
        f"and MXP-02 (total EUR {fmt(RT['frontier_s3_cox_only']['total_alloc_m'], 1)} million) and Fine-Gray CIF "
        f"alone flips VCE-03 and TRS-07 (total EUR {fmt(RT['frontier_s3_fg_only']['total_alloc_m'], 1)} million). "
        f"Losing any pair of steps produces a distinct wrong reserve total (step 1 and step 2 EUR "
        f"{fmt(RT['drop_S1_S2']['total_alloc_m'], 1)} million; step 1 and step 3 EUR "
        f"{fmt(RT['drop_S1_S3']['total_alloc_m'], 1)} million; step 2 and step 3 EUR "
        f"{fmt(RT['drop_S2_S3']['total_alloc_m'], 1)} million)."
    )
    w(
        f"Why this answer and no other: VAP-WRP-2027 pins the seven-fleet scope, the statutory cost weights "
        f"(EUR {fmt_int(fig['unit_s1_eur'])}, EUR {fmt_int(fig['unit_s2_eur'])} times "
        f"{fmt_int(fig['work_orders_per_engine_yr'])} work orders, EUR {fmt_int(fig['unit_s3_eur'])} times "
        f"{fmt(fig['aog_events_per_engine_yr'])} AOG events), the unrounded EUR {fmt(fig['tier_low_eur_k'])} "
        f"thousand and EUR {fmt(fig['tier_high_eur_k'])} thousand tier cuts, the `SUBSURFACE_CRACK` target "
        f"definition, the 31 December 2026 expiry of `OEM_LEASE_SWAP`, and the `APPROVED_2027` operating schedules. "
        f"All {fmt_int(fig['single_step_variants_count'])} listed single-step valid variants and all "
        f"{fmt_int(fig['cartesian_combos'])} Cartesian combinations across the {fmt_int(fig['n_variants_per_step'])} "
        f"valid estimators per step preserve the exact seven-fleet tier vector and EUR {fmt(fig['total_alloc_m'], 1)} "
        f"million total ({fmt_int(fig['cartesian_flips'])} flips). Both the thinnest absolute golden margin and the "
        f"thinnest margin-to-half-spread ratio sit on {fig['nearest_cart_margin_fleet']} at EUR "
        f"{fmt(fig['thinnest_abs_margin_eur_k'])} thousand per engine ({fmt(fig['nearest_cart_margin_ratio'])}x "
        f"its 1,728-cross half-spread; next closest GOA-05 at EUR {fmt(FL['GOA-05']['margin_eur_k'])} thousand "
        f"and {fmt(FL['GOA-05']['cartesian_margin_ratio'])}x), and the worst Cartesian margin across all "
        f"{fmt_int(fig['cartesian_combos'])} crosses is EUR {fmt(fig['worst_cartesian_margin'])} thousand per engine "
        f"on {fig['worst_cartesian_fleet']} ({fig['worst_cartesian_combo_label']}).\n"
    )

    # 5. Alternative Answers / Paths
    w("## Alternative Answers / Paths\n")
    w("Valid routes:")
    unw = fig["s1_unw_bbse"]
    w(
        f"1. Step 1 3-class conditional label-shift quantification via quadratic or ridge-regularized 3-class "
        f"SLD-EM, recent-window (2025 to 2026) 3-class SLD-EM, prior-balanced soft or hard argmax 3-class BBSE "
        f"(prior-balancing is standard for hard-argmax 3-class BBSE because unweighted OEM argmax has only "
        f"{fmt(unw['unw_crack_recall'], 3)} crack recall and confusion-matrix condition number "
        f"{fmt(unw['unw_cond'])} in STANDARD_CRUISE versus {fmt(unw['bal_crack_recall'], 3)} and "
        f"{fmt(unw['bal_cond'])} prior-balanced, inflating finite-sample variance while still keeping BLQ-04 in "
        f"Intensive Tier at {fmt(unw['blq04_s1_pct'])}% and EUR {fmt(unw['blq04_total_eur_k'])} thousand per "
        f"engine), 9-bin simplex OLS or GLS BBSE, or Regularized Learning under Label Shift (RLLS) within each "
        f"duty regime: TOR-01 {var_range(VS1, 'TOR-01')}%, VCE-03 {var_range(VS1, 'VCE-03')}%, BLQ-04 "
        f"{var_range(VS1, 'BLQ-04')}%; all inside band and preserving the exact EUR {fmt(fig['total_alloc_m'], 1)} "
        "million seven-fleet tier allocation."
    )
    w(
        f"2. Step 1 3-class generative conditional mixture estimation per `(fleet, duty_regime)` via 3D "
        f"Multivariate-Gaussian Mixture MLE, 2D LDA-projected KDE Mixture MLE, or 3D moment-matching on the 3-simplex: "
        f"TOR-01 {fmt(VS1['v10_3c_mvn_mle']['TOR-01'])}% (MVN) and {fmt(VS1['v11_3c_kde_mle']['TOR-01'])}% (KDE), "
        f"VCE-03 {fmt(VS1['v10_3c_mvn_mle']['VCE-03'])}% and {fmt(VS1['v11_3c_kde_mle']['VCE-03'])}%, BLQ-04 "
        f"{fmt(VS1['v10_3c_mvn_mle']['BLQ-04'])}% and {fmt(VS1['v11_3c_kde_mle']['BLQ-04'])}%; all inside band "
        "and preserving the exact call."
    )
    w(
        f"3. Step 2 multi-stage sequential-MAR adjustment via Horvitz-Thompson IPW, direct sequential "
        f"post-stratification over `(module_class, streak_bin, m5)`, pooled-fleet propensity IPW, 5-stage IPW, "
        f"logistic or spline propensity IPW, decision-tree or bagged-tree random forest propensity IPW (RF base seed "
        f"{fmt_int(fig['rf_propensity_seed_base'])}), or doubly-robust AIPW: MXP-02 {var_range(VS2, 'MXP-02')}, "
        f"GOA-05 {var_range(VS2, 'GOA-05')}, TRS-07 {var_range(VS2, 'TRS-07')} per 1,000 work orders; all inside "
        "band and preserving the exact call."
    )
    w(
        f"4. Step 2 unit-sequence ignorable-MAR two-state or three-state Hidden Markov Model MLE stepping transition "
        f"powers across uninspected `lot_seq` gaps: MXP-02 {fmt(VS2['v11_mar_hmm_2s']['MXP-02'])} (2s) and "
        f"{fmt(VS2['v12_mar_hmm_3s']['MXP-02'])} (3s), GOA-05 {fmt(VS2['v11_mar_hmm_2s']['GOA-05'])} and "
        f"{fmt(VS2['v12_mar_hmm_3s']['GOA-05'])}, TRS-07 {fmt(VS2['v11_mar_hmm_2s']['TRS-07'])} and "
        f"{fmt(VS2['v12_mar_hmm_3s']['TRS-07'])} per 1,000 work orders; inside every Step 2 band and preserving the "
        "exact call."
    )
    s3_v_lo = min(min(float(v["VCE-03"]) for v in VS3.values()), float(PAJ["VCE-03"]))
    s3_v_hi = max(max(float(v["VCE-03"]) for v in VS3.values()), float(PAJ["VCE-03"]))
    s3_t_lo = min(min(float(v["TOR-01"]) for v in VS3.values()), float(PAJ["TOR-01"]))
    s3_t_hi = max(max(float(v["TOR-01"]) for v in VS3.values()), float(PAJ["TOR-01"]))
    s3_g_lo = min(min(float(v["GOA-05"]) for v in VS3.values()), float(PAJ["GOA-05"]))
    s3_g_hi = max(max(float(v["GOA-05"]) for v in VS3.values()), float(PAJ["GOA-05"]))
    w(
        f"5. Step 3 per-fleet non-proportional cause-specific survival estimation via pure unclosed 0.1-day "
        f"Aalen-Johansen, daily product-limit, daily exponential hazard, 3-day / 5-day / 7-day piecewise-constant "
        f"hazards, 12-bin quantile piecewise-exponential, recent 2025 to 2026 Aalen-Johansen, per-fleet parametric "
        f"Weibull ({fmt(VS3['v8_weibull_mle']['VCE-03'])}%, {fmt(VS3['v8_weibull_mle']['TOR-01'])}%, "
        f"{fmt(VS3['v8_weibull_mle']['GOA-05'])}%), Log-logistic, or Log-normal MLE ({fmt(VS3['v10_lognormal_mle']['VCE-03'])}%, "
        f"{fmt(VS3['v10_lognormal_mle']['TOR-01'])}%, {fmt(VS3['v10_lognormal_mle']['GOA-05'])}%), or per-fleet "
        f"smooth log-time spline Poisson hazard GLM: VCE-03 {fmt(s3_v_lo)} to {fmt(s3_v_hi)}%, TOR-01 {fmt(s3_t_lo)} "
        f"to {fmt(s3_t_hi)}%, GOA-05 {fmt(s3_g_lo)} to {fmt(s3_g_hi)}%; all inside band and preserving the exact call."
    )
    w(
        f"6. Combining any of the {fmt_int(fig['n_variants_per_step'])} valid estimators per step across all "
        f"{fmt_int(fig['cartesian_combos'])} Cartesian combinations: {fmt_int(fig['cartesian_flips'])} tier flips "
        f"with worst Cartesian margin EUR {fmt(fig['worst_cartesian_margin'])} thousand per engine on "
        f"{fig['worst_cartesian_fleet']}.\n"
    )

    w("Tempting wrong approaches:")
    w(
        f"1. Frontier Trap A (calibrated discriminative `P_ref(D = 2 | Z, C)` on commercial telemetry, joint "
        f"`(N_insp,d, R_d)` production-day exchangeable 2-state Binomial HMM on borescope audits, and complete-case "
        f"deletion of discontinued `OEM_LEASE_SWAP` rows after verifying baseline covariate balance `min p = "
        f"{fmt(fig['min_balance_p'], 3)}`): files TOR-01 at {fmt(FL['TOR-01']['s1_rigorous'])}% crack, MXP-02 at "
        f"{fmt(FL['MXP-02']['s2_day_hmm_2s'])} per 1,000 and GOA-05 at {fmt(FL['GOA-05']['s2_day_hmm_2s'])} per "
        f"1,000 borescope, and VCE-03 at {fmt(FL['VCE-03']['s3_rigorous'])}% and GOA-05 at "
        f"{fmt(FL['GOA-05']['s3_rigorous'])}% AOG overhaul, mis-tiering six of seven fleets at EUR "
        f"{fmt(fig['comb_a_alloc_m'], 1)} million (the pure rigorous standard pipeline with module GLM instead of "
        f"day-HMM mis-tiers four fleets at EUR {fmt(fig['rigorous_alloc_m'], 1)} million). Ruled out by standard "
        f"practice and all three 2026 verification checks: F1 OEM LOCO {fmt(FAL['f1_loco_rigor_pct'])}% versus "
        f"{fmt(FAL['f1_loco_gold_pct'])}%, F2 within-day {fmt(FAL['f2_jump_ratio'])}x jump refuting day-level "
        f"exchangeability (1.00x), and F3 per-fleet duration-quartile RMSE {fmt(FAL['f3_q2026_rigor_pct'])}% versus "
        f"{fmt(FAL['f3_q2026_gold_pct'])}% (composite error ratio {fmt(FAL['composite_comb_a'])} versus "
        f"{fmt(FAL['composite_gold'])})."
    )
    w(
        f"2. Frontier Trap B (binary `{{0, 1}} vs {{2}}` conditional SLD-EM collapsing benign spalling with intact "
        f"blades, joint `(N_insp,d, R_d)` production-day 3-state Binomial HMM on borescope audits, and textbook "
        f"shared-baseline Cause-Specific Cox PH misled by the near-flat pooled duration quartiles "
        f"{fmt(pq[0])}% to {fmt(pq[3])}%): fails 0/3 on every step (TOR-01 {fmt(FL['TOR-01']['s1_binary_sld'])}%, "
        f"BLQ-04 {fmt(FL['BLQ-04']['s1_binary_sld'])}%; MXP-02 {fmt(FL['MXP-02']['s2_day_hmm_3s'])} per 1,000, "
        f"GOA-05 {fmt(FL['GOA-05']['s2_day_hmm_3s'])} per 1,000; VCE-03 {fmt(FL['VCE-03']['s3_cox_ph'])}%, GOA-05 "
        f"{fmt(FL['GOA-05']['s3_cox_ph'])}%) and files EUR {fmt(fig['comb_b_alloc_m'], 1)} million instead of EUR "
        f"{fmt(fig['total_alloc_m'], 1)} million (each upgraded trap also flips fleet tiers on its own). Ruled out by "
        f"F1 OEM LOCO RMSE {fmt(FAL['f1_loco_binary_sld_pct'])}% versus {fmt(FAL['f1_loco_gold_pct'])}% and "
        f"2026 3-ch `Z | C` RMSE {fmt(FAL['f1_z2026_binary_sld'], 4)} versus {fmt(FAL['f1_z2026_gold'], 4)}, F2 "
        f"2026 cell RMSE {fmt(FAL['f2_cell_hmm3'], 4)} versus {fmt(FAL['f2_cell_gold'], 4)} plus the "
        f"{fmt(FAL['f2_jump_ratio'])}x within-day jump, and F3 per-fleet duration-quartile RMSE "
        f"{fmt(FAL['f3_q2026_cox_pct'])}% versus {fmt(FAL['f3_q2026_gold_pct'])}% (composite error ratio "
        f"{fmt(FAL['composite_comb_b'])} versus {fmt(FAL['composite_gold'])})."
    )

    text = "\n".join(out) + "\n"
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    return text


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    text = build_blocks(fig)
    with open(SUB_PATH, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"submission.md written ({len(text):,} bytes)")


if __name__ == "__main__":
    main()
