#!/usr/bin/env python3
"""Generate ag_task12/submission.md directly from figures.json (zero em/en dashes, 100% exact figures)."""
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
    pd = figs["pools"]
    fl = figs["falsification"]
    wm = figs["writeup_metrics"]
    ctl = figs["conformance"]
    order = figs["desc_order"]
    lat = figs["lattice"]
    rts = figs["routes"]

    def _f(v):
        return f"{v:.2f}"

    def _bnd(fid):
        return f"{b[fid][0]:.2f}% to {b[fid][1]:.2f}%"

    lines = [
        "# ag_task12: Savo-Karjala Osuusluotto 2027 Distressed-Credit Recovery Valuation & Workout Allocation",
        "",
        "## Final Recommendation",
        "",
        (
            "Do not retain all seven regional distressed-credit pools for internal legal or hybrid agency workout. "
            "Under Credit Risk Standard SKO-2027-03 (Internal Legal >= 58%, Hybrid Agency 35% to < 58%, External Sale "
            f"< 35%), retain exactly two pools in **Internal Legal**: **KOUV-KYMI** (Kouvola Kymenlaakso Pool, "
            f"**{_f(g['A_KOUV_KYMI'])}%**, band {_bnd('A_KOUV_KYMI')}) and **VAAS-POHJ** (Vaasa Ostrobothnia Pool, "
            f"**{_f(g['A_VAAS_POHJ'])}%**, band {_bnd('A_VAAS_POHJ')}). Assign two pools to **Hybrid Agency** placement: "
            f"**PORI-SATA** (Pori Satakunta Pool, **{_f(g['A_PORI_SATA'])}%**, band {_bnd('A_PORI_SATA')}) and "
            f"**JYVA-KESK** (Jyvaskyla Central Finland Pool, **{_f(g['A_JYVA_KESK'])}%**, band {_bnd('A_JYVA_KESK')}). "
            "Package three impaired pools for immediate 2027 **External Sale**: **TAMP-PIRK** (Tampere Pirkanmaa Pool, "
            f"**{_f(g['A_TAMP_PIRK'])}%**, band {_bnd('A_TAMP_PIRK')}), **JOEN-KARJ** (Joensuu North Karelia Pool, "
            f"**{_f(g['A_JOEN_KARJ'])}%**, band {_bnd('A_JOEN_KARJ')}), and **KUOP-SAVO** (Kuopio North Savo Pool, "
            f"**{_f(g['A_KUOP_SAVO'])}%**, band {_bnd('A_KUOP_SAVO')}). Book a full-portfolio unweighted mean 24-month "
            f"net discounted cash recovery rate of **{_f(g['A_portfolio_mean_recovery_pct'])}%** (band "
            f"{_bnd('A_portfolio_mean_recovery_pct')}), with an Internal Legal group mean of "
            f"**{_f(g['A_legal_group_mean_pct'])}%**, a Hybrid Agency group mean of "
            f"**{_f(wm['hybrid_group_mean_pct'])}%**, an External Sale group mean of "
            f"**{_f(g['A_sale_group_mean_pct'])}%**, and a total recovery shortfall below the 58% internal-legal hurdle "
            f"of **{_f(g['A_total_recovery_shortfall_pp'])} pp** (band {b['A_total_recovery_shortfall_pp'][0]:.2f} to "
            f"{b['A_total_recovery_shortfall_pp'][1]:.2f} pp)."
        ),
        "",
        (
            "This allocation rejects both the unadjusted gross book route (which places all seven pools in Internal Legal "
            f"at {_f(rts['direct']['members']['KUOP-SAVO'])}% to {_f(rts['direct']['members']['KOUV-KYMI'])}%) and the "
            "standard analytical route combining the clean first-mortgage auction baseline (skipping lien-registry "
            "stratification), origination-employment solvent baseline garnishment loss (skipping PRH insolvency "
            "matching), and 6-year pooled district-court enforcement velocity (which places all seven pools in Internal "
            f"Legal at {_f(rts['reflex']['members']['KUOP-SAVO'])}% to {_f(rts['reflex']['members']['KOUV-KYMI'])}%). "
            f"Across all {wm['n_variants']} specification variants, all {wm['n_cart_combos']} Cartesian combinations "
            f"({wm['n_cart_flips']}/{wm['n_cart_combos']} tier flips, {wm['n_cart_rank_swaps']}/{wm['n_cart_combos']} "
            f"rank swaps), and all {wm['n_perturbations']} stream perturbations ({wm['n_pert_flips']}/"
            f"{wm['n_perturbations']} flips), every pool holds its exact workout channel and descending recovery rank."
        ),
        "",
        "## How is each model stumped?",
        "",
        "(Pre-platform design expectation; to be updated from saved platform runs after `/triage-runs`.)",
        "",
        (
            "Three independent analytical judgments across six interlinked Finnish distressed-credit datasets defeat "
            "both direct and standard pooled routes while remaining completely pinned by production data and F1-F3 audits:"
        ),
        "",
        (
            f"1. **Cross-collateralized co-obligor senior lien inheritance (S1, opens KUOP-SAVO):** Checking only "
            f"standalone borrower liens misses cross-collateralized co-obligor master facilities holding rank-1 senior "
            f"mortgages on the same `pledged_asset_id` ({pd['KUOP-SAVO']['ead_share_coob_lien_pct']:.2f}% of `KUOP-SAVO` "
            f"EAD, empirical liquidation haircut {pd['KUOP-SAVO']['hc_coob_lien_pct']:.2f}%). Dropping S1 alone lifts "
            f"`KUOP-SAVO` from {_f(g['A_KUOP_SAVO'])}% (External Sale) to {_f(lat['S1']['members']['KUOP-SAVO'])}% "
            f"(Hybrid Agency), misses C1 ({_f(g['C1_kuop_lien_haircut_pct'])}%), and degrades F1 liquidated haircut RMSE "
            f"from {fl['F1_golden_pp']:.2f} pp to {fl['F1_reflex_pp']:.2f} pp."
        ),
        "",
        (
            f"2. **Linked employer bankruptcy (`KONKURSSI`) and restructuring (`SANEERAUS`) garnishment loss (S2, opens "
            f"JOEN-KARJ):** Origination employment shows every borrower employed, but joining `employer_ytunnus` to the "
            f"PRH insolvency docket exposes {pd['JOEN-KARJ']['ead_share_konkurssi_pct']:.2f}% `KONKURSSI` (loss rate "
            f"{pd['JOEN-KARJ']['loss_konkurssi_pct']:.2f}%) and {pd['JOEN-KARJ']['ead_share_saneeraus_pct']:.2f}% "
            f"`SANEERAUS` (loss rate {pd['JOEN-KARJ']['loss_saneeraus_pct']:.2f}%) EAD in `JOEN-KARJ`. Dropping S2 alone "
            f"lifts `JOEN-KARJ` from {_f(g['A_JOEN_KARJ'])}% (External Sale) to {_f(lat['S2']['members']['JOEN-KARJ'])}% "
            f"(Hybrid Agency), misses C2 ({_f(g['C2_joen_insolvency_loss_pct'])}%), and degrades F2 garnishment RMSE "
            f"from {fl['F2_golden_pp']:.2f} pp to {fl['F2_reflex_pp']:.2f} pp."
        ),
        "",
        (
            f"3. **Recency-weighted post-reform district-court enforcement velocity drift (S3, opens TAMP-PIRK):** "
            f"Pooling 2021-2026 remittances masks Pirkanmaa District Court's post-2024 slowdown from "
            f"{pd['TAMP-PIRK']['vel_2021_mean_per_1000']:.2f} to {pd['TAMP-PIRK']['vel_ewma_per_1000']:.2f} per 1,000 "
            f"EUR/month (6-year pooled mean {pd['TAMP-PIRK']['vel_6yr_mean_per_1000']:.2f}). Dropping S3 alone lifts "
            f"`TAMP-PIRK` from {_f(g['A_TAMP_PIRK'])}% (External Sale) to {_f(lat['S3']['members']['TAMP-PIRK'])}% "
            f"(Hybrid Agency), misses C3 ({_f(g['C3_tamp_velocity_discount_pct'])}%), and degrades F3 closed court "
            f"velocity RMSE from {fl['F3_golden_vel']:.2f} to {fl['F3_reflex_vel']:.2f} per 1,000 EUR/month."
        ),
        "",
        "## Supplementary Questions",
        "",
        "### 1. Projected 2027 24-Month Net Discounted Cash Recovery Rate and Workout Channel by Credit Pool",
        "",
        "| Rank | Pool Code | Regional Credit Pool | Gross Book (%) | C1 Lien Haircut (%) | C2 Insolvency Loss (%) | C3 Velocity Discount (%) | Net Recovery (%) | Cross-Spec Band (%) | Shortfall < 58% (pp) | Workout Channel |",
        "|---:|---|---|---:|---:|---:|---:|---:|---|---:|---|",
    ]

    for idx, pcode in enumerate(order, start=1):
        r = pd[pcode]
        fid = f"A_{pcode.replace('-', '_')}"
        lines.append(
            f"| {idx} | {pcode} | {r['pool_name']} | {_f(r['gross_book_pct'])} | "
            f"{_f(r['c1_lien_haircut_pct'])} | {_f(r['c2_insolvency_loss_pct'])} | "
            f"{_f(r['c3_velocity_discount_pct'])} | **{_f(r['net_recovery_pct'])}** | "
            f"{b[fid][0]:.2f} to {b[fid][1]:.2f} | {_f(r['shortfall_below_58_pp'])} | **{r['workout_channel']}** |"
        )

    lines += [
        "",
        "### 2. Channel Averages, Full-Portfolio Mean Recovery, and Total Shortfall Below 58% Hurdle",
        "",
        "| Summary Metric | Golden Value | 216-Combo Cross-Spec Band | Definition / Scope |",
        "|---|---:|---|---|",
        f"| External Sale Group Mean | **{_f(g['A_sale_group_mean_pct'])}%** | {b['A_sale_group_mean_pct'][0]:.2f}% to {b['A_sale_group_mean_pct'][1]:.2f}% | Unweighted mean of TAMP-PIRK, JOEN-KARJ, KUOP-SAVO |",
        f"| Hybrid Agency Group Mean | **{_f(wm['hybrid_group_mean_pct'])}%** | {wm['hybrid_group_band_low_pct']:.2f}% to {wm['hybrid_group_band_high_pct']:.2f}% | Unweighted mean of PORI-SATA, JYVA-KESK |",
        f"| Internal Legal Group Mean | **{_f(g['A_legal_group_mean_pct'])}%** | {b['A_legal_group_mean_pct'][0]:.2f}% to {b['A_legal_group_mean_pct'][1]:.2f}% | Unweighted mean of KOUV-KYMI, VAAS-POHJ |",
        f"| Full-Portfolio Mean Recovery | **{_f(g['A_portfolio_mean_recovery_pct'])}%** | {b['A_portfolio_mean_recovery_pct'][0]:.2f}% to {b['A_portfolio_mean_recovery_pct'][1]:.2f}% | Unweighted mean across all 7 active credit pools |",
        f"| Total Recovery Shortfall (< 58% Hurdle) | **{_f(g['A_total_recovery_shortfall_pp'])} pp** | {b['A_total_recovery_shortfall_pp'][0]:.2f} to {b['A_total_recovery_shortfall_pp'][1]:.2f} pp | Sum of max(0, 58 - Net Recovery) across all 7 active pools |",
        "",
        "## Critical Components",
        "",
        (
            f"1. **Kuopio North Savo Collateral Lien Haircut (`KUOP-SAVO`, C1):** "
            f"**{_f(g['C1_kuop_lien_haircut_pct'])}%** (216-combo band {_bnd('C1_kuop_lien_haircut_pct')}), "
            f"reported in `savokarjala_recovery_review_2027.csv` and `savokarjala_recovery_model_2027.xlsx` "
            "(`Executive_Summary`, `Pool_Recovery_Model`, `CoObligor_Lien_Audit`)."
        ),
        (
            f"2. **Joensuu North Karelia Employer-Insolvency Garnishment Loss (`JOEN-KARJ`, C2):** "
            f"**{_f(g['C2_joen_insolvency_loss_pct'])}%** (216-combo band {_bnd('C2_joen_insolvency_loss_pct')}), "
            f"reported in `savokarjala_recovery_review_2027.csv` and `savokarjala_recovery_model_2027.xlsx` "
            "(`Executive_Summary`, `Pool_Recovery_Model`, `Employer_Insolvency_Audit`)."
        ),
        (
            f"3. **Tampere Pirkanmaa Court Enforcement Velocity Discount (`TAMP-PIRK`, C3):** "
            f"**{_f(g['C3_tamp_velocity_discount_pct'])}%** (216-combo band {_bnd('C3_tamp_velocity_discount_pct')}), "
            f"reported in `savokarjala_recovery_review_2027.csv` and `savokarjala_recovery_model_2027.xlsx` "
            "(`Executive_Summary`, `Pool_Recovery_Model`, `Court_Velocity_Model`)."
        ),
        "",
        "## Step-by-Step Solution",
        "",
        "### Step 1: Six-Table Conformance, Legacy Identifier Crosswalk, and Version Hygiene (R1)",
        "",
        (
            f"Parse all ten operational and governance files as of 2026-10-31 while excluding the three non-credit "
            f"cooperative distractors (`branch_atm_cash_servicing_2026.csv`, `member_shareholder_meetings_2026.csv`, and "
            f"`headquarters_it_licenses_2026.json`). Filter `regional_credit_pool_master.xlsx` (`Credit_Pool_Register`) "
            f"to `register_status = ACTIVE`, retaining {ctl['d6_active_pools']} active 2027 pools and excluding "
            f"{ctl['d6_draft_rows_excluded']} superseded `DRAFT_2026` rows. Resolve legacy pre-2024 pool codes "
            f"(`SK-P1` to `SK-P7`) and legacy court codes (`KO-01` to `KO-07`) via `Pool_Court_Crosswalk`, and normalize "
            f"pre-cutover `DD-MM-YYYY` and post-cutover `YYYY-MM-DD` date strings uniformly. This yields "
            f"{ctl['d1_ledger_rows']:,} delinquent ledger rows ({ctl['d1_active_accounts']:,} active distressed accounts "
            f"as of 2026-10-31, {ctl['d1_legacy_rows']:,} legacy-coded historical rows), {ctl['d2a_lien_rows']:,} "
            f"collateral lien filings ({ctl['d2a_legacy_rows']:,} legacy-coded), {ctl['d2b_liquidated_loans']:,} "
            f"closed 2024-2025 judicial foreclosure auction realizations, {ctl['d3a_employers_registered']} PRH "
            f"corporate employer records, {ctl['d3b_garnishment_actuals']:,} Ulosottolaitos payroll-garnishment "
            f"remittance advices, {ctl['d5a_remittance_rows']:,} monthly district-court remittance rows "
            f"({ctl['d5a_legacy_rows']:,} legacy-coded), and {ctl['d5b_intake_rows']} quarterly district-court "
            f"caseload and backlog observations."
        ),
        "",
        "### Step 2: Cross-Collateralized Co-Obligor Senior Lien Haircut (R2, S1 -> C1)",
        "",
        (
            "Group `collateral_lien_registry_2024_2026.csv` by `pledged_asset_id` to detect every prior-dated senior "
            "mortgage held outside Savo-Karjala. On co-obligor cross-collateralized loans, Savo-Karjala's own borrower "
            "record shows `borrower_lien_rank = 1`, yet an earlier-registered `COOBLIGOR_MASTER_FACILITY` senior "
            "mortgage under a sibling `borrower_id` encumbers the exact same `pledged_asset_id`. Join "
            "`foreclosure_liquidation_log_2024_2026.tsv` on `pledged_asset_id` to estimate empirical liquidation "
            "haircuts `1 - net_liquidation_proceeds / gross_collateral` across clean pledges, same-borrower senior "
            "liens, and co-obligor senior liens, then weight by active distressed `ead_eur_k`. In `KUOP-SAVO`, "
            f"cross-collateralized co-obligor senior liens encumber {pd['KUOP-SAVO']['ead_share_coob_lien_pct']:.2f}% "
            f"of EAD (haircut {pd['KUOP-SAVO']['hc_coob_lien_pct']:.2f}%), alongside "
            f"{pd['KUOP-SAVO']['ead_share_same_lien_pct']:.2f}% same-borrower senior liens "
            f"({pd['KUOP-SAVO']['hc_same_lien_pct']:.2f}%) and {pd['KUOP-SAVO']['ead_share_clean_pct']:.2f}% clean "
            f"pledges ({pd['KUOP-SAVO']['hc_clean_pct']:.2f}%), producing C1 = **{_f(g['C1_kuop_lien_haircut_pct'])}%** "
            f"(band {_bnd('C1_kuop_lien_haircut_pct')}), versus `{_f(wm['kuop_flat_c1_pct'])}%` under the clean "
            f"first-mortgage baseline (understatement of `{_f(wm['kuop_c1_bias_pp'])} pp`) and "
            f"`{_f(wm['kuop_same_c1_pct'])}%` when checking borrower-level lien rank alone without sibling co-obligor "
            "encumbrances."
        ),
        "",
        "### Step 3: Linked Employer-Insolvency Payroll-Garnishment Loss (R3, S2 -> C2)",
        "",
        (
            "Join each active distressed account's `employer_ytunnus` to `prh_employer_insolvency_register_2026.csv` "
            "to recover current PRH legal standing (`SOLVENT`, `KONKURSSI`, `SANEERAUS`), and join "
            "`payroll_garnishment_remittances_2025_2026.csv` on `employer_ytunnus` to estimate empirical garnishment "
            "shortfall rates `1 - remitted / ordered` by employer insolvency status. Multiply each pool's EAD-weighted "
            "garnishment shortfall rate by `garnishment_base_share_pct` from `Credit_Pool_Register`. In `JOEN-KARJ` "
            f"(garnishment base share {pd['JOEN-KARJ']['garn_base_pct']:.2f}%), "
            f"{pd['JOEN-KARJ']['ead_share_konkurssi_pct']:.2f}% of EAD links to `KONKURSSI` bankrupt employers "
            f"(loss rate {pd['JOEN-KARJ']['loss_konkurssi_pct']:.2f}%) and "
            f"{pd['JOEN-KARJ']['ead_share_saneeraus_pct']:.2f}% links to `SANEERAUS` restructuring employers "
            f"(loss rate {pd['JOEN-KARJ']['loss_saneeraus_pct']:.2f}%), driving blended garnishment loss rate "
            f"{pd['JOEN-KARJ']['weighted_garn_loss_rate_pct']:.2f}% and C2 = **{_f(g['C2_joen_insolvency_loss_pct'])}%** "
            f"(band {_bnd('C2_joen_insolvency_loss_pct')}), versus `{_f(wm['joen_flat_c2_pct'])}%` under the "
            f"origination-employment solvent baseline (understatement of `{_f(wm['joen_c2_bias_pp'])} pp`) and "
            f"`{_f(wm['joen_konk_c2_pct'])}%` when flagging `KONKURSSI` alone while ignoring `SANEERAUS`."
        ),
        "",
        "### Step 4: Recency-Weighted Post-Reform District-Court Velocity Discount (R4, S3 -> C3)",
        "",
        (
            "Aggregate `enforcement_remittance_ledger_2021_2026.csv` by canonical district court and calendar month across "
            "all 70 months (2021-01 to 2026-10) to measure monthly enforcement hazard `v_t = sum(monthly_remitted) / "
            "sum(open_docket_ead)`, cross-checked against rising docket backlogs in `district_court_case_intake_2021_2026.csv`. "
            "Fit exponentially recency-weighted velocity (6-month half-life EWMA; confirmed across 4m/8m half-lives, "
            "12m/18m recent windows, and 24m local-linear trend) and apply Standard SKO-2027-03 Section "
            f"1.2(c) with `r = {wm['monthly_discount_r']:.3f}` per month over {wm['horizon_months']} months: "
            "`C3_p = court_share_pct * (1 - (v / (v + r)) * (1 - exp(-24 * (v + r))))`. In `TAMP-PIRK` (`CAR-TMP`, "
            f"court share {pd['TAMP-PIRK']['court_share_pct']:.2f}%), Pirkanmaa's pending docket backlog rose from "
            f"{pd['TAMP-PIRK']['backlog_2021q1']} in 2021-Q1 to {pd['TAMP-PIRK']['backlog_2026q3']} in 2026-Q3 while "
            f"remittance velocity slowed from {pd['TAMP-PIRK']['vel_2021_mean_per_1000']:.2f} to "
            f"{pd['TAMP-PIRK']['vel_ewma_per_1000']:.2f} per 1,000 EUR/month (24m PV factor "
            f"{pd['TAMP-PIRK']['pv_24m_factor']:.4f}), producing C3 = **{_f(g['C3_tamp_velocity_discount_pct'])}%** "
            f"(band {_bnd('C3_tamp_velocity_discount_pct')}), versus `{_f(wm['tamp_6yr_c3_pct'])}%` under the 6-year "
            f"pooled velocity (understatement of `{_f(wm['tamp_c3_bias_pp'])} pp`) and `{_f(wm['tamp_drop2122_c3_pct'])}%` "
            "when only dropping 2021-2022."
        ),
        "",
        "### Step 5: Out-of-Sample Empirical Falsification Diagnostics (R5: F1, F2, F3)",
        "",
        (
            f"All three blind models are validated out-of-sample on native-unit transaction holdouts: **F1** "
            f"(2025H2 closed judicial auctions in `foreclosure_liquidation_log_2024_2026.tsv`) yields lot-level RMSE "
            f"**{fl['F1_golden_pp']:.2f} pp** vs `{fl['F1_reflex_pp']:.2f} pp` (clean first-mortgage baseline) and "
            f"`{fl['F1_ofs_pp']:.2f} pp` (same-borrower lien rank only); **F2** (2026 remittance advices in "
            f"`payroll_garnishment_remittances_2025_2026.csv`) yields case-level RMSE **{fl['F2_golden_pp']:.2f} pp** "
            f"vs `{fl['F2_reflex_pp']:.2f} pp` (origination-employment solvent baseline) and `{fl['F2_ofs_pp']:.2f} pp` "
            f"(`KONKURSSI` only); **F3** (walk-forward 2026-05 to 2026-10 monthly velocities in "
            f"`enforcement_remittance_ledger_2021_2026.csv`) yields RMSE **{fl['F3_golden_vel']:.2f}** vs "
            f"`{fl['F3_reflex_vel']:.2f}` (6-year pooled) and `{fl['F3_ofs_vel']:.2f}` (2023-2026 unweighted) per "
            f"1,000 EUR/month. Composite out-of-sample error is **1.00 times** for the golden specification versus "
            f"**{fl['composite_ofs']:.2f} times** (one-fact shortcuts), **{fl['composite_rigorous']:.2f} times** "
            f"(reflex standard), **{fl['composite_direct']:.2f} times** (direct gross book), and "
            f"**{fl['composite_over']:.2f} times** (worst-case stress over-correction)."
        ),
        "",
        "### Step 6: Net Recovery Assembly, Robustness Verification, and Exclusion of Rival Conclusions (R6-R8)",
        "",
        (
            "Combining `Net_Recovery_Pct_p = Gross_Book_Potential_p - C1_p - C2_p - C3_p` orders the seven Finnish "
            f"credit pools strictly from **KOUV-KYMI ({_f(g['A_KOUV_KYMI'])}%)** and **VAAS-POHJ ({_f(g['A_VAAS_POHJ'])}%)** "
            f"[Internal Legal], through **PORI-SATA ({_f(g['A_PORI_SATA'])}%)** and **JYVA-KESK ({_f(g['A_JYVA_KESK'])}%)** "
            f"[Hybrid Agency], down to **TAMP-PIRK ({_f(g['A_TAMP_PIRK'])}%)**, **JOEN-KARJ ({_f(g['A_JOEN_KARJ'])}%)**, "
            f"and **KUOP-SAVO ({_f(g['A_KUOP_SAVO'])}%)** [External Sale]. The tightest hurdle margin is "
            f"`{figs['min_margin_pp']:.2f} pp` (`{figs['min_margin_pool']}`). Across all {wm['n_variants']} variants, "
            f"all {wm['n_cart_combos']} Cartesian combinations (`0/216` tier flips, `0/216` rank swaps), and all "
            f"{wm['n_perturbations']} stream perturbations (`0/6` flips), no alternative channel designation or pool "
            "ranking survives both Standard SKO-2027-03 and the F1-F3 out-of-sample transaction holdouts."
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
