"""Emit ag_task1/submission.md strictly from figures.json (zero typed figures, zero em/en dashes)."""


def write(path, fig):
    bmap = {r["book_id"]: r for r in fig["book_rows"]}
    fal = fig["falsification"]
    rt = fig["routes"]
    ps = fig["pack_stats"]
    s1p = fig["s1_params"]
    s2p = fig["s2_params"]
    s3p = fig["s3_params"]

    expand_str = ", ".join(
        f"{b} (CHF {bmap[b]['stress_reserve_2027_chf_m']:.2f} M, band {bmap[b]['reserve_band_low_chf_m']:.2f} to {bmap[b]['reserve_band_high_chf_m']:.2f} M)"
        for b in fig["tier_groups"]["expand"]
    )
    renew_str = ", ".join(
        f"{b} (CHF {bmap[b]['stress_reserve_2027_chf_m']:.2f} M, band {bmap[b]['reserve_band_low_chf_m']:.2f} to {bmap[b]['reserve_band_high_chf_m']:.2f} M)"
        for b in fig["tier_groups"]["renew"]
    )
    step_str = ", ".join(
        f"{b} (CHF {bmap[b]['stress_reserve_2027_chf_m']:.2f} M, band {bmap[b]['reserve_band_low_chf_m']:.2f} to {bmap[b]['reserve_band_high_chf_m']:.2f} M)"
        for b in fig["tier_groups"]["step_down"]
    )

    book_table_lines = [
        "| Book ID | Gross Intraday Draw (CHF M) | Effective Offset (%) | Net VM Draw (CHF M) | Stressed Haircut Gap (CHF M) | 2027 Stress Reserve (CHF M) | Honest Band (CHF M) | Renewal Tier |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in fig["book_rows"]:
        book_table_lines.append(
            f"| {r['book_id']} | {r['gross_intraday_draw_2027_chf_m']:.2f} | {r['effective_offset_2027_pct']:.2f}% | "
            f"{r['net_vm_draw_2027_chf_m']:.2f} | {r['stressed_haircut_gap_2027_chf_m']:.2f} | "
            f"{r['stress_reserve_2027_chf_m']:.2f} | {r['reserve_band_low_chf_m']:.2f} to {r['reserve_band_high_chf_m']:.2f} | "
            f"{r['renewal_tier']} |"
        )
    book_table = "\n".join(book_table_lines)

    wm = fig["writeup_metrics"]

    txt = f"""## Final Recommendation

For the 2027 syndicate liquidity facility renewal under Policy LCT-LR-2027 (as of {fig['as_of']}), Limmat Clearing & Treasury AG requires a **Total Pool 2027 5-Day ES95 Stress Liquidity Reserve of CHF {fig['pool_total_reserve_chf_m']:.2f} M** (honest estimation band CHF {fig['total_band'][0]:.2f} M to {fig['total_band'][1]:.2f} M), composed of **CHF {fig['pool_net_vm_draw_chf_m']:.2f} M** in book-summed net intraday variation-margin draw (sum of book-level `D_gross * (1 - theta_b)` across CHF {fig['c1_intraday_draw_2027_chf_m']:.2f} M gross intraday draw, representing a {wm['draw_weighted_offset_pct']:.2f}% draw-weighted effective reduction alongside the {fig['c3_cross_margin_offset_pct']:.2f}% Policy Section 2.3 schedule-weighted omnibus cross-margin offset) plus **CHF {fig['c2_haircut_gap_2027_chf_m']:.2f} M** in stressed wrong-way collateral haircut gap at V=44.0.

Assigned 2027 credit-line facility dispositions across the six client clearing books:

- **Expand Credit Line (>= CHF 60.0 M):** {expand_str} (Expand-tier subtotal: **CHF {fig['expand_tier_reserve_chf_m']:.2f} M**, band CHF {fig['expand_band'][0]:.2f} M to {fig['expand_band'][1]:.2f} M).
- **Maintain / Renew (CHF 35.0 M to < 60.0 M):** {renew_str}.
- **Step Down (< CHF 35.0 M):** {step_str}.

This filing explicitly rejects three standard shortcut conclusions that fail 2026 native-unit out-of-regime falsification checks by {fal['cutoff']['composite']:.2f} times to {fal['over_all']['composite']:.2f} times:

1. **Direct face-value / EOD route (pool total CHF {rt['direct']['total_reserve']:.2f} M):** Reading 2026 EOD net settlements, 2026 peak weekly haircuts, and 2026 mean omnibus offsets misclassifies five of six books, placing every Expand book (NORD-EQ CHF {rt['direct']['members']['NORD-EQ']:.2f} M, ALPEN-IR CHF {rt['direct']['members']['ALPEN-IR']:.2f} M, JURA-CM CHF {rt['direct']['members']['JURA-CM']:.2f} M) into Step Down.
2. **Rigorous standard route (pool total CHF {rt['rigorous']['total_reserve']:.2f} M):** Fitting constant-rate intraday stock-flow (kappa=0), standalone-issuer haircut OLS, and linear-encumbrance offset OLS still drops all three Expand books below CHF 60.0 M (NORD-EQ CHF {rt['rigorous']['members']['NORD-EQ']:.2f} M, ALPEN-IR CHF {rt['rigorous']['members']['ALPEN-IR']:.2f} M, JURA-CM CHF {rt['rigorous']['members']['JURA-CM']:.2f} M) and misplaces SUD-CR and RHEIN-FX into Step Down.
3. **Full-stress over-correction / generous route (pool total CHF {rt['generous']['total_reserve']:.2f} M):** Assuming zero intraday client-wire clearance, uniform worst-case wrong-way haircuts, or collapsed omnibus relief across all books erroneously pushes Renew books RHEIN-FX (CHF {rt['generous']['members']['RHEIN-FX']:.2f} M) and SUD-CR (CHF {rt['generous']['members']['SUD-CR']:.2f} M) above CHF 60.0 M and pushes Step-Down book AARE-HY (CHF {rt['generous']['members']['AARE-HY']:.2f} M) above CHF 35.0 M.

## Supplementary Questions

1. **Book-Level 2027 5-Day ES95 Stress Liquidity Reserves, Honest Estimation Bands, and Facility Renewal Tiers:** What is each clearing book's 2027 reserve breakdown (`D_gross`, `theta_eff`, `Net VM Draw`, `H_stress`, total `R_b`), honest uncertainty range, and renewal classification under Policy LCT-LR-2027?

{book_table}

2. **Pool-Level 2027 Liquidity Facility Totals and Expand-Tier Sizing:** What are the combined 2027 pool totals across all six books and for the Expand-tier cohort?
   - **Total Pool 2027 Stress Liquidity Reserve:** CHF {fig['pool_total_reserve_chf_m']:.2f} M (honest band CHF {fig['total_band'][0]:.2f} M to {fig['total_band'][1]:.2f} M).
   - **Expand-Tier Reserve Subtotal (ALPEN-IR, JURA-CM, NORD-EQ):** CHF {fig['expand_tier_reserve_chf_m']:.2f} M (honest band CHF {fig['expand_band'][0]:.2f} M to {fig['expand_band'][1]:.2f} M).
   - **Pool Net Intraday VM Draw (post cross-margin offset):** CHF {fig['pool_net_vm_draw_chf_m']:.2f} M (honest band CHF {fig['net_vm_band'][0]:.2f} M to {fig['net_vm_band'][1]:.2f} M).

3. **Out-of-Regime 2026 Model Validation and Sensitivity Across Honest Variants:** How do the three calibrated stress models perform on 2026 native-unit out-of-regime falsification checks (F1-F3) relative to rival routes, and does the 6-book renewal call hold across estimation variants and +/-20% parameter perturbations?
   - **F1 (High-volatility 15:00 snapshot RMSE):** Validated nonlinear stock-flow achieves **{fal['golden']['f1_chf_m']:.3f} CHF M** vs direct EOD ({fal['direct']['f1_chf_m']:.3f} CHF M), constant-rate rigorous ({fal['rigorous']['f1_chf_m']:.3f} CHF M), snapshot-max cutoff ({fal['cutoff']['f1_chf_m']:.3f} CHF M), and zero-clearance over-correction ({fal['over_all']['f1_chf_m']:.3f} CHF M).
   - **F2 (2026 mini-stress high-wrong-way bond haircut RMSE):** Validated multi-hop parent convex model achieves **{fal['golden']['f2_pp']:.3f} pp** vs direct 2026 peak ({fal['direct']['f2_pp']:.3f} pp), standalone-issuer rigorous ({fal['rigorous']['f2_pp']:.3f} pp), linear-parent cutoff ({fal['cutoff']['f2_pp']:.3f} pp), and uniform worst-case ({fal['over_all']['f2_pp']:.3f} pp).
   - **F3 (2026 tight-headroom / high-demand omnibus offset RMSE):** Validated hyperbolic headroom saturation achieves **{fal['golden']['f3_pp']:.3f} pp** vs direct full-year mean ({fal['direct']['f3_pp']:.3f} pp), linear-encumbrance rigorous ({fal['rigorous']['f3_pp']:.3f} pp), delivery-day mean cutoff ({fal['cutoff']['f3_pp']:.3f} pp), and zero-offset over-correction ({fal['over_all']['f3_pp']:.3f} pp).
   - **Composite Falsification Index & Forcing:** Validated composite = **{fal['golden']['composite']:.2f} times** vs cutoff ({fal['cutoff']['composite']:.2f} times), direct ({fal['direct']['composite']:.2f} times), rigorous ({fal['rigorous']['composite']:.2f} times), and over-correction ({fal['over_all']['composite']:.2f} times). All {wm['variant_count']} blind estimation variants and all {wm['perturbation_count']} independent +/-{wm['perturbation_pct']}% perturbations preserve the exact 6-book renewal classification.

## Critical Components

1. **Pool 2027 Gross 5-Day ES95 Intraday Variation-Margin Draw (C1):** **CHF {fig['c1_intraday_draw_2027_chf_m']:.2f} M** (honest band CHF {fig['c1_band'][0]:.2f} M to {fig['c1_band'][1]:.2f} M), reported in `limmat_facility_renewal_model_2027.xlsx` (`Executive_Summary`, `Book_Reserves_2027`, and `S1_Intraday_StockFlow`) and summed from `limmat_liquidity_reserve_forecast_2027.csv`. Dropping volatility-congested stock-flow dynamics alone drops C1 to CHF {rt['S1_lost']['c1']:.2f} M and flips NORD-EQ from Expand (CHF {bmap['NORD-EQ']['stress_reserve_2027_chf_m']:.2f} M) to Maintain/Renew (CHF {rt['S1_lost']['members']['NORD-EQ']:.2f} M).
2. **Pool 2027 Stressed Wrong-Way Collateral Haircut Gap at V=44.0 (C2):** **CHF {fig['c2_haircut_gap_2027_chf_m']:.2f} M** (honest band CHF {fig['c2_band'][0]:.2f} M to {fig['c2_band'][1]:.2f} M), reported in `limmat_facility_renewal_model_2027.xlsx` (`Executive_Summary`, `Book_Reserves_2027`, and `S2_WrongWay_Haircuts`) and summed from `limmat_liquidity_reserve_forecast_2027.csv`. Dropping multi-hop ultimate-parent wrong-way convexity alone drops C2 to CHF {rt['S2_lost']['c2']:.2f} M and flips ALPEN-IR from Expand (CHF {bmap['ALPEN-IR']['stress_reserve_2027_chf_m']:.2f} M) to Maintain/Renew (CHF {rt['S2_lost']['members']['ALPEN-IR']:.2f} M).
3. **2027 Delivery-Window Schedule-Weighted Effective Omnibus Cross-Margin Offset (C3):** **{fig['c3_cross_margin_offset_pct']:.2f}%** (honest band {fig['c3_band'][0]:.2f}% to {fig['c3_band'][1]:.2f}%), reported in `limmat_facility_renewal_model_2027.xlsx` (`Executive_Summary`, `Book_Reserves_2027`, and `S3_Omnibus_Offset`). Dropping hyperbolic delivery-encumbrance saturation alone raises C3 to {rt['S3_lost']['c3']:.2f}% and flips JURA-CM from Expand (CHF {bmap['JURA-CM']['stress_reserve_2027_chf_m']:.2f} M) to Maintain/Renew (CHF {rt['S3_lost']['members']['JURA-CM']:.2f} M).

## Step-by-Step

### Step 1: Multi-System Clearing Register Conformance (R1)
1. **Sub-Account & Currency Harmonization:** Parse all {ps['hourly_call_rows']:,} hourly clearing rows in `hourly_ccp_calls_2026.csv` (normalizing both `DD.MM.YYYY` Q1 dates and ISO `YYYY-MM-DD` Q2-Q4 dates), map legacy `ACCT-` sub-account codes to active clearing books via `clearing_subaccount_crosswalk.csv` ({ps['active_subaccounts']} active sub-accounts across 6 books), and divide the {ps['chf_k_converted_rows']:,} `CHF_K` rows by 1,000 to express every hourly variation-margin call and mark-to-market return notice in CHF millions. Reconcile daily net totals against `eod_margin_settlements_2026.csv` across all {ps['trading_days']} trading days.
2. **Collateral & Guarantee Hierarchy Resolution:** Filter `collateral_pledge_inventory_2026.csv` to active `2026-12-31` records (removing {ps['superseded_pledge_rows']} superseded Q3 draft rows to leave {ps['active_bonds']} active ISINs). Traverse `entity_guarantee_hierarchy.csv` using records active on `2026-12-31` (excluding {ps['expired_hierarchy_rows']} pre-M&A expired guarantee links) across 1 to 3 hops to resolve every issuing SPV/subsidiary to its ultimate parent guarantor (`ULT-01` to `ULT-24`). Join ultimate-parent consolidated leverage from `guarantor_financials_2026.csv` and compute each bond's book-to-ultimate-parent macro risk-factor cosine alignment clipped to `[0, 1]` from `guarantor_factor_betas_2026.csv`.
3. **Omnibus Pool Headroom & 2027 Delivery Calendar:** Aggregate the {ps['daily_lot_rows']:,} daily lot rows in `collateral_allocation_lots_2026.csv` to confirm daily `Encumbered + Free = CHF 240.0 M` across all 252 trading days. Sweep calendar-year 2027 windows in `exchange_delivery_calendar_2026_2027.csv` to identify the peak concurrent delivery/IMM/auction encumbrance of **CHF {ps['peak_encumbrance_2027_chf_m']:.2f} M** on {ps['peak_encumbrance_date_2027']} (leaving 2027 free omnibus headroom `H_avail = CHF {ps['h_avail_2027_chf_m']:.2f} M`). Exclude unlabelled non-policy files (`basel_rwa_capital_summary_2026.xlsx`, `swift_wire_ack_latency_2026.csv`, `clearing_venue_fee_schedule_2026.pdf`).

### Step 2: Volatility-Congested Intraday Stock-Flow Reconstruction (R2 / S1 -> C1)
1. **Why EOD and Constant-Rate Models Fail:** Reading `eod_margin_settlements_2026.csv` nets out midday call surges that reverse by 17:00 CET (`F1 = {fal['direct']['f1_chf_m']:.3f} CHF M`). Fitting a constant-rate hourly stock-flow model (`kappa = 0`) to `treasury_pool_snapshots_2026.csv` fits calm days well but severely under-predicts 15:00 uncollected balances during high-volatility stress days (`F1 = {fal['rigorous']['f1_chf_m']:.3f} CHF M`, {wm['f1_rig_ratio']:.1f} times worse than validated).
2. **Blind Profile-NLS Estimation:** Fit the nonlinear volatility-congested hourly queue `U[d,h] = max(0, (1 - alpha[b,d]) * U[d,h-1] + C_pos[b,d,h] - gamma_b * C_neg[b,d,h])` with `alpha[b,d] = alpha0_b / (1 + kappa_b * (V_d / V_med)^p)` directly against the 11:00 and 15:00 CET snapshots across all 252 days (using coarse-to-fine profile-NLS grid over shared exponent `p`), recovering `p = {s1p['NORD-EQ']['p']:.3f}` and per-book `(alpha0, kappa, gamma)` (e.g., NORD-EQ `alpha0 = {s1p['NORD-EQ']['alpha0']:.4f}`, `kappa = {s1p['NORD-EQ']['kappa']:.4f}`, `gamma = {s1p['NORD-EQ']['gamma']:.4f}`), slashing high-volatility F1 RMSE to **{fal['golden']['f1_chf_m']:.3f} CHF M**.
3. **2027 Projection & ES95:** Apply each book's 2027 notional multiplier (`clearing_schedule_2027.xlsx`) to hourly cash flows and the 2027 volatility scaling (`1.18` ratio) strictly to daily `vol_index` per Policy Section 2.1, compute daily 8-hour intraday peak balances `max_h U_2027`, and average the worst 13 of 248 rolling 5-day sums. Pool Gross Intraday Draw **C1 = CHF {fig['c1_intraday_draw_2027_chf_m']:.2f} M** (NORD-EQ CHF {bmap['NORD-EQ']['gross_intraday_draw_2027_chf_m']:.2f} M, JURA-CM CHF {bmap['JURA-CM']['gross_intraday_draw_2027_chf_m']:.2f} M, SUD-CR CHF {bmap['SUD-CR']['gross_intraday_draw_2027_chf_m']:.2f} M, RHEIN-FX CHF {bmap['RHEIN-FX']['gross_intraday_draw_2027_chf_m']:.2f} M, ALPEN-IR CHF {bmap['ALPEN-IR']['gross_intraday_draw_2027_chf_m']:.2f} M, AARE-HY CHF {bmap['AARE-HY']['gross_intraday_draw_2027_chf_m']:.2f} M).

### Step 3: Ultimate-Parent Wrong-Way Collateral Haircut Convexity (R3 / S2 -> C2)
1. **Why Standalone & Linear Models Fail:** Issuing covered-bond SPVs carry benign standalone leverage and ratings, so standalone-issuer OLS fails 2026 mini-stress high-wrong-way residuals by {wm['f2_rig_ratio']:.1f} times (`F2 = {fal['rigorous']['f2_pp']:.3f} pp`). Even resolving ultimate parents with a linear-in-volatility regression omits both stress convexity and book-parent factor alignment (`F2 = {fal['cutoff']['f2_pp']:.3f} pp`, dropping ALPEN-IR to CHF {rt['ofs_S2']['members']['ALPEN-IR']:.2f} M).
2. **Blind Convex NLS Fit:** Fit `dh[i,w] = b_dur * dur_i * (V_w - 14)/30 + (b_lev * Lev_ult + b_ww * rho_{{b,ult}} * Lev_ult) * ((V_w - v0)/10)^q` across all {ps['weekly_haircut_rows']:,} bond-week observations in `collateral_haircut_history_2026.csv`, recovering `b_dur = {s2p['b_dur']:.4f}`, `b_lev = {s2p['b_lev']:.4f}`, `b_ww = {s2p['b_ww']:.4f}`, `q = {s2p['q']:.4f}`, `v0 = {s2p['v0']:.4f}` and cutting F2 RMSE to **{fal['golden']['f2_pp']:.3f} pp**.
3. **2027 Stress Evaluation at V=44.0:** Evaluate `MV_2027 * dh(V=44.0) / 100` across all 288 ISINs per Policy Section 2.2. Pool Stressed Haircut Gap **C2 = CHF {fig['c2_haircut_gap_2027_chf_m']:.2f} M** (ALPEN-IR CHF {bmap['ALPEN-IR']['stressed_haircut_gap_2027_chf_m']:.2f} M, SUD-CR CHF {bmap['SUD-CR']['stressed_haircut_gap_2027_chf_m']:.2f} M, JURA-CM CHF {bmap['JURA-CM']['stressed_haircut_gap_2027_chf_m']:.2f} M, RHEIN-FX CHF {bmap['RHEIN-FX']['stressed_haircut_gap_2027_chf_m']:.2f} M, NORD-EQ CHF {bmap['NORD-EQ']['stressed_haircut_gap_2027_chf_m']:.2f} M, AARE-HY CHF {bmap['AARE-HY']['stressed_haircut_gap_2027_chf_m']:.2f} M).

### Step 4: Omnibus Cross-Margin Delivery-Encumbrance Saturation (R4 / S3 -> C3)
1. **Why Averages & Linear Dummies Fail:** 2026 full-year means (`F3 = {fal['direct']['f3_pp']:.3f} pp`), 2026 delivery-day averages (`F3 = {fal['cutoff']['f3_pp']:.3f} pp`), and linear-encumbrance OLS (`F3 = {fal['rigorous']['f3_pp']:.3f} pp`) miss multiplicative contention when free pool headroom shrinks simultaneously with surging stress VM demand.
2. **Blind Michaelis-Menten Fit:** Fit `theta[b,d] = theta_max_b * H_avail_d / (H_avail_d + psi_b * L[b,d])` per book on `omnibus_offset_history_2026.csv` paired with daily lot headroom `H_avail_d` (e.g., JURA-CM `theta_max = {s3p['JURA-CM']['theta_max']:.4f}`, `psi = {s3p['JURA-CM']['psi']:.4f}`), reducing F3 tight-headroom RMSE to **{fal['golden']['f3_pp']:.3f} pp**.
3. **2027 Peak Overlap Projection:** Evaluate at `H_avail_2027 = CHF {ps['h_avail_2027_chf_m']:.2f} M` and each book's 2027 stress VM demand from `clearing_schedule_2027.xlsx`. JURA-CM's offset drops to **{bmap['JURA-CM']['effective_offset_2027_pct']:.2f}%** while the remaining five books retain {wm['other_offset_min_pct']:.2f}% to {wm['other_offset_max_pct']:.2f}%. Fixed schedule-weighted average **C3 = {fig['c3_cross_margin_offset_pct']:.2f}%**.

### Step 5: Reserve Synthesis, Falsification, and Why No Rival Conclusion Survives (R5-R8)
Combining `R_b = D_{{b,gross,2027}} * (1 - theta_{{b,eff,2027}}) + H_{{b,stress,2027}}` yields **Total Pool Reserve CHF {fig['pool_total_reserve_chf_m']:.2f} M** and **Expand-Tier Subtotal CHF {fig['expand_tier_reserve_chf_m']:.2f} M** across ALPEN-IR (CHF {bmap['ALPEN-IR']['stress_reserve_2027_chf_m']:.2f} M), JURA-CM (CHF {bmap['JURA-CM']['stress_reserve_2027_chf_m']:.2f} M), and NORD-EQ (CHF {bmap['NORD-EQ']['stress_reserve_2027_chf_m']:.2f} M). Every book sits at least CHF {wm['min_boundary_margin']:.2f} M away from its nearest policy boundary (35.0 M or 60.0 M), all {wm['variant_count']} honest estimation variants and all {wm['perturbation_count']} independent +/-{wm['perturbation_pct']}% perturbations file the exact same six-book tier classification, and every alternative shortcut or over-correction fails native-unit 2026 falsification residuals by {fal['cutoff']['composite']:.2f} times to {fal['over_all']['composite']:.2f} times.
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt.strip() + "\n")
