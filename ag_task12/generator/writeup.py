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
    v_jnt = vars_m["V_S3_joint_rev_clm"]
    v_cl26 = vars_m["V_S3_claims_logit_2026"]
    v_rl26 = vars_m["V_S3_reviews_logit_2026"]
    v_re26 = vars_m["V_S3_reviews_exp_2026"]

    r_rig = routes["rigorous"]
    r_dir = routes["direct"]
    r_ofs1 = routes["ofs_S1"]
    r_ofs2 = routes["ofs_S2"]
    r_ofs3 = routes["ofs_S3"]
    r_over1 = routes["over_S1"]

    run1_path = os.path.join(TASK_DIR, "runs", "run1.md")
    run2_path = os.path.join(TASK_DIR, "runs", "run2.md")
    stump_section = ""
    if os.path.exists(run1_path) and os.path.exists(run2_path):
        import re
        r1_txt = re.sub(r"\s+", " ", open(run1_path, encoding="utf-8").read().replace("\u2019", "'").replace("\u2018", "'"))
        r2_txt = re.sub(r"\s+", " ", open(run2_path, encoding="utf-8").read().replace("\u2019", "'").replace("\u2018", "'"))
        tot_s2_eur = sum(books[b]["s2_eur"] for b in order)
        tot_xfer_2027 = sum(books[b]["s2_xfer_2027"] for b in order)
        stump_body = f"""## How is each model stumped?

### Independent step 1: Projected 2027 external unsecured borrower cash collections

**Where it fails:** Both responses fail to reconstruct completed silence duration since last payment and roll forward the non-monotonic reactivation curve for dormant accounts, causing both models to undervalue the two Wallonian portfolios (`LUIK-MAAS` and `CHAR-SAMB`) by 3.60 to 4.86 percentage points of face and flip both from Retain to Sell. Response 1 kept dormant accounts in scope ("Written-off-inactive ledger months were included in unsecured borrower cash.") but modeled cash using static tenure since transfer plus shrunk historical account errors ("Fitted face-weighted linear models separately for SALARIED and SELF_EMPLOYED: calendar-month base coefficients plus adjustments for tenure-since-first-tape/transfer phases" and "Added each account's historical residual as residual sum / (history months + K), K = 12"). Because recent late-2025 and 2026 silent entrants had little historical cash on file, negative shrunk residuals pulled their 2027 projections down, putting `LUIK-MAAS` at 10.80% (EUR 513,606.99) against the validated {books['LUIK-MAAS']['s1_cash_pct']:.2f}% (EUR {books['LUIK-MAAS']['s1_eur']:,.2f}), `CHAR-SAMB` at 10.74% (EUR 476,678.35) against {books['CHAR-SAMB']['s1_cash_pct']:.2f}% (EUR {books['CHAR-SAMB']['s1_eur']:,.2f}), and exhausted `ANTW-NOORD` at 6.35% (EUR 325,788.24) against {books['ANTW-NOORD']['s1_cash_pct']:.2f}% (EUR {books['ANTW-NOORD']['s1_eur']:,.2f}). Response 2 relied on trailing 2026 book-level monthly rates ("The 31 Dec 2026 face-normalized monthly rates were summed for 2026 and applied to December face: projected cash = December face x sum of twelve monthly rates."), projecting `LUIK-MAAS` at 9.766% (EUR 464,389.03), `CHAR-SAMB` at 9.596% (EUR 425,715.30), and `ANTW-NOORD` at 6.656% (EUR 341,415.96), while dismissing its own 2025-to-2026 backtest miss ("LUIK-MAAS -2.161 (Wallonia 2026 rate break; even full reversion to 2025 leaves LUIK-MAAS a Sell at -1.490 pp margin)") and setting aside a dynamic state check ("Dynamic state/segment 2026 collections model: also identical calls (e.g. CHAR-SAMB projection 11.915% still -1.798 pp; LUIK-MAAS 11.129% -2.289 pp; NAMU-ARDE -1.086 pp)."). Both responses missed the validated unsecured cash ranges on the deciding books and wrongly recommended selling `LUIK-MAAS` and `CHAR-SAMB`.

**Why it's fair:** All evidence sits directly in `borrower_credit_master_2026.csv` ({ctrl['active_accounts']:,} active accounts, EUR {ctrl['total_face_eur']:,.2f} total face, employment segment, and pre-transfer last payment dates) and `account_monthly_payment_tape_2024_2026.csv` ({ctrl['tape_clean_rows']:,} deduplicated account-month records), reconciled to EUR {ctrl['max_cash_recon_diff_eur']:.2f} against `monthly_book_cash_collections_2023_2026.csv`. Nothing is hidden: the same universal payment and reactivation process operates across all seven regional books, and both responses independently verified exact tape-to-book reconciliation and confirmed that accounts labeled `WRITTEN_OFF_INACTIVE` continue generating lumpy external settlements in May-June and November-December. Comparing `borrower_credit_master_2026.csv` with `account_monthly_payment_tape_2024_2026.csv` shows directly that {books['LUIK-MAAS']['fresh_dormant_6_15_pct']:.2f}% of `LUIK-MAAS` and {books['CHAR-SAMB']['fresh_dormant_6_15_pct']:.2f}% of `CHAR-SAMB` sit at 6 to 15 months of silence as of December 2026 (against only {books['ANTW-NOORD']['fresh_dormant_6_15_pct']:.2f}% in `ANTW-NOORD`), right ahead of the {s1p['peak_d']:.2f}-month empirical reactivation peak where average lump-sum settlements reach {s1p['react_mu_pct']:.2f}% of face.

**Why it takes reasoning:** Simply noticing that dormant accounts still pay does not solve the projection. Applying a flat duration-blind dormant return rate by employment segment puts `LUIK-MAAS` at {r_ofs1['s1']['LUIK-MAAS']:.2f}% and `CHAR-SAMB` at {r_ofs1['s1']['CHAR-SAMB']:.2f}% (still more than 2.50 percentage points low and wrongly Sell) while overstating aged `ANTW-NOORD` at {r_ofs1['s1']['ANTW-NOORD']:.2f}% (wrongly Retain), and applying the peak reactivation rate uniformly inflates `ANTW-NOORD` to {r_over1['s1']['ANTW-NOORD']:.2f}%. Getting the 2027 cash projection right requires reconstructing each account's 0-indexed completed silence duration from pre-transfer payment dates through 36 monthly tape records, fitting a non-monotonic duration-by-segment reactivation hazard with empirical calendar-month seasonality and separate active versus reactivation severities, proving the model out-of-time on 2026 full-book cash ({fal['f1_mae_pp']['golden']:.2f} pp MAE versus {fal['f1_mae_pp']['direct']:.2f} pp for trailing-12m cash and {fal['f1_mae_pp']['rigorous']:.2f} pp for an active-only absorbing Markov chain), and rolling each book's December 2026 silence-age distribution month-by-month across 2027.

### Independent step 2: Projected 2027 direct servicing and legal handling costs

**Where it fails:** Both responses rejected Finance's naive open-stock budget allocation yet failed on opposite sides of the validated 2027 servicing costs because neither reconstructed the complete set of chronological handler transfers across the {ctrl['gl_rows']} monthly shared-center GL observations. Response 1 aggregated workflow rows solely by event type ("fitted non-negative least squares of GL expense on case reviews, legal notices and promise-broken follow-ups"), omitted handler handoffs completely ("Panel transfers are disclosed but not separately priced because no historical panel-transfer counterpart exists"), and priced unscheduled case reviews at EUR 126.2388 per review alongside EUR 192.3056 per legal notice and EUR 99.1880 per broken promise. That underpriced `LEUV-BRAB`'s {books['LEUV-BRAB']['s2_xfer_2027']} scheduled 2027 panel transfers at EUR 0, putting `LEUV-BRAB` cost at 7.48% of face (EUR 349,521.14) against the validated {books['LEUV-BRAB']['s2_cost_pct']:.2f}% (EUR {books['LEUV-BRAB']['s2_eur']:,.2f}) and flipping `LEUV-BRAB` to Retain (+2.37 pp margin), while overpricing low-turnover `GENT-LEIE` at 2.62% (EUR 110,566.08) against {books['GENT-LEIE']['s2_cost_pct']:.2f}% (EUR {books['GENT-LEIE']['s2_eur']:,.2f}). Response 2 spotted handler changes in the workflow log but collapsed the {ctrl['gl_rows']} monthly GL invoices into annual totals ("aggregated twelve cost-center-years (four centers x three years), including both Antwerp portfolios.") and restricted transfers to one subset ("Panel transfers were identified as handler changes HND->BPN observed at case reviews (593 in 2024; 705 in 2025; 584 in 2026)."). Counting only 584 transfers across all eight books in 2026 while multiplying the resulting inflated rate into {tot_xfer_2027:,} scheduled 2027 transfers across seven books ("Fitted four activity rates by non-negative least squares, no intercept: case review 71.710312 EUR; legal notice 193.286318 EUR; promise-broken follow-up 120.409548 EUR; panel transfer 421.368720 EUR." and "Statements/stock fell to zero at the NNLS boundary because reviews scale with stock.") inflated every portfolio's cost by 37% to 71%, putting `LEUV-BRAB` at 14.431% (EUR 674,277.25) and `GENT-LEIE` at 2.387% (EUR 100,665.64), with total seven-book 2027 cost reaching EUR 2,108,683.77 against the validated EUR {tot_s2_eur:,.2f} (and exceeding historical spend across all eight books including `RUNOFF-KEM`).

**Why it's fair:** Every required record sits in `workflow_event_log_2024_2026.csv` ({ctrl['wf_clean_rows']:,} deduplicated events with `account_id`, `event_date`, `event_id`, `event_type`, and `handler_id`), `gl_collections_expense_2024_2026.csv` ({ctrl['gl_rows']} monthly shared-center expense invoices), `collections_budget_allocation_2026.xlsx` (open stock and the `Operations_Schedule_2027` workload table), and `BSK_Collections_Operations_Charter_2026.pdf` (mapping all eight serviced books including `RUNOFF-KEM` to the four shared centers). Both responses cleaned the exact {ctrl['wf_clean_rows']:,} workflow rows, retained `RUNOFF-KEM` in historical `CC-ANTWERP` calibration, and recognized that Finance's stock-share allocation misprices `LEUV-BRAB`'s 2027 enforcement surge ({books['LEUV-BRAB']['s2_legal_2027']} legal notices, {books['LEUV-BRAB']['s2_break_2027']:,} broken promises, {books['LEUV-BRAB']['s2_xfer_2027']} panel transfers) and `GENT-LEIE`'s quiet schedule ({books['GENT-LEIE']['s2_legal_2027']} legal notices, {books['GENT-LEIE']['s2_break_2027']} broken promises, {books['GENT-LEIE']['s2_xfer_2027']} panel transfers). Comparing historical annual counts against `Operations_Schedule_2027` immediately exposes that a 584-per-year subset cannot match a {tot_xfer_2027:,}-per-year scheduled activity volume across normal books.

**Why it takes reasoning:** Rejecting Finance's stock allocation is only the first step. Regressing GL cost on total raw workflow events still misprices `LEUV-BRAB` at {r_ofs2['s2']['LEUV-BRAB']:.2f}% (wrongly Retain) and `GENT-LEIE` at {r_ofs2['s2']['GENT-LEIE']:.2f}% (wrongly Sell) because routine monthly statements dominate event counts, while omitting chronological handler handoffs leaves `LEUV-BRAB` at 7.48% (wrongly Retain) and counting only one transition subset on 12 annual aggregates inflates transfer unit cost by more than 2.3x and drives open-stock hosting to zero. Recovering accurate unit economics (EUR {s2p['open_account_month']:.2f} per open account-month, EUR {s2p['legal_notice']:.2f} per legal notice, EUR {s2p['broken_promise']:.2f} per broken promise, and EUR {s2p['handler_handoff']:.2f} per handler handoff) requires sorting all {ctrl['wf_clean_rows']:,} events chronologically by account to detect every `handler_id` transition, separating true cost drivers from routine statements and unscheduled case reviews, estimating constrained non-negative cost rates on the full {ctrl['gl_rows']} monthly shared-center GL series (achieving {fal['f2_mape_pct']['golden']:.2f}% out-of-time 2026 monthly MAPE versus {fal['f2_mape_pct']['direct']:.2f}% for Finance stock allocation and {fal['f2_mape_pct']['rigorous']:.2f}% for stock-only OLS), and applying those rates to `Operations_Schedule_2027`.

### Independent step 3: Projected 2027 third-party credit-guarantee recoveries

**Where it fails:** Both responses missed the validated 2027 credit-guarantee recovery rates across all seven portfolios, with Response 1 missing the post-July-2025 regional scheme tightening entirely and Response 2 failing to split exposure intervals across the regime break or fit continuous survival. Response 1 pooled all three years of compliance reviews into a single stationary logistic fit ("scheme-specific logistic survival fitted to 6,800 refresh reviews with age/365") and checked only a similarly pooled three-year claims-days model ("Claims-days sensitivity lowers Bruges to €345,878.62 and margin to +0.83 pp but leaves Retain."). Averaging low pre-July-2025 lapse rates with heightened post-July-2025 enforcement overstated `BRUG-KUST` guarantee recovery at 8.10% of face (EUR 376,389.85) against the validated {books['BRUG-KUST']['s3_guar_pct']:.2f}% (EUR {books['BRUG-KUST']['s3_eur']:,.2f}) and `NAMU-ARDE` at 8.23% (EUR 353,471.53) against {books['NAMU-ARDE']['s3_guar_pct']:.2f}% (EUR {books['NAMU-ARDE']['s3_eur']:,.2f}), flipping both stale-certificate portfolios to Retain (+1.49 pp and +2.95 pp margins). Response 2 detected the sharp 2026 regional lapse drop in the review log ("2026 ACTIVE rates were FED 0.861671 (694 reviews), SOWALFIN 0.480601 (799), VLAIO 0.462670 (884), versus 2024 FED 0.864583 / SOWALFIN 0.845917 / VLAIO 0.805014"), yet discarded all {ctrl['review_rows']:,} review checks and 2024-2025 claims in its primary fit ("Filtered filings to 2026: FED-GARANTIE n=247, paid rate 0.923077; SOWALFIN-REG n=275, 0.581818; VLAIO-KMO n=319, 0.564263." and "Fit a separate unregularized logistic regression per scheme on 2026 claims only, P(paid) = logistic(intercept + coefficient x age days)"). Because stale 2026 claims carried substantial pre-July-2025 low-hazard exposure inside their refresh-to-filing intervals and a free-intercept logistic violates 100% survival at zero age while flattening tail decay, Response 2 overstated guarantee recovery on every single portfolio, putting `BRUG-KUST` at 4.570% (EUR 212,305.49, +21% high) and `NAMU-ARDE` at 4.323% (EUR 185,732.39, +35% high).

**Why it's fair:** All data sit openly in `loan_guarantee_register_2026.csv` ({ctrl['active_accounts']:,} accounts with cached status, cover caps, last refresh dates, and scheduled 2027 filing dates), `facility_review_refresh_log_2024_2026.csv` ({ctrl['review_rows']:,} compliance checks spanning varying exposure intervals across 2024 to 2026), and `guarantee_claims_settled_2024_2026.csv` ({ctrl['claim_rows']:,} formal filings with {s3p['payout_severity_pct']:.1f}% settled payout severity on approved claims). The same scheme-level hazard laws govern all seven portfolios under `BSK_Collections_Operations_Charter_2026.pdf`, and both responses confirmed that `BRUG-KUST` ({books['BRUG-KUST']['s3_active_share_pct']:.2f}% active share, {books['BRUG-KUST']['s3_mean_staleness_mo']:.2f} months mean December 2026 staleness) and `NAMU-ARDE` ({books['NAMU-ARDE']['s3_active_share_pct']:.2f}% active share, {books['NAMU-ARDE']['s3_mean_staleness_mo']:.2f} months mean staleness) carry far staler regional certificates than historical filings (Response 1 explicitly noted "Certificates older than historical ~594-day support (Bruges/Namur up to ~820 days) are extrapolated.").

**Why it takes reasoning:** Noticing certificate staleness or the 2026 regional drop is not sufficient to value the 2027 register. Multiplying cached active caps by settled payout severity yields {r_dir['s3']['BRUG-KUST']:.2f}% on `BRUG-KUST` and {r_dir['s3']['NAMU-ARDE']:.2f}% on `NAMU-ARDE` ({fal['f3_rmse_pp']['direct']:.2f} pp claim-approval RMSE across staleness bins); applying flat scheme review survival yields {r_rig['s3']['BRUG-KUST']:.2f}% and {r_rig['s3']['NAMU-ARDE']:.2f}% ({fal['f3_rmse_pp']['rigorous']:.2f} pp RMSE); even applying post-July-2025 raw scheme review survival without continuous staleness integration leaves `BRUG-KUST` at {r_ofs3['s3']['BRUG-KUST']:.2f}% and `NAMU-ARDE` at {r_ofs3['s3']['NAMU-ARDE']:.2f}% ({fal['f3_rmse_pp']['ofs']:.2f} pp RMSE, both still wrongly Retain); and truncating claims by filing year in a linear-in-age logistic leaves +21% to +35% upward bias because long 2026 intervals straddle the mid-2025 break. Accurate valuation requires measuring exact continuous refresh-to-event intervals, estimating a two-regime piecewise-constant interval-censored survival model per scheme (`VLAIO-KMO` hazard jumping from {s3p['lam_pre']['VLAIO-KMO']:.4f} to {s3p['lam_post']['VLAIO-KMO']:.4f} per month, `SOWALFIN-REG` from {s3p['lam_pre']['SOWALFIN-REG']:.4f} to {s3p['lam_post']['SOWALFIN-REG']:.4f} per month, `FED-GARANTIE` steady at {s3p['lam_pre']['FED-GARANTIE']:.4f} to {s3p['lam_post']['FED-GARANTIE']:.4f} per month), validating against 2026 formal claim approval rates across scheme-by-staleness bins ({fal['f3_rmse_pp']['golden']:.2f} pp RMSE), and integrating each December 2026 active certificate's full pre- and post-break exposure through its scheduled 2027 filing date (mean {s3p['mean_filing_lag_mo']:.2f} months into 2027).

Both Response 1 and Response 2 completed archive conformance, deduplication, legacy-code mapping, binding-bid filtering, distractor exclusion, and linked workbook delivery; neither response landed the validated projection range on any of the three independent analytical steps, although Response 2 identified the directional cost drivers of Independent step 2 and the 2026 regional lapse shift of Independent step 3 without carrying either into calibrated 2027 figures.

"""
        for q in re.findall(r'"([^"\n]{12,}?)"', stump_body):
            qn = re.sub(r"\s+", " ", q).strip()
            assert qn in r1_txt or qn in r2_txt, f"Unverified quote in stump block: {qn}"
        stump_section = "\n" + stump_body

    text = f"""## Tags

**Domain:** Banking, Credit & Financial Risk, collections and distressed-debt recovery.
**Analytical objective:** Opportunity Sizing & Decision Support.

## Final Recommendation

Retain LUIK-MAAS, CHAR-SAMB, and GENT-LEIE for in-house collections in 2027 and accept the external buyer's binding bids to sell ANTW-NOORD, LEUV-BRAB, BRUG-KUST, and NAMU-ARDE. Selling the three retained portfolios or retaining the four sold books on trailing collections, stock-allocated center budgets, or cached active guarantee registers misprices true economic recovery net of direct servicing costs.
{stump_section}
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
4. Joint periodic-review plus settled-claims interval-censored MLE refitting per-scheme mid-2025 breaks (`V_S3_joint_rev_clm`): `BRUG-KUST` guarantee {v_jnt['s3']['BRUG-KUST']:.2f}%, `NAMU-ARDE` {v_jnt['s3']['NAMU-ARDE']:.2f}%; same 7-book Retain/Sell call.
5. Regime-aware 2026-dated settled-claims logistic regression on elapsed staleness (`V_S3_claims_logit_2026`): `BRUG-KUST` guarantee {v_cl26['s3']['BRUG-KUST']:.2f}% (net {v_cl26['net']['BRUG-KUST']:.2f}% vs {books['BRUG-KUST']['retain_hurdle_pct']:.2f}% hurdle), `NAMU-ARDE` {v_cl26['s3']['NAMU-ARDE']:.2f}% (net {v_cl26['net']['NAMU-ARDE']:.2f}% vs {books['NAMU-ARDE']['retain_hurdle_pct']:.2f}% hurdle); same 7-book Retain/Sell call.
6. Regime-aware 2026-dated review-log logistic (`V_S3_reviews_logit_2026`) and constant-hazard exponential (`V_S3_reviews_exp_2026`) models: `BRUG-KUST` guarantee {v_rl26['s3']['BRUG-KUST']:.2f}% to {v_re26['s3']['BRUG-KUST']:.2f}% (net {v_rl26['net']['BRUG-KUST']:.2f}% to {v_re26['net']['BRUG-KUST']:.2f}%), `NAMU-ARDE` {v_re26['s3']['NAMU-ARDE']:.2f}% to {v_rl26['s3']['NAMU-ARDE']:.2f}% (net {v_re26['net']['NAMU-ARDE']:.2f}% to {v_rl26['net']['NAMU-ARDE']:.2f}%); same 7-book Retain/Sell call.

Tempting wrong approaches.
1. Active-only absorbing Markov chain + stock-only GL OLS + raw scheme review-lapse discount: puts `LUIK-MAAS` at {r_rig['net']['LUIK-MAAS']:.2f}% (Sell), `CHAR-SAMB` {r_rig['net']['CHAR-SAMB']:.2f}% (Sell), `GENT-LEIE` {r_rig['net']['GENT-LEIE']:.2f}% (Sell), `LEUV-BRAB` {r_rig['net']['LEUV-BRAB']:.2f}% (Retain), `BRUG-KUST` {r_rig['net']['BRUG-KUST']:.2f}% (Retain), and `NAMU-ARDE` {r_rig['net']['NAMU-ARDE']:.2f}% (Retain), misclassifying 6 of 7 portfolios; ruled out by 2026 native-unit data checks (`F1` MAE {fal['f1_mae_pp']['rigorous']:.2f} pp vs {fal['f1_mae_pp']['golden']:.2f} pp, `F2` GL MAPE {fal['f2_mape_pct']['rigorous']:.2f}% vs {fal['f2_mape_pct']['golden']:.2f}%, `F3` claim RMSE {fal['f3_rmse_pp']['rigorous']:.2f} pp vs {fal['f3_rmse_pp']['golden']:.2f} pp, composite {fal['composite_ratio']['rigorous']:.2f}x).
2. Trailing-12m book cash + Finance stock-allocated center budget + nominal `ACTIVE` guarantee payout: puts `LUIK-MAAS` at {r_dir['net']['LUIK-MAAS']:.2f}% (Sell), `CHAR-SAMB` {r_dir['net']['CHAR-SAMB']:.2f}% (Sell), `GENT-LEIE` {r_dir['net']['GENT-LEIE']:.2f}% (Sell), `LEUV-BRAB` {r_dir['net']['LEUV-BRAB']:.2f}% (Retain), `BRUG-KUST` {r_dir['net']['BRUG-KUST']:.2f}% (Retain), and `NAMU-ARDE` {r_dir['net']['NAMU-ARDE']:.2f}% (Retain), misclassifying 6 of 7 portfolios; ruled out by 2026 native-unit data checks (`F1` MAE {fal['f1_mae_pp']['direct']:.2f} pp, `F2` GL MAPE {fal['f2_mape_pct']['direct']:.2f}%, `F3` claim RMSE {fal['f3_rmse_pp']['direct']:.2f} pp, composite {fal['composite_ratio']['direct']:.2f}x).
"""
    with open(SUB_PATH, "w", encoding="utf-8") as f:
        f.write(text.strip() + "\n")
    print(f"Wrote {SUB_PATH} ({len(text)} chars).")


if __name__ == "__main__":
    write_submission()
