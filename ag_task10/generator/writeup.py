#!/usr/bin/env python3
"""Generate ag_task10/submission.md strictly from generator/figures.json (zero em/en dashes, exact figures)."""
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

    adq = [z for z in order if zd[z]["adequacy_tier"] == "Adequate"]
    wat = [z for z in order if zd[z]["adequacy_tier"] == "Watchlist"]
    inj = [z for z in order if zd[z]["adequacy_tier"] == "Capital Injection"]

    lines = [
        "# ag_task10: Vestland Kystgjensidig Forsikring 2027 Solvency-II Catastrophe Capital Allocation",
        "",
        "## Final Recommendation",
        "",
        (
            f"Under Vestland Kystgjensidig Forsikring Actuarial Standard VKF-2027-02 (active 2027 zones, active "
            f"2026-10-31 policies, active multi-peril aggregate treaty VKF-AGG-2027, and 1-in-200 winter scenario), "
            f"Vestland Kystgjensidig should mandate **{g['A_total_shortfall_m']:.2f} NOK M** in pre-winter mutual "
            f"solvency capital injections across **three Capital Injection zones** (below {wm['hurdle_inj']:.1f} NOK M), "
            f"place **two zones on Watchlist** ({wm['hurdle_inj']:.1f} to under {wm['hurdle_adq']:.1f} NOK M), and "
            f"confirm **two zones as Adequate** ({wm['hurdle_adq']:.1f} NOK M or higher). The unweighted full-portfolio "
            f"mean net catastrophe capital margin across all seven zones is **{g['A_portfolio_mean_margin_m']:.2f} NOK M** "
            f"(216-variant range `{b['A_portfolio_mean_margin_m'][0]:.2f}` to `{b['A_portfolio_mean_margin_m'][1]:.2f}` NOK M), "
            f"with total solvency capital shortfall `{g['A_total_shortfall_m']:.2f} NOK M` "
            f"(range `{b['A_total_shortfall_m'][0]:.2f}` to `{b['A_total_shortfall_m'][1]:.2f}` NOK M):"
        ),
        "",
        "- **Adequate (>= 35.0 NOK M):** " + ", ".join(f"`{z}` (`{zd[z]['net_margin_m']:.2f} NOK M`)" for z in adq) + ".",
        "- **Watchlist (0.0 to < 35.0 NOK M):** " + ", ".join(f"`{z}` (`{zd[z]['net_margin_m']:.2f} NOK M`)" for z in wat) + ".",
        "- **Capital Injection (< 0.0 NOK M):** " + ", ".join(f"`{z}` (`{zd[z]['net_margin_m']:.2f} NOK M`, shortfall `{zd[z]['shortfall_m']:.2f} NOK M`)" for z in inj) + ".",
        "",
        (
            f"We reject the municipal-cadastre / localized-cost / unconditional-inland reflex allocation (which places "
            f"zero zones in Capital Injection and puts `SOGN-YTRE` at `{zd['SOGN-YTRE']['reflex_margin_m']:.2f}`, "
            f"`BERGEN-S` at `{zd['BERGEN-S']['reflex_margin_m']:.2f}`, and `HARD-FJORD` at "
            f"`{zd['HARD-FJORD']['reflex_margin_m']:.2f} NOK M`), and we reject the linear-surge / single-zone-cost / "
            f"linear-NAO standard route (which still places zero zones in Capital Injection, with `SOGN-YTRE` at "
            f"`{zd['SOGN-YTRE']['rigorous_margin_m']:.2f}`, `BERGEN-S` at `{zd['BERGEN-S']['rigorous_margin_m']:.2f}`, "
            f"and `HARD-FJORD` at `{zd['HARD-FJORD']['rigorous_margin_m']:.2f} NOK M`). All `{wm['n_cart_combos']}` "
            f"cross-specification variants and all `{wm['n_perturbations']}` parameter perturbations preserve the exact "
            f"seven-zone ordering and adequacy slate (`{wm['n_cart_flips']}` tier flips, `{wm['n_cart_rank_swaps']}` "
            f"rank swaps, `{wm['n_pert_flips']}` perturbation flips; nearest margin to a hurdle is "
            f"`{figs['min_margin_zone']}` at `{figs['min_margin_m']:.2f} NOK M`)."
        ),
        "",
        "## How is each model stumped?",
        "",
        "*Pending platform rollouts (to be populated by `/triage-runs` once the two platform responses are saved).*",
        "",
        "## Supplementary Questions",
        "",
        "### 1. Zone-by-Zone Projected 2027 1-in-200 Net Catastrophe Capital Margins, Inundated Floor Areas, Contractor Unit Costs, Treaty Recoveries, and Adequacy Tiers",
        "",
        "| Rank | Zone Code | Underwriting Zone | Allocated Cap (NOK M) | Inundated Area (ksqm) | Unit Cost (NOK k/sqm) | Gross Loss (NOK M) | Treaty Recovery (NOK M) | Net Margin (NOK M) | 216-Combo Range (NOK M) | Adequacy Tier |",
        "|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for idx, z in enumerate(order, start=1):
        zr = zd[z]
        lines.append(
            f"| {idx} | `{z}` | {zr['zone_name']} | {zr['allocated_capital_nok_m']:.2f} | {zr['dmg_200_ksqm']:.2f} | "
            f"{zr['unit_cost_200_k']:.2f} | {zr['gross_loss_200_m']:.2f} | {zr['treaty_recovery_200_m']:.2f} | "
            f"**{zr['net_margin_m']:.2f}** | {zr['band_low_m']:.2f} to {zr['band_high_m']:.2f} | **{zr['adequacy_tier']}** |"
        )

    lines += [
        "",
        "### 2. Remaining 2027 Coastal-Surge Aggregate Treaty Pool, Portfolio Mean Margin, and Total Solvency Capital Shortfall",
        "",
        (
            f"- **Remaining 2027 Coastal-Surge Aggregate Treaty Pool:** **`{g['C3_remaining_treaty_m']:.2f} NOK M`** "
            f"(216-combo range `{b['C3_remaining_treaty_m'][0]:.2f}` to `{b['C3_remaining_treaty_m'][1]:.2f}` NOK M), "
            f"after `{fp['e_inland_cond_m']:.2f} NOK M` of positive-NAO conditional autumn and early-winter inland peril "
            f"losses erode `{fp['inland_consumed_m']:.2f} NOK M` of the active `VKF-AGG-2027` aggregate treaty layer "
            f"ahead of `{fp['total_gross_surge_m']:.2f} NOK M` in total seven-zone gross 1-in-200 coastal surge loss."
        ),
        (
            f"- **Full-Portfolio Unweighted Mean Net Capital Margin (7 Zones):** **`{g['A_portfolio_mean_margin_m']:.2f} NOK M`** "
            f"(216-combo range `{b['A_portfolio_mean_margin_m'][0]:.2f}` to `{b['A_portfolio_mean_margin_m'][1]:.2f}` NOK M)."
        ),
        (
            f"- **Total Pre-Winter Solvency Capital Shortfall (`sum max(0, -Net Margin)`):** **`{g['A_total_shortfall_m']:.2f} NOK M`** "
            f"(216-combo range `{b['A_total_shortfall_m'][0]:.2f}` to `{b['A_total_shortfall_m'][1]:.2f}` NOK M), "
            f"comprising `SOGN-YTRE` (`{zd['SOGN-YTRE']['shortfall_m']:.2f}`), `BERGEN-S` (`{zd['BERGEN-S']['shortfall_m']:.2f}`), "
            f"and `HARD-FJORD` (`{zd['HARD-FJORD']['shortfall_m']:.2f} NOK M`)."
        ),
        "",
        "## Critical Components",
        "",
        (
            f"1. **Ytre Sogn Outer Coast (`SOGN-YTRE`) Projected 1-in-200 Inundated Floor Area:** **`{g['C1_sogn_dmg_ksqm']:.2f} ksqm`** "
            f"(216-combo band `{b['C1_sogn_dmg_ksqm'][0]:.2f}` to `{b['C1_sogn_dmg_ksqm'][1]:.2f}` ksqm; reported in "
            f"`vestland_cat_capital_2027.xlsx` and `vestland_cat_capital_2027.pptx`)."
        ),
        (
            f"2. **Bergen South & Sotra (`BERGEN-S`) Projected 1-in-200 Contractor Unit Repair Cost:** **`{g['C2_bergen_unit_cost_k']:.2f} NOK k/sqm`** "
            f"(216-combo band `{b['C2_bergen_unit_cost_k'][0]:.2f}` to `{b['C2_bergen_unit_cost_k'][1]:.2f}` NOK k/sqm; "
            f"reported in `vestland_cat_capital_2027.xlsx` and `vestland_cat_capital_2027.pptx`)."
        ),
        (
            f"3. **Remaining 2027 Coastal-Surge Aggregate Catastrophe Treaty Pool:** **`{g['C3_remaining_treaty_m']:.2f} NOK M`** "
            f"(216-combo band `{b['C3_remaining_treaty_m'][0]:.2f}` to `{b['C3_remaining_treaty_m'][1]:.2f}` NOK M; "
            f"reported in `vestland_cat_capital_2027.xlsx` and `vestland_cat_capital_2027.pptx`)."
        ),
        "",
        "## Step-by-Step Solution",
        "",
        "### Step 1: Six-Table Archive Conformation and Legacy Identifier Normalization (R1)",
        "",
        (
            f"Conform all operational extracts as of 2026-10-31 while excluding the three non-underwriting corporate "
            f"administration files (`branch_office_leases_2026.csv`, `mutual_member_dividends_2025.csv`, and "
            f"`bergen_hq_fleet_mileage_2026.json`). Filter `zone_underwriting_register.xlsx` (`Zone_Capital_Register` "
            f"and `Treaty_Layer_Terms`) to the `{ctl['active_zones']}` active 2027 zones and active `VKF-AGG-2027` "
            f"treaty, dropping `{ctl['draft_zones_excluded']}` superseded `DRAFT_2026` rows and "
            f"`{ctl['expired_treaties_excluded']}` expired 2026 treaty row. Map pre-2024 legacy zone codes (`VK-Z1` "
            f"through `VK-Z7`) and European `DD-MM-YYYY` dates across `active_policy_register_2026.csv` "
            f"(`{ctl['pol_total_rows']:,}` total rows, `{ctl['pol_active_total']:,}` active 2026-10-31 policies, "
            f"`{ctl['pol_legacy_rows']:,}` legacy-coded rows), `historical_storm_claims_2014_2025.csv` "
            f"(`{ctl['claim_total_rows']:,}` closed claims across `{ctl['n_storms']}` winter storms, "
            f"`{ctl['claim_legacy_rows']:,}` legacy rows), `coastal_storm_surge_gauges_2014_2025.csv` "
            f"(`{ctl['gauge_rows']}` storm-zone readings), `municipal_cadastre_elevation_2026.csv` "
            f"(`{ctl['cad_rows']}` municipality-band records), `north_atlantic_nao_monthly_2008_2026.tsv` "
            f"(`{ctl['nao_rows']}` monthly records across `{ctl['n_uys']}` underwriting years), and "
            f"`inland_peril_claims_2008_2026.csv` (`{ctl['inland_rows']:,}` settled autumn/early-winter claims)."
        ),
        "",
        "### Step 2: Blind Per-Zone Elevation-Band Exposure Deconvolution (R2 / Component 1)",
        "",
        (
            f"Because `active_policy_register_2026.csv` carries zero elevation field, weighting active insured floor "
            f"area by the all-insurer `municipal_cadastre_elevation_2026.csv` footprint assumes Vestland's coastal "
            f"mutual portfolio matches general municipal building stock. Aggregate `historical_storm_claims_2014_2025.csv` "
            f"`repaired_sqm` by `(storm_id, zone_code)`, join `coastal_storm_surge_gauges_2014_2025.csv` peak surge "
            f"`H`, and fit constrained simplex shares `w_z = (w_0, w_1, w_2)` (`w_b >= 0`, `sum w_b = 1`) against the "
            f"Norsk Naturskadepool stage-damage matrix `D(H)` across all six robust/weighted/windowed specifications. "
            f"In `SOGN-YTRE`, deconvolution recovers `{zd['SOGN-YTRE']['est_w0_pct']:.1f}%` Band 0 (`0-1.5m`) and "
            f"`{zd['SOGN-YTRE']['est_w1_pct']:.1f}%` Band 1 (`1.5-3.0m`) versus municipal cadastre shares of "
            f"`{zd['SOGN-YTRE']['cad_w0_pct']:.1f}%` and `{zd['SOGN-YTRE']['cad_w1_pct']:.1f}%`, projecting "
            f"**`{g['C1_sogn_dmg_ksqm']:.2f} ksqm`** inundated floor area at `H_200 = {zd['SOGN-YTRE']['design_h200_m']:.2f} m` "
            f"(band `{b['C1_sogn_dmg_ksqm'][0]:.2f}` to `{b['C1_sogn_dmg_ksqm'][1]:.2f}` ksqm). By contrast, "
            f"municipal cadastre weighting (`{wm['sogn_ref_c1_ksqm']:.2f} ksqm`) and pooled all-zone deconvolution "
            f"(`{wm['sogn_ofs_c1_ksqm']:.2f} ksqm`) severely understate `SOGN-YTRE` and flip it above Capital Injection, "
            f"while single-zone linear `H` OLS ignores the mandated stage-damage schedule, overstates `SOGN-YTRE` at "
            f"`{wm['sogn_rig_c1_ksqm']:.2f} ksqm` (outside the `{b['C1_sogn_dmg_ksqm'][0]:.2f}` to `{b['C1_sogn_dmg_ksqm'][1]:.2f}` ksqm band), "
            f"doubles high-surge F1 error (`{fl['F1_rig']:.2f}%` vs `{fl['F1_gold']:.2f}%`), and swaps the `BERGEN-S`/`HARD-FJORD` "
            f"ranking. Summing across all seven zones gives total simultaneous 1-in-200 damaged area `R_200 = {fp['R200_total_ksqm']:.2f} ksqm`."
        ),
        "",
        "### Step 3: Simultaneous Cross-Zone Regional Contractor Demand-Surge Deconvolution (R3 / Component 2)",
        "",
        (
            f"Compute realized storm-zone unit repair cost `sum(settled_claim_nok_k) / sum(repaired_sqm)` across all "
            f"`{ctl['n_storms']}` closed historical storms and pair each storm-zone observation with simultaneous "
            f"seven-zone regional damaged floor area `R_s = sum_j dmg_ksqm(s, j)`. Fitting the joint zone-baseline "
            f"plus regional contractor capacity hinge `base_z * (1 + beta * max(0, R_s - K) / K)` across all six "
            f"specifications recovers regional contractor capacity `K = {fp['K_contractor_ksqm']:.2f} ksqm` and "
            f"surge slope `beta = {fp['beta_demand_surge']:.4f}`. At the simultaneous 1-in-200 regional load "
            f"`R_200 = {fp['R200_total_ksqm']:.2f} ksqm`, the demand-surge multiplier reaches `{fp['ds_multiplier_200']:.4f}x`, "
            f"lifting `BERGEN-S` from its localized baseline `{zd['BERGEN-S']['base_cost_k']:.3f}` to **`{g['C2_bergen_unit_cost_k']:.2f} NOK k/sqm`** "
            f"(band `{b['C2_bergen_unit_cost_k'][0]:.2f}` to `{b['C2_bergen_unit_cost_k'][1]:.2f}` NOK k/sqm). Because "
            f"historical `BERGEN-S` storms were largely localized, historical zone-mean unit cost (`{wm['bergen_ref_c2_k']:.2f}`) "
            f"and non-negative-slope single-zone local-damage regression (`{wm['bergen_rig_c2_k']:.2f}` / one-fact `{wm['bergen_ofs_c2_k']:.2f} NOK k/sqm`) "
            f"both miss the simultaneous seven-zone surge and misclassify `BERGEN-S` out of Capital Injection."
        ),
        "",
        "### Step 4: Positive-NAO Synoptic-Regime Pre-Winter Inland Treaty Erosion (R4 / Component 3)",
        "",
        (
            f"Aggregate `north_atlantic_nao_monthly_2008_2026.tsv` `DJF_WINTER` indices and `inland_peril_claims_2008_2026.csv` "
            f"settled autumn/early-winter payouts across all `{ctl['n_uys']}` underwriting years (`2008/09` through `2025/26`). "
            f"While the unconditional 18-year mean autumn inland loss is `{fp['e_inland_uncond_m']:.2f} NOK M` (leaving "
            f"the entire `{wm['treaty_ref_c3_m']:.2f} NOK M` treaty limit intact), autumn landslide and windstorm losses "
            f"accelerate sharply under strongly positive NAO winters. Fitting the central positive-NAO quadratic hinge "
            f"specification (corroborated across all six nonlinear NAO specifications) projects `{fp['e_inland_cond_m']:.2f} NOK M` "
            f"of pre-winter inland peril losses at `NAO_200 = {wm['design_nao']:.2f}`, consuming "
            f"`{fp['e_inland_cond_m'] - wm['treaty_attach']:.2f} NOK M` above the `{wm['treaty_attach']:.1f} NOK M` "
            f"attachment and leaving **`{g['C3_remaining_treaty_m']:.2f} NOK M`** (band `{b['C3_remaining_treaty_m'][0]:.2f}` "
            f"to `{b['C3_remaining_treaty_m'][1]:.2f}` NOK M) for coastal storm surge. Linear NAO OLS (`{fp['e_inland_linear_m']:.2f} NOK M` "
            f"inland -> `{wm['treaty_rig_c3_m']:.2f} NOK M` remaining treaty) and unconditional averaging (`{wm['treaty_ref_c3_m']:.2f} NOK M`) "
            f"both overstate `HARD-FJORD`'s treaty recovery and misclassify `HARD-FJORD` above `0.0 NOK M`."
        ),
        "",
        "### Step 5: Indirect Stratified Falsification (R5)",
        "",
        (
            f"With zero policy-level elevations, zero claim-level demand-surge tags, and zero pre-computed treaty tables, "
            f"every rival model is decisively refuted on three held-out/extreme aggregate strata: "
            f"**F1** (high-surge `H >= 2.30 m` `SOGN-YTRE` damaged-area error): golden `{fl['F1_gold']:.2f}%` vs "
            f"`{fl['F1_rig']:.2f}%` (linear `H`), `{fl['F1_ofs']:.2f}%` (pooled deconvolution), and `{fl['F1_ref']:.2f}%` (cadastre); "
            f"**F2** (basin-wide `R_storm >= 55 ksqm` cyclone unit repair cost error): golden `{fl['F2_gold']:.2f}%` vs "
            f"`{fl['F2_rig']:.2f}%` (local-damage regression) and `{fl['F2_ref']:.2f}%` (zone mean); "
            f"**F3** (positive-NAO `>= 1.70` inland peril loss error): golden `{fl['F3_gold']:.2f}%` vs "
            f"`{fl['F3_rig']:.2f}%` (linear NAO) and `{fl['F3_ref']:.2f}%` (unconditional mean). Composite falsification "
            f"error is `{fl['sum_golden']:.2f}%` for the golden specification versus `{fl['sum_rigorous']:.2f}%` (linear), "
            f"`{fl['sum_ofs']:.2f}%` (one-fact shortcuts), `{fl['sum_cutoff']:.2f}%` (cutoff), `{fl['sum_reflex']:.2f}%` "
            f"(reflex), and `{fl['sum_over']:.2f}%` (over-corrected)."
        ),
        "",
        "### Step 6: Capital Margin Synthesis, Robustness, and Why No Other Conclusion Survives (R6-R8)",
        "",
        (
            f"Evaluating `Net_Margin(z) = Allocated_Capital(z) - (Inundated_Area_ksqm(z) * Unit_Cost_k(z)) + Treaty_Recovery(z)` "
            f"ranks all seven zones cleanly from `ROMS-BUKT` (`{zd['ROMS-BUKT']['net_margin_m']:.2f} NOK M`) down to "
            f"`SOGN-YTRE` (`{zd['SOGN-YTRE']['net_margin_m']:.2f} NOK M`), yielding unweighted portfolio mean "
            f"`{g['A_portfolio_mean_margin_m']:.2f} NOK M` and total capital shortfall `{g['A_total_shortfall_m']:.2f} NOK M`. "
            f"Every single zone clears its nearest hurdle by at least `{figs['min_margin_m']:.2f} NOK M` (`{figs['min_margin_zone']}`), "
            f"and all `{wm['n_cart_combos']}` Cartesian variants and all `{wm['n_perturbations']}` parameter perturbations "
            f"preserve the exact seven-zone adequacy slate (`{wm['n_cart_flips']}` flips, `{wm['n_cart_rank_swaps']}` swaps). "
            f"No alternative tier assignment survives simultaneous empirical falsification across historical coastal "
            f"surge heights, basin-wide contractor repair costs, and positive-NAO autumn inland losses."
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
