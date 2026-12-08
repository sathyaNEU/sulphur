#!/usr/bin/env python3
"""Generate ag_task12 v2 submission.md directly from figures.json (zero em/en dashes, 100% exact figures)."""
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
    fp = figs["fitted_params"]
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
            "Under Credit Risk Valuation Standard SKO-2027-03 (Internal Legal >= 52.0%, Hybrid Agency 32.0% to "
            "< 52.0%, External Sale < 32.0%), retain exactly two pools in **Internal Legal**: **KOUV-KYMI** "
            f"(Kouvola Kymenlaakso Pool, **{_f(g['A_KOUV_KYMI'])}%**, band {_bnd('A_KOUV_KYMI')}) and **VAAS-POHJ** "
            f"(Vaasa Ostrobothnia Pool, **{_f(g['A_VAAS_POHJ'])}%**, band {_bnd('A_VAAS_POHJ')}). Assign two pools to "
            f"**Hybrid Agency** servicing: **PORI-SATA** (Pori Satakunta Pool, **{_f(g['A_PORI_SATA'])}%**, band "
            f"{_bnd('A_PORI_SATA')}) and **JYVA-KESK** (Jyvaskyla Central Finland Pool, **{_f(g['A_JYVA_KESK'])}%**, "
            f"band {_bnd('A_JYVA_KESK')}). Package three impaired pools for immediate 2027 **External Sale**: "
            f"**TAMP-PIRK** (Tampere Pirkanmaa Pool, **{_f(g['A_TAMP_PIRK'])}%**, band {_bnd('A_TAMP_PIRK')}), "
            f"**JOEN-KARJ** (Joensuu North Karelia Pool, **{_f(g['A_JOEN_KARJ'])}%**, band {_bnd('A_JOEN_KARJ')}), "
            f"and **KUOP-SAVO** (Kuopio North Savo Pool, **{_f(g['A_KUOP_SAVO'])}%**, band {_bnd('A_KUOP_SAVO')}). "
            f"Book a full-portfolio unweighted mean 24-month net discounted cash recovery rate of "
            f"**{_f(g['A_portfolio_mean_recovery_pct'])}%** (band {_bnd('A_portfolio_mean_recovery_pct')}) and a "
            f"total recovery shortfall below the 52.0% internal-legal hurdle of **{_f(g['A_total_shortfall_pp'])} pp** "
            f"(band {b['A_total_shortfall_pp'][0]:.2f} to {b['A_total_shortfall_pp'][1]:.2f} pp)."
        ),
        "",
        (
            "This allocation rejects the pooled historical-rate reflex route (which assigns zero pools to External "
            f"Sale, pricing pools from {_f(min(rts['reflex']['members'].values()))}% to "
            f"{_f(max(rts['reflex']['members'].values()))}%) and rejects the strongest linear analytical route "
            "combining linear net-equity bundle OLS (`alpha * max(0, V - P_prior)`), competing-creditor employer-batch "
            "OLS without statutory super-priority first-cut clipping, and recent single-stage district-court settlement "
            f"velocity (which assigns zero pools to External Sale, pricing them from "
            f"{_f(min(rts['rigorous']['members'].values()))}% to {_f(max(rts['rigorous']['members'].values()))}%). "
            f"Across all {wm['n_variants']} single-axis variants, all {wm['n_cart_combos']} Cartesian combinations "
            f"({wm['n_cart_flips']}/{wm['n_cart_combos']} tier flips, {wm['n_cart_rank_swaps']}/{wm['n_cart_combos']} "
            f"rank swaps), and all {wm['n_perturbations']} parameter perturbations ({wm['n_pert_flips']}/"
            f"{wm['n_perturbations']} flips), every pool holds its exact workout channel and descending recovery rank."
        ),
        "",
        "## How is each model stumped?",
        "",
        "(Pre-platform design expectation; to be updated from saved platform runs after `/triage-runs`.)",
        "",
        (
            "Zero loan-level liquidation proceeds, zero worker-level garnishment payouts, and zero individual court "
            "stage durations exist in the archive. Three independent unobserved-process deconvolutions across eight "
            "interlinked Finnish credit, land-registry, enforcement, and court-fee tables defeat both pooled and "
            "strongest linear routes:"
        ),
        "",
        (
            f"1. **Nonlinear parcel-level mortgage-deed waterfall deconvolution inside multi-loan settlement bundles "
            f"(S1, opens KUOP-SAVO):** Historical workout cash is observed only as lump sums across 4,200 multi-loan "
            "bundles. Even after joining `kiinteistorekisteri_mortgage_deeds_2021_2026.csv`, fitting linear OLS on "
            "net equity `max(0, V - P_prior)` applies the auction discount after subtracting prior bearer deeds rather "
            "than inside `max(0, alpha * V - P_prior)`. Dropping S1 to linear net-equity OLS lifts `KUOP-SAVO` "
            f"collateral realization from {_f(g['C1_kuop_coll_realization_pct'])}% to {_f(wm['kuop_rig_c1_pct'])}% "
            f"and lifts `KUOP-SAVO` net recovery from {_f(g['A_KUOP_SAVO'])}% (External Sale) to "
            f"{_f(lat['S1']['members']['KUOP-SAVO'])}% (Hybrid Agency), blowing up high-encumbrance bundle bias (F1) "
            f"from {fl['F1_gold_bias_pp']:.2f} pp to {fl['F1_rig_bias_pp']:.2f} pp."
        ),
        "",
        (
            f"2. **Nonlinear super-priority first-cut garnishment deconvolution inside pooled employer batches "
            f"(S2, opens JOEN-KARJ):** Payroll garnishments are remitted only as monthly employer lump sums across "
            "5 to 12 workers. Historical `JOEN-KARJ` batches predate a sharp late-2026 surge in statutory super-priority "
            f"maintenance and tax orders (`super_priority_monthly_eur > 0` on `{pd['JOEN-KARJ']['etuoik_active_pct']:.2f}%` of active `JOEN-KARJ` borrowers). Regressing employer batches on ordinary shares "
            "without super-priority first-cut clipping lifts `JOEN-KARJ` garnishment PV from "
            f"{_f(g['C2_joen_garn_pv_pct'])}% to {_f(wm['joen_rig_c2_pct'])}% and lifts `JOEN-KARJ` net recovery from "
            f"{_f(g['A_JOEN_KARJ'])}% (External Sale) to {_f(lat['S2']['members']['JOEN-KARJ'])}% (Hybrid Agency), "
            f"blowing up heavy super-priority employer-batch bias (F2) from {fl['F2_gold_bias_pct']:.2f}% to "
            f"{fl['F2_rig_bias_pct']:.2f}%."
        ),
        "",
        (
            f"3. **Two-stage district-court queue stock-flow conservation from statutory `AUCTION_ORDER` fees (S3, "
            f"opens TAMP-PIRK):** Pirkanmaa District Court (`CAR-TMP`) still settles "
            f"{pd['TAMP-PIRK']['mean_bout_2026']:.1f} final auctions/month in 2026 by draining its pre-2023 Stage-B "
            "buffer (`qb_oct2026 = "
            f"{pd['TAMP-PIRK']['qb_oct2026']}` down from `{pd['TAMP-PIRK']['qb_init']}`), making even recent 2026 "
            "single-stage velocity look healthy. Closing exact monthly stock-flow conservation with `AUCTION_ORDER` "
            "transition fees exposes that Stage A choked to "
            f"`{pd['TAMP-PIRK']['mean_a2b_2026']:.1f}` transitions/month against `qa_oct2026 = "
            f"{pd['TAMP-PIRK']['qa_oct2026']}` (`mu_A = {pd['TAMP-PIRK']['mu_a']:.4f}/mo`). Dropping S3 to recent "
            f"single-stage EWMA lifts `TAMP-PIRK` 24m judicial PV from {_f(g['C3_tamp_court_pv_pct'])}% to "
            f"{_f(wm['tamp_rig_c3_pct'])}% and lifts `TAMP-PIRK` net recovery from {_f(g['A_TAMP_PIRK'])}% (External "
            f"Sale) to {_f(lat['S3']['members']['TAMP-PIRK'])}% (Hybrid Agency), failing F3 Stage A->B throughput "
            f"consistency ({fl['F3_gold_err_pct']:.2f}% vs {fl['F3_rig_err_pct']:.2f}%)."
        ),
        "",
        "## Supplementary Questions",
        "",
        "### 1. Projected 2027 24-Month Net Discounted Cash Recovery Schedule and Workout Channel by Pool",
        "",
        "| Rank | Pool Code | Regional Credit Pool | Gross Coll. Realization (%) | Judicial PV 24m (%) | Disc. Coll. (%) | Garnishment PV 24m (%) | Net Recovery (%) | 216-Combo Band (%) | Shortfall < 52% (pp) | Workout Channel |",
        "|---:|---|---|---:|---:|---:|---:|---:|---|---:|---|",
    ]

    for idx, pcode in enumerate(order, start=1):
        r = pd[pcode]
        fid = f"A_{pcode.replace('-', '_')}"
        lines.append(
            f"| {idx} | {pcode} | {r['pool_name']} | {_f(r['coll_realization_pct'])} | "
            f"{_f(r['court_pv_24m_pct'])} | {_f(r['discounted_coll_pct'])} | "
            f"{_f(r['garn_pv_24m_pct'])} | **{_f(r['net_recovery_pct'])}** | "
            f"{b[fid][0]:.2f} to {b[fid][1]:.2f} | {_f(r['shortfall_below_52_pp'])} | **{r['workout_channel']}** |"
        )

    lines += [
        "",
        "### 2. Full-Portfolio Mean Recovery and Total Shortfall Below 52.0% Hurdle",
        "",
        "| Portfolio Metric | Golden Value | 216-Combo Cross-Spec Band | Definition |",
        "|---|---:|---|---|",
        f"| Full-Portfolio Mean 24m Net Recovery | **{_f(g['A_portfolio_mean_recovery_pct'])}%** | {_bnd('A_portfolio_mean_recovery_pct')} | Unweighted arithmetic mean across all 7 active regional pools |",
        f"| Total Portfolio Shortfall (< 52.0% Hurdle) | **{_f(g['A_total_shortfall_pp'])} pp** | {b['A_total_shortfall_pp'][0]:.2f} to {b['A_total_shortfall_pp'][1]:.2f} pp | Sum of max(0, 52.0 - Net Recovery) across all 7 active pools |",
        "",
        "## Critical Components",
        "",
        (
            f"1. **Kuopio North Savo Gross Collateral Realization Rate (`KUOP-SAVO`, C1):** "
            f"**{_f(g['C1_kuop_coll_realization_pct'])}%** (216-combo band {_bnd('C1_kuop_coll_realization_pct')}), "
            "reported in `savokarjala_recovery_review_2027.csv` and `savokarjala_recovery_model_2027.xlsx` "
            "(`Executive_Summary`, `Pool_Recovery_Model`, `Collateral_Settlement_Schedule`)."
        ),
        (
            f"2. **Joensuu North Karelia 24-Month Discounted Payroll-Garnishment Recovery Rate (`JOEN-KARJ`, C2):** "
            f"**{_f(g['C2_joen_garn_pv_pct'])}%** (216-combo band {_bnd('C2_joen_garn_pv_pct')}), "
            "reported in `savokarjala_recovery_review_2027.csv` and `savokarjala_recovery_model_2027.xlsx` "
            "(`Executive_Summary`, `Pool_Recovery_Model`, `Payroll_Garnishment_Schedule`)."
        ),
        (
            f"3. **Tampere Pirkanmaa 24-Month Judicial PV Realization Factor (`TAMP-PIRK`, C3):** "
            f"**{_f(g['C3_tamp_court_pv_pct'])}%** (216-combo band {_bnd('C3_tamp_court_pv_pct')}), "
            "reported in `savokarjala_recovery_review_2027.csv` and `savokarjala_recovery_model_2027.xlsx` "
            "(`Executive_Summary`, `Pool_Recovery_Model`, `Court_Queue_Schedule`)."
        ),
        "",
        "## Step-by-Step Solution",
        "",
        "### Step 1: Eight-Table Conformance, Legacy Identifier Crosswalk, and Version Hygiene (R1)",
        "",
        (
            f"Conform all eleven operational and governance files as of 2026-10-31 while excluding the three non-credit "
            "cooperative files (`branch_atm_cash_servicing_2026.csv`, `member_shareholder_meetings_2026.csv`, and "
            "`headquarters_it_licenses_2026.json`). Filter `regional_credit_pool_master.xlsx` (`Credit_Pool_Register`) "
            f"to `register_status = ACTIVE`, retaining {ctl['d6_active_pools']} active 2027 pools and excluding "
            f"{ctl['d6_draft_rows_excluded']} superseded `DRAFT_2026` rows. Resolve legacy pre-2024 pool codes "
            "(`SK-P1` to `SK-P7`) and court codes (`KO-01` to `KO-07`) via `Pool_Court_Crosswalk` and parse mixed "
            f"`DD-MM-YYYY` / `YYYY-MM-DD` dates uniformly. This conforms {ctl['ledger_rows']:,} delinquent ledger rows "
            f"({ctl['ledger_active_accounts']:,} active distressed accounts as of 2026-10-31, {ctl['ledger_legacy_rows']:,} "
            f"legacy-coded rows), {ctl['deed_rows']:,} Land Registry mortgage deeds, {ctl['bundle_rows']:,} closed "
            f"multi-loan settlement bundles spanning {ctl['manifest_rows']:,} loan-bundle records, "
            f"{ctl['garn_batch_rows']:,} employer monthly payroll-garnishment batches, {ctl['docket_rows']:,} "
            f"quarterly debtor creditor-docket rows, {ctl['court_mo_rows']} monthly district-court docket summaries, "
            f"and {ctl['fee_rows']:,} statutory court fee invoice records."
        ),
        "",
        "### Step 2: Nonlinear Parcel-Deed Waterfall Deconvolution Across Multi-Loan Bundles (R2, S1 -> C1)",
        "",
        (
            "Group `kiinteistorekisteri_mortgage_deeds_2021_2026.csv` by `parcel_id` to sum `deed_face_eur_k` of all "
            "prior-ranking bearer mortgage deeds (`deed_rank < savo_deed_rank`) on every closed bundle loan and every "
            "active 2026 loan. Because `settlement_bundle_ledger_2022_2026.csv` reports only one lump-sum cash payout "
            "per multi-loan bundle of 4 to 8 loans, fit the statutory parcel-level waterfall inside a bundle-level "
            "nonlinear least squares deconvolution: `Payout_j = min(EAD_j, max(0, alpha_class * V_parcel - P_prior_j)) "
            "+ u * max(0, EAD_j - max(0, alpha_class * V_parcel - P_prior_j))`, minimizing bundle cash recovery-rate "
            "errors `((pred_cash - obs_cash) / bundle_gross_ead_eur_k)` across all 4,200 bundles (confirmed across "
            "unweighted NLS, Huber, L1/LAD, 36-month recent, and 5%-trimmed specifications). The deconvolved realization parameters are `RESIDENTIAL_APT = "
            f"{fp['alpha_by_class']['RESIDENTIAL_APT']:.4f}`, `COMMERCIAL_RETAIL = "
            f"{fp['alpha_by_class']['COMMERCIAL_RETAIL']:.4f}`, `LIGHT_INDUSTRIAL = "
            f"{fp['alpha_by_class']['LIGHT_INDUSTRIAL']:.4f}`, `TIMBERLAND = {fp['alpha_by_class']['TIMBERLAND']:.4f}`, "
            f"and unsecured deficiency rate `u = {fp['unsec_rate']:.4f}`. Applied to active 2026 loans in `KUOP-SAVO` "
            f"({pd['KUOP-SAVO']['prior_encumbered_ead_pct']:.2f}% EAD behind prior bearer deeds averaging "
            f"{pd['KUOP-SAVO']['mean_prior_to_appraised_pct']:.2f}% of appraised parcel value), this yields C1 = "
            f"**{_f(g['C1_kuop_coll_realization_pct'])}%** (band {_bnd('C1_kuop_coll_realization_pct')}), versus "
            f"`{_f(wm['kuop_rig_c1_pct'])}%` under linear net-equity OLS (`alpha * max(0, V - P_prior)`), "
            f"`{_f(wm['kuop_ref_c1_pct'])}%` under pooled historical bundle averages, and `{_f(wm['kuop_ofs_c1_pct'])}%` "
            "when deconvolving asset-class alphas without prior bearer deeds."
        ),
        "",
        "### Step 3: Nonlinear Employer-Batch Super-Priority Garnishment Deconvolution (R3, S2 -> C2)",
        "",
        (
            "Link `employer_garnishment_batches_2024_2026.csv` (19,040 monthly employer lump sums) to the quarterly "
            "debtor panel inside `ulosotto_creditor_docket_2024_2026.csv` (`record_scope = GARNISHMENT_PANEL`) by "
            "`employer_ytunnus` and calendar quarter. Fit sector-specific monthly garnishable wage shares `gamma_sector` "
            "by nonlinear least squares over employer-quarter sums of the Finnish Enforcement Code statutory waterfall "
            "`m_i = max(0, gamma_sector * W_i - super_priority_monthly_eur_i) * [Savo_i / (Savo_i + OtherOrd_i)]` (confirmed across "
            "EAD-weighted NLS, Huber, soft-L1, 2025-2026 recent, and full-quarters excluding partial 2026-Q4 variants), yielding "
            f"`MANUFACTURING = {fp['gamma_by_sector']['MANUFACTURING']:.4f}`, `TIMBER_FORESTRY = "
            f"{fp['gamma_by_sector']['TIMBER_FORESTRY']:.4f}`, `RETAIL_HOSPITALITY = "
            f"{fp['gamma_by_sector']['RETAIL_HOSPITALITY']:.4f}`, and `PUBLIC_SERVICES = "
            f"{fp['gamma_by_sector']['PUBLIC_SERVICES']:.4f}`. Projecting active 2026-10-31 borrowers (`record_scope = "
            f"ACTIVE_BOOK`) at the pinned 24-month continuous annuity factor `{wm['annuity_24m']:.4f}` months "
            f"(`r = {wm['monthly_discount_r']:.3f}/mo`), `JOEN-KARJ` ({pd['JOEN-KARJ']['etuoik_active_pct']:.2f}% of "
            f"active accounts carrying statutory super-priority orders) produces C2 = **{_f(g['C2_joen_garn_pv_pct'])}%** "
            f"(band {_bnd('C2_joen_garn_pv_pct')}), versus `{_f(wm['joen_rig_c2_pct'])}%` when omitting super-priority "
            f"first-cut clipping, `{_f(wm['joen_ofs_c2_pct'])}%` when treating super-priority orders pro rata, and "
            f"`{_f(wm['joen_ref_c2_pct'])}%` under pooled historical bank garnishment rates."
        ),
        "",
        "### Step 4: Two-Stage District-Court Queue Stock-Flow Conservation & 24m PV Factor (R4, S3 -> C3)",
        "",
        (
            "Aggregate `court_statutory_fee_ledger_2022_2026.tsv` by canonical district court and calendar month across "
            "all 58 months (`2022-01` to `2026-10`). Verify `WRIT_INTAKE` (`270 EUR`) counts equal `new_writs_filed` "
            "every court-month, and extract `AUCTION_ORDER` (`540 EUR`) counts as the exact monthly Stage A -> Stage B "
            "transition flow. Starting from the 2021-12-31 Ministry of Justice baseline split `(Q_A_init, Q_B_init)` in "
            "`District_Court_Census_2021`, propagate exact monthly conservation `Q_A(t) = Q_A(t-1) + Writs(t) - "
            "AuctionOrders(t)` and `Q_B(t) = Q_B(t-1) + AuctionOrders(t) - Settlements(t)`, verifying `Q_A(t) + Q_B(t) "
            "== month_end_total_pending_dockets(t)` to zero error on all 406 court-months. Estimate current stage "
            "clearing rates `(mu_A, mu_B)` by 6-month half-life EWMA (confirmed across 4m half-life, 6m/12m ratio, and "
            "post-break 2024-2026 / 2025-2026 stationary window estimators) and evaluate the SKO-2027-03 Section 1.2(b) two-stage 24-month PV integral. On `TAMP-PIRK` "
            f"(`CAR-TMP`), Stage A expanded from `{pd['TAMP-PIRK']['qa_init']}` to `{pd['TAMP-PIRK']['qa_oct2026']}` "
            f"cases (`{pd['TAMP-PIRK']['mean_a2b_2026']:.1f}` transitions/mo, `mu_A = {pd['TAMP-PIRK']['mu_a']:.4f}/mo`) "
            f"while Stage B drained from `{pd['TAMP-PIRK']['qb_init']}` to `{pd['TAMP-PIRK']['qb_oct2026']}` "
            f"(`{pd['TAMP-PIRK']['mean_bout_2026']:.1f}` settlements/mo, `mu_B = {pd['TAMP-PIRK']['mu_b']:.4f}/mo`), "
            f"yielding C3 = **{_f(g['C3_tamp_court_pv_pct'])}%** (band {_bnd('C3_tamp_court_pv_pct')}), versus "
            f"`{_f(wm['tamp_rig_c3_pct'])}%` under recent single-stage EWMA, `{_f(wm['tamp_ofs_c3_pct'])}%` under "
            f"recent 12-month single-stage velocity, and `{_f(wm['tamp_ref_c3_pct'])}%` under 5-year pooled velocity."
        ),
        "",
        "### Step 5: Indirect Stratified & Conservation Falsification Diagnostics (R5: F1, F2, F3)",
        "",
        (
            "Because zero loan-level sale prices, worker-level garnishments, or case durations ship, every rival is "
            "falsified indirectly on observable group aggregates: **F1** (mean absolute bias on heavily encumbered "
            f"closed bundles with `prior_deeds / appraised >= 35%`) is **{fl['F1_gold_bias_pp']:.2f} pp** (RMSE "
            f"`{fl['F1_gold_rmse_pp']:.2f} pp`) for nonlinear waterfall deconvolution vs `{fl['F1_rig_bias_pp']:.2f} pp` "
            f"(linear net-equity OLS), `{fl['F1_ofs_bias_pp']:.2f} pp` (no-prior deconvolution), and "
            f"`{fl['F1_ref_bias_pp']:.2f} pp` (pool bundle average); **F2** (relative bias on heavy super-priority employer "
            f"batches with `>= 60%` super-priority worker share) is **{fl['F2_gold_bias_pct']:.2f}%** vs "
            f"`{fl['F2_rig_bias_pct']:.2f}%` (omitting super-priority OLS), `{fl['F2_ofs_bias_pct']:.2f}%` (pro-rata super-priority), "
            f"and `{fl['F2_ref_bias_pct']:.2f}%` (pool historical rate); **F3** (2026 `CAR-TMP` Stage A -> B "
            f"throughput discrepancy against observed `AUCTION_ORDER` fee volume) is **{fl['F3_gold_err_pct']:.2f}%** "
            f"vs `{fl['F3_rig_err_pct']:.2f}%` (recent 1-stage EWMA), `{fl['F3_ofs_err_pct']:.2f}%` (12m 1-stage), "
            f"and `{fl['F3_ref_err_pct']:.2f}%` (5-year pooled 1-stage). Total indirect falsification error is "
            f"**{fl['sum_golden']:.2f}** for golden versus **{fl['sum_rigorous']:.2f}** (strongest linear), "
            f"**{fl['sum_ofs']:.2f}** (one-fact shortcuts), **{fl['sum_reflex']:.2f}** (pooled reflex), "
            f"**{fl['sum_cutoff']:.2f}** (cutoff), and **{fl['sum_direct']:.2f}** (direct face)."
        ),
        "",
        "### Step 6: Net Recovery Assembly, Robustness Verification, and Exclusion of Rival Conclusions (R6-R8)",
        "",
        (
            "Combining `Net_Recovery_Pct(p) = Coll_Realization(p) * Court_PV_24m(p) + Garn_PV_24m(p)` orders all seven "
            f"pools strictly from **KOUV-KYMI ({_f(g['A_KOUV_KYMI'])}%)** and **VAAS-POHJ ({_f(g['A_VAAS_POHJ'])}%)** "
            f"[Internal Legal], through **PORI-SATA ({_f(g['A_PORI_SATA'])}%)** and **JYVA-KESK "
            f"({_f(g['A_JYVA_KESK'])}%)** [Hybrid Agency], down to **TAMP-PIRK ({_f(g['A_TAMP_PIRK'])}%)**, "
            f"**JOEN-KARJ ({_f(g['A_JOEN_KARJ'])}%)**, and **KUOP-SAVO ({_f(g['A_KUOP_SAVO'])}%)** [External Sale]. "
            f"The tightest hurdle margin is `{figs['min_margin_pp']:.2f} pp` (`{figs['min_margin_pool']}`). Across "
            f"all {wm['n_variants']} single-axis variants, all {wm['n_cart_combos']} Cartesian combinations "
            f"(`0/216` tier flips, `0/216` rank swaps), and all {wm['n_perturbations']} parameter perturbations "
            "(`0/6` flips), no rival workout-channel designation or pool ranking survives both Standard SKO-2027-03 "
            "and the F1-F3 indirect falsification checks."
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
