#!/usr/bin/env python3
"""Generate ag_task11/submission.md directly from figures.json (zero em/en dashes, 100% exact figures)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")


def write_submission():
    figs = json.load(open(FIGURES_PATH, encoding="utf-8"))
    g = figs["golden"]
    b = figs["bands"]
    bd = figs["banners"]
    fl = figs["falsification"]
    wm = figs["writeup_metrics"]
    ctl = figs["conformance"]
    order = figs["desc_order"]
    lat = figs["lattice"]
    rts = figs["routes"]

    def _f(val):
        return f"{val:.2f}"

    def _bnd(fid):
        return f"{b[fid][0]:.2f} to {b[fid][1]:.2f} EUR k"

    lines = [
        "# ag_task11: Alpenmilch & Feinkost Genossenschaft 2027 National Dairy Trade-Promotion Rollout",
        "",
        "## Final Recommendation",
        "",
        (
            "Do not authorize a blanket national shelf-tag rollout across all seven Austrian retail partner banners. "
            "Under Policy AFG-2027-01 (Authorize >= 120 EUR k, Conditional Pilot 0 to < 120 EUR k, Hold < 0 EUR k), "
            f"**Authorize** full 12-week rollout for exactly two banners: **POLT-NIED** (St Polten Niederosterreich, "
            f"**{_f(g['A_POLT_NIED'])} EUR k**, band {_bnd('A_POLT_NIED')}) and **KLAG-KAR** (Klagenfurt Karnten Depot, "
            f"**{_f(g['A_KLAG_KAR'])} EUR k**, band {_bnd('A_KLAG_KAR')}). Restrict two banners to a **Conditional Pilot** "
            f"pending fixed-fee renegotiation: **SALZ-ALP** (Salzburg Alpenhandel, **{_f(g['A_SALZ_ALP'])} EUR k**, band "
            f"{_bnd('A_SALZ_ALP')}) and **LINZ-DON** (Linz Donau Genuss, **{_f(g['A_LINZ_DON'])} EUR k**, band "
            f"{_bnd('A_LINZ_DON')}). Place three margin-negative banners on **Hold** (rejecting blanket rollout): "
            f"**GRAZ-STEI** (Graz Steiermark Markt, **{_f(g['A_GRAZ_STEI'])} EUR k**, band {_bnd('A_GRAZ_STEI')}), "
            f"**WIEN-OST** (Wien Ost Lebensmittel, **{_f(g['A_WIEN_OST'])} EUR k**, band {_bnd('A_WIEN_OST')}), and "
            f"**INNS-TIR** (Innsbruck Tirol Frische, **{_f(g['A_INNS_TIR'])} EUR k**, band {_bnd('A_INNS_TIR')}). "
            f"Budget **{_f(g['A_authorized_chain_profit_eur_k'])} EUR k** in total profit across the four positive-margin "
            f"banners (band {_bnd('A_authorized_chain_profit_eur_k')}), with a full-chain unweighted mean net margin of "
            f"**{_f(g['A_chain_mean_margin_eur_k'])} EUR k** (band {_bnd('A_chain_mean_margin_eur_k')}), an Authorize group "
            f"mean of **{_f(g['A_authorize_group_mean_eur_k'])} EUR k**, a Conditional Pilot group mean of "
            f"**{_f(wm['pilot_group_mean_eur_k'])} EUR k**, and a Hold group mean of **{_f(g['A_hold_group_mean_eur_k'])} EUR k**."
        ),
        "",
        (
            "This selective rollout rejects both the unadjusted direct scanner route (which approves all seven banners at "
            f"{_f(rts['direct']['members']['WIEN-OST'])} to {_f(rts['direct']['members']['POLT-NIED'])} EUR k) and the "
            "standard analytical route combining endogenous OLS demand elasticity, brand-app pilot dilution, and gross "
            f"physical cold-store headroom (which also approves all seven banners at {_f(rts['reflex']['members']['WIEN-OST'])} "
            f"to {_f(rts['reflex']['members']['POLT-NIED'])} EUR k). Across all {wm['n_variants']} specification variants, "
            f"all {wm['n_cart_combos']} Cartesian combinations ({wm['n_cart_flips']}/{wm['n_cart_combos']} tier flips, "
            f"{wm['n_cart_rank_swaps']}/{wm['n_cart_combos']} rank swaps), and all {wm['n_perturbations']} stream perturbations "
            f"({wm['n_pert_flips']}/{wm['n_perturbations']} flips), every banner holds its exact authorization tier and "
            "descending margin rank."
        ),
        "",
        "## How is each model stumped?",
        "",
        "(Pre-platform design expectation; to be updated from saved platform runs after `/triage-runs`.)",
        "",
        (
            "Three independent analytical judgments across six interlinked Austrian dairy datasets defeat both direct "
            "and standard pooled routes while remaining completely pinned by production data and empirical audits F1-F3:"
        ),
        "",
        (
            f"1. **Endogenous promotional timing unwound via commodity cost shocks (S1, opens WIEN-OST):** Retail account "
            f"managers systematically deepen off-invoice discounts during positive unobserved demand spikes, inflating "
            f"OLS elasticity in WIEN-OST to {bd['WIEN-OST']['beta_ols']:.4f} (and seasonal-FE OLS to "
            f"{bd['WIEN-OST']['beta_ols_fe']:.4f}) vs the true 2SLS causal elasticity of {bd['WIEN-OST']['beta_iv']:.4f} "
            f"(first-stage F = {bd['WIEN-OST']['first_stage_f']:.1f}) identified from exogenous Austrian farm-gate raw-milk "
            f"spot prices and packaging resin indices. Dropping S1 alone moves WIEN-OST from {_f(g['A_WIEN_OST'])} EUR k "
            f"(Hold) to {_f(lat['S1']['members']['WIEN-OST'])} EUR k (Conditional Pilot), misses C1 "
            f"({_f(g['C1_wien_iv_promo_margin_eur_k'])} EUR k), and degrades F1 exogenous pass-through RMSE from "
            f"{fl['F1_golden_lift']:.3f} to {fl['F1_reflex_lift']:.3f}."
        ),
        "",
        (
            f"2. **Multi-channel shelf-tag margin dilution across loyalty and anonymous cash checkouts (S2, opens GRAZ-STEI):** "
            f"Extrapolating the brand-app cashback pilot ({bd['GRAZ-STEI']['rate_app']*100:.1f}% inframarginal in GRAZ-STEI) "
            f"across store-wide shelf tags misses far heavier baseline giveaway among retailer-loyalty "
            f"({bd['GRAZ-STEI']['rate_loy']*100:.1f}%) and anonymous cash/card ({bd['GRAZ-STEI']['rate_cash']*100:.1f}%) "
            f"shoppers ({wm['graz_nonapp_share_pct']:.1f}% of GRAZ-STEI volume). Dropping S2 alone moves GRAZ-STEI from "
            f"{_f(g['A_GRAZ_STEI'])} EUR k (Hold) to {_f(lat['S2']['members']['GRAZ-STEI'])} EUR k (Conditional Pilot), "
            f"misses C2 ({_f(g['C2_graz_shelftag_dilution_eur_k'])} EUR k), and degrades F2 control-store subsidy RMSE from "
            f"{fl['F2_golden_eur']:.2f} to {fl['F2_reflex_eur']:.2f} EUR per 100 cases."
        ),
        "",
        (
            f"3. **Weekly chilled cold-store staging replay net of ring-fenced seasonal export bays (S3, opens INNS-TIR):** "
            f"Sizing campaign headroom from gross physical pallet capacity or deducting flat annual-average export holds "
            f"misses peak-week seasonal export reservations (up to {bd['INNS-TIR']['peak_export_pallets']:.1f} pallets in "
            f"CS-AT03) that leave {bd['INNS-TIR']['total_shortfall_pallets']:.1f} unfulfilled promotional pallets across "
            f"{bd['INNS-TIR']['binding_weeks']} binding weeks. Dropping S3 alone moves INNS-TIR from "
            f"{_f(g['A_INNS_TIR'])} EUR k (Hold) to {_f(lat['S3']['members']['INNS-TIR'])} EUR k (Conditional Pilot), "
            f"misses C3 ({_f(g['C3_inns_staging_shortfall_eur_k'])} EUR k), and degrades F3 historical weekly stockout RMSE "
            f"from {fl['F3_golden_pallets']:.2f} to {fl['F3_reflex_pallets']:.2f} pallets."
        ),
        "",
        "## Supplementary Questions",
        "",
        "### 1. Projected 2027 Net Trade-Promotion Contribution Margin and Authorization Tier by Partner Banner",
        "",
        "| Rank | Banner | Retail Partner Name | C1 Volume Margin (EUR k) | C2 Shelf-Tag Dilution (EUR k) | C3 Staging Shortfall (EUR k) | Fixed Fee (EUR k) | Net Margin (EUR k) | Cross-Spec Band (EUR k) | Authorization Tier |",
        "|---:|---|---|---:|---:|---:|---:|---:|---|---|",
    ]

    for idx, bcode in enumerate(order, start=1):
        r = bd[bcode]
        fid = f"A_{bcode.replace('-', '_')}"
        lines.append(
            f"| {idx} | {bcode} | {r['banner_name']} | {_f(r['c1_iv_promo_margin_eur_k'])} | "
            f"{_f(r['c2_shelftag_dilution_eur_k'])} | {_f(r['c3_staging_shortfall_eur_k'])} | "
            f"{_f(r['fixed_fee_eur_k'])} | **{_f(r['net_promo_margin_eur_k'])}** | "
            f"{b[fid][0]:.2f} to {b[fid][1]:.2f} | **{r['authorization_tier']}** |"
        )

    lines += [
        "",
        "### 2. Cohort Averages, Full-Chain Mean Margin, and Positive-Banner Total Profit",
        "",
        "| Summary Metric | Golden Value (EUR k) | 216-Combo Cross-Spec Band (EUR k) | Definition / Scope |",
        "|---|---:|---|---|",
        f"| Hold Group Mean Margin | **{_f(g['A_hold_group_mean_eur_k'])}** | {b['A_hold_group_mean_eur_k'][0]:.2f} to {b['A_hold_group_mean_eur_k'][1]:.2f} | Unweighted mean of GRAZ-STEI, WIEN-OST, INNS-TIR |",
        f"| Conditional Pilot Group Mean Margin | **{_f(wm['pilot_group_mean_eur_k'])}** | {wm['pilot_group_band_low_eur_k']:.2f} to {wm['pilot_group_band_high_eur_k']:.2f} | Unweighted mean of SALZ-ALP, LINZ-DON |",
        f"| Authorize Group Mean Margin | **{_f(g['A_authorize_group_mean_eur_k'])}** | {b['A_authorize_group_mean_eur_k'][0]:.2f} to {b['A_authorize_group_mean_eur_k'][1]:.2f} | Unweighted mean of POLT-NIED, KLAG-KAR |",
        f"| Full-Chain Mean Net Margin | **{_f(g['A_chain_mean_margin_eur_k'])}** | {b['A_chain_mean_margin_eur_k'][0]:.2f} to {b['A_chain_mean_margin_eur_k'][1]:.2f} | Unweighted mean across all 7 active partner banners |",
        f"| Total Profit Across Positive-Margin Banners | **{_f(g['A_authorized_chain_profit_eur_k'])}** | {b['A_authorized_chain_profit_eur_k'][0]:.2f} to {b['A_authorized_chain_profit_eur_k'][1]:.2f} | Sum of max(0, Net Margin) across POLT-NIED, KLAG-KAR, SALZ-ALP, LINZ-DON |",
        "",
        "## Critical Components",
        "",
        (
            f"1. **Wien Ost 2027 Incremental Promotional Volume Margin (`WIEN-OST`, C1):** "
            f"**{_f(g['C1_wien_iv_promo_margin_eur_k'])} EUR k** (216-combo band {_bnd('C1_wien_iv_promo_margin_eur_k')}), "
            f"reported in `alpenmilch_promo_rollout_2027.xlsx` (`Executive_Summary`, `Banner_Contribution_Model`, `IV_Elasticity_Audit`)."
        ),
        (
            f"2. **Graz Steiermark 2027 Shelf-Tag Margin Dilution (`GRAZ-STEI`, C2):** "
            f"**{_f(g['C2_graz_shelftag_dilution_eur_k'])} EUR k** (216-combo band {_bnd('C2_graz_shelftag_dilution_eur_k')}), "
            f"reported in `alpenmilch_promo_rollout_2027.xlsx` (`Executive_Summary`, `Banner_Contribution_Model`, `MultiChannel_Dilution`)."
        ),
        (
            f"3. **Innsbruck Tirol 2027 Chilled Cold-Store Staging Shortfall Cost (`INNS-TIR`, C3):** "
            f"**{_f(g['C3_inns_staging_shortfall_eur_k'])} EUR k** (216-combo band {_bnd('C3_inns_staging_shortfall_eur_k')}), "
            f"reported in `alpenmilch_promo_rollout_2027.xlsx` (`Executive_Summary`, `Banner_Contribution_Model`, `ColdStore_Staging_Replay`)."
        ),
        "",
        "## Step-by-Step Solution",
        "",
        "### Step 1: Six-Table Conformance, Legacy Identifier Crosswalk, and Version Hygiene (R1)",
        "",
        (
            f"Parse all ten operational and governance files as of 2026-10-31 while excluding the three non-commercial "
            f"cooperative distractors (`milk_tanker_maintenance_2026.csv`, `alpine_trade_fair_expenses_2026.csv`, and "
            f"`canteen_catering_invoices_2026.json`). Filter `retail_partner_banner_master.xlsx` (`Banner_Commercial_Register`) "
            f"to `register_status = ACTIVE`, retaining {ctl['d6_active_banners']} active 2027 banners and excluding "
            f"{ctl['d6_draft_rows_excluded']} superseded `DRAFT_2026` rows. Resolve legacy pre-2025 partner banner codes "
            f"(`AF-B1` to `AF-B7`) and legacy depot codes (`AT-W1` to `AT-W7`) via `Banner_Depot_Crosswalk`, and normalize "
            f"mixed European `DD-MM-YYYY` and ISO `YYYY-MM-DD` date strings across all operational logs. This yields "
            f"{ctl['d1_pos_scan_rows']:,} conformed SKU-store-week POS scan rows ({ctl['d1_legacy_rows']:,} legacy-coded) "
            f"across {ctl['d1b_panel_stores']} panel stores aligned 1-to-1 to {ctl['d2_cost_rows']:,} weekly landed "
            f"wholesale dairy procurement cost rows, {ctl['d3b_sku_catalog_rows']} SKU pricing catalog entries, "
            f"{ctl['d3_basket_rows']:,} multi-channel checkout panel batch records ({ctl['d3_legacy_rows']:,} legacy-coded), "
            f"{ctl['d5a_hist_stockout_rows']} historical 2025-2026 weekly cold-store stockout rows ({ctl['d5a_legacy_rows']} "
            f"legacy-coded), and {ctl['d5b_active_rows']} active 2027 campaign staging weeks (excluding "
            f"{ctl['d5b_cancelled_rows']} `CANCELLED` draft rows)."
        ),
        "",
        "### Step 2: 2SLS Wholesale-Procurement-Instrumented Promotional Volume Margin (R2, S1 -> C1)",
        "",
        (
            "Aggregate `retail_pos_weekly_scans_2024_2026.csv` across the four branded dairy SKUs to store-week volume-weighted "
            "lift `(sum(scanned_cases) / sum(baseline_cases) - 1)` and join on `(banner_code, store_id, week_start_date)` to "
            "`wholesale_dairy_procurement_costs_2024_2026.csv` (`landed_milk_cost_eur_100kg` and `packaging_freight_index`). Because "
            "account managers deepen discounts during positive demand spikes, direct OLS and seasonal-FE OLS severely overstate "
            f"causal elasticity across every banner, most sharply in `WIEN-OST` (OLS `{bd['WIEN-OST']['beta_ols']:.4f}` and "
            f"seasonal-FE OLS `{bd['WIEN-OST']['beta_ols_fe']:.4f}` vs 2SLS causal elasticity "
            f"`{bd['WIEN-OST']['beta_iv']:.4f}`, first-stage joint F = `{bd['WIEN-OST']['first_stage_f']:.1f}`). Applying "
            "Policy AFG-2027-01 Section 1.2(a) "
            "`C1_b = promo_weeks * base_wk_cases * (beta_iv * planned_disc) * unit_margin * (1 - planned_disc) * 0.25` "
            f"produces `WIEN-OST` C1 = **{_f(g['C1_wien_iv_promo_margin_eur_k'])} EUR k** (216-combo band "
            f"{_bnd('C1_wien_iv_promo_margin_eur_k')}), versus `{_f(wm['wien_ols_c1_eur_k'])} EUR k` under endogenous OLS "
            f"(an upward bias of `+{_f(wm['wien_ols_bias_eur_k'])} EUR k` that alone flips `WIEN-OST` out of Hold). All six "
            "blind IV and control-function estimators (2SLS 2-IV, single milk-cost IV, 2SLS without seasonality, split-sample "
            "LIML, reduced-form Wald ratio, and control-function Huber) converge tightly inside the C1 band."
        ),
        "",
        "### Step 3: Three-Channel Shelf-Tag Inframarginal Margin Dilution (R3, S2 -> C2)",
        "",
        (
            "Aggregate `multichannel_shelftag_baskets_2025_2026.csv` to event-by-channel inframarginal subsidy rates "
            "`sum(matched_baseline_units) / sum(promo_units_sold)` separately for `BRAND_APP`, `RETAILER_LOYALTY`, and "
            "`ANONYMOUS_CASH`. Across all seven banners, brand-app cashback baskets exhibit low baseline giveaway, "
            "whereas shelf-tag redemption among loyalty and anonymous cash shoppers is dramatically higher. In `GRAZ-STEI`, "
            f"brand-app shoppers represent only {bd['GRAZ-STEI']['sh_app']*100:.1f}% of checkout volume (inframarginal rate "
            f"{bd['GRAZ-STEI']['rate_app']*100:.2f}%), while loyalty ({bd['GRAZ-STEI']['sh_loy']*100:.1f}% share, "
            f"{bd['GRAZ-STEI']['rate_loy']*100:.2f}% inframarginal) and anonymous cash ({bd['GRAZ-STEI']['sh_cash']*100:.1f}% "
            f"share, {bd['GRAZ-STEI']['rate_cash']*100:.2f}% inframarginal) drive a blended banner-wide subsidy rate of "
            f"`{bd['GRAZ-STEI']['blend_infra_rate']:.4f}`. Under Policy AFG-2027-01 Section 1.2(b) "
            "`C2_b = promo_weeks * base_wk_cases * planned_disc * unit_margin * blend_rate * 0.42`, `GRAZ-STEI` C2 equals "
            f"**{_f(g['C2_graz_shelftag_dilution_eur_k'])} EUR k** (216-combo band {_bnd('C2_graz_shelftag_dilution_eur_k')}), "
            f"compared with `{_f(wm['graz_app_c2_eur_k'])} EUR k` under the brand-app pilot projection (an understatement of "
            f"`{_f(wm['graz_app_bias_eur_k'])} EUR k` that alone flips `GRAZ-STEI` out of Hold)."
        ),
        "",
        "### Step 4: Weekly Chilled Cold-Store Staging Replay Net of Export Bays (R4, S3 -> C3)",
        "",
        (
            "Join active 2027 weekly rows in `coldstore_campaign_schedule_2027.csv` to `Coldstore_Depot_Master` in "
            "`retail_partner_banner_master.xlsx`. Empirical 2025-2026 weekly stockout logs in "
            "`coldstore_historical_stockouts_2025_2026.csv` prove that net chilled staging headroom deducts both baseline "
            "chilled occupancy and ring-fenced seasonal export bay holds from gross physical capacity: "
            "`net_headroom_t = max(0, phys_cap - baseline_occ_t - ringfenced_export_t)` and "
            "`shortfall_t = max(0, planned_promo_t - net_headroom_t)`. In `INNS-TIR` (depot "
            f"`{bd['INNS-TIR']['depot_code']}`, physical capacity {bd['INNS-TIR']['phys_cap_pallets']:.1f} pallets, penalty "
            f"{bd['INNS-TIR']['penalty_per_pallet_k']:.2f} EUR k/pallet), peak seasonal export holds reach "
            f"{bd['INNS-TIR']['peak_export_pallets']:.1f} pallets during campaign weeks 4-9, causing "
            f"{bd['INNS-TIR']['total_shortfall_pallets']:.1f} total unfulfilled promotional pallets across "
            f"{bd['INNS-TIR']['binding_weeks']} binding weeks and C3 = **{_f(g['C3_inns_staging_shortfall_eur_k'])} EUR k** "
            f"(216-combo band {_bnd('C3_inns_staging_shortfall_eur_k')}). Ignoring ring-fenced export bays projects "
            f"`{_f(wm['inns_phys_c3_eur_k'])} EUR k` shortfall (missing `{_f(g['C3_inns_staging_shortfall_eur_k'])} EUR k` "
            "and flipping `INNS-TIR` from Hold to Conditional Pilot)."
        ),
        "",
        "### Step 5: Out-of-Sample Empirical Falsification Diagnostics (R5: F1, F2, F3)",
        "",
        (
            f"All three blind models are validated out-of-sample on native-unit operational holdouts with zero target leakage: "
            f"**F1** (2024-2025 estimators evaluated against 2026 held-out procurement-cost IV lift response across all 7 banners) "
            f"yields lift RMSE **{fl['F1_golden_lift']:.3f}** vs `{fl['F1_reflex_lift']:.3f}` (endogenous OLS) and "
            f"`{fl['F1_ofs_lift']:.3f}` (seasonal-FE OLS); **F2** (2025 panel models evaluated against held-out 2026 "
            f"multi-channel basket subsidy rates) yields RMSE **{fl['F2_golden_eur']:.2f} EUR/100 cases** vs "
            f"`{fl['F2_reflex_eur']:.2f}` (app-only pilot) and `{fl['F2_ofs_eur']:.2f}` (omitting anonymous cash); "
            f"**F3** (`coldstore_historical_stockouts_2025_2026.csv`, 364 depot-weeks) yields stockout RMSE "
            f"**{fl['F3_golden_pallets']:.2f} pallets** vs `{fl['F3_reflex_pallets']:.2f}` (gross physical headroom) and "
            f"`{fl['F3_ofs_pallets']:.2f}` (flat annual-average exports). Composite out-of-sample error is **1.00 times** "
            f"for the golden specification versus **{fl['composite_ofs']:.2f} times** (one-fact shortcuts), "
            f"**{fl['composite_rigorous']:.2f} times** (reflex standard), **{fl['composite_direct']:.2f} times** "
            f"(direct raw), and **{fl['composite_over']:.2f} times** (over-correction)."
        ),
        "",
        "### Step 6: Net Margin Assembly, Robustness Verification, and Exclusion of Rival Conclusions (R6-R8)",
        "",
        (
            "Combining `Net_Margin_b = C1_b - C2_b - C3_b - Fixed_Fee_b` ranks the seven Austrian partner banners strictly "
            f"from **POLT-NIED ({_f(g['A_POLT_NIED'])} EUR k)** and **KLAG-KAR ({_f(g['A_KLAG_KAR'])} EUR k)** [Authorize], "
            f"through **SALZ-ALP ({_f(g['A_SALZ_ALP'])} EUR k)** and **LINZ-DON ({_f(g['A_LINZ_DON'])} EUR k)** "
            f"[Conditional Pilot], down to **GRAZ-STEI ({_f(g['A_GRAZ_STEI'])} EUR k)**, **WIEN-OST ({_f(g['A_WIEN_OST'])} "
            f"EUR k)**, and **INNS-TIR ({_f(g['A_INNS_TIR'])} EUR k)** [Hold]. The tightest margin to any governance hurdle "
            f"is `{figs['min_margin_eur_k']:.2f} EUR k` (`{figs['min_margin_banner']}`). Across all {wm['n_variants']} "
            f"one-at-a-time estimators, all {wm['n_cart_combos']} Cartesian combinations (`0/216` tier flips, `0/216` rank "
            f"swaps), and all {wm['n_perturbations']} stream perturbations (`0/6` flips), no alternative tier assignment or "
            "ranking survives both the commercial accounting definitions and the empirical F1-F3 audit evidence."
        ),
        "",
    ]

    txt = "\n".join(lines)
    assert "\u2014" not in txt and "\u2013" not in txt, "Em/en dash detected in submission.md!"
    with open(SUB_PATH, "w", encoding="utf-8") as f:
        f.write(txt)
    print(f"Wrote {SUB_PATH} ({len(txt):,} chars).")


if __name__ == "__main__":
    write_submission()
