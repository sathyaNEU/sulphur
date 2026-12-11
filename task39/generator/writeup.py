#!/usr/bin/env python3
"""task39/generator/writeup.py: Emit task39/submission.md directly from generator/figures.json
in exact 2026-12-07 paste order (Tags, Final Recommendation, How is each model stumped? once
runs/run1.md is saved, Supplementary Questions, Step-by-Step with Independent step 1..3 + Combine,
Alternative Answers / Paths). Zero markdown tables, zero em/en dashes, zero Combine EUR M totals
in Final Recommendation, zero cross-step citations.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

BOOKS = WD.BOOKS
GF = WD.GOLDEN_FILES


def _band(b):
    return f"{b[0]:.2f} to {b[1]:.2f}"


def _var_map(fig, step_name):
    return {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == step_name}


def _norm_ws(s):
    return re.sub(r"\s+", " ", s.replace("\u2019", "'").replace("\u2018", "'")).strip()


def _parse_run1_table(run1_text):
    """Extract Response 1's reported Ch1, Ch2 external, Ch3 placements/net, and total EUR M per book from runs/run1.md."""
    out = {}
    pat = re.compile(
        r"^(ARN-GELD|EHV-BRAB|GRO-NOOR|MST-LIMB|RTM-RIJN|UTR-MIDD|ZWO-OVER)\t"
        r"(-?[0-9]+\.[0-9]+)\t"
        r"[^\t]*=\s*(-?[0-9]+\.[0-9]+)\t"
        r"[^\t]*-\s*([0-9]+\.[0-9]+)\s*=\s*(-?[0-9]+\.[0-9]+)\t"
        r"(-?[0-9]+\.[0-9]+)\t",
        re.M,
    )
    for m in pat.finditer(run1_text):
        out[m.group(1)] = {
            "ch1": float(m.group(2)),
            "ch2": float(m.group(3)),
            "ch3_ret": float(m.group(4)),
            "ch3": float(m.group(5)),
            "tot": float(m.group(6)),
        }
    assert set(out.keys()) == set(BOOKS), f"Missing books in runs/run1.md table: {set(BOOKS) - set(out.keys())}"
    return out


def build_stump_block(fig, task_dir):
    """Emit ## How is each model stumped? directly from runs/run1.md + figures.json with verbatim quote assertions."""
    run1_path = os.path.join(task_dir, "runs", "run1.md")
    if not os.path.exists(run1_path):
        return []
    raw_run1 = open(run1_path, "r", encoding="utf-8").read()
    norm_run1 = _norm_ws(raw_run1)
    r1_tbl = _parse_run1_table(raw_run1)

    quotes = {
        "call": "Pre-fund EUR 100.0 million of standby covered-bond Level-1 HQLA: 4 discrete EUR 25 million tranches, allocated RTM-RIJN 2 (EUR 50.0m) and UTR-MIDD 2 (EUR 50.0m); the other five books receive 0.",
        "ch1_fit": "fitted daily net outflow in EUR millions on a constant, CDS 5Y, Euribor-OIS, month-turn indicator and one lag of outflow (OLS; n = 1,249 per series)",
        "ch1_sens": "wholesale sensitivity 30-day cumulative RMSE 0.7687 all desks, 0.7662 municipal-only, 0.7644 desk-sum versus about 0.765 base",
        "ch1_excl": "excluded from the regional channels because the desks are not the three standard funding channels",
        "ch2_dep": "fitted each book separately on weekly proportional change in balance (\u0394D/D) with a constant, corporate stress index, payroll-cycle index and quarter-end indicator",
        "ch2_rcf": "pooled weekly gross drawdown as a fraction of opening available headroom on stress plus book fixed effects",
        "ch2_gro": "This yields GRO-NOOR -1.62 (net inflow: deposits +6.996, draws 5.371) and large outflows where renewed headroom is ample (UTR 52.82, RTM 44.72).",
        "ch2_rat": "on GRO-NOOR deposits are projected to grow and facility headroom is only 24.0m, so it is a net inflow, not a large outflow.",
        "ch3_fit": "existing-client rate = existing-client placements/active book; one-month-ahead OLS on maturity-principal share + stress + spread in percentage points + prior-month rate + book fixed effects",
        "ch3_weak": "placements 3.032 versus 2.838 all, 2.232 versus 2.242 late - the weakest component, disclosed rather than smoothed.",
        "ch3_stop": "No customer-level January placement schedule exists; rate \u00d7 active book is a forecast.",
    }
    for key, q in quotes.items():
        assert _norm_ws(q) in norm_run1, f"Verbatim quote '{key}' not found in {run1_path}: {q}"

    g1, g2, g3 = fig["step1_golden"], fig["step2_golden"], fig["step3_golden"]
    b1, b2, b3 = fig["step1_bands"], fig["step2_bands"], fig["step3_bands"]
    d1, d2, d3 = fig["step1_diag"], fig["step2_diag"], fig["step3_diag"]
    p2 = fig["step2_params"]
    bd3 = fig["step3_book_details"]
    r1 = fig["r1_controls"]
    rt = fig["routes"]
    fal = fig["falsification"]

    max_book_t = max(
        v
        for row in d1["fwd_lag3_t_grid"].values()
        for v in row.values()
    )
    phi_min = min(p2[b]["phi"] for b in BOOKS)
    phi_max = max(p2[b]["phi"] for b in BOOKS)
    del_min = min(p2[b]["delta"] for b in BOOKS)
    del_max = max(p2[b]["delta"] for b in BOOKS)

    return [
        "## How is each model stumped?",
        "",
        "### Independent step 1: January 2027 30-day severe-stress sight-deposit net outflow by regional book",
        "",
        (
            f"**Where it fails:** Response 1 missed Independent step 1 completely, landing 0 of 7 regional books inside "
            f"admissible bands and misstating the 2027 funding call (\"{quotes['call']}\"). Instead of modeling cross-desk "
            f"lagged contagion from national wholesale sweeps, Response 1 \"{quotes['ch1_fit']}\" after checking only "
            f"non-lagged wholesale sensitivity (\"{quotes['ch1_sens']}\") and stating that wholesale sweeps were "
            f"\"{quotes['ch1_excl']}\". This own-pod AR(1) shortcut understates EHV-BRAB at {r1_tbl['EHV-BRAB']['ch1']:.2f} "
            f"EUR M (golden {g1['EHV-BRAB']:.2f}, band {_band(b1['EHV-BRAB'])}), ARN-GELD at {r1_tbl['ARN-GELD']['ch1']:.2f} "
            f"EUR M (golden {g1['ARN-GELD']:.2f}, band {_band(b1['ARN-GELD'])}), GRO-NOOR at {r1_tbl['GRO-NOOR']['ch1']:.2f} "
            f"EUR M (golden {g1['GRO-NOOR']:.2f}, band {_band(b1['GRO-NOOR'])}), and MST-LIMB at "
            f"{r1_tbl['MST-LIMB']['ch1']:.2f} EUR M (golden {g1['MST-LIMB']:.2f}, band {_band(b1['MST-LIMB'])}), while "
            f"overstating RTM-RIJN at {r1_tbl['RTM-RIJN']['ch1']:.2f} EUR M (golden {g1['RTM-RIJN']:.2f}, band "
            f"{_band(b1['RTM-RIJN'])}), UTR-MIDD at {r1_tbl['UTR-MIDD']['ch1']:.2f} EUR M (golden {g1['UTR-MIDD']:.2f}, "
            f"band {_band(b1['UTR-MIDD'])}), and ZWO-OVER at {r1_tbl['ZWO-OVER']['ch1']:.2f} EUR M (golden "
            f"{g1['ZWO-OVER']:.2f}, band {_band(b1['ZWO-OVER'])})."
        ),
        "",
        (
            f"**Why it's fair:** Both daily archives (regional_sight_deposit_daily_2022_2026.csv and "
            f"wholesale_anchor_sweeps_daily_2022_2026.csv) align cleanly on {fig['archive_meta']['hist_bdays']:,} shared "
            f"business dates across 2022 to 2026, and alco_stress_scenario_2027.csv supplies the full 30-business-day "
            f"January 2027 stress path for all six wholesale desks alongside CDS and Euribor-OIS. The lagged transmission "
            f"operates across all seven regional books ({d1['coupled_pairs_count']} coupled book-desk pairs with "
            f"book-level forward lag-3 Granger t-statistics from {d1['min_coupled_fwd_lag3_t']:.2f} to {max_book_t:.2f} "
            f"and pod-level t-statistics from {d1['pod_coupled_fwd_lag3_t_range'][0]:.2f} to "
            f"{d1['pod_coupled_fwd_lag3_t_range'][1]:.2f}), not on one planted subset. Under ALCO-LCR-2027 Section 4.1, "
            f"models must be selected by out-of-time forecast accuracy across closed 2022 to 2026 stress periods: adding "
            f"multi-day wholesale lags cuts 2026 burst F1 MAE from 0.8981 EUR M (Response 1 pod-level AR(1); "
            f"{fal['F1']['reflex']:.4f} book-level) to {fal['F1']['golden']:.4f} EUR M and cuts RMSE across Response 1's "
            f"own eight expanding stress windows by 31% (0.5310 Ridge / 0.5191 OLS vs 0.7653 base)."
        ),
        "",
        (
            f"**Why it takes reasoning:** Same-day residual correlation between sight pods and wholesale desks is near "
            f"zero (max |r| = {d1['max_same_day_abs_r']:.4f}) and reverse lag-3 correlation is flat (max |r| = "
            f"{d1['max_rev_lag3_abs_r']:.4f}), so a standard contemporaneous regression check confirms omitting wholesale "
            f"sweeps. Even once an analyst knows that wholesale sweeps propagate into sight deposits over business-day "
            f"lags 2 to 5, the obvious one-step fix of adding pooled total wholesale sweeps across lags 1 to 6 still fails "
            f"5 of 7 bands (EHV-BRAB {rt['ofs_S1']['ch1']['EHV-BRAB']:.2f}, ARN-GELD {rt['ofs_S1']['ch1']['ARN-GELD']:.2f}, "
            f"RTM-RIJN {rt['ofs_S1']['ch1']['RTM-RIJN']:.2f}, UTR-MIDD {rt['ofs_S1']['ch1']['UTR-MIDD']:.2f}, ZWO-OVER "
            f"{rt['ofs_S1']['ch1']['ZWO-OVER']:.2f} EUR M), files a wrong {rt['ofs_S1']['total_tranches']}-tranche "
            f"(EUR {rt['ofs_S1']['total_funding_eur_m']:.0f}M) call, and is refuted by F1 burst MAE "
            f"({fal['F1']['ofs_S1']:.4f} vs {fal['F1']['golden']:.4f} EUR M). Getting Step 1 right requires stripping own "
            f"AR(1) and macro effects, identifying the unlabelled vertical desk-to-book impulse matrix across six desks "
            f"and lags 1 to 6, and propagating the 30-day January 2027 scenario recursively from closing December 2026 sweeps."
        ),
        "",
        "### Independent step 2: January 2027 30-day severe-stress combined corporate operational and RCF external cash outflow by regional book",
        "",
        (
            f"**Where it fails:** Response 1 missed Independent step 2 completely, landing 0 of 7 regional books inside "
            f"admissible bands. Response 1 \"{quotes['ch2_dep']}\" and separately \"{quotes['ch2_rcf']}\", then subtracted "
            f"the two uncoupled paths via dU - dD. Because GRO-NOOR historically held large RCF headroom whose stress "
            f"drawdowns parked temporarily inside operational accounts, the uncoupled deposit regression picked up a "
            f"positive stress slope (+0.00250) and projected deposit inflows of +7.00 EUR M during severe stress even "
            f"after GRO-NOOR's renewed headroom fell to {p2['GRO-NOOR']['h0_dec26']:.1f} EUR M: \"{quotes['ch2_gro']}\" "
            f"Response 1 rationalized the sign flip (\"{quotes['ch2_rat']}\") and filed GRO-NOOR "
            f"{r1_tbl['GRO-NOOR']['ch2']:.2f} EUR M (golden {g2['GRO-NOOR']:.2f}, band {_band(b2['GRO-NOOR'])}), UTR-MIDD "
            f"{r1_tbl['UTR-MIDD']['ch2']:.2f} EUR M (golden {g2['UTR-MIDD']:.2f}, band {_band(b2['UTR-MIDD'])}), RTM-RIJN "
            f"{r1_tbl['RTM-RIJN']['ch2']:.2f} EUR M (golden {g2['RTM-RIJN']:.2f}, band {_band(b2['RTM-RIJN'])}), EHV-BRAB "
            f"{r1_tbl['EHV-BRAB']['ch2']:.2f} EUR M (golden {g2['EHV-BRAB']:.2f}, band {_band(b2['EHV-BRAB'])}), MST-LIMB "
            f"{r1_tbl['MST-LIMB']['ch2']:.2f} EUR M (golden {g2['MST-LIMB']:.2f}, band {_band(b2['MST-LIMB'])}), ARN-GELD "
            f"{r1_tbl['ARN-GELD']['ch2']:.2f} EUR M (golden {g2['ARN-GELD']:.2f}, band {_band(b2['ARN-GELD'])}), and "
            f"ZWO-OVER {r1_tbl['ZWO-OVER']['ch2']:.2f} EUR M (golden {g2['ZWO-OVER']:.2f}, band {_band(b2['ZWO-OVER'])})."
        ),
        "",
        (
            f"**Why it's fair:** corp_operational_accounts_legacy_2022_2024.csv, corp_operational_accounts_sap_2025_2026.csv, "
            f"corp_rcf_utilisation_weekly_2022_2026.csv, and corp_balance_sheet_dec2026.csv align across all "
            f"{r1['corp_op_unique_book_weeks']:,} book-weeks and all seven regional books, and ALCO-LCR-2027 Section 3.2 "
            f"explicitly defines Channel 2 as consolidated external cash outflow (ExternalOutflow = dU - dD) from the "
            f"renewed 31 December 2026 balance sheet. In every regional book, operational deposit balances jump "
            f"contemporaneously with large RCF draws (phi = {phi_min:.3f} to {phi_max:.3f}) and burn off externally over "
            f"subsequent calm weeks (delta = {del_min:.2f} to {del_max:.2f}). Under Section 4.1 out-of-time testing, the "
            f"coupled stock-flow reservoir cuts calm-week post-RCF-surge burn-off MAE (F2) from 1.8125 EUR M (Response 1; "
            f"{fal['F2']['reflex']:.4f} baseline separate models) to {fal['F2']['golden']:.4f} EUR M and halves "
            f"external-flow RMSE across Response 1's own five expanding stress episodes (2.6658 vs 5.4155 EUR M all "
            f"episodes; 2.0851 vs 2.9404 late)."
        ),
        "",
        (
            f"**Why it takes reasoning:** Separate operational-deposit and RCF regressions achieve high in-file R-squared "
            f"({d2['sep_dep_r2_range'][0]:.3f} to {d2['sep_dep_r2_range'][1]:.3f} operational; "
            f"{d2['sep_rcf_r2_range'][0]:.3f} to {d2['sep_rcf_r2_range'][1]:.3f} RCF) because historical headroom shifted "
            f"only late in 2026. Even once an analyst recognizes balance-sheet draw-and-park coupling, the obvious "
            f"one-step repair of regressing historical net external outflow (dU - dD) directly on stress still misses all "
            f"7 regional bands (GRO-NOOR {rt['ofs_S2']['ch2']['GRO-NOOR']:.2f}, UTR-MIDD "
            f"{rt['ofs_S2']['ch2']['UTR-MIDD']:.2f}, RTM-RIJN {rt['ofs_S2']['ch2']['RTM-RIJN']:.2f}, ARN-GELD "
            f"{rt['ofs_S2']['ch2']['ARN-GELD']:.2f} EUR M), misallocates ARN-GELD to 2 tranches and UTR-MIDD to 0 "
            f"tranches, and is refuted by F2 calm-week burn-off MAE ({fal['F2']['ofs_S2']:.4f} vs "
            f"{fal['F2']['golden']:.4f} EUR M). Solving Step 2 requires deconvolving unobserved parked loan proceeds from "
            f"core operational deposits (via profile-OLS state space or a 6-to-8-week finite distributed lag) and "
            f"propagating stock-flow conservation forward through each book's renewed 31 December 2026 RCF headroom cap."
        ),
        "",
        "### Independent step 3: January 2027 30-day severe-stress retail fixed-term deposit net outflow by regional book",
        "",
        (
            f"**Where it fails:** Response 1 missed Independent step 3 completely, landing 0 of 7 regional books inside "
            f"admissible bands. Although Response 1 deduplicated all {r1['retail_events_unique']:,} customer-level rows in "
            f"retail_term_lifecycle_events_2022_2026.csv to reconcile them against "
            f"retail_term_monthly_book_summary_2022_2026.csv, it discarded customer-level spell tracking and modeled "
            f"placements solely on the monthly aggregate table: \"{quotes['ch3_fit']}\". Response 1's own verification "
            f"flagged that this aggregate placement equation failed even to beat a naive benchmark "
            f"(\"{quotes['ch3_weak']}\"), yet it stopped at \"{quotes['ch3_stop']}\" This overstated returning inflows in "
            f"depleted books and understated them in fresh-exit books, filing MST-LIMB {r1_tbl['MST-LIMB']['ch3']:.2f} "
            f"EUR M (golden {g3['MST-LIMB']:.2f}, band {_band(b3['MST-LIMB'])}; placements "
            f"{r1_tbl['MST-LIMB']['ch3_ret']:.2f} vs golden {bd3['MST-LIMB']['ret_inflow_gold_eur_m']:.2f}), GRO-NOOR "
            f"{r1_tbl['GRO-NOOR']['ch3']:.2f} EUR M (golden {g3['GRO-NOOR']:.2f}, band {_band(b3['GRO-NOOR'])}), EHV-BRAB "
            f"{r1_tbl['EHV-BRAB']['ch3']:.2f} EUR M (golden {g3['EHV-BRAB']:.2f}, band {_band(b3['EHV-BRAB'])}), ARN-GELD "
            f"{r1_tbl['ARN-GELD']['ch3']:.2f} EUR M (golden {g3['ARN-GELD']:.2f}, band {_band(b3['ARN-GELD'])}), RTM-RIJN "
            f"{r1_tbl['RTM-RIJN']['ch3']:.2f} EUR M (golden {g3['RTM-RIJN']:.2f}, band {_band(b3['RTM-RIJN'])}; placements "
            f"{r1_tbl['RTM-RIJN']['ch3_ret']:.2f} vs golden {bd3['RTM-RIJN']['ret_inflow_gold_eur_m']:.2f}), UTR-MIDD "
            f"{r1_tbl['UTR-MIDD']['ch3']:.2f} EUR M (golden {g3['UTR-MIDD']:.2f}, band {_band(b3['UTR-MIDD'])}), and "
            f"ZWO-OVER {r1_tbl['ZWO-OVER']['ch3']:.2f} EUR M (golden {g3['ZWO-OVER']:.2f}, band {_band(b3['ZWO-OVER'])})."
        ),
        "",
        (
            f"**Why it's fair:** retail_term_lifecycle_events_2022_2026.csv carries longitudinal customer_id, event_month, "
            f"and event_type across 60 months for all seven regional books, and ALCO-LCR-2027 Section 3.3 explicitly "
            f"defines Channel 3 inflows as January 2027 fixed-term placements by existing retail term customers onboarded "
            f"on or before 31 December 2026. Tracking exiting customers forward until re-entry shows across every regional "
            f"book that fresh exits (1 to 3 months since exit) return at {d3['recency_rate_ratio_1_3_vs_12_24'][0]:.2f}x "
            f"to {d3['recency_rate_ratio_1_3_vs_12_24'][1]:.2f}x the monthly rate of stale exits (12 to 24 months), and "
            f"Q4 2026 maturity waves left RTM-RIJN with {bd3['RTM-RIJN']['fresh_pool_1_3m_cnt']:,} fresh stopped customers "
            f"versus {bd3['MST-LIMB']['fresh_pool_1_3m_cnt']:,} in MST-LIMB. Under Section 4.1 out-of-time accuracy, the "
            f"stopped-pool recency hazard cuts 2026 Q4 held-out placement MAE (F3) from 1.7625 EUR M (Response 1; "
            f"{fal['F3']['reflex']:.4f} active-balance baseline) to {fal['F3']['golden']:.4f} EUR M and cuts expanding "
            f"2024 to 2026 monthly placement RMSE from 2.5474 to 0.9634 EUR M (1.1385 vs 2.4485 on high-stress months)."
        ),
        "",
        (
            f"**Why it takes reasoning:** Scaling existing-client placements against active book balances with "
            f"maturity-share and lag terms achieves a misleadingly high in-sample R-squared (0.872) while masking "
            f"cohort-age shifts across the off-balance-sheet exited pool. Even once told that returning placements come "
            f"from previously exited customers, the obvious one-step repair of fitting a flat return rate over all "
            f"ever-stopped customers still misses all 7 regional bands (MST-LIMB {rt['ofs_S3']['ch3']['MST-LIMB']:.2f}, "
            f"RTM-RIJN {rt['ofs_S3']['ch3']['RTM-RIJN']:.2f}, GRO-NOOR {rt['ofs_S3']['ch3']['GRO-NOOR']:.2f} EUR M), "
            f"files a wrong {rt['ofs_S3']['total_tranches']}-tranche (EUR {rt['ofs_S3']['total_funding_eur_m']:.0f}M) "
            f"call (GRO-NOOR:1, MST-LIMB:0, RTM-RIJN:2), and is refuted by F3 MAE ({fal['F3']['ofs_S3']:.4f} vs "
            f"{fal['F3']['golden']:.4f} EUR M) and the {d3['recency_rate_ratio_1_3_vs_12_24'][0]:.2f}x to "
            f"{d3['recency_rate_ratio_1_3_vs_12_24'][1]:.2f}x empirical recency ratio. Solving Step 3 requires "
            f"reconstructing right-censored customer exit-to-reentry spells across {r1['retail_events_unique']:,} events, "
            f"estimating a discrete-time recency-decaying return hazard (logit, probit, cloglog, or piecewise recency "
            f"bins), and integrating that hazard over each book's 31 December 2026 stopped cohort age distribution before "
            f"netting against gross maturity non-rollovers and early redemptions."
        ),
        "",
        (
            f"**Steps made by Response 1:** none of Independent step 1, Independent step 2, or Independent step 3 "
            f"(Response 1 completed only the Layer-1 archive conformance and APPROVED_2027 reserve controls cleanly, "
            f"filing 0 of 21 regional channel figures in band and misallocating all six open regional books). Rebuilding "
            f"Response 1's actual models in code confirms all three steps are strictly independent and individually "
            f"necessary: plugging Response 1's Channel 1 alone into golden Channels 2 and 3 drops EHV-BRAB to 1 tranche, "
            f"ARN-GELD to 0, and pushes RTM-RIJN to 2 (7 tranches / EUR 175M); plugging Response 1's Channel 2 alone into "
            f"golden Channels 1 and 3 flips GRO-NOOR to 0, UTR-MIDD to 2, and RTM-RIJN to 2 (misallocating EUR 100M); "
            f"plugging Response 1's Channel 3 alone into golden Channels 1 and 2 drops GRO-NOOR to 1 and MST-LIMB to 0 "
            f"(6 tranches / EUR 150M)."
        ),
        "",
    ]


def build_submission(fig):
    g1, g2, g3 = fig["step1_golden"], fig["step2_golden"], fig["step3_golden"]
    b1, b2, b3 = fig["step1_bands"], fig["step2_bands"], fig["step3_bands"]
    d1, d2, d3 = fig["step1_diag"], fig["step2_diag"], fig["step3_diag"]
    p2 = fig["step2_params"]
    bd3 = fig["step3_book_details"]
    r1 = fig["r1_controls"]
    rt = fig["routes"]
    fal = fig["falsification"]
    v1 = _var_map(fig, "step1")
    v2 = _var_map(fig, "step2")
    v3 = _var_map(fig, "step3")
    tot = rt["golden"]["total"]

    stump_lines = build_stump_block(fig, TASK_DIR)

    lines = [
        "## Tags",
        "",
        "Domain: Banking, Credit & Financial Risk",
        "Subdomain: Deposit & Liquidity Behaviour",
        "Analysis type: Forecasting & Predictive Modeling",
        "",
        "## Final Recommendation",
        "",
        (
            "Pre-fund eight standby EUR 25 million HQLA liquidity tranches (EUR 200 million total) across Rijnveld "
            "Spaar- en Handelsbank's regional deposit books for the January 2027 severe stress under ALCO-LCR-2027, "
            "allocating two tranches each to EHV-BRAB and GRO-NOOR, one tranche each to ARN-GELD, MST-LIMB, "
            "RTM-RIJN, and UTR-MIDD, and zero tranches to ZWO-OVER, rather than the under-funded five-tranche "
            "allocation produced by separate-file ALM shortcuts. "
            f"Projected 30-day severe-stress sight-deposit net outflow peaks in EHV-BRAB at {g1['EHV-BRAB']:.2f} EUR M "
            f"and ARN-GELD at {g1['ARN-GELD']:.2f} EUR M. "
            f"Projected 30-day severe-stress combined corporate operational and committed RCF external cash outflow "
            f"peaks in GRO-NOOR at {g2['GRO-NOOR']:.2f} EUR M, with UTR-MIDD at {g2['UTR-MIDD']:.2f} EUR M. "
            f"Projected 30-day severe-stress retail fixed-term deposit net outflow peaks in MST-LIMB at "
            f"{g3['MST-LIMB']:.2f} EUR M, while RTM-RIJN drops to {g3['RTM-RIJN']:.2f} EUR M."
        ),
        "",
    ] + stump_lines + [
        "## Supplementary Questions",
        "",
        f"### {GF['xlsx']}",
        "Multi-sheet liquidity stress workbook placing the eight-tranche regional funding schedule on Executive_Summary with live links to three channel calculation sheets, out-of-time archive accuracy checks, variant sensitivity, and rival route audits.",
        "",
        "1. Projected January 2027 30-day severe-stress sight-deposit net cash outflow (EUR millions) by regional book:",
        f"a. EHV-BRAB: {g1['EHV-BRAB']:.2f} EUR M (admissible band {_band(b1['EHV-BRAB'])} EUR M)",
        f"b. ARN-GELD: {g1['ARN-GELD']:.2f} EUR M (admissible band {_band(b1['ARN-GELD'])} EUR M)",
        f"c. GRO-NOOR: {g1['GRO-NOOR']:.2f} EUR M (admissible band {_band(b1['GRO-NOOR'])} EUR M)",
        f"d. MST-LIMB: {g1['MST-LIMB']:.2f} EUR M (admissible band {_band(b1['MST-LIMB'])} EUR M)",
        f"e. RTM-RIJN: {g1['RTM-RIJN']:.2f} EUR M (admissible band {_band(b1['RTM-RIJN'])} EUR M)",
        f"f. UTR-MIDD: {g1['UTR-MIDD']:.2f} EUR M (admissible band {_band(b1['UTR-MIDD'])} EUR M)",
        f"g. ZWO-OVER: {g1['ZWO-OVER']:.2f} EUR M (admissible band {_band(b1['ZWO-OVER'])} EUR M)",
        "",
        "2. Projected January 2027 30-day severe-stress combined corporate operational deposit and committed RCF external cash outflow (EUR millions) by regional book:",
        f"a. GRO-NOOR: {g2['GRO-NOOR']:.2f} EUR M (admissible band {_band(b2['GRO-NOOR'])} EUR M)",
        f"b. UTR-MIDD: {g2['UTR-MIDD']:.2f} EUR M (admissible band {_band(b2['UTR-MIDD'])} EUR M)",
        f"c. RTM-RIJN: {g2['RTM-RIJN']:.2f} EUR M (admissible band {_band(b2['RTM-RIJN'])} EUR M)",
        f"d. EHV-BRAB: {g2['EHV-BRAB']:.2f} EUR M (admissible band {_band(b2['EHV-BRAB'])} EUR M)",
        f"e. MST-LIMB: {g2['MST-LIMB']:.2f} EUR M (admissible band {_band(b2['MST-LIMB'])} EUR M)",
        f"f. ARN-GELD: {g2['ARN-GELD']:.2f} EUR M (admissible band {_band(b2['ARN-GELD'])} EUR M)",
        f"g. ZWO-OVER: {g2['ZWO-OVER']:.2f} EUR M (admissible band {_band(b2['ZWO-OVER'])} EUR M)",
        "",
        "3. Projected January 2027 30-day severe-stress retail fixed-term deposit net cash outflow (EUR millions) by regional book:",
        f"a. MST-LIMB: {g3['MST-LIMB']:.2f} EUR M (admissible band {_band(b3['MST-LIMB'])} EUR M)",
        f"b. GRO-NOOR: {g3['GRO-NOOR']:.2f} EUR M (admissible band {_band(b3['GRO-NOOR'])} EUR M)",
        f"c. EHV-BRAB: {g3['EHV-BRAB']:.2f} EUR M (admissible band {_band(b3['EHV-BRAB'])} EUR M)",
        f"d. ARN-GELD: {g3['ARN-GELD']:.2f} EUR M (admissible band {_band(b3['ARN-GELD'])} EUR M)",
        f"e. RTM-RIJN: {g3['RTM-RIJN']:.2f} EUR M (admissible band {_band(b3['RTM-RIJN'])} EUR M)",
        f"f. UTR-MIDD: {g3['UTR-MIDD']:.2f} EUR M (admissible band {_band(b3['UTR-MIDD'])} EUR M)",
        f"g. ZWO-OVER: {g3['ZWO-OVER']:.2f} EUR M (admissible band {_band(b3['ZWO-OVER'])} EUR M)",
        "",
        f"### {GF['pptx']}",
        "Six-slide ALCO review briefing opening with the EUR 200 million eight-tranche funding call and regional stacked bar chart on Slide 1, channel analyses on Slides 2 to 4, sensitivity and accuracy checks on Slide 5, and regional schedule controls on Slide 6.",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: January 2027 30-day severe-stress sight-deposit net outflow by regional book",
        (
            f"1. Map legacy provincial aliases in regional_sight_deposit_daily_2022_2026.csv via REGIONAL_CROSSWALK in "
            f"alco_liquidity_policy_2027.xlsx, normalize mixed European and ISO dates, convert EUR thousands to EUR "
            f"millions, and deduplicate exact batch retransmissions alongside wholesale_anchor_sweeps_daily_2022_2026.csv "
            f"per ALCO-LCR-2027 Section 1.4, recovering {r1['sight_unique_rows']:,} sight pod-days (21 pods across 1,250 "
            f"business days) and {r1['wholesale_unique_rows']:,} wholesale desk-days across six vertical desks."
        ),
        (
            f"2. Join the two daily archives strictly by business_date and test cross-desk dynamics after stripping own "
            f"AR(1) persistence, CDS, Euribor-OIS, and month-turn clearing effects. Contemporaneous lag-0 residual "
            f"correlation stays near zero across every book-desk pair (max |r| = {d1['max_same_day_abs_r']:.4f}; "
            f"book-level own ARX(1) R^2 = {d1['own_arx_r2_range'][0]:.3f} to {d1['own_arx_r2_range'][1]:.3f}, pod-level "
            f"{d1['pod_own_arx_r2_range'][0]:.3f} to {d1['pod_own_arx_r2_range'][1]:.3f}), and reverse lag-3 correlation "
            f"is flat (max |r| = {d1['max_rev_lag3_abs_r']:.4f}), whereas forward business-day lag 2 to 5 wholesale sweeps "
            f"transmit sharply into coupled regional books (book-level min coupled lag-3 Granger t = "
            f"{d1['min_coupled_fwd_lag3_t']:.2f}, pod-level {d1['pod_coupled_fwd_lag3_t_range'][0]:.2f} to "
            f"{d1['pod_coupled_fwd_lag3_t_range'][1]:.2f})."
        ),
        (
            f"3. Fit a deterministic closed-form pod-level ARX(1) distributed-lag model with wholesale desk lags 1 to 6 "
            f"(Ridge 0.5), propagate recursively over the 30-business-day January 2027 severe-stress path in "
            f"alco_stress_scenario_2027.csv from closing December 2026 sweeps, and sum the three pods per regional book "
            f"per ALCO-LCR-2027 Section 3.1. An own-pod ARX macro shortcut drops EHV-BRAB to "
            f"{rt['reflex']['ch1']['EHV-BRAB']:.2f} EUR M and ARN-GELD to {rt['reflex']['ch1']['ARN-GELD']:.2f} EUR M "
            f"while inflating RTM-RIJN to {rt['reflex']['ch1']['RTM-RIJN']:.2f} EUR M (and a pooled total-wholesale lag "
            f"1-6 shortcut inflates RTM-RIJN to {rt['ofs_S1']['ch1']['RTM-RIJN']:.2f} EUR M); both are refuted by "
            f"out-of-time 2026 burst Day +2 to +6 cumulative MAE (F1, train t = 6 to 999 / test t = 1000 to 1249 across "
            f"coupled book-desk local burst peaks W >= 5.5 EUR M: {fal['F1']['golden']:.4f} EUR M golden vs "
            f"{fal['F1']['reflex']:.4f} EUR M own-ARX and {fal['F1']['ofs_S1']:.4f} EUR M pooled)."
        ),
        (
            f"4. Result: Projected January 2027 30-day severe-stress sight-deposit net cash outflows are EHV-BRAB "
            f"{g1['EHV-BRAB']:.2f} EUR M (band {_band(b1['EHV-BRAB'])}), ARN-GELD {g1['ARN-GELD']:.2f} EUR M "
            f"({_band(b1['ARN-GELD'])}), GRO-NOOR {g1['GRO-NOOR']:.2f} EUR M ({_band(b1['GRO-NOOR'])}), MST-LIMB "
            f"{g1['MST-LIMB']:.2f} EUR M ({_band(b1['MST-LIMB'])}), RTM-RIJN {g1['RTM-RIJN']:.2f} EUR M "
            f"({_band(b1['RTM-RIJN'])}), UTR-MIDD {g1['UTR-MIDD']:.2f} EUR M ({_band(b1['UTR-MIDD'])}), and ZWO-OVER "
            f"{g1['ZWO-OVER']:.2f} EUR M ({_band(b1['ZWO-OVER'])})."
        ),
        "",
        "### Independent step 2: January 2027 30-day severe-stress combined corporate operational and RCF external cash outflow by regional book",
        (
            f"1. Stack 2022 to 2024 corporate operational balances from corp_operational_accounts_legacy_2022_2024.csv "
            f"(mapping legacy region codes via REGIONAL_CROSSWALK, normalizing dates, converting EUR thousands to EUR "
            f"millions) with 2025 to 2026 SAP postings in corp_operational_accounts_sap_2025_2026.csv, deduplicate "
            f"retransmissions, and aggregate across six corporate sectors into {r1['corp_op_unique_book_weeks']:,} "
            f"book-weeks paired with {r1['rcf_unique_rows']:,} weekly committed RCF rows in "
            f"corp_rcf_utilisation_weekly_2022_2026.csv and closing 31 December 2026 balances in corp_balance_sheet_dec2026.csv."
        ),
        (
            f"2. Audit post-RCF-surge operational deposit trajectories during calm weeks (F2 window: weeks w >= 5 with "
            f"stress < 0.30 following weekly RCF draws R_(w-1) or R_(w-2) > 5.0 EUR M): although separate Basel operational "
            f"and RCF regressions carry high in-file R^2 ({d2['sep_dep_r2_range'][0]:.3f} to "
            f"{d2['sep_dep_r2_range'][1]:.3f} operational; {d2['sep_rcf_r2_range'][0]:.3f} to "
            f"{d2['sep_rcf_r2_range'][1]:.3f} RCF), observed operational deposits fall persistently after large RCF "
            f"drawdowns as temporarily parked loan proceeds drain externally, yielding calm-week burn-off MAE of "
            f"{fal['F2']['reflex']:.4f} EUR M under separate regressions vs {fal['F2']['golden']:.4f} EUR M under the "
            f"coupled reservoir (F2)."
        ),
        (
            f"3. Estimate the coupled draw-and-park stock-flow state space per regional book by two-pass deterministic "
            f"profile-OLS over weekly decay delta in [0.10, 0.48], regressing dD_w on intercept, lagged core balance "
            f"C_(w-1) = D_(w-1) - phi*Z_(w-1), quarter_end_ind, payroll_cycle_idx, -S_w*C_(w-1), and net parked-cash "
            f"change (R_w - delta*Z_(w-1)), alongside weekly RCF draws R_w on intercept and S_w*H_(w-1) (for example "
            f"GRO-NOOR phi = {p2['GRO-NOOR']['phi']:.3f}, delta = {p2['GRO-NOOR']['delta']:.2f}, Dec-2026 headroom "
            f"{p2['GRO-NOOR']['h0_dec26']:.0f} EUR M; UTR-MIDD phi = {p2['UTR-MIDD']['phi']:.3f}, delta = "
            f"{p2['UTR-MIDD']['delta']:.2f}, headroom {p2['UTR-MIDD']['h0_dec26']:.0f} EUR M). Initialize core balance "
            f"C_0 = D_0 - P_0 and closing parked stock P_0 = phi*Z_260 from corp_balance_sheet_dec2026.csv, project four "
            f"stress weeks (STRESS_HORIZON_2027 in alco_liquidity_policy_2027.xlsx) under pure stress run-off "
            f"(dC_w = -beta*S_w*C_(w-1), dU_w = min(H_(w-1), gamma*S_w*H_(w-1)), P_w = (1-delta)*P_(w-1) + phi*dU_w, "
            f"omitting baseline mean reversion and the RCF intercept; retaining both in full conditional state-space "
            f"projection lands cleanly within the admissible Channel 2 bands below), and compute ExternalOutflow = dU - dD "
            f"per ALCO-LCR-2027 Section 3.2. Summing separate Basel models drops GRO-NOOR to "
            f"{rt['reflex']['ch2']['GRO-NOOR']:.2f} EUR M and inflates UTR-MIDD to {rt['reflex']['ch2']['UTR-MIDD']:.2f} "
            f"EUR M (and regressing historical dU - dD directly on stress inflates GRO-NOOR to "
            f"{rt['ofs_S2']['ch2']['GRO-NOOR']:.2f} EUR M and drops UTR-MIDD to {rt['ofs_S2']['ch2']['UTR-MIDD']:.2f} "
            f"EUR M); both are refuted by F2 ({fal['F2']['golden']:.4f} vs {fal['F2']['reflex']:.4f} and "
            f"{fal['F2']['ofs_S2']:.4f} EUR M)."
        ),
        (
            f"4. Result: Projected January 2027 30-day severe-stress combined corporate operational and RCF external cash "
            f"outflows are GRO-NOOR {g2['GRO-NOOR']:.2f} EUR M (band {_band(b2['GRO-NOOR'])}), UTR-MIDD "
            f"{g2['UTR-MIDD']:.2f} EUR M ({_band(b2['UTR-MIDD'])}), RTM-RIJN {g2['RTM-RIJN']:.2f} EUR M "
            f"({_band(b2['RTM-RIJN'])}), EHV-BRAB {g2['EHV-BRAB']:.2f} EUR M ({_band(b2['EHV-BRAB'])}), MST-LIMB "
            f"{g2['MST-LIMB']:.2f} EUR M ({_band(b2['MST-LIMB'])}), ARN-GELD {g2['ARN-GELD']:.2f} EUR M "
            f"({_band(b2['ARN-GELD'])}), and ZWO-OVER {g2['ZWO-OVER']:.2f} EUR M ({_band(b2['ZWO-OVER'])})."
        ),
        "",
        "### Independent step 3: January 2027 30-day severe-stress retail fixed-term deposit net outflow by regional book",
        (
            f"1. Map legacy regional aliases and deduplicate retail_term_lifecycle_events_2022_2026.csv into "
            f"{r1['retail_events_unique']:,} unique customer lifecycle events reconciled to "
            f"retail_term_monthly_book_summary_2022_2026.csv and {r1['retail_active_rows']:,} active 31 December 2026 "
            f"contract tranches in retail_term_active_book_dec2026.csv, excluding brand-new acquisition inflows "
            f"(NEW_TO_BANK_PLACEMENT) per ALCO-LCR-2027 Section 3.3."
        ),
        (
            f"2. Track each exiting customer (MATURITY_WITHDRAWAL or EARLY_REDEMPTION) forward by months since exit "
            f"(tau) until re-entry (EXISTING_CLIENT_PLACEMENT) or right-censoring at 31 December 2026. Across all seven "
            f"regional books, empirical monthly re-entry rates are {d3['recency_rate_ratio_1_3_vs_12_24'][0]:.2f}x to "
            f"{d3['recency_rate_ratio_1_3_vs_12_24'][1]:.2f}x higher among fresh exits (tau = 1 to 3 months) than among "
            f"stale exits (12 to 24 months), and Q4 2026 maturity waves leave RTM-RIJN with "
            f"{bd3['RTM-RIJN']['fresh_pool_1_3m_cnt']:,} fresh stopped customers versus only "
            f"{bd3['MST-LIMB']['fresh_pool_1_3m_cnt']:,} in MST-LIMB."
        ),
        (
            f"3. Fit deterministic binomial IRLS logit models per regional book for gross maturity non-rollover and early "
            f"redemption against monthly stress (applied to January 2027 maturing and unmatured principal in "
            f"retail_term_active_book_dec2026.csv at Jan-2027 stress 2.10 from STRESS_HORIZON_2027), and subtract "
            f"returning existing-client placements predicted by a discrete-time log-recency logit hazard over the "
            f"31 December 2026 stopped customer cohorts (tau = 1 to 48 months). Regressing placements on active book "
            f"balances cuts MST-LIMB to {rt['reflex']['ch3']['MST-LIMB']:.2f} EUR M and inflates RTM-RIJN to "
            f"{rt['reflex']['ch3']['RTM-RIJN']:.2f} EUR M (and a flat ever-stopped return rate yields MST-LIMB "
            f"{rt['ofs_S3']['ch3']['MST-LIMB']:.2f} and RTM-RIJN {rt['ofs_S3']['ch3']['RTM-RIJN']:.2f} EUR M); both are "
            f"refuted by out-of-time 2026 Q4 held-out existing-client placement MAE (F3, train 2022-01 to 2026-08 / test "
            f"2026-09 to 2026-12: {fal['F3']['golden']:.4f} EUR M golden vs {fal['F3']['reflex']:.4f} EUR M "
            f"active-balance and {fal['F3']['ofs_S3']:.4f} EUR M flat stopped)."
        ),
        (
            f"4. Result: Projected January 2027 30-day severe-stress retail fixed-term deposit net cash outflows are "
            f"MST-LIMB {g3['MST-LIMB']:.2f} EUR M (band {_band(b3['MST-LIMB'])}), GRO-NOOR {g3['GRO-NOOR']:.2f} EUR M "
            f"({_band(b3['GRO-NOOR'])}), EHV-BRAB {g3['EHV-BRAB']:.2f} EUR M ({_band(b3['EHV-BRAB'])}), ARN-GELD "
            f"{g3['ARN-GELD']:.2f} EUR M ({_band(b3['ARN-GELD'])}), RTM-RIJN {g3['RTM-RIJN']:.2f} EUR M "
            f"({_band(b3['RTM-RIJN'])}), UTR-MIDD {g3['UTR-MIDD']:.2f} EUR M ({_band(b3['UTR-MIDD'])}), and ZWO-OVER "
            f"{g3['ZWO-OVER']:.2f} EUR M ({_band(b3['ZWO-OVER'])})."
        ),
        "",
        "### Combine",
        (
            f"1. Sum each regional book's three disjoint channel outflows under ALCO-LCR-2027 Section 2.1 (computed on "
            f"unrounded channel totals before 2-decimal display) and compare against APPROVED_2027 baseline Level-1 HQLA "
            f"reserves (excluding superseded DRAFT_2026 rows and out-of-scope mortgage, lease, and IT files per Sections "
            f"1.2 and 1.3), rounding any shortfall up into discrete EUR 25.0 million standby tranches up to each book's "
            f"2-tranche collateral cap (Section 2.2): EHV-BRAB {tot['EHV-BRAB']:.2f} vs 75.0 EUR M (2 tranches / EUR 50M), "
            f"GRO-NOOR {tot['GRO-NOOR']:.2f} vs 75.0 EUR M (2 tranches / EUR 50M), ARN-GELD {tot['ARN-GELD']:.2f} "
            f"(unrounded sum) vs 90.0 EUR M (1 tranche / EUR 25M), MST-LIMB {tot['MST-LIMB']:.2f} (unrounded sum) vs "
            f"90.0 EUR M (1 tranche / EUR 25M), RTM-RIJN {tot['RTM-RIJN']:.2f} (unrounded sum) vs 60.0 EUR M (1 tranche / "
            f"EUR 25M), UTR-MIDD {tot['UTR-MIDD']:.2f} vs 60.0 EUR M (1 tranche / EUR 25M), and ZWO-OVER "
            f"{tot['ZWO-OVER']:.2f} vs 85.0 EUR M (0 tranches / EUR 0M), totaling 8 standby tranches (EUR 200 million)."
        ),
        (
            f"2. Independence across steps: dropping Step 1 alone (own-pod ARX) flips EHV-BRAB, ARN-GELD, and RTM-RIJN "
            f"({rt['S1_dropped']['answer']}); dropping Step 2 alone (separate Basel models) flips GRO-NOOR, MST-LIMB, and "
            f"UTR-MIDD ({rt['S2_dropped']['answer']}); dropping Step 3 alone (active-balance retail regression) flips "
            f"MST-LIMB, RTM-RIJN, and UTR-MIDD ({rt['S3_dropped']['answer']}). Dropping any two steps or all three "
            f"(reflex route: {rt['reflex']['answer']}) misallocates four to six regional books and misses the funding call."
        ),
        (
            f"3. Margins and archive verification: the thinnest threshold distance across all seven books is "
            f"{fig['min_book_margin_eur_m']:.2f} EUR M on MST-LIMB (98.90 vs 90.0 / 115.0 EUR M), equal to "
            f"{fig['min_book_margin_to_spread_ratio']:.2f}x maximum 24-variant spread (all other books sit 3.77x to "
            f"20.72x clear). Every one of the 24 core Cartesian combinations, all {fig['extended_cartesian_count']:,} "
            f"extended all-variant combinations including full conditional Channel 2 state-space forecasts (minimum margin "
            f"{fig['extended_cartesian_min_margin_eur_m']:.2f} EUR M), all {fig['single_step_variant_count']} single-step "
            f"variants, and all six +/-20% forcing perturbations preserve the identical 8-tranche / EUR 200M allocation, "
            f"and composite out-of-time archive MAE across F1, F2, and F3 is {fal['composite']['golden']:.4f} EUR M "
            f"against {fal['composite']['reflex']:.4f} EUR M for standard single-file shortcuts (7.8x lower)."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Unregularized OLS lags 1-5 or sparse Granger-selected (t >= 3.0, Ridge 0.1 or OLS) cross-desk "
            f"distributed-lag models on Step 1: OLS lags 1-5 gives EHV-BRAB {v1['V1_ols_dl15']['EHV-BRAB']:.2f} EUR M "
            f"and ARN-GELD {v1['V1_ols_dl15']['ARN-GELD']:.2f} EUR M; sparse Granger (Ridge 0.1) gives EHV-BRAB "
            f"{v1['V1_sparse_granger']['EHV-BRAB']:.2f} and ARN-GELD {v1['V1_sparse_granger']['ARN-GELD']:.2f} EUR M "
            f"(unregularized OLS sparse Granger gives {v1['V1_sparse_granger_ols16']['EHV-BRAB']:.2f} and "
            f"{v1['V1_sparse_granger_ols16']['ARN-GELD']:.2f} EUR M); all land inside bands and hold the exact 8-tranche "
            f"/ EUR 200M call."
        ),
        (
            f"2. Book-aggregated distributed lag, Huber-robust lags 1-5, AR(2) lags 1-7, or steady-state pre-2027 sweeps "
            f"on Step 1: book-aggregated DL gives EHV-BRAB {v1['V1_book_agg_dl']['EHV-BRAB']:.2f} and ARN-GELD "
            f"{v1['V1_book_agg_dl']['ARN-GELD']:.2f} EUR M (Huber gives {v1['V1_huber_dl15']['EHV-BRAB']:.2f} and "
            f"{v1['V1_huber_dl15']['ARN-GELD']:.2f} EUR M); all hold the exact 8-tranche / EUR 200M call."
        ),
        (
            f"3. Full conditional state-space projection on Step 2 retaining estimated core mean reversion "
            f"(c_0 + c_rev*C_(w-1)) and the fitted RCF baseline intercept (R ~ 1 + S*H_lag or rate R/H_lag ~ 1 + S, with "
            f"or without sinusoidal January payroll continuation): level-intercept full state space gives EHV-BRAB "
            f"{v2['V2_fullss_lev']['EHV-BRAB']:.2f}, GRO-NOOR {v2['V2_fullss_lev']['GRO-NOOR']:.2f}, and UTR-MIDD "
            f"{v2['V2_fullss_lev']['UTR-MIDD']:.2f} EUR M (rate-intercept gives GRO-NOOR "
            f"{v2['V2_fullss_rate']['GRO-NOOR']:.2f}, RTM-RIJN {v2['V2_fullss_rate']['RTM-RIJN']:.2f}, and ZWO-OVER "
            f"{v2['V2_fullss_rate']['ZWO-OVER']:.2f} EUR M); all land inside the admissible Channel 2 bands and hold "
            f"the exact 8-tranche / EUR 200M call."
        ),
        (
            f"4. Linearized profile-OLS, Huber-robust profile, WLS profile, or unconstrained 6-, 7-, and 8-week finite "
            f"distributed-lag RCF burn-off models on Step 2 (pure stress run-off projection omitting baseline mean "
            f"reversion and RCF intercept): linearized profile gives GRO-NOOR {v2['V2_linear_profile']['GRO-NOOR']:.2f} "
            f"and UTR-MIDD {v2['V2_linear_profile']['UTR-MIDD']:.2f} EUR M; Huber gives "
            f"{v2['V2_huber_profile']['GRO-NOOR']:.2f} and {v2['V2_huber_profile']['UTR-MIDD']:.2f} EUR M; 6-lag DL "
            f"gives GRO-NOOR {v2['V2_finite_dl6']['GRO-NOOR']:.2f} and UTR-MIDD {v2['V2_finite_dl6']['UTR-MIDD']:.2f} "
            f"EUR M (7-lag gives {v2['V2_finite_dl7']['GRO-NOOR']:.2f} and {v2['V2_finite_dl7']['UTR-MIDD']:.2f} EUR M); "
            f"all land inside bands and keep the exact 8-tranche / EUR 200M call."
        ),
        (
            f"5. Probit, complementary log-log, quadratic log-recency, or 7-bin nonparametric piecewise hazard models "
            f"(plus tau = 1-60m horizon, exit-principal EUR-weighted recency logit, or linear OLS gross non-rollover and "
            f"early-redemption rates paired with log-recency logit) on Step 3: 7-bin piecewise gives MST-LIMB "
            f"{v3['V3_pw_7bins']['MST-LIMB']:.2f} and RTM-RIJN {v3['V3_pw_7bins']['RTM-RIJN']:.2f} EUR M; cloglog "
            f"gives {v3['V3_cloglog']['MST-LIMB']:.2f} and {v3['V3_cloglog']['RTM-RIJN']:.2f} EUR M; exit-principal "
            f"EUR-weighted logit gives MST-LIMB {v3['V3_eur_weighted']['MST-LIMB']:.2f} and RTM-RIJN "
            f"{v3['V3_eur_weighted']['RTM-RIJN']:.2f} EUR M; linear OLS gross rates gives GRO-NOOR "
            f"{v3['V3_ols_gross_logit']['GRO-NOOR']:.2f} and RTM-RIJN {v3['V3_ols_gross_logit']['RTM-RIJN']:.2f} EUR M; "
            f"all keep the exact 8-tranche / EUR 200M call."
        ),
        (
            f"6. Dropping the 2022 burn-in year (2023 to 2026 estimation window across any channel) and all "
            f"{fig['extended_cartesian_count']:,} multi-family Cartesian combinations across the three steps: 2023-2026 "
            f"subwindow gives EHV-BRAB Ch1 {v1['V1_recent_2023_26']['EHV-BRAB']:.2f}, GRO-NOOR Ch2 "
            f"{v2['V2_recent_2023_26']['GRO-NOOR']:.2f}, and MST-LIMB Ch3 {v3['V3_recent_2023_26']['MST-LIMB']:.2f} "
            f"EUR M; 100% of Cartesian combinations file 8 tranches (EUR 200M)."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Standard single-file ALM shortcuts (own-pod ARX macro on sight deposits after observing max same-day "
            f"|r| = {d1['max_same_day_abs_r']:.4f}, summing separate Basel operational-deposit and RCF-draw models "
            f"without parked-stock coupling, and active-balance retail placement regressions): files "
            f"{rt['reflex']['answer']} on the reflex pass and {rt['rigorous']['answer']} on the rigorous single-file "
            f"pass (adding AR(5)+lag-0 wholesale, lagged operational stress S_(w-1), and retail seasonality; 5 to 6 "
            f"tranches without lagged operational stress), misallocating every open regional book. Ruled out directly by "
            f"ALCO-LCR-2027 Section 4.1 (out-of-time archive accuracy) and closed-archive checks F1 "
            f"({fal['F1']['golden']:.4f} vs {fal['F1']['reflex']:.4f} EUR M), F2 ({fal['F2']['golden']:.4f} vs "
            f"{fal['F2']['reflex']:.4f} EUR M), and F3 ({fal['F3']['golden']:.4f} vs {fal['F3']['reflex']:.4f} EUR M)."
        ),
        (
            f"2. Direct raw stress-period averages or partial one-fact fixes (pooled total wholesale lag 1-6 giving "
            f"{rt['ofs_S1']['answer']}, direct historical dU-dD stress regression giving {rt['ofs_S2']['answer']}, "
            f"flat ever-stopped return rate giving {rt['ofs_S3']['answer']}, or raw top-decile/quintile stress means "
            f"giving {rt['direct']['answer']}): all misallocate regional standby tranches and are ruled out by "
            f"ALCO-LCR-2027 Section 4.1 ('selected and verified on out-of-time forecast accuracy across closed 2022 to "
            f"2026 historical stress periods') and closed-archive falsification checks F1, F2, and F3 (composite MAE "
            f"{fal['composite']['ofs_all']:.4f} EUR M for one-fact shortcuts and {fal['composite']['direct']:.4f} EUR M "
            f"for direct stress means vs {fal['composite']['golden']:.4f} EUR M golden)."
        ),
        "",
    ]
    return "\n".join(lines)


def main():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        fig = json.load(fh)
    text = build_submission(fig)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"Wrote {out_path} ({len(text):,} chars)")


if __name__ == "__main__":
    main()
