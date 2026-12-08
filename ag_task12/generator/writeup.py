#!/usr/bin/env python3
"""Generate ag_task12 v2 submission.md strictly from figures.json (2026-12-07 v6 blocks, approved house style, zero tables, zero em/en dashes)."""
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
    vs = figs["variants"]

    def _f(v):
        return f"{v:.2f}"

    def _bnd(fid):
        return f"{b[fid][0]:.2f}% to {b[fid][1]:.2f}%"

    letters = "abcdefg"
    pool_lines = []
    for ch, pcode in zip(letters, order):
        r = pd[pcode]
        fid = f"A_{pcode.replace('-', '_')}"
        pool_lines.append(
            f"   {ch}. {pcode} ({r['pool_name']}): "
            f"{_f(r['coll_realization_pct'])}% gross collateral realization, "
            f"{_f(r['court_pv_24m_pct'])}% 24m judicial PV factor, "
            f"{_f(r['garn_pv_24m_pct'])}% 24m garnishment PV, "
            f"{_f(r['net_recovery_pct'])}% net recovery (band {b[fid][0]:.2f}% to {b[fid][1]:.2f}%), "
            f"{_f(r['shortfall_below_52_pp'])} pp shortfall, {r['workout_channel']}."
        )
    pool_block = "\n".join(pool_lines)

    v_s1_hub = vs["S1_huber"]["vals"]
    v_s1_lad = vs["S1_lad_l1"]["vals"]
    v_s2_hub = vs["S2_huber"]["vals"]
    v_s2_rec = vs["S2_recent_2025_2026"]["vals"]
    v_s3_hl4 = vs["S3_ewma_hl4"]["vals"]
    v_s3_pb = vs["S3_post_break_2025_2026"]["vals"]

    stump_section = ""
    r1_path = os.path.join(TASK_DIR, "runs", "run1.md")
    r2_path = os.path.join(TASK_DIR, "runs", "run2.md")
    if os.path.exists(r1_path) and os.path.exists(r2_path):
        r1_txt = open(r1_path, encoding="utf-8").read()
        r2_txt = open(r2_path, encoding="utf-8").read()
        q1_surp = "Statutory surplus = max(net wage/3 − super-priority, 0); every docket row had wage/3 > super-priority (minimum active surplus EUR 30.676667/mo), so the max did not bind at row level."
        q1_brk = "From Jul 2026 Joensuu breaks sharply"
        q2_mod = "Model: max(0, sector surplus rate × net wage − super-priority monthly order) × Savo claim / (Savo + other ordinary claims)."
        assert q1_surp in r1_txt and q1_brk in r1_txt, "Run 1 quote mismatch in ag_task12 writeup.py"
        assert q2_mod in r2_txt, "Run 2 quote mismatch in ag_task12 writeup.py"
        stump_section = f"""
## How is each model stumped?

**Independent step 2: 24-month discounted payroll-garnishment recovery rate by regional pool** (honest triage note: only Response 1 missed Independent step 2, without flipping JOEN-KARJ out of External Sale, while Response 2 made all three designed steps and both responses landed the exact 7/7 recommendation; this build is Level 3 and routed to REDESIGN rather than submission).

**Where it fails.** Response 2 made Independent step 2 cleanly, fitting the four-sector nonlinear employer-batch waterfall ("{q2_mod}") to recover 0.24 / 0.30 / 0.16 / 0.19 and filing JOEN-KARJ at 3.605214% versus golden {_f(g['C2_joen_garn_pv_pct'])}% (band {_bnd('C2_joen_garn_pv_pct')}). Response 1 missed Independent step 2, filing JOEN-KARJ at 5.633618% (+55.4% high) and overstating every other pool by +6.0% to +13.7% (KUOP-SAVO 13.708939% vs {_f(pd['KUOP-SAVO']['garn_pv_24m_pct'])}%). Instead of fitting sector garnishable wage shares inside the nonlinear super-priority threshold, Response 1 wrote "{q1_surp}", misdiagnosed nonlinear zero-clipping as an exogenous July 2026 capture collapse ("{q1_brk}"), and applied an outside employer capture factor that implicitly discounted super-priority deductions. Even isolated on golden collateral and court inputs, Response 1's Step 2 error still leaves JOEN-KARJ below 32.0% External Sale.

**Why it's fair.** Section 1.2(c) of `SKO_Recovery_Valuation_Standard_2027.pdf` states the statutory first-cut super-priority waterfall and the {wm['annuity_24m']:.4f}-month annuity factor verbatim, and super-priority orders appear across all {ctl['d6_active_pools']} pools in `employer_garnishment_batches_2024_2026.csv` ({ctl['garn_batch_rows']:,} batches) joined to `ulosotto_creditor_docket_2024_2026.csv` ({ctl['docket_rows']:,} rows). Response 2 recovered the exact four-sector nonlinear fit unprompted across both full history and Jul-Oct 2026, confirming the step is reachable from the shipped files alone.

**Why it takes reasoning.** No file gives worker-level remittances or sector garnishable wage shares; fixing gross surplus at net wage/3 with an outside capture multiplier passes pre-July employer batches yet breaks out-of-sample when active JOEN-KARJ super-priority saturation reaches {pd['JOEN-KARJ']['etuoik_active_pct']:.2f}% (leaving Response 1 +55.4% high at 5.63% versus {_f(g['C2_joen_garn_pv_pct'])}%), whereas fitting `gamma_sector` inside `max(0, gamma_sector * W - super_priority)` closes F2 bias to {fl['F2_gold_bias_pct']:.2f}% versus {fl['F2_rig_bias_pct']:.2f}% for unclipped OLS.

Independence summary: both Response 1 and Response 2 made Independent step 1 unprompted (KUOP-SAVO 15.805% and 15.810% versus golden {_f(g['C1_kuop_coll_realization_pct'])}%) and solved Independent step 3's two-stage stock-flow conservation and hypoexponential PV formula unprompted (closing all {ctl['court_mo_rows']} court-months to 0 error and exact 3,169 / 1,103 Tampere stocks; their 21.18% and 21.96% figures vs {_f(g['C3_tamp_court_pv_pct'])}% came solely from a `dayfirst=True` date-parsing bug plus an unpinned `Q_end` denominator), landing 7/7 exact workout channels on both runs and routing the task to REDESIGN.
"""

    txt = f"""# ag_task12: Savo-Karjala Osuusluotto 2027 Distressed-Credit Recovery Valuation & Workout Allocation

## Tags

**Domain:** Finance and Economics, Quantitative Finance & Risk (credit risk and distressed-debt recovery).
**Analytical objective:** Opportunity Sizing & Decision Support.

## Final Recommendation

**Retain KOUV-KYMI and VAAS-POHJ in Internal Legal workout, assign PORI-SATA and JYVA-KESK to Hybrid Agency servicing, and sell TAMP-PIRK, JOEN-KARJ, and KUOP-SAVO via External Sale for 2027 under Credit Risk Valuation Standard SKO-2027-03.** This rejects both the pooled historical-rate reading and the linear net-equity / unclipped-garnishment / single-stage-court standard reading, which place zero pools in External Sale by overstating subordinated collateral realization in Kuopio, ignoring statutory super-priority wage garnishments in Joensuu, and missing the Stage-A docket choke in Tampere.
{stump_section}
## Supplementary Questions

### savokarjala_recovery_model_2027.xlsx

Opening sheet `Executive_Summary` states the seven-pool workout channel call and portfolio recovery metrics with live formulas linked to `Pool_Recovery_Model`, `Collateral_Settlement_Schedule`, `Payroll_Garnishment_Schedule`, `Court_Enforcement_Schedule`, and `Sensitivity_Falsification`.

1. Projected 2027 full-portfolio 24-month net discounted cash recovery metrics (216-combination band in parentheses):
   a. Full-portfolio unweighted mean 24-month net recovery rate: {_f(g['A_portfolio_mean_recovery_pct'])}% ({_bnd('A_portfolio_mean_recovery_pct')}).
   b. Total portfolio shortfall below the 52.0% internal-legal hurdle: {_f(g['A_total_shortfall_pp'])} pp ({b['A_total_shortfall_pp'][0]:.2f} to {b['A_total_shortfall_pp'][1]:.2f} pp).

### savokarjala_recovery_review_2027.csv

Seven rows, one per active regional credit pool sorted descending by projected 24-month net recovery rate, holding gross collateral realization, 24-month judicial PV factor, 24-month garnishment PV, net recovery rate with 216-combination band, shortfall below 52.0%, and workout channel.

2. Pool-level 2027 recovery components (primary-step bands KUOP-SAVO collateral {_bnd('C1_kuop_coll_realization_pct')}, JOEN-KARJ garnishment {_bnd('C2_joen_garn_pv_pct')}, TAMP-PIRK judicial PV {_bnd('C3_tamp_court_pv_pct')}), net recovery rate, shortfall, and workout channel:
{pool_block}

## Step-by-Step

Independent step 1: Gross collateral realization rate by regional pool

1. Filter `regional_credit_pool_master.xlsx` (`Credit_Pool_Register`) to {ctl['d6_active_pools']} active 2027 pools (dropping {ctl['d6_draft_rows_excluded']} `DRAFT_2026` rows), exclude the three non-credit distractors (`branch_atm_cash_servicing_2026.csv`, `member_shareholder_meetings_2026.csv`, `headquarters_it_licenses_2026.json`), resolve legacy `SK-P1`..`SK-P7` codes via `Pool_Court_Crosswalk`, and sum prior bearer mortgage deeds (`deed_rank < savo_deed_rank`) per parcel in `kiinteistorekisteri_mortgage_deeds_2021_2026.csv` ({ctl['deed_rows']:,} deeds) across {ctl['ledger_active_accounts']:,} active accounts.
2. Because `settlement_bundle_ledger_2022_2026.csv` ({ctl['bundle_rows']:,} bundles, {ctl['manifest_rows']:,} loans) reports only bundle lump sums, fit the statutory parcel-level waterfall `min(EAD, max(0, alpha_class * V - P_prior)) + u * max(0, EAD - max(0, alpha_class * V - P_prior))` by nonlinear least squares, recovering `RESIDENTIAL_APT = {fp['alpha_by_class']['RESIDENTIAL_APT']:.4f}`, `COMMERCIAL_RETAIL = {fp['alpha_by_class']['COMMERCIAL_RETAIL']:.4f}`, `LIGHT_INDUSTRIAL = {fp['alpha_by_class']['LIGHT_INDUSTRIAL']:.4f}`, `TIMBERLAND = {fp['alpha_by_class']['TIMBERLAND']:.4f}`, and unsecured rate `u = {fp['unsec_rate']:.4f}`.
3. Reject pooled historical bundle averages (KUOP-SAVO `{_f(wm['kuop_ref_c1_pct'])}%`, F1 bias `{fl['F1_ref_bias_pp']:.2f} pp`) and linear net-equity OLS `alpha * max(0, V - P_prior)` (`{_f(wm['kuop_rig_c1_pct'])}%`, F1 bias `{fl['F1_rig_bias_pp']:.2f} pp`); nonlinear waterfall deconvolution matches heavily encumbered bundles to F1 bias `{fl['F1_gold_bias_pp']:.2f} pp` (RMSE `{fl['F1_gold_rmse_pp']:.2f} pp`).
4. Result: Gross collateral realization rates are **KUOP-SAVO {_f(g['C1_kuop_coll_realization_pct'])}%** (band {_bnd('C1_kuop_coll_realization_pct')}), KOUV-KYMI {_f(pd['KOUV-KYMI']['coll_realization_pct'])}%, TAMP-PIRK {_f(pd['TAMP-PIRK']['coll_realization_pct'])}%, VAAS-POHJ {_f(pd['VAAS-POHJ']['coll_realization_pct'])}%, PORI-SATA {_f(pd['PORI-SATA']['coll_realization_pct'])}%, JYVA-KESK {_f(pd['JYVA-KESK']['coll_realization_pct'])}%, and JOEN-KARJ {_f(pd['JOEN-KARJ']['coll_realization_pct'])}%.

Independent step 2: 24-month discounted payroll-garnishment recovery rate by regional pool

1. Join `employer_garnishment_batches_2024_2026.csv` ({ctl['garn_batch_rows']:,} monthly employer lump sums) to the quarterly debtor panel in `ulosotto_creditor_docket_2024_2026.csv` ({ctl['docket_rows']:,} rows, `record_scope = GARNISHMENT_PANEL`) by `employer_ytunnus` and quarter.
2. Fit sector monthly garnishable wage shares `gamma_sector` by nonlinear least squares over employer-quarter sums of the Finnish Enforcement Code waterfall `max(0, gamma_sector * W - super_priority) * [Savo / (Savo + OtherOrd)]`, recovering `MANUFACTURING = {fp['gamma_by_sector']['MANUFACTURING']:.4f}`, `TIMBER_FORESTRY = {fp['gamma_by_sector']['TIMBER_FORESTRY']:.4f}`, `RETAIL_HOSPITALITY = {fp['gamma_by_sector']['RETAIL_HOSPITALITY']:.4f}`, and `PUBLIC_SERVICES = {fp['gamma_by_sector']['PUBLIC_SERVICES']:.4f}`.
3. Reject pooled bank garnishment rates (JOEN-KARJ `{_f(wm['joen_ref_c2_pct'])}%`, F2 bias `{fl['F2_ref_bias_pct']:.2f}%`), pro-rata super-priority (`{_f(wm['joen_ofs_c2_pct'])}%`, F2 bias `{fl['F2_ofs_bias_pct']:.2f}%`), and unclipped OLS (`{_f(wm['joen_rig_c2_pct'])}%`, F2 bias `{fl['F2_rig_bias_pct']:.2f}%`); the statutory first-cut model matches heavy super-priority batches to F2 bias `{fl['F2_gold_bias_pct']:.2f}%` and discounts `ACTIVE_BOOK` borrowers ({pd['JOEN-KARJ']['etuoik_active_pct']:.2f}% super-priority in JOEN-KARJ) at continuous annuity factor `{wm['annuity_24m']:.4f}` months (`r = {wm['monthly_discount_r']:.3f}/mo`).
4. Result: 24-month discounted payroll-garnishment recovery rates are **JOEN-KARJ {_f(g['C2_joen_garn_pv_pct'])}%** (band {_bnd('C2_joen_garn_pv_pct')}), KUOP-SAVO {_f(pd['KUOP-SAVO']['garn_pv_24m_pct'])}%, KOUV-KYMI {_f(pd['KOUV-KYMI']['garn_pv_24m_pct'])}%, JYVA-KESK {_f(pd['JYVA-KESK']['garn_pv_24m_pct'])}%, VAAS-POHJ {_f(pd['VAAS-POHJ']['garn_pv_24m_pct'])}%, PORI-SATA {_f(pd['PORI-SATA']['garn_pv_24m_pct'])}%, and TAMP-PIRK {_f(pd['TAMP-PIRK']['garn_pv_24m_pct'])}%.

Independent step 3: 24-month judicial PV realization factor by district court

1. Aggregate `court_statutory_fee_ledger_2022_2026.tsv` ({ctl['fee_rows']:,} invoices) by canonical court (`Pool_Court_Crosswalk`) and month across all 58 months (`2022-01` to `2026-10`), extracting `WRIT_INTAKE` (`270 EUR`) and `AUCTION_ORDER` (`540 EUR`) transition counts alongside the {ctl['court_mo_rows']} monthly docket rows.
2. Propagate exact monthly stock-flow conservation from the 2021-12-31 baseline split in `District_Court_Census_2021` (`Q_A(t) + Q_B(t) == month_end_total_pending_dockets(t)` to zero error on all {ctl['court_mo_rows']} court-months), exposing that Pirkanmaa District Court (`CAR-TMP`) grew Stage A from {pd['TAMP-PIRK']['qa_init']} to {pd['TAMP-PIRK']['qa_oct2026']} cases (`mu_A = {pd['TAMP-PIRK']['mu_a']:.4f}/mo`) while draining Stage B from {pd['TAMP-PIRK']['qb_init']} to {pd['TAMP-PIRK']['qb_oct2026']} (`mu_B = {pd['TAMP-PIRK']['mu_b']:.4f}/mo`).
3. Estimate current clearing rates by 6-month half-life EWMA and evaluate the SKO-2027-03 Section 1.2(b) two-stage 24-month PV integral, rejecting 5-year pooled single-stage velocity (TAMP-PIRK `{_f(wm['tamp_ref_c3_pct'])}%`, F3 `{fl['F3_ref_err_pct']:.2f}%`) and recent single-stage EWMA (`{_f(wm['tamp_rig_c3_pct'])}%`, F3 `{fl['F3_rig_err_pct']:.2f}%` vs golden `{fl['F3_gold_err_pct']:.2f}%`).
4. Result: 24-month judicial PV realization factors are **TAMP-PIRK {_f(g['C3_tamp_court_pv_pct'])}%** (band {_bnd('C3_tamp_court_pv_pct')}), KOUV-KYMI {_f(pd['KOUV-KYMI']['court_pv_24m_pct'])}%, VAAS-POHJ {_f(pd['VAAS-POHJ']['court_pv_24m_pct'])}%, KUOP-SAVO {_f(pd['KUOP-SAVO']['court_pv_24m_pct'])}%, JOEN-KARJ {_f(pd['JOEN-KARJ']['court_pv_24m_pct'])}%, PORI-SATA {_f(pd['PORI-SATA']['court_pv_24m_pct'])}%, and JYVA-KESK {_f(pd['JYVA-KESK']['court_pv_24m_pct'])}%.

Combine

1. Combine `Net_Recovery_Pct(p) = Coll_Realization(p) * Court_PV_24m(p) + Garn_PV_24m(p)` from Independent steps 1, 2, and 3 to place KOUV-KYMI ({_f(g['A_KOUV_KYMI'])}%) and VAAS-POHJ ({_f(g['A_VAAS_POHJ'])}%) in Internal Legal (`>= 52.0%`), PORI-SATA ({_f(g['A_PORI_SATA'])}%) and JYVA-KESK ({_f(g['A_JYVA_KESK'])}%) in Hybrid Agency (`32.0%` to `< 52.0%`), and TAMP-PIRK ({_f(g['A_TAMP_PIRK'])}%), JOEN-KARJ ({_f(g['A_JOEN_KARJ'])}%), and KUOP-SAVO ({_f(g['A_KUOP_SAVO'])}%) in External Sale (`< 32.0%`), for portfolio mean {_f(g['A_portfolio_mean_recovery_pct'])}% and total shortfall {_f(g['A_total_shortfall_pp'])} pp.
2. Each step independently flips its own impaired pool: dropping Independent step 1 alone lifts KUOP-SAVO to {_f(lat['S1']['members']['KUOP-SAVO'])}% (Hybrid Agency); dropping Independent step 2 alone lifts JOEN-KARJ to {_f(lat['S2']['members']['JOEN-KARJ'])}% (Hybrid Agency); dropping Independent step 3 alone lifts TAMP-PIRK to {_f(lat['S3']['members']['TAMP-PIRK'])}% (Hybrid Agency).
3. The tightest hurdle clearance is {figs['min_margin_pp']:.2f} pp ({figs['min_margin_pool']}), all {wm['n_variants']} single-axis variants, all {wm['n_cart_combos']} Cartesian combinations (`0/{wm['n_cart_combos']}` tier flips, `0/{wm['n_cart_combos']}` rank swaps), and all {wm['n_perturbations']} parameter perturbations preserve the exact channel call and rank order, with total indirect falsification error {fl['sum_golden']:.2f} versus {fl['sum_rigorous']:.2f} (rigorous) and {fl['sum_reflex']:.2f} (reflex).

## Alternative Answers / Paths

Valid routes that reach the same answer:
1. Huber-loss parcel-deed waterfall deconvolution (`S1_huber`): KUOP-SAVO {_f(v_s1_hub['KUOP-SAVO'])}%, JOEN-KARJ {_f(v_s1_hub['JOEN-KARJ'])}%, TAMP-PIRK {_f(v_s1_hub['TAMP-PIRK'])}%, same seven-pool call.
2. L1/LAD parcel-deed waterfall deconvolution (`S1_lad_l1`): KUOP-SAVO {_f(v_s1_lad['KUOP-SAVO'])}%, JOEN-KARJ {_f(v_s1_lad['JOEN-KARJ'])}%, TAMP-PIRK {_f(v_s1_lad['TAMP-PIRK'])}%, same seven-pool call.
3. Huber-loss employer-batch garnishment deconvolution (`S2_huber`): KUOP-SAVO {_f(v_s2_hub['KUOP-SAVO'])}%, JOEN-KARJ {_f(v_s2_hub['JOEN-KARJ'])}%, TAMP-PIRK {_f(v_s2_hub['TAMP-PIRK'])}%, same seven-pool call.
4. Recent 2025-2026 employer-batch garnishment fit (`S2_recent_2025_2026`): KUOP-SAVO {_f(v_s2_rec['KUOP-SAVO'])}%, JOEN-KARJ {_f(v_s2_rec['JOEN-KARJ'])}%, TAMP-PIRK {_f(v_s2_rec['TAMP-PIRK'])}%, same seven-pool call.
5. Four-month half-life EWMA two-stage court clearing (`S3_ewma_hl4`): KUOP-SAVO {_f(v_s3_hl4['KUOP-SAVO'])}%, JOEN-KARJ {_f(v_s3_hl4['JOEN-KARJ'])}%, TAMP-PIRK {_f(v_s3_hl4['TAMP-PIRK'])}%, same seven-pool call.
6. Post-break 2025-2026 stationary two-stage court clearing (`S3_post_break_2025_2026`): KUOP-SAVO {_f(v_s3_pb['KUOP-SAVO'])}%, JOEN-KARJ {_f(v_s3_pb['JOEN-KARJ'])}%, TAMP-PIRK {_f(v_s3_pb['TAMP-PIRK'])}%, same seven-pool call.

Tempting wrong approaches:
1. Linear net-equity bundle OLS, unclipped employer-batch OLS, and recent single-stage court EWMA (`rigorous` route): assigns zero pools to External Sale (pools {_f(min(rts['rigorous']['members'].values()))}% to {_f(max(rts['rigorous']['members'].values()))}%); ruled out by the three indirect falsification checks (F1 `{fl['F1_rig_bias_pp']:.2f} pp` vs `{fl['F1_gold_bias_pp']:.2f} pp`, F2 `{fl['F2_rig_bias_pct']:.2f}%` vs `{fl['F2_gold_bias_pct']:.2f}%`, F3 `{fl['F3_rig_err_pct']:.2f}%` vs `{fl['F3_gold_err_pct']:.2f}%`, sum `{fl['sum_rigorous']:.2f}` vs `{fl['sum_golden']:.2f}`).
2. Pooled historical bundle realization, pooled historical garnishment rates, and 5-year pooled single-stage court velocity (`reflex` route): assigns zero pools to External Sale (pools {_f(min(rts['reflex']['members'].values()))}% to {_f(max(rts['reflex']['members'].values()))}%); ruled out by the three indirect falsification checks (F1 `{fl['F1_ref_bias_pp']:.2f} pp`, F2 `{fl['F2_ref_bias_pct']:.2f}%`, F3 `{fl['F3_ref_err_pct']:.2f}%`, sum `{fl['sum_reflex']:.2f}`).
"""
    assert "\u2014" not in txt and "\u2013" not in txt, "Em/en dash detected in submission.md!"
    with open(SUB_PATH, "w", encoding="utf-8") as f:
        f.write(txt.strip() + "\n")
    print(f"Wrote {SUB_PATH} ({len(txt):,} chars).")


if __name__ == "__main__":
    write_submission()
