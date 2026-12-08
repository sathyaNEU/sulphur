#!/usr/bin/env python3
"""Generate ag_task10/submission.md in the 2026-12-07 house style strictly from generator/figures.json.

No markdown tables, no wall-of-text paragraphs, no em/en dashes, figure-free Final Recommendation,
three self-contained Independent steps ending on Result: lines + Combine, and Alternative Answers / Paths.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")


def build_submission():
    figs = json.load(open(FIGURES_PATH, encoding="utf-8"))
    order = figs["desc_order"]
    zd = figs["zones"]
    g = figs["golden"]
    b = figs["bands"]
    fl = figs["falsification"]
    fp = figs["fitted_params"]
    wm = figs["writeup_metrics"]
    ctl = figs["conformance"]
    vr = figs["variants"]
    rt = figs["routes"]

    adq = [z for z in order if zd[z]["adequacy_tier"] == "Adequate"]
    wat = [z for z in order if zd[z]["adequacy_tier"] == "Watchlist"]
    inj = [z for z in order if zd[z]["adequacy_tier"] == "Capital Injection"]

    v_s1_hub = vr["S1_huber"]["margins"]
    v_s1_trm = vr["S1_trimmed"]["margins"]
    v_s2_lad = vr["S2_lad"]["margins"]
    v_s2_pow = vr["S2_smooth_power"]["margins"]
    v_s3_pwl = vr["S3_piecewise_linear"]["margins"]
    v_s3_exp = vr["S3_exp_curve"]["margins"]

    lines = [
        "# ag_task10: Vestland Kystgjensidig Forsikring 2027 Solvency-II Catastrophe Capital Allocation",
        "",
        "## Tags",
        "",
        "**Domain:** Finance and Economics, Actuarial Science & Insurance (catastrophe exposure accumulation).",
        "**Analytical objective:** Opportunity Sizing & Decision Support.",
        "",
        "## Final Recommendation",
        "",
        (
            f"**Mandate pre-winter solvency capital injections for {', '.join(inj)}, place {', '.join(wat)} "
            f"on Watchlist, and confirm {', '.join(adq)} as Adequate under Standard VKF-2027-02.** This rejects "
            f"both the municipal-cadastre / localized-cost / unconditional-inland reading and the linear-surge / "
            f"single-zone-cost / linear-NAO standard reading, which place zero zones in Capital Injection by "
            f"understating coastal mutual waterfront exposure in Sogn, missing regional contractor demand surge "
            f"in Bergen, and ignoring positive-NAO autumn inland treaty erosion ahead of Hardanger."
        ),
        "",
    ]

    r1_path = os.path.join(TASK_DIR, "runs", "run1.md")
    r2_path = os.path.join(TASK_DIR, "runs", "run2.md")
    if os.path.exists(r1_path) and os.path.exists(r2_path):
        r1_txt = open(r1_path, encoding="utf-8").read()
        r2_txt = open(r2_path, encoding="utf-8").read()
        q1_area = (
            "Applied H200 3.35 BERGEN-S, 3.45 HARD-FJORD, 3.20 HAUG-NES, 3.25 NORD-FJORD, "
            "3.15 ROMS-BUKT, 3.50 SOGN-YTRE, 3.30 SUNN-KYST to floor × cadastre share."
        )
        q1_cad = "cadastre band shares were constant within each zone"
        q2_area = (
            "Areas: Bergen 11.236, Hardanger 17.567, Haugalandet 11.297, Nordfjord 10.524, "
            "Romsdal 13.938, Sogn 9.167, Sunn 8.478; total 82.207 (49.5% of 166.0 floor)."
        )
        q2_cad = "shares are constant within each zone across municipalities"
        q2_rmse = "rejected because event multiplier RMSE about 0.0213 is materially worse than actual-repair 0.014055"
        assert q1_area in r1_txt and q1_cad in r1_txt, "Run 1 quote mismatch in writeup.py"
        assert q2_area in r2_txt and q2_cad in r2_txt and q2_rmse in r2_txt, "Run 2 quote mismatch in writeup.py"

        lines += [
            "## How is each model stumped?",
            "",
            "**Independent step 1: Per-zone 1-in-200 coastal inundated floor area** (honest triage note: only 1 of 3 steps was missed across both runs, and triage classes this loss as `missed_one_fact` / `missed_shallow_hidden_factor`, routing the build to REDESIGN rather than submission).",
            "",
            (
                f"**Where it fails.** Both Response 1 and Response 2 missed Independent step 1 identically by multiplying "
                f"active insured floor area by all-insurer shares in `municipal_cadastre_elevation_2026.csv` rather than "
                f"deconvolving Vestland's mutual elevation mix from `historical_storm_claims_2014_2025.csv` and "
                f"`coastal_storm_surge_gauges_2014_2025.csv`. Response 1 wrote \"{q1_area}\", filing SOGN-YTRE at "
                f"9.167 ksqm versus golden {g['C1_sogn_dmg_ksqm']:.2f} ksqm (band {b['C1_sogn_dmg_ksqm'][0]:.2f} to "
                f"{b['C1_sogn_dmg_ksqm'][1]:.2f}) and ROMS-BUKT at 13.938 ksqm versus {zd['ROMS-BUKT']['dmg_200_ksqm']:.2f} "
                f"ksqm; that flipped SOGN-YTRE to +34.93 NOK M (Watchlist) versus {g['A_SOGN_YTRE']:.2f} NOK M (Capital "
                f"Injection) and HAUG-NES to +30.16 NOK M (Watchlist) versus {g['A_HAUG_NES']:.2f} NOK M (Adequate), "
                f"putting total shortfall at 4.76 NOK M versus {g['A_total_shortfall_m']:.2f} NOK M. Response 2 wrote "
                f"\"{q2_area}\", and even after noting cadastre area was \"{q2_rmse}\", kept the same cadastre shares "
                f"and filed SOGN-YTRE +34.17 and HAUG-NES +29.45 NOK M (both Watchlist) with total shortfall 6.90 NOK M."
            ),
            "",
            (
                f"**Why it's fair.** Both responses passed all Layer 1 conformance checks identically to golden "
                f"({ctl['pol_active_total']:,} active policies, {ctl['active_zones']} active 2027 zones, "
                f"{ctl['draft_zones_excluded']} draft rows and 1 expired treaty dropped, all 3 distractors excluded), "
                f"and the evidence sits across all {ctl['active_zones']} zones in comparing `historical_storm_claims_2014_2025.csv` "
                f"and `coastal_storm_surge_gauges_2014_2025.csv` against `Stage_Damage_Schedule` in `zone_underwriting_register.xlsx` "
                f"(cadastre misses high-surge SOGN-YTRE by {fl['F1_ref']:.2f}% versus golden {fl['F1_gold']:.2f}%). "
                f"However, triage flags this step as failing the v6 fairness and construction-tell screen because the "
                f"cadastre shares were zero-variance within each zone (Response 1 noted \"{q1_cad}\"; Response 2 noted "
                f"\"{q2_cad}\") and the seven-zone cadastre sum (82.207 vs {fp['R200_total_ksqm']:.2f} ksqm) was balanced."
            ),
            "",
            (
                f"**Why it takes reasoning.** Recovering mutual elevation mix without a policy elevation column requires "
                f"inverting `Stage_Damage_Schedule` against realized storm `repaired_sqm` by zone (pooled 7-zone "
                f"deconvolution drops SOGN-YTRE to {wm['sogn_ofs_c1_ksqm']:.2f} ksqm with {fl['F1_ofs']:.2f}% F1 error). "
                f"Even so, triage flags that once told cadastre diverges from Vestland's mutual book, plain per-zone "
                f"linear OLS on surge height recovers {wm['sogn_rig_c1_ksqm']:.2f} ksqm (+1.56%, inside the v6 3% floor) "
                f"and all seven exact tiers, failing the v6 one-fact catch check."
            ),
            "",
            (
                f"Independence summary: both Response 1 and Response 2 made Independent step 2 unprompted (BERGEN-S "
                f"8.685 and 8.7089 versus golden {g['C2_bergen_unit_cost_k']:.2f} NOK k/sqm, band "
                f"{b['C2_bergen_unit_cost_k'][0]:.2f} to {b['C2_bergen_unit_cost_k'][1]:.2f}) and made Independent step 3 "
                f"unprompted (66.650 and 62.243 versus golden {g['C3_remaining_treaty_m']:.2f} NOK M, band "
                f"{b['C3_remaining_treaty_m'][0]:.2f} to {b['C3_remaining_treaty_m'][1]:.2f}); missing only Independent "
                f"step 1 leaves fewer than two hard steps stumping either response and routes the task to REDESIGN."
            ),
            "",
        ]

    lines += [
        "## Supplementary Questions",
        "",
        "### vestland_cat_capital_2027.xlsx",
        "",
        (
            "Opening sheet `Executive_Summary` states the seven-zone adequacy tiering call in descending net margin "
            "order with live formulas linked to `Zone_Capital_Model`, `Coastal_Exposure_Schedule`, "
            "`Repair_Cost_Schedule`, `Aggregate_Treaty_Schedule`, and `Sensitivity_Diagnostics`."
        ),
        "",
        "1. Projected 2027 1-in-200 inundated floor area (ksqm), contractor unit repair cost (NOK k/sqm), gross loss (NOK M), treaty recovery (NOK M), net capital margin (NOK M, 216-variant band in parentheses), and adequacy tier by underwriting zone:",
    ]
    letters = "abcdefg"
    for i, z in enumerate(order):
        zr = zd[z]
        lines.append(
            f"   {letters[i]}. {z} ({zr['zone_name']}): {zr['dmg_200_ksqm']:.2f} ksqm inundated, "
            f"{zr['unit_cost_200_k']:.2f} NOK k/sqm repair cost, {zr['gross_loss_200_m']:.2f} NOK M gross loss, "
            f"{zr['treaty_recovery_200_m']:.2f} NOK M treaty recovery, {zr['net_margin_m']:.2f} NOK M net margin "
            f"(band {zr['band_low_m']:.2f} to {zr['band_high_m']:.2f}), {zr['adequacy_tier']}."
        )

    lines += [
        "2. Remaining 2027 coastal-surge aggregate treaty pool and portfolio capital summary (216-variant band in parentheses):",
        (
            f"   a. Remaining 2027 coastal-surge aggregate treaty pool: {g['C3_remaining_treaty_m']:.2f} NOK M "
            f"(band {b['C3_remaining_treaty_m'][0]:.2f} to {b['C3_remaining_treaty_m'][1]:.2f}), after "
            f"{fp['e_inland_cond_m']:.2f} NOK M of positive-NAO autumn inland losses erode "
            f"{fp['inland_consumed_m']:.2f} NOK M of VKF-AGG-2027."
        ),
        (
            f"   b. Full-portfolio unweighted mean net capital margin: {g['A_portfolio_mean_margin_m']:.2f} NOK M "
            f"(band {b['A_portfolio_mean_margin_m'][0]:.2f} to {b['A_portfolio_mean_margin_m'][1]:.2f})."
        ),
        (
            f"   c. Total pre-winter solvency capital shortfall: {g['A_total_shortfall_m']:.2f} NOK M "
            f"(band {b['A_total_shortfall_m'][0]:.2f} to {b['A_total_shortfall_m'][1]:.2f}), from "
            f"SOGN-YTRE {zd['SOGN-YTRE']['shortfall_m']:.2f}, BERGEN-S {zd['BERGEN-S']['shortfall_m']:.2f}, "
            f"and HARD-FJORD {zd['HARD-FJORD']['shortfall_m']:.2f} NOK M."
        ),
        "",
        "### vestland_cat_capital_2027.pptx",
        "",
        (
            "3. Short presentation deck opening on the solvency tiering call and portfolio capital summary, followed by "
            "per-zone margin bars against the 0.0 and 35.0 NOK M hurdles, coastal exposure and repair-cost drivers, "
            "the VKF-AGG-2027 treaty waterfall, and cross-specification sensitivity across all 216 variants."
        ),
        "",
        "## Step-by-Step",
        "",
        "Independent step 1: Per-zone 1-in-200 coastal inundated floor area",
        "",
        (
            f"1. Filter `zone_underwriting_register.xlsx` (`Zone_Capital_Register`) to the {ctl['active_zones']} active "
            f"2027 zones (dropping {ctl['draft_zones_excluded']} DRAFT_2026 rows), filter `active_policy_register_2026.csv` "
            f"to {ctl['pol_active_total']:,} active 2026-10-31 policies (excluding historical snapshots and corporate "
            f"distractors `branch_office_leases_2026.csv`, `mutual_member_dividends_2025.csv`, and "
            f"`bergen_hq_fleet_mileage_2026.json`), and map pre-2024 `VK-Z1`..`VK-Z7` codes and `DD-MM-YYYY` dates across "
            f"`historical_storm_claims_2014_2025.csv` ({ctl['claim_total_rows']:,} claims, {ctl['n_storms']} storms) and "
            f"`coastal_storm_surge_gauges_2014_2025.csv` ({ctl['gauge_rows']} readings)."
        ),
        (
            f"2. Because `active_policy_register_2026.csv` has no elevation field, test `municipal_cadastre_elevation_2026.csv` "
            f"against historical storm-zone `repaired_sqm`: cadastre shares miss high-surge (`H >= 2.30 m`) SOGN-YTRE "
            f"inundated area by {fl['F1_ref']:.2f}% (projecting only {wm['sogn_ref_c1_ksqm']:.2f} ksqm), while single-zone "
            f"linear `H` OLS ignores `Stage_Damage_Schedule` and doubles high-surge F1 error ({fl['F1_rig']:.2f}% vs "
            f"{fl['F1_gold']:.2f}%, projecting {wm['sogn_rig_c1_ksqm']:.2f} ksqm)."
        ),
        (
            f"3. Aggregate `repaired_sqm` by `(storm_id, zone_code)`, join gauge surge `H`, and solve per-zone constrained "
            f"simplex elevation shares (`w_b >= 0`, `sum w_b = 1`) against `Stage_Damage_Schedule` `D(H)` (SOGN-YTRE "
            f"recovers {zd['SOGN-YTRE']['est_w0_pct']:.1f}% Band 0 and {zd['SOGN-YTRE']['est_w1_pct']:.1f}% Band 1 vs "
            f"cadastre {zd['SOGN-YTRE']['cad_w0_pct']:.1f}% and {zd['SOGN-YTRE']['cad_w1_pct']:.1f}%), then evaluate at "
            f"each zone's 2027 `H_200`."
        ),
        (
            f"4. Result: Projected 1-in-200 inundated floor area is **SOGN-YTRE {g['C1_sogn_dmg_ksqm']:.2f} ksqm** "
            f"(band {b['C1_sogn_dmg_ksqm'][0]:.2f} to {b['C1_sogn_dmg_ksqm'][1]:.2f}), HARD-FJORD "
            f"{zd['HARD-FJORD']['dmg_200_ksqm']:.2f}, BERGEN-S {zd['BERGEN-S']['dmg_200_ksqm']:.2f}, NORD-FJORD "
            f"{zd['NORD-FJORD']['dmg_200_ksqm']:.2f}, SUNN-KYST {zd['SUNN-KYST']['dmg_200_ksqm']:.2f}, HAUG-NES "
            f"{zd['HAUG-NES']['dmg_200_ksqm']:.2f}, and ROMS-BUKT {zd['ROMS-BUKT']['dmg_200_ksqm']:.2f} ksqm "
            f"(seven-zone simultaneous total {fp['R200_total_ksqm']:.2f} ksqm; F1 error {fl['F1_gold']:.2f}%)."
        ),
        "",
        "Independent step 2: Simultaneous 1-in-200 contractor unit repair cost",
        "",
        (
            f"1. Map legacy `VK-Z1`..`VK-Z7` codes and pre-2024 dates in `historical_storm_claims_2014_2025.csv` "
            f"({ctl['claim_total_rows']:,} closed-paid claims across {ctl['n_storms']} storms) and compute realized "
            f"storm-zone unit repair cost `sum(settled_claim_nok_k) / sum(repaired_sqm)` alongside total simultaneous "
            f"seven-zone storm repair footprint `R_s`."
        ),
        (
            f"2. Historical zone means (BERGEN-S {wm['bergen_ref_c2_k']:.2f} NOK k/sqm, F2 error {fl['F2_ref']:.2f}%) and "
            f"single-zone local-damage regression ({wm['bergen_rig_c2_k']:.2f} NOK k/sqm, F2 error {fl['F2_rig']:.2f}%) "
            f"fail basin-wide cyclones (`R_s >= 55 ksqm`) because contractor unit costs surge once simultaneous regional "
            f"repairs cross capacity `K`."
        ),
        (
            f"3. Fit the joint zone-baseline regional capacity hinge `base_z * (1 + beta * max(0, R_s - K) / K)` across "
            f"all {ctl['n_storms']} storms (`K = {fp['K_contractor_ksqm']:.2f} ksqm`, `beta = {fp['beta_demand_surge']:.4f}`, "
            f"F2 error {fl['F2_gold']:.2f}%; multiplier {fp['ds_multiplier_200']:.4f}x at simultaneous 1-in-200 load "
            f"{fp['R200_total_ksqm']:.2f} ksqm)."
        ),
        (
            f"4. Result: Projected 1-in-200 contractor unit repair cost is **BERGEN-S {g['C2_bergen_unit_cost_k']:.2f} "
            f"NOK k/sqm** (band {b['C2_bergen_unit_cost_k'][0]:.2f} to {b['C2_bergen_unit_cost_k'][1]:.2f}), HARD-FJORD "
            f"{zd['HARD-FJORD']['unit_cost_200_k']:.2f}, SOGN-YTRE {zd['SOGN-YTRE']['unit_cost_200_k']:.2f}, SUNN-KYST "
            f"{zd['SUNN-KYST']['unit_cost_200_k']:.2f}, HAUG-NES {zd['HAUG-NES']['unit_cost_200_k']:.2f}, NORD-FJORD "
            f"{zd['NORD-FJORD']['unit_cost_200_k']:.2f}, and ROMS-BUKT {zd['ROMS-BUKT']['unit_cost_200_k']:.2f} NOK k/sqm."
        ),
        "",
        "Independent step 3: Remaining 2027 coastal-surge aggregate treaty pool",
        "",
        (
            f"1. Retain active 2027 treaty `VKF-AGG-2027` (Limit {wm['treaty_limit']:.1f} NOK M excess of Attachment "
            f"{wm['treaty_attach']:.1f} NOK M, dropping {ctl['expired_treaties_excluded']} expired 2026 treaty) in "
            f"`zone_underwriting_register.xlsx`, aggregate `DJF_WINTER` indices in `north_atlantic_nao_monthly_2008_2026.tsv` "
            f"({ctl['nao_rows']} rows), and sum `inland_peril_claims_2008_2026.csv` ({ctl['inland_rows']:,} claims) across "
            f"all {ctl['n_uys']} underwriting years (`2008/09` to `2025/26`)."
        ),
        (
            f"2. Reject the 18-year unconditional mean ({fp['e_inland_uncond_m']:.2f} NOK M, leaving all "
            f"{wm['treaty_ref_c3_m']:.2f} NOK M intact, F3 error {fl['F3_ref']:.2f}%) and all-year linear NAO OLS "
            f"({fp['e_inland_linear_m']:.2f} NOK M inland -> {wm['treaty_rig_c3_m']:.2f} NOK M remaining, F3 error "
            f"{fl['F3_rig']:.2f}%), both of which miss convex autumn inland loss acceleration under positive-NAO winters "
            f"(`NAO >= 1.70`)."
        ),
        (
            f"3. Fit the positive-NAO quadratic hinge across all {ctl['n_uys']} underwriting years (F3 error "
            f"{fl['F3_gold']:.2f}%), projecting {fp['e_inland_cond_m']:.2f} NOK M of pre-winter inland losses at "
            f"`NAO_200 = {wm['design_nao']:.2f}`, consuming {fp['inland_consumed_m']:.2f} NOK M above the "
            f"{wm['treaty_attach']:.1f} NOK M attachment."
        ),
        (
            f"4. Result: Remaining 2027 coastal-surge aggregate treaty pool is **{g['C3_remaining_treaty_m']:.2f} NOK M** "
            f"(band {b['C3_remaining_treaty_m'][0]:.2f} to {b['C3_remaining_treaty_m'][1]:.2f})."
        ),
        "",
        "Combine",
        "",
        (
            f"1. Multiply each zone's inundated floor area from Independent step 1 by its unit repair cost from "
            f"Independent step 2 (total gross loss {fp['total_gross_surge_m']:.2f} NOK M), allocate the "
            f"{g['C3_remaining_treaty_m']:.2f} NOK M treaty pool from Independent step 3 pro rata by gross loss share, "
            f"and evaluate `Allocated Capital - Gross Loss + Treaty Recovery` under Standard VKF-2027-02 to obtain "
            f"ROMS-BUKT {zd['ROMS-BUKT']['net_margin_m']:.2f} and HAUG-NES {zd['HAUG-NES']['net_margin_m']:.2f} "
            f"(Adequate), NORD-FJORD {zd['NORD-FJORD']['net_margin_m']:.2f} and SUNN-KYST "
            f"{zd['SUNN-KYST']['net_margin_m']:.2f} (Watchlist), and HARD-FJORD {zd['HARD-FJORD']['net_margin_m']:.2f}, "
            f"BERGEN-S {zd['BERGEN-S']['net_margin_m']:.2f}, and SOGN-YTRE {zd['SOGN-YTRE']['net_margin_m']:.2f} NOK M "
            f"(Capital Injection), for portfolio mean {g['A_portfolio_mean_margin_m']:.2f} NOK M and total shortfall "
            f"{g['A_total_shortfall_m']:.2f} NOK M."
        ),
        (
            f"2. Each step is independently decisive: dropping Independent step 1 alone flips SOGN-YTRE to "
            f"{rt['drop_S1']['members']['SOGN-YTRE']:.2f} NOK M (Watchlist) and HAUG-NES to "
            f"{rt['drop_S1']['members']['HAUG-NES']:.2f} NOK M (Watchlist); dropping Independent step 2 alone flips "
            f"BERGEN-S to {rt['drop_S2']['members']['BERGEN-S']:.2f} NOK M (Watchlist); dropping Independent step 3 "
            f"alone flips HARD-FJORD to {rt['drop_S3']['members']['HARD-FJORD']:.2f} NOK M (Watchlist)."
        ),
        (
            f"3. Every zone clears its nearest 0.0 or 35.0 NOK M hurdle by at least {figs['min_margin_m']:.2f} NOK M "
            f"({figs['min_margin_zone']}), all {wm['n_cart_combos']} cross-specification variants and all "
            f"{wm['n_perturbations']} parameter perturbations hold the exact seven-zone slate and rank order "
            f"({wm['n_cart_flips']} tier flips, {wm['n_cart_rank_swaps']} rank swaps), and composite falsification error "
            f"is {fl['sum_golden']:.2f}% versus {fl['sum_rigorous']:.2f}% (linear) and {fl['sum_reflex']:.2f}% (reflex)."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes that reach the same answer:",
        (
            f"1. Huber-loss per-zone elevation deconvolution (`S1_huber`): SOGN-YTRE {v_s1_hub['SOGN-YTRE']:.2f}, "
            f"BERGEN-S {v_s1_hub['BERGEN-S']:.2f}, HARD-FJORD {v_s1_hub['HARD-FJORD']:.2f} NOK M, same seven-zone call."
        ),
        (
            f"2. Trimmed-storm per-zone elevation deconvolution (`S1_trimmed`): SOGN-YTRE {v_s1_trm['SOGN-YTRE']:.2f}, "
            f"BERGEN-S {v_s1_trm['BERGEN-S']:.2f}, HARD-FJORD {v_s1_trm['HARD-FJORD']:.2f} NOK M, same seven-zone call."
        ),
        (
            f"3. L1/LAD joint contractor capacity hinge (`S2_lad`): SOGN-YTRE {v_s2_lad['SOGN-YTRE']:.2f}, "
            f"BERGEN-S {v_s2_lad['BERGEN-S']:.2f}, HARD-FJORD {v_s2_lad['HARD-FJORD']:.2f} NOK M, same seven-zone call."
        ),
        (
            f"4. Smooth-power regional contractor demand curve (`S2_smooth_power`): SOGN-YTRE {v_s2_pow['SOGN-YTRE']:.2f}, "
            f"BERGEN-S {v_s2_pow['BERGEN-S']:.2f}, HARD-FJORD {v_s2_pow['HARD-FJORD']:.2f} NOK M, same seven-zone call."
        ),
        (
            f"5. Piecewise-linear positive-NAO inland regime (`S3_piecewise_linear`): SOGN-YTRE {v_s3_pwl['SOGN-YTRE']:.2f}, "
            f"BERGEN-S {v_s3_pwl['BERGEN-S']:.2f}, HARD-FJORD {v_s3_pwl['HARD-FJORD']:.2f} NOK M, same seven-zone call."
        ),
        (
            f"6. Exponential positive-NAO inland curve (`S3_exp_curve`): SOGN-YTRE {v_s3_exp['SOGN-YTRE']:.2f}, "
            f"BERGEN-S {v_s3_exp['BERGEN-S']:.2f}, HARD-FJORD {v_s3_exp['HARD-FJORD']:.2f} NOK M, same seven-zone call."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Municipal-cadastre elevation shares, localized zone-mean repair costs, and 18-year unconditional inland "
            f"mean (`reflex` route): puts zero zones in Capital Injection (SOGN-YTRE {zd['SOGN-YTRE']['reflex_margin_m']:.2f}, "
            f"BERGEN-S {zd['BERGEN-S']['reflex_margin_m']:.2f}, HARD-FJORD {zd['HARD-FJORD']['reflex_margin_m']:.2f} NOK M); "
            f"ruled out by the three 2026 native-unit data checks (F1 high-surge SOGN-YTRE error {fl['F1_ref']:.2f}% vs "
            f"{fl['F1_gold']:.2f}%, F2 basin-wide cyclone repair error {fl['F2_ref']:.2f}% vs {fl['F2_gold']:.2f}%, "
            f"F3 positive-NAO inland error {fl['F3_ref']:.2f}% vs {fl['F3_gold']:.2f}%, composite {fl['sum_reflex']:.2f}%)."
        ),
        (
            f"2. Single-zone linear surge OLS, single-zone local-damage cost regression, and all-year linear NAO OLS "
            f"(`rigorous` route): places zero zones in Capital Injection (SOGN-YTRE {zd['SOGN-YTRE']['rigorous_margin_m']:.2f}, "
            f"BERGEN-S {zd['BERGEN-S']['rigorous_margin_m']:.2f}, HARD-FJORD {zd['HARD-FJORD']['rigorous_margin_m']:.2f} "
            f"NOK M, all Watchlist); ruled out by `Stage_Damage_Schedule` in `zone_underwriting_register.xlsx` and the "
            f"three native-unit data checks (F1 {fl['F1_rig']:.2f}%, F2 {fl['F2_rig']:.2f}%, F3 {fl['F3_rig']:.2f}%, "
            f"composite {fl['sum_rigorous']:.2f}% vs {fl['sum_golden']:.2f}%)."
        ),
        "",
    ]
    txt = "\n".join(lines)
    assert "\u2014" not in txt and "\u2013" not in txt
    with open(SUB_PATH, "w", encoding="utf-8") as f:
        f.write(txt)
    print(f"Wrote {SUB_PATH} ({len(txt):,} chars).")


if __name__ == "__main__":
    build_submission()
