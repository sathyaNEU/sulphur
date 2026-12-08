#!/usr/bin/env python3
"""Emit ag_task12/submission.md strictly from figures.json in the 2026-12-07 approved house style.

Rules enforced by construction:
- Zero markdown tables anywhere in submission.md.
- Figure-free 2-sentence Final Recommendation naming call and rejected alternative only.
- Supplementary Questions grouped under ### bsk_recovery_valuation_2027.xlsx with 3 single-step asks
  (zero cross-step Combine figures graded in Supplementary Questions).
- Step-by-Step: Independent step 1, Independent step 2, Independent step 3 (zero cross-step references
  and zero R1/R2/R3/BSK-R* tokens inside steps), each ending on a Result: line, followed by Combine.
- Alternative Answers / Paths: 6 valid blind routes + 2 tempting wrong approaches on plain numbered lines.
- No Critical Components, no pre-run stump block, zero em/en dashes.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")


def write_submission():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    order = fig["desc_order"]
    books = fig["books"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    routes = fig["routes"]
    lat = fig["lattice"]
    vars_m = fig["variants"]

    letters = "abcdefg"

    def _s1_lines():
        out = []
        for ch, b in zip(letters, order):
            rec = books[b]
            out.append(
                f"   {ch}. {b} ({rec['book_name']}): {rec['s1_cash_pct']:.2f}% of face "
                f"(band {rec['s1_band'][0]:.2f}% to {rec['s1_band'][1]:.2f}%)."
            )
        return "\n".join(out)

    def _s2_lines():
        out = []
        for ch, b in zip(letters, order):
            rec = books[b]
            out.append(
                f"   {ch}. {b} ({rec['book_name']}): {rec['s2_cost_pct']:.2f}% of face "
                f"(band {rec['s2_band'][0]:.2f}% to {rec['s2_band'][1]:.2f}%)."
            )
        return "\n".join(out)

    def _s3_lines():
        out = []
        for ch, b in zip(letters, order):
            rec = books[b]
            out.append(
                f"   {ch}. {b} ({rec['book_name']}): {rec['s3_guar_pct']:.2f}% of face "
                f"(band {rec['s3_band'][0]:.2f}% to {rec['s3_band'][1]:.2f}%)."
            )
        return "\n".join(out)

    s1p = fp["s1"]
    s2p = fp["s2_eur_per_unit"]
    s3p = fp["s3"]

    v_bins = vars_m["V_S1_empirical_bins"]
    v_gam = vars_m["V_S1_gamma_kernel"]
    v_hub = vars_m["V_S2_huber"]
    v_log = vars_m["V_S2_log_nls"]
    v_jnt = vars_m["V_S3_joint_rev_clm"]
    v_c7 = vars_m["V_S3_joint_common_jul25"]

    r_rig = routes["rigorous"]
    r_dir = routes["direct"]

    text = f"""## Tags

**Domain:** Banking, Credit & Financial Risk, collections and distressed-debt recovery.
**Analytical objective:** Opportunity Sizing & Decision Support.

## Final Recommendation

Retain LUIK-MAAS, CHAR-SAMB, and GENT-LEIE for in-house collections in 2027 and accept the external buyer's binding bids to sell ANTW-NOORD, LEUV-BRAB, BRUG-KUST, and NAMU-ARDE. Selling the three retained portfolios or retaining the four sold books on trailing collections, stock-allocated center budgets, or cached active guarantee registers misprices true economic recovery net of direct servicing costs.

## Supplementary Questions

### bsk_recovery_valuation_2027.xlsx

Seven linked sheets (`Executive_Summary`, `Portfolio_Valuation_2027`, `S1_Cash_Reactivation`, `S2_Servicing_Turnover`, `S3_Guarantee_Staleness`, `Falsification_2026`, `Sensitivity_Variants`) ordered descending by projected 2027 net economic recovery with live Excel formulas tying each portfolio's unsecured cash, direct servicing cost, credit-guarantee recovery, retain hurdle, and disposition.

1. Projected 2027 external unsecured borrower cash collections (% of Dec-2026 face) by regional portfolio:
{_s1_lines()}

2. Projected 2027 direct servicing and legal handling cost (% of Dec-2026 face) by regional portfolio:
{_s2_lines()}

3. Projected 2027 third-party credit-guarantee payout recovery (% of Dec-2026 face) by regional portfolio:
{_s3_lines()}

## Step-by-Step

### Independent step 1: Projected 2027 external unsecured borrower cash collections

1. Conformed `borrower_credit_master_2026.csv` ({ctrl['active_accounts']:,} active accounts, EUR {ctrl['total_face_eur']:,.2f} face across {ctrl['active_books']} portfolios) with `account_monthly_payment_tape_2024_2026.csv` after removing {ctrl['tape_dups_dropped']} exact duplicate replay rows ({ctrl['tape_clean_rows']:,} clean records) and mapping legacy Q1-2024 codes via `book_code_crosswalk.csv`, matching `monthly_book_cash_collections_2023_2026.csv` to EUR {ctrl['max_cash_recon_diff_eur']:.2f}.
2. Reconstructed each borrower's 0-indexed completed silence months (`d = 0` after payment, advancing +1 each unpaid month) from `last_payment_date_prior_transfer` and monthly receipts, rejecting the hurried active-only absorbing roll-rate (`LUIK-MAAS` {r_rig['s1']['LUIK-MAAS']:.2f}%, `CHAR-SAMB` {r_rig['s1']['CHAR-SAMB']:.2f}%) and trailing-12m cash (`LUIK-MAAS` {r_dir['s1']['LUIK-MAAS']:.2f}%, `CHAR-SAMB` {r_dir['s1']['CHAR-SAMB']:.2f}%) because `WRITTEN_OFF_INACTIVE` accounts (`d >= 6`) reactivate strongly in months 6 to 15.
3. Fitted a log-normal silence-duration hump plus additive deep-silence tail floor (`{s1p['floor']:.4f}`/month, peak at `{s1p['peak_d']:.2f}` months, log-width `{s1p['log_w']:.4f}`, salaried base `{s1p['b_sal']:.4f}`, self-employed `{s1p['b_self']:.4f}`, reactivation lump-sum `{s1p['react_mu_pct']:.2f}%` of face) with full empirical calendar-month seasonality on dormant accounts and damped seasonality on active payers, validated out-of-time on 2026 full-book cash (MAE {fal['f1_mae_pp']['golden']:.2f} pp vs {fal['f1_mae_pp']['rigorous']:.2f} pp active-only and {fal['f1_mae_pp']['direct']:.2f} pp trailing-12m).
4. Rolled each portfolio's Dec-2026 silence-age distribution (`d = 0` to `60`) forward across Jan-Dec 2027 via exact deterministic Markov expectation (zero simulation seed variance).
5. Result: 2027 unsecured cash recovery (% of Dec-2026 face) is `LUIK-MAAS` {books['LUIK-MAAS']['s1_cash_pct']:.2f}% (band {books['LUIK-MAAS']['s1_band'][0]:.2f}% to {books['LUIK-MAAS']['s1_band'][1]:.2f}%), `CHAR-SAMB` {books['CHAR-SAMB']['s1_cash_pct']:.2f}% ({books['CHAR-SAMB']['s1_band'][0]:.2f}% to {books['CHAR-SAMB']['s1_band'][1]:.2f}%), `ANTW-NOORD` {books['ANTW-NOORD']['s1_cash_pct']:.2f}% ({books['ANTW-NOORD']['s1_band'][0]:.2f}% to {books['ANTW-NOORD']['s1_band'][1]:.2f}%), `BRUG-KUST` {books['BRUG-KUST']['s1_cash_pct']:.2f}% ({books['BRUG-KUST']['s1_band'][0]:.2f}% to {books['BRUG-KUST']['s1_band'][1]:.2f}%), `NAMU-ARDE` {books['NAMU-ARDE']['s1_cash_pct']:.2f}% ({books['NAMU-ARDE']['s1_band'][0]:.2f}% to {books['NAMU-ARDE']['s1_band'][1]:.2f}%), `LEUV-BRAB` {books['LEUV-BRAB']['s1_cash_pct']:.2f}% ({books['LEUV-BRAB']['s1_band'][0]:.2f}% to {books['LEUV-BRAB']['s1_band'][1]:.2f}%), and `GENT-LEIE` {books['GENT-LEIE']['s1_cash_pct']:.2f}% ({books['GENT-LEIE']['s1_band'][0]:.2f}% to {books['GENT-LEIE']['s1_band'][1]:.2f}%).

### Independent step 2: Projected 2027 direct servicing and legal handling costs

1. Deduplicated `workflow_event_log_2024_2026.csv` ({ctrl['wf_dups_dropped']} duplicate rows dropped, {ctrl['wf_clean_rows']:,} clean events across all eight serviced books including `RUNOFF-KEM` in `CC-ANTWERP` per `BSK_Collections_Operations_Charter_2026.pdf`) and mapped legacy Q1-2024 portfolio codes via `book_code_crosswalk.csv`.
2. Sorted case events chronologically by `(account_id, event_date, event_id)` to detect actual `handler_id` transfers rather than counting routine file reviews or monthly statements, reconciling monthly open stock to `collections_budget_allocation_2026.xlsx` with zero discrepancy.
3. Fitted non-negative relative-error least squares on the {ctrl['gl_rows']} monthly shared-center rows in `gl_collections_expense_2024_2026.csv`, recovering EUR {s2p['open_account_month']:.2f}/open account-month, EUR {s2p['legal_notice']:.2f}/legal notice, EUR {s2p['broken_promise']:.2f}/broken promise, and EUR {s2p['handler_handoff']:.2f}/handler handoff (2026 held-out center GL MAPE {fal['f2_mape_pct']['golden']:.2f}% vs {fal['f2_mape_pct']['direct']:.2f}% Finance stock-allocation and {fal['f2_mape_pct']['rigorous']:.2f}% stock-only OLS).
4. Applied the fitted activity rates to each active portfolio's 2027 planned workload in `Operations_Schedule_2027` (`collections_budget_allocation_2026.xlsx`), rejecting Finance's stock-allocated cost (`LEUV-BRAB` {r_dir['s2']['LEUV-BRAB']:.2f}%, `GENT-LEIE` {r_dir['s2']['GENT-LEIE']:.2f}%) and stock-only OLS (`LEUV-BRAB` {r_rig['s2']['LEUV-BRAB']:.2f}%, `GENT-LEIE` {r_rig['s2']['GENT-LEIE']:.2f}%).
5. Result: 2027 direct servicing and legal cost (% of Dec-2026 face) is `LEUV-BRAB` {books['LEUV-BRAB']['s2_cost_pct']:.2f}% (band {books['LEUV-BRAB']['s2_band'][0]:.2f}% to {books['LEUV-BRAB']['s2_band'][1]:.2f}%), `GENT-LEIE` {books['GENT-LEIE']['s2_cost_pct']:.2f}% ({books['GENT-LEIE']['s2_band'][0]:.2f}% to {books['GENT-LEIE']['s2_band'][1]:.2f}%), `CHAR-SAMB` {books['CHAR-SAMB']['s2_cost_pct']:.2f}% ({books['CHAR-SAMB']['s2_band'][0]:.2f}% to {books['CHAR-SAMB']['s2_band'][1]:.2f}%), `BRUG-KUST` {books['BRUG-KUST']['s2_cost_pct']:.2f}% ({books['BRUG-KUST']['s2_band'][0]:.2f}% to {books['BRUG-KUST']['s2_band'][1]:.2f}%), `LUIK-MAAS` {books['LUIK-MAAS']['s2_cost_pct']:.2f}% ({books['LUIK-MAAS']['s2_band'][0]:.2f}% to {books['LUIK-MAAS']['s2_band'][1]:.2f}%), `NAMU-ARDE` {books['NAMU-ARDE']['s2_cost_pct']:.2f}% ({books['NAMU-ARDE']['s2_band'][0]:.2f}% to {books['NAMU-ARDE']['s2_band'][1]:.2f}%), and `ANTW-NOORD` {books['ANTW-NOORD']['s2_cost_pct']:.2f}% ({books['ANTW-NOORD']['s2_band'][0]:.2f}% to {books['ANTW-NOORD']['s2_band'][1]:.2f}%).

### Independent step 3: Projected 2027 third-party credit-guarantee recoveries

1. Extracted continuous refresh-to-review exposure intervals (`days / 30.4375`) across {ctrl['review_rows']:,} compliance checks in `facility_review_refresh_log_2024_2026.csv` and {ctrl['claim_rows']:,} formal filings in `guarantee_claims_settled_2024_2026.csv` (mean approved claim payout severity {s3p['payout_severity_pct']:.2f}% of cover cap).
2. Fitted piecewise-constant two-regime interval-censored survival per scheme on the review log by profile log-likelihood over mid-2025 candidate month-ends (months 17 to 21 since Dec 2023; selected break month `{s3p['bm_sel']['VLAIO-KMO']}` for `VLAIO-KMO` with hazard rising from {s3p['lam_pre']['VLAIO-KMO']:.4f} to {s3p['lam_post']['VLAIO-KMO']:.4f}/month, month `{s3p['bm_sel']['SOWALFIN-REG']}` for `SOWALFIN-REG` rising from {s3p['lam_pre']['SOWALFIN-REG']:.4f} to {s3p['lam_post']['SOWALFIN-REG']:.4f}/month, and stable `FED-GARANTIE` from {s3p['lam_pre']['FED-GARANTIE']:.4f} to {s3p['lam_post']['FED-GARANTIE']:.4f}/month).
3. Validated survival predictions against 2026 formal claim approval rates across scheme-by-staleness bins (RMSE {fal['f3_rmse_pp']['golden']:.2f} pp vs {fal['f3_rmse_pp']['direct']:.2f} pp nominal `ACTIVE` and {fal['f3_rmse_pp']['rigorous']:.2f} pp flat scheme review-lapse), rejecting nominal cached coverage (`BRUG-KUST` {r_dir['s3']['BRUG-KUST']:.2f}%, `NAMU-ARDE` {r_dir['s3']['NAMU-ARDE']:.2f}%) and flat review-lapse discounting (`BRUG-KUST` {r_rig['s3']['BRUG-KUST']:.2f}%, `NAMU-ARDE` {r_rig['s3']['NAMU-ARDE']:.2f}%).
4. Integrated every Dec-2026 `ACTIVE` account's elapsed certificate staleness from `last_cert_refresh_date` through `scheduled_claim_filing_date_2027` in `loan_guarantee_register_2026.csv` (mean filing lag {s3p['mean_filing_lag_mo']:.2f} months into 2027, evaluating at the mid-2025 break boundary month 19; evaluating `SOWALFIN-REG` at its own month 20 break agrees closely inside the band).
5. Result: 2027 third-party credit-guarantee recovery (% of Dec-2026 face) is `BRUG-KUST` {books['BRUG-KUST']['s3_guar_pct']:.2f}% (band {books['BRUG-KUST']['s3_band'][0]:.2f}% to {books['BRUG-KUST']['s3_band'][1]:.2f}%), `NAMU-ARDE` {books['NAMU-ARDE']['s3_guar_pct']:.2f}% ({books['NAMU-ARDE']['s3_band'][0]:.2f}% to {books['NAMU-ARDE']['s3_band'][1]:.2f}%), `LEUV-BRAB` {books['LEUV-BRAB']['s3_guar_pct']:.2f}% ({books['LEUV-BRAB']['s3_band'][0]:.2f}% to {books['LEUV-BRAB']['s3_band'][1]:.2f}%), `ANTW-NOORD` {books['ANTW-NOORD']['s3_guar_pct']:.2f}% ({books['ANTW-NOORD']['s3_band'][0]:.2f}% to {books['ANTW-NOORD']['s3_band'][1]:.2f}%), `GENT-LEIE` {books['GENT-LEIE']['s3_guar_pct']:.2f}% ({books['GENT-LEIE']['s3_band'][0]:.2f}% to {books['GENT-LEIE']['s3_band'][1]:.2f}%), `LUIK-MAAS` {books['LUIK-MAAS']['s3_guar_pct']:.2f}% ({books['LUIK-MAAS']['s3_band'][0]:.2f}% to {books['LUIK-MAAS']['s3_band'][1]:.2f}%), and `CHAR-SAMB` {books['CHAR-SAMB']['s3_guar_pct']:.2f}% ({books['CHAR-SAMB']['s3_band'][0]:.2f}% to {books['CHAR-SAMB']['s3_band'][1]:.2f}%).

### Combine

1. Filtered `portfolio_bids_and_schedules_2027.xlsx` to `BINDING_2027` offers ({ctrl['draft_bids_dropped']} superseded `DRAFT_2026` rows excluded) and summed unrounded step figures under `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` (`Net = Unsecured Cash + Guarantee Recovery - Servicing Cost`, Retain iff `Net >= Bid + {fig['hurdle_buffer_pp']:.2f} pp`; rounding to 2 decimals after summing): Retain `LUIK-MAAS` ({books['LUIK-MAAS']['net_recovery_pct']:.2f}% vs {books['LUIK-MAAS']['retain_hurdle_pct']:.2f}%), `CHAR-SAMB` ({books['CHAR-SAMB']['net_recovery_pct']:.2f}% vs {books['CHAR-SAMB']['retain_hurdle_pct']:.2f}%), and `GENT-LEIE` ({books['GENT-LEIE']['net_recovery_pct']:.2f}% vs {books['GENT-LEIE']['retain_hurdle_pct']:.2f}%); Sell `ANTW-NOORD` ({books['ANTW-NOORD']['net_recovery_pct']:.2f}% vs {books['ANTW-NOORD']['retain_hurdle_pct']:.2f}%), `BRUG-KUST` ({books['BRUG-KUST']['net_recovery_pct']:.2f}% vs {books['BRUG-KUST']['retain_hurdle_pct']:.2f}%), `NAMU-ARDE` ({books['NAMU-ARDE']['net_recovery_pct']:.2f}% vs {books['NAMU-ARDE']['retain_hurdle_pct']:.2f}%), and `LEUV-BRAB` ({books['LEUV-BRAB']['net_recovery_pct']:.2f}% vs {books['LEUV-BRAB']['retain_hurdle_pct']:.2f}%).
2. Independence check across the step lattice: omitting Step 1 alone flips `LUIK-MAAS` to {lat['S1']['net']['LUIK-MAAS']:.2f}% (Sell) and `CHAR-SAMB` to {lat['S1']['net']['CHAR-SAMB']:.2f}% (Sell); omitting Step 2 alone flips `LEUV-BRAB` to {lat['S2']['net']['LEUV-BRAB']:.2f}% (Retain) and `GENT-LEIE` to {lat['S2']['net']['GENT-LEIE']:.2f}% (Sell); omitting Step 3 alone flips `BRUG-KUST` to {lat['S3']['net']['BRUG-KUST']:.2f}% (Retain) and `NAMU-ARDE` to {lat['S3']['net']['NAMU-ARDE']:.2f}% (Retain); omitting any pair flips four portfolios, and omitting all three misclassifies six of seven portfolios.
3. Stability check: all {fig['cartesian']['n_combos']} Cartesian cross-specification combinations across the {fig['n_variants']} blind variants and all 6 component perturbations (+/-10%) produce {fig['cartesian']['n_flips']} disposition flips; the thinnest boundary clearance is `{fig['min_margin_book']}` at {fig['min_margin_pp']:.2f} pp below its {books[fig['min_margin_book']]['retain_hurdle_pct']:.2f}% hurdle.
4. No competing valuation survives `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` and the three 2026 native-unit checks (`F1` cash MAE {fal['f1_mae_pp']['golden']:.2f} pp, `F2` GL holdout MAPE {fal['f2_mape_pct']['golden']:.2f}%, `F3` claim-approval RMSE {fal['f3_rmse_pp']['golden']:.2f} pp; composite {fal['composite_ratio']['golden']:.2f}x against {fal['composite_ratio']['ofs']:.2f}x to {fal['composite_ratio']['over']:.2f}x across every shortcut route).

## Alternative Answers / Paths

Valid routes.
1. Non-parametric 8-bin silence-duration hazard (`V_S1_empirical_bins`): `LUIK-MAAS` cash {v_bins['s1']['LUIK-MAAS']:.2f}%, `CHAR-SAMB` {v_bins['s1']['CHAR-SAMB']:.2f}%, `ANTW-NOORD` {v_bins['s1']['ANTW-NOORD']:.2f}%; same 7-book Retain/Sell call.
2. Gamma-kernel silence-duration hazard (`V_S1_gamma_kernel`): `LUIK-MAAS` cash {v_gam['s1']['LUIK-MAAS']:.2f}%, `CHAR-SAMB` {v_gam['s1']['CHAR-SAMB']:.2f}%, `ANTW-NOORD` {v_gam['s1']['ANTW-NOORD']:.2f}%; same 7-book Retain/Sell call.
3. Huber-loss shared-center GL regression (`V_S2_huber`): `LEUV-BRAB` cost {v_hub['s2']['LEUV-BRAB']:.2f}%, `GENT-LEIE` {v_hub['s2']['GENT-LEIE']:.2f}%; same 7-book Retain/Sell call.
4. Log-NLS shared-center GL regression (`V_S2_log_nls`): `LEUV-BRAB` cost {v_log['s2']['LEUV-BRAB']:.2f}%, `GENT-LEIE` {v_log['s2']['GENT-LEIE']:.2f}%; same 7-book Retain/Sell call.
5. Joint periodic-review plus settled-claims interval-censored MLE refitting per-scheme mid-2025 breaks (`V_S3_joint_rev_clm`): `BRUG-KUST` guarantee {v_jnt['s3']['BRUG-KUST']:.2f}%, `NAMU-ARDE` {v_jnt['s3']['NAMU-ARDE']:.2f}%; same 7-book Retain/Sell call.
6. Joint periodic-review plus settled-claims MLE with a single common 1 July 2025 break (`V_S3_joint_common_jul25`): `BRUG-KUST` guarantee {v_c7['s3']['BRUG-KUST']:.2f}%, `NAMU-ARDE` {v_c7['s3']['NAMU-ARDE']:.2f}%; same 7-book Retain/Sell call.

Tempting wrong approaches.
1. Active-only absorbing Markov chain + stock-only GL OLS + raw scheme review-lapse discount: puts `LUIK-MAAS` at {r_rig['net']['LUIK-MAAS']:.2f}% (Sell), `CHAR-SAMB` {r_rig['net']['CHAR-SAMB']:.2f}% (Sell), `GENT-LEIE` {r_rig['net']['GENT-LEIE']:.2f}% (Sell), `LEUV-BRAB` {r_rig['net']['LEUV-BRAB']:.2f}% (Retain), `BRUG-KUST` {r_rig['net']['BRUG-KUST']:.2f}% (Retain), and `NAMU-ARDE` {r_rig['net']['NAMU-ARDE']:.2f}% (Retain), misclassifying 6 of 7 portfolios; ruled out by 2026 native-unit data checks (`F1` MAE {fal['f1_mae_pp']['rigorous']:.2f} pp vs {fal['f1_mae_pp']['golden']:.2f} pp, `F2` GL MAPE {fal['f2_mape_pct']['rigorous']:.2f}% vs {fal['f2_mape_pct']['golden']:.2f}%, `F3` claim RMSE {fal['f3_rmse_pp']['rigorous']:.2f} pp vs {fal['f3_rmse_pp']['golden']:.2f} pp, composite {fal['composite_ratio']['rigorous']:.2f}x).
2. Trailing-12m book cash + Finance stock-allocated center budget + nominal `ACTIVE` guarantee payout: puts `LUIK-MAAS` at {r_dir['net']['LUIK-MAAS']:.2f}% (Sell), `CHAR-SAMB` {r_dir['net']['CHAR-SAMB']:.2f}% (Sell), `GENT-LEIE` {r_dir['net']['GENT-LEIE']:.2f}% (Sell), `LEUV-BRAB` {r_dir['net']['LEUV-BRAB']:.2f}% (Retain), `BRUG-KUST` {r_dir['net']['BRUG-KUST']:.2f}% (Retain), and `NAMU-ARDE` {r_dir['net']['NAMU-ARDE']:.2f}% (Retain), misclassifying 6 of 7 portfolios; ruled out by 2026 native-unit data checks (`F1` MAE {fal['f1_mae_pp']['direct']:.2f} pp, `F2` GL MAPE {fal['f2_mape_pct']['direct']:.2f}%, `F3` claim RMSE {fal['f3_rmse_pp']['direct']:.2f} pp, composite {fal['composite_ratio']['direct']:.2f}x).
"""
    with open(SUB_PATH, "w", encoding="utf-8") as f:
        f.write(text.strip() + "\n")
    print(f"Wrote {SUB_PATH} ({len(text)} chars).")


if __name__ == "__main__":
    write_submission()
