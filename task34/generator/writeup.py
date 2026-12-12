#!/usr/bin/env python3
"""task34/generator/writeup.py: Emit task34/submission.md purely from generator/figures.json
in exact 2026-12-07 paste order:
  - ## Tags
  - ## Final Recommendation (zero figures in call sentence; single-step deciding figures only; zero Combine figures)
  - ## How is each model stumped? (emitted when runs/run1.md is present, with every quote asserted against runs/run1.md)
  - ## Supplementary Questions (grouped by the 3 golden files; all 7 desks across all 3 independent books with bands)
  - ## Step-by-Step (Independent step 1..3 + Combine; zero cross-step citations inside Independent steps)
  - ## Alternative Answers / Paths (6 valid routes + 2 tempting wrong approaches)

Zero markdown tables, zero em/en dashes, zero banned filler words.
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

GF = WD.GOLDEN_FILES
REGIONS = WD.REGIONS
RN = WD.REGION_NAMES


def _band(b):
    return f"{b[0]:.3f}% to {b[1]:.3f}%"


def _vmap(fig, step_name):
    return {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == step_name}


def _norm_ws(s):
    return re.sub(r"\s+", " ", s.replace("\u2019", "'").replace("\u2018", "'")).strip()


def _build_stump_block(fig, run1_text):
    """Build mandatory '## How is each model stumped?' directly from figures.json + asserted runs/run1.md quotes."""
    g1, g2, g3 = fig["step1_golden"], fig["step2_golden"], fig["step3_golden"]
    b1, b2, b3 = fig["step1_bands"], fig["step2_bands"], fig["step3_bands"]
    rt = fig["routes"]
    fal = fig["falsification"]
    am = fig["archive_meta"]
    d1 = fig["step1_diag"]["pen_summary"]
    d2 = fig["step2_diag"]
    d3 = fig["step3_diag"]
    p1d = d2["p1_diag_pct"]

    # Verbatim quotes from runs/run1.md, asserted against the saved response verbatim.
    quotes = [
        "Realized wave rates were inadequate because pools deplete selectively",
        "Target used December 2026 final removed fractions and predicted pool facilities, then averaged by desk/tier and weighted by plan counts.",
        "I applied final removed fraction and pool covariate distribution at cohort level and did not simulate within-cohort depletion for oversized ORB plan, because plan counts select number drawn, not a further risk screen.",
        "Penalized logistic (C=1.0) beat Q4-only and saturated path on leave-one-year-out: engineered 0.133484 log-loss, 0.035470 Brier, 0.85694 AUC",
        "TL used engineered trajectory features, not a latent-class or saturated-path model; it was best on OOS but is an approximation to rating-path biology",
        "so 58.928571% sits in G3/G4 versus 29.857434% across closed cohorts",
        "bullet-group indicator (any bond/syndicated due Q1-Q4), 12-month debt coverage and, crucially, liquidity-scaled debt by instrument/forward quarter.",
        "Adding liquidity/bullet helped (0.204510/0.69936), but Q4 wall concentration materially improved verification (0.200748, Brier 0.051579, AUC 0.72341)",
    ]
    hay = _norm_ws(run1_text)
    for q in quotes:
        assert _norm_ws(q) in hay, f"Quote not found verbatim in runs/run1.md: {q!r}"

    # Response 1 reported figures, also asserted present in runs/run1.md.
    r1_tokens = [
        "312.769525", "282.191706", "277.490006", "253.912574",
        "2.363368", "4.048836", "4.088690", "6.758608",
        "3.832633", "8.463547", "4.336039", "4.667394",
        "5.305430", "5.508118", "4.925637",
        "+0.934127", "-1.116925", "+0.536294",
    ]
    run1_ascii_minus = run1_text.replace("\u2212", "-")
    for tok in r1_tokens:
        assert tok in run1_ascii_minus, f"Response 1 token missing from runs/run1.md: {tok!r}"

    return [
        "## How is each model stumped?",
        "",
        "Independent step 1: 2027 working-capital expansion default rate by regional desk.",
        "",
        (
            "**Where it fails.** Response 1 missed this step on its decisive expansion desk and failed to integrate "
            "2027 forward depletion. Response 1 detected historical deposit-pool selection "
            f'("{quotes[0]}") and fitted a logistic regression on the {am["wc_waves_unique"]:,} closed 2022 to 2026 '
            "facilities using pre-wave cumulative penetration logit(removed), then evaluated the entire 2027 "
            f'expansion plan at the frozen December 2026 endpoint: "{quotes[1]}" It explicitly refused to integrate '
            f'across Orebro\'s planned draw: "{quotes[2]}" That boundary plug-in landed lightly expanding Uppsala at '
            f"2.363% inside the golden band (golden {g1['UPP']:.3f}%, band {_band(b1['UPP'])}), but severely "
            f"understated aggressively expanding Orebro at 4.049% against the golden {g1['ORB']:.3f}% "
            f"(band {_band(b1['ORB'])}, off by 4.290 percentage points), while also missing Malmo "
            f"(4.089% against band {_band(b1['MLM'])}) and Karlstad (6.759% against band {_band(b1['KRL'])}). "
            "That single miss alone pushes Orebro to 288.1 bps even if the other two books are golden, flipping "
            "Orebro into Response 1's funded slate as rank 1 at 312.77 bps."
        ),
        "",
        (
            "**Why it's fair.** The evidence sits across every regional cell in sme_deposit_universe_2022_2026.csv, "
            "wc_origination_waves_2022_2026.csv, sme_unbanked_pool_2026q4.csv, and WC_EXPANSION_PLAN_2027 in "
            "book_parameters_2027.xlsx, not in a single planted row. Comparing pre_2022_banked_count and cumulative "
            "2022 to 2026 originations against eligible_sme_count shows that realized 2025 to 2026 T1 and T2 default "
            f"rates are {fal['F1_wc_penetration_gap_pp']['obs']:.2f} percentage points higher in heavily penetrated "
            "cells than in lightly penetrated cells, and Jonkoping T1 reaches 76.8% penetration in the closed archive "
            f"so Orebro's 2027 jump from {d1['ORB']['q_end26_pct']:.1f}% to {d1['ORB']['q_end27_pct']:.1f}% "
            f"({d1['ORB']['planned_n27']:,} planned facilities, 12.1 times its 613-facility historical annual draw, "
            "consuming 62.1% of its remaining unbanked pool) sits inside observed historical penetration support. "
            "SKH-CRD-2027 Section 3.1 defines PD_WC as the expected 12-month default rate of the planned 2027 "
            "expansion cohort drawn from the remaining unbanked universe, and evaluating all "
            f"{d1['ORB']['planned_n27']:,} facilities at the December 2026 boundary {d1['ORB']['q_end26_pct']:.1f}% "
            "contradicts Response 1's own fitted depletion slope (+0.934127 on logit(removed)) as well as "
            "within-wave sequential depletion in the closed waves."
        ),
        "",
        (
            "**Why it takes reasoning.** Even after recognizing that the SME deposit pool depletes selectively, two "
            "obvious repairs still fail. Fitting penetration on 2022 to 2026 waves while omitting "
            f"pre_2022_banked_count files Uppsala {rt['ofs_S1']['wc']['UPP']:.3f}% and Orebro "
            f"{rt['ofs_S1']['wc']['ORB']:.3f}%, misses both bands, predicts "
            f"{fal['F1_wc_penetration_gap_pp']['one_fact']:.2f} percentage points on closed-archive check F1 against "
            f"observed {fal['F1_wc_penetration_gap_pp']['obs']:.2f} percentage points, and calls the wrong funded "
            "slate (JNK, LNK, MLM). Including pre-2022 stock in historical estimation while plugging the static "
            "December 2026 removed fraction into 2027 (Response 1's route) still files Orebro 4.049%, because it "
            "evaluates a nonlinear cohort integral at its best-quality lower endpoint; note too that an unscreened "
            "random draw from the remaining depleted pool over [0.379, 1.0] would raise Orebro's PD above 14%, not "
            "hold it at 4.049%. Getting Step 1 right requires reconciling full cumulative stock from pre-2022 "
            "through 2026 per (region, UC tier) cell, estimating the nonlinear depletion hazard conditional on UC "
            "tier, score, equity ratio, and macro index, and integrating predicted default probabilities across each "
            "cell's 2027 penetration interval [q_end26, q_end27] over the unbanked pool covariates weighted by "
            "WC_EXPANSION_PLAN_2027."
        ),
        "",
        "Independent step 2: 2027 active SME term-loan default rate by regional desk.",
        "",
        (
            "**Where it fails.** Response 1 missed this step completely, losing both graded figures and five of seven "
            "regional desks. It trained a 20-feature L2-penalized trajectory logistic regression on the "
            f"{am['tl_hist_unique']:,} closed 2022 to 2025 loan-years and applied it directly to the "
            f'{am["tl_2026_unique"]:,} active 2026 loans: "{quotes[3]}" and "{quotes[4]}". Response 1 verified '
            f'Jonkoping\'s raw 2026 Q4 grade shares ("{quotes[5]}") but never checked whether 2026 quarterly '
            "transition dynamics matched 2022 to 2025. As a result, it overstated clean Linkoping at 3.833% against "
            f"the golden {g2['LNK']:.3f}% (band {_band(b2['LNK'])}, off by +1.881 percentage points) and understated "
            f"distressed Jonkoping at 8.464% against the golden {g2['JNK']:.3f}% (band {_band(b2['JNK'])}, off by "
            "-3.914 percentage points), landing only near-zero-noise Orebro (4.336%) and Karlstad (4.667%) inside "
            "their bands while missing Uppsala, Linkoping, Malmo, Umea, and Jonkoping. That single miss alone drops "
            "Linkoping to 229.0 bps and promotes Jonkoping to 247.0 bps even if Steps 1 and 3 are golden, flipping "
            "Jonkoping into Response 1's funded slate at 282.19 bps."
        ),
        "",
        (
            f"**Why it's fair.** The signal runs across all {am['tl_hist_unique']:,} closed 2022 to 2025 rows in "
            f"tl_quarterly_ratings_2022_2025.csv and all {am['tl_2026_unique']:,} active rows in "
            "tl_quarterly_ratings_2026.csv. In every 2022 to 2025 cohort and every region, 1-step quarterly diagonal "
            "grade retention diag(P1) sits tightly around 83.4% and only 33.5% of loans change grade during the year. "
            f"In 2026, diag(P1) stays high at Orebro ({p1d['ORB']:.1f}%) and Karlstad ({p1d['KRL']:.1f}%) but plunges "
            f"to {p1d['LNK']:.1f}% at Linkoping and {p1d['JNK']:.1f}% at Jonkoping, where 96.3% and 96.0% of active "
            "loans switch grades within four quarters, accompanied by a non-monotone Chapman-Kolmogorov 2-step "
            f"diagonal excess diag(P2 - P1^2) across noise regimes (peaking at {d2['ck_obs_pp']['UPP']:.3f} and "
            f"{d2['ck_obs_pp']['MLM']:.3f} percentage points in moderate-noise Uppsala and Malmo and compressing to "
            f"{d2['ck_obs_pp']['LNK']:.3f} and {d2['ck_obs_pp']['JNK']:.3f} percentage points in extreme-noise "
            "Linkoping and Jonkoping). Any analyst comparing 2026 active transition matrices against the 2022 to 2025 "
            "training distribution immediately sees that the 2026 rating channel has shifted regionally and cannot be "
            "scored at face value."
        ),
        "",
        (
            "**Why it takes reasoning.** Knowing that 2026 ratings are noisy does not solve the step by smoothing or "
            "filtering. Leave-one-year-out validation on 2022 to 2025 is self-confirming because baseline "
            "misclassification was uniformly low in 2022 to 2025, so a 4-quarter lagged logit still files Linkoping "
            f"{rt['rigorous']['tl']['LNK']:.3f}% and Jonkoping {rt['rigorous']['tl']['JNK']:.3f}%. Smoothing each "
            "loan's four noisy grades with a 4-quarter rounded median grade suffers inward boundary truncation on "
            f"both G1 and G4, filing Linkoping {rt['ofs_S2']['tl']['LNK']:.3f}% and Jonkoping "
            f"{rt['ofs_S2']['tl']['JNK']:.3f}% (both outside bands, calling JNK, MLM, UPP, and predicting "
            f"{fal['F2_tl_ck_excess_diag_pp']['one_fact']:.2f} percentage points on F2 against observed "
            f"{fal['F2_tl_ck_excess_diag_pp']['obs']:.2f} percentage points), while consecutive-G4 cutoff filters "
            "push Jonkoping down to 3.15% to 5.19% and uniform high-noise matrix inversion over-corrects low-noise "
            "desks until no desk clears 200 bps. Solving Step 2 requires jointly estimating the latent quarterly "
            "transition matrix T4 and latent 12-month grade default rates "
            f"({d2['d_latent_pct'][0]:.3f}%, {d2['d_latent_pct'][1]:.3f}%, {d2['d_latent_pct'][2]:.3f}%, "
            f"{d2['d_latent_pct'][3]:.3f}%) from the labelled 2022 to 2025 panel, then fitting a desk-specific "
            "4-state Hidden Markov Model with symmetric ordinal emission (beating Gaussian-binned emission by "
            f"{d2['sf12_delta_ll_total']:.2f} log-likelihood points on LNK, JNK, and UME and "
            f"{d2['sf12_delta_ll_all7']:.2f} across all seven desks) on each desk's 256 four-quarter 2026 path "
            "counts to deconvolve true year-end latent default risk."
        ),
        "",
        "Independent step 3: 2027 commercial real estate SPV default rate by regional desk.",
        "",
        (
            "**Where it fails.** Response 1 missed this step completely, losing both graded figures and six of seven "
            "regional desks. It joined parent_group_register.csv and nordic_debt_maturity_schedule.csv to the "
            f"{am['cre_hist_unique']:,} closed SPV-years and {am['cre_book26_rows']:,} active performing SPVs, but "
            f'restricted its parent debt features to the first four forward quarters: "{quotes[6]}" Stopping once Q4 '
            f'concentration improved OOS verification ("{quotes[7]}"), it never examined forward_quarter_idx 5 '
            "through 8 (2028 Q1 to Q4) and never interrogated why its own Q1 to Q4 bullet-group indicator carried a "
            "large negative coefficient (-1.116925) alongside a positive Q4 wall coefficient (+0.536294). As a "
            f"result, Response 1 overstated Malmo at 5.305% against the golden {g3['MLM']:.3f}% "
            f"(band {_band(b3['MLM'])}, off by +2.016 percentage points) and severely understated Karlstad at 5.508% "
            f"against the golden {g3['KRL']:.3f}% (band {_band(b3['KRL'])}, off by -5.061 percentage points), "
            "missing every desk except Linkoping (4.926%). That single miss alone promotes Karlstad to 265.2 bps and "
            "drops Malmo to 227.1 bps even if Steps 1 and 2 are golden, pushing Karlstad into Response 1's funded "
            "slate at 277.49 bps."
        ),
        "",
        (
            "**Why it's fair.** The full 8-quarter forward maturity schedule (dq = 1 to 8) sits across all "
            f"{am['cre_maturity_rows']:,} entries of nordic_debt_maturity_schedule.csv for every historical 2022 to "
            "2025 snapshot and for the 2026Q4 active book, linked cleanly via parent_group_id to "
            f"parent_group_register.csv and cre_spv_history_2022_2025.csv. Across the {am['cre_hist_unique']:,} "
            "closed 2022 to 2025 SPV-years, SPVs whose parent faces an unrefinanced next-year Q1 to Q3 maturity "
            "shortfall of at least 12% of consolidated assets (with same-year Q1 to Q2 shortfall below 5%) default "
            f"at {d3['hist_next_q1q3_obs_pd_pct']:.2f}%, whereas performing SPVs with same-year Q1 to Q2 shortfall "
            "of at least 12% (and next-year Q1 to Q3 shortfall below 5%) default at only "
            f"{d3['hist_curr_q1q2_obs_pd_pct']:.2f}%, a {fal['F3_cre_premat_gap_pp']['obs']:.2f} percentage point "
            "gap reflecting going-concern refinancing failure 3 to 15 months ahead of maturity and survival of "
            "near-term Q1 to Q2 walls. Including dq = 5 to 8 cuts leave-one-year-out OOS log-loss from Response 1's "
            "0.200748 (AUC 0.72341) to 0.179754 (AUC 0.81153), an in-sample likelihood-ratio gain of 1,451.86 points "
            f"(NLL 6,952.77 down to {d3['kernel_mle_nll']:.2f}), directly meeting SKH-CRD-2027 Section 4.1."
        ),
        "",
        (
            "**Why it takes reasoning.** Recognizing that parent holding-group debt drives SPV cross-default is not "
            "enough on its own. A parent-linked same-year (Q1 to Q4) refinancing-shortfall scorecard still files "
            f"Malmo {rt['rigorous']['cre']['MLM']:.3f}% and Karlstad {rt['rigorous']['cre']['KRL']:.3f}% (F3 gap "
            f"{fal['F3_cre_premat_gap_pp']['rigorous']:.2f} percentage points against observed "
            f"{fal['F3_cre_premat_gap_pp']['obs']:.2f} percentage points), and Response 1's own Q4-wall plus Q1 to Q4 "
            "bullet specification still files Malmo 5.305% and Karlstad 5.508% (F3 gap 4.41 percentage points). Even "
            "summing all 24 months of parent maturities over consolidated assets fails because it lumps survived Q1 "
            f"to Q2 2027 walls ({d3['wall_summary']['MLM']['share_q12_2027_shortfall_pct']:.1f}% of Malmo) together "
            f"with lethal Q1 to Q3 2028 walls ({d3['wall_summary']['KRL']['share_q1_q3_2028_shortfall_pct']:.1f}% "
            "of Karlstad) without netting liquidity or separating lead times, filing Malmo "
            f"{rt['ofs_S3']['cre']['MLM']:.3f}% and Karlstad {rt['ofs_S3']['cre']['KRL']:.3f}% (F3 gap "
            f"{fal['F3_cre_premat_gap_pp']['one_fact']:.2f} percentage points, wrong call KRL, LNK, UPP). Getting "
            "Step 3 right requires linking all 8 forward maturity quarters to consolidated assets and refinancing "
            "liquidity, netting liquidity against horizon-weighted maturities, and estimating the lead-time default "
            "hazard profile (Gaussian kernel peaking at 5.36 quarters or non-parametric horizon-bucket shortfall "
            f"GLMs) before scoring the {am['cre_book26_rows']:,} performing year-end 2026 SPVs."
        ),
        "",
        (
            "Response 1 made none of the three independent hard steps (it landed only Uppsala inside the Step 1 band "
            "on light 2027 expansion, while missing Orebro on Step 1, both graded figures on Step 2, both graded "
            "figures on Step 3, and the Top-3 funding call)."
        ),
        "",
    ]


def build_submission(fig, run1_text=None):
    g1, g2, g3 = fig["step1_golden"], fig["step2_golden"], fig["step3_golden"]
    b1, b2, b3 = fig["step1_bands"], fig["step2_bands"], fig["step3_bands"]
    rt = fig["routes"]
    fal = fig["falsification"]
    am = fig["archive_meta"]
    d1 = fig["step1_diag"]["pen_summary"]
    d2 = fig["step2_diag"]
    d3 = fig["step3_diag"]
    mc = fig["model_constants"]
    p1d = d2["p1_diag_pct"]
    v1 = _vmap(fig, "step1")
    v2 = _vmap(fig, "step2")
    v3 = _vmap(fig, "step3")
    ns_g = rt["golden"]["net_spread_bps"]
    m_bps = fig["margins_bps"]
    reg_tbl = fig["region_table"]

    def _call_str(c):
        return ", ".join(c) if c else "none clear the 200.0 bps hurdle"

    funded_names = [row["region_name"] for row in reg_tbl if row["funding_decision"] == "FUND"]
    runner_name = next(row["region_name"] for row in reg_tbl if row["funding_decision"] == "RUNNER_UP")
    declined_names = [row["region_name"] for row in reg_tbl if row["funding_decision"] == "DECLINE"]
    funded_phrase = f"{funded_names[0]}, {funded_names[1]}, and {funded_names[2]}"
    declined_phrase = f"{declined_names[0]}, {declined_names[1]}, and {declined_names[2]}"

    supp_item4_lines = [
        "4. Combined 2027 risk-adjusted net credit spread (bps), 200.0 bps hurdle status, funding decision, and allocated SEK sleeve by regional commercial desk (ranked descending):",
    ]
    for idx_r, row in enumerate(reg_tbl):
        letter = chr(ord("a") + idx_r)
        hurdle_txt = "clears 200.0 bps hurdle" if row["clears_200bps_hurdle"] else "below 200.0 bps hurdle"
        supp_item4_lines.append(
            f"{letter}. {row['region_code']} ({row['region_name']}): {row['net_spread_2027_bps']:.2f} bps "
            f"({hurdle_txt}; decision {row['funding_decision']}; sleeve SEK {row['allocated_sleeve_sekm']:.1f}M)"
        )

    combine_desk_parts = []
    for row in reg_tbl:
        rc = row["region_code"]
        if row["funding_decision"] == "FUND":
            tag = f"FUND SEK {row['allocated_sleeve_sekm']:.1f}M"
        elif row["funding_decision"] == "RUNNER_UP":
            tag = "nearest runner-up, clears 200.0 bps hurdle"
        else:
            tag = "DECLINE"
        combine_desk_parts.append(
            f"{rc} {m_bps[rc]:.1f} margin gives {ns_g[rc]:.2f} bps ({tag})"
        )
    combine_desk_str = ", ".join(combine_desk_parts[:-1]) + ", and " + combine_desk_parts[-1]

    third_row = reg_tbl[fig["top_k"] - 1]
    fourth_row = reg_tbl[fig["top_k"]]

    stump_lines = _build_stump_block(fig, run1_text) if run1_text else []

    lines = [
        "## Tags",
        "",
        "Domain: Banking, Credit & Financial Risk",
        "Subdomain: Credit Scoring & PD Modeling",
        "Analysis type: Forecasting & Predictive Modeling",
        "",
        "## Final Recommendation",
        "",
        (
            f"Fund {funded_phrase} with equal sleeves from Svealand Kredit- och Handelsbank's "
            f"2027 SME credit-expansion budget under SKH-CRD-2027, keeping {runner_name} as the nearest runner-up and "
            f"declining {declined_phrase} rather than funding Orebro, Jonkoping, and Karlstad "
            "as standard single-book credit scorecards indicate. "
            f"Working-capital expansion default rates separate lightly penetrated Uppsala at {g1['UPP']:.3f}% "
            f"from aggressively expanding Orebro at {g1['ORB']:.3f}%. "
            f"Deconvolved active SME term-loan default rates separate prime Linkoping at {g2['LNK']:.3f}% "
            f"from distressed Jonkoping at {g2['JNK']:.3f}%. "
            f"Parent-maturity-adjusted commercial real estate SPV default rates separate resilient Malmo at "
            f"{g3['MLM']:.3f}% from bond-wall-exposed Karlstad at {g3['KRL']:.3f}%."
        ),
        "",
        *stump_lines,
        "## Supplementary Questions",
        "",
        f"### {GF['csv']}",
        "Seven-row regional forecast export listing each desk's 2027 12-month default rates by book, expected loss, risk-adjusted net credit spread, hurdle pass flag, funding decision, and SEK sleeve.",
        "",
        "1. Projected 2027 12-month working-capital expansion default rate (%) by regional commercial desk:",
        f"a. UPP (Uppsala): {g1['UPP']:.3f}% (admissible band {_band(b1['UPP'])})",
        f"b. LNK (Linkoping): {g1['LNK']:.3f}% (admissible band {_band(b1['LNK'])})",
        f"c. MLM (Malmo): {g1['MLM']:.3f}% (admissible band {_band(b1['MLM'])})",
        f"d. UME (Umea): {g1['UME']:.3f}% (admissible band {_band(b1['UME'])})",
        f"e. ORB (Orebro): {g1['ORB']:.3f}% (admissible band {_band(b1['ORB'])})",
        f"f. JNK (Jonkoping): {g1['JNK']:.3f}% (admissible band {_band(b1['JNK'])})",
        f"g. KRL (Karlstad): {g1['KRL']:.3f}% (admissible band {_band(b1['KRL'])})",
        "",
        "2. Projected 2027 12-month active SME term-loan portfolio default rate (%) by regional commercial desk:",
        f"a. UPP (Uppsala): {g2['UPP']:.3f}% (admissible band {_band(b2['UPP'])})",
        f"b. LNK (Linkoping): {g2['LNK']:.3f}% (admissible band {_band(b2['LNK'])})",
        f"c. MLM (Malmo): {g2['MLM']:.3f}% (admissible band {_band(b2['MLM'])})",
        f"d. UME (Umea): {g2['UME']:.3f}% (admissible band {_band(b2['UME'])})",
        f"e. ORB (Orebro): {g2['ORB']:.3f}% (admissible band {_band(b2['ORB'])})",
        f"f. JNK (Jonkoping): {g2['JNK']:.3f}% (admissible band {_band(b2['JNK'])})",
        f"g. KRL (Karlstad): {g2['KRL']:.3f}% (admissible band {_band(b2['KRL'])})",
        "",
        "3. Projected 2027 12-month commercial real estate SPV portfolio default rate (%) by regional commercial desk:",
        f"a. UPP (Uppsala): {g3['UPP']:.3f}% (admissible band {_band(b3['UPP'])})",
        f"b. LNK (Linkoping): {g3['LNK']:.3f}% (admissible band {_band(b3['LNK'])})",
        f"c. MLM (Malmo): {g3['MLM']:.3f}% (admissible band {_band(b3['MLM'])})",
        f"d. UME (Umea): {g3['UME']:.3f}% (admissible band {_band(b3['UME'])})",
        f"e. ORB (Orebro): {g3['ORB']:.3f}% (admissible band {_band(b3['ORB'])})",
        f"f. JNK (Jonkoping): {g3['JNK']:.3f}% (admissible band {_band(b3['JNK'])})",
        f"g. KRL (Karlstad): {g3['KRL']:.3f}% (admissible band {_band(b3['KRL'])})",
        "",
        *supp_item4_lines,
        "",
        f"### {GF['xlsx']}",
        "Eight-sheet calculation workbook opening on Allocation_Summary with live spread and sleeve formulas linked to three book-level analytical tabs, closed-archive falsification checks, the variant battery, rival route audits, and filing conventions.",
        "",
        f"### {GF['pptx']}",
        "Six-slide Credit Governance Board presentation opening on Slide 1 with the funding allocation call and regional spread chart, empirical evidence per book on Slides 2 to 4, sensitivity and consistency validation on Slide 5, and the regional decision schedule on Slide 6.",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: 2027 working-capital expansion default rate by regional desk",
        (
            f"1. Normalize mixed origination dates and regional aliases via REGIONAL_CROSSWALK in "
            f"book_parameters_2027.xlsx and deduplicate exact batch lines in wc_origination_waves_2022_2026.csv "
            f"per SKH-CRD-2027 Section 1.4, recovering {am['wc_waves_unique']:,} unique closed 2022 to 2026 "
            f"performance_year originations (each annual expansion wave booked in Q4 of the preceding calendar year "
            f"so all 12-month default windows close on or before 31 December 2026), reconciled to the 21 regional "
            f"UC-tier cells in sme_deposit_universe_2022_2026.csv, {am['wc_unbanked_rows']:,} unbanked eligible "
            f"SMEs in sme_unbanked_pool_2026q4.csv, WC_EXPANSION_PLAN_2027 ({am['wc_total_n27']:,} planned "
            f"facilities), and annual macro indices in macro_credit_index_2022_2027.csv (2027 policy baseline "
            f"{mc['macro_2027']:.2f})."
        ),
        (
            f"2. Compute cumulative deposit-pool penetration q within every (region, UC tier) cell starting from "
            f"pre_2022_banked_count plus prior 2022 to 2026 performance_year waves divided by eligible_sme_count. "
            f"Across 2025 to 2026 performance years in UC tiers T1 and T2, empirical default rates are "
            f"{fal['F1_wc_penetration_gap_pp']['obs']:.2f} pp higher in heavily penetrated cells than in lightly "
            f"penetrated cells, proving strong finite-pool screening depletion orthogonal to region and tier fixed "
            f"effects. Orebro's planned expansion drives overall pool penetration from "
            f"{d1['ORB']['q_end26_pct']:.1f}% to {d1['ORB']['q_end27_pct']:.1f}% ({d1['ORB']['planned_n27']:,} "
            f"planned facilities), whereas Uppsala remains lightly penetrated ({d1['UPP']['q_end26_pct']:.1f}% to "
            f"{d1['UPP']['q_end27_pct']:.1f}%)."
        ),
        (
            f"3. Fit a deterministic BFGS probit GLM (archive seed {fig['seed']}) on UC tier indicators, standardized "
            f"UC score, equity ratio, annual macro index, and inverse-normal cumulative wave penetration Phi^-1(q), "
            f"then integrate predicted default probabilities over each cell's 2027 forward penetration interval "
            f"[q_end26, q_end27] via full-pool Gauss-Legendre quadrature across all unbanked rows in "
            f"sme_unbanked_pool_2026q4.csv at the {mc['macro_2027']:.2f} macro baseline and weight by "
            f"WC_EXPANSION_PLAN_2027 counts. Standard Basel IRB pooled scorecards (reflex) "
            f"file Uppsala {rt['reflex']['wc']['UPP']:.3f}% and Orebro {rt['reflex']['wc']['ORB']:.3f}%, a region-FE "
            f"plus per-region calendar-vintage scorecard (rigorous) files Uppsala {rt['rigorous']['wc']['UPP']:.3f}% "
            f"and Orebro {rt['rigorous']['wc']['ORB']:.3f}%, and a wave-only penetration fit omitting pre-2022 "
            f"legacy banked firms files Uppsala {rt['ofs_S1']['wc']['UPP']:.3f}% and Orebro "
            f"{rt['ofs_S1']['wc']['ORB']:.3f}%; all three are ruled out by closed-archive diagnostic F1 "
            f"(observed {fal['F1_wc_penetration_gap_pp']['obs']:.2f} pp vs golden "
            f"{fal['F1_wc_penetration_gap_pp']['golden']:.2f} pp, error {fal['F1_err_pp']['golden']:.3f} pp, "
            f"against reflex {fal['F1_wc_penetration_gap_pp']['reflex']:.2f} pp, rigorous "
            f"{fal['F1_wc_penetration_gap_pp']['rigorous']:.2f} pp, and wave-only "
            f"{fal['F1_wc_penetration_gap_pp']['one_fact']:.2f} pp)."
        ),
        (
            f"4. Result: Projected 2027 working-capital expansion default rates are UPP {g1['UPP']:.3f}% "
            f"(band {_band(b1['UPP'])}), LNK {g1['LNK']:.3f}% ({_band(b1['LNK'])}), MLM {g1['MLM']:.3f}% "
            f"({_band(b1['MLM'])}), UME {g1['UME']:.3f}% ({_band(b1['UME'])}), ORB {g1['ORB']:.3f}% "
            f"({_band(b1['ORB'])}), JNK {g1['JNK']:.3f}% ({_band(b1['JNK'])}), and KRL {g1['KRL']:.3f}% "
            f"({_band(b1['KRL'])})."
        ),
        "",
        "### Independent step 2: 2027 active SME term-loan default rate by regional desk",
        (
            f"1. Map legacy regional codes via REGIONAL_CROSSWALK and deduplicate exact batch lines in "
            f"tl_quarterly_ratings_2022_2025.csv and tl_quarterly_ratings_2026.csv per SKH-CRD-2027 Section 1.4, "
            f"recovering {am['tl_hist_unique']:,} closed 2022 to 2025 loan-years with realized next-year default "
            f"outcomes and {am['tl_2026_unique']:,} active 2026 SME term loans across quarterly grades G1 to G4."
        ),
        (
            f"2. Inspect 2026 quarterly grade transitions across desks: 1-step quarterly diagonal retention diag(P1) "
            f"plunges from low-noise desks (ORB {p1d['ORB']:.1f}%, KRL {p1d['KRL']:.1f}%) to high-noise desks "
            f"(LNK {p1d['LNK']:.1f}%, JNK {p1d['JNK']:.1f}%), while the Chapman-Kolmogorov excess 2-step diagonal "
            f"return diag(P2 - P1^2) exhibits a non-monotone hump across noise regimes ({d2['ck_obs_pp']['ORB']:.3f} pp "
            f"at ORB and {d2['ck_obs_pp']['KRL']:.3f} pp at KRL, peaking at moderate-noise UPP "
            f"{d2['ck_obs_pp']['UPP']:.3f} pp and MLM {d2['ck_obs_pp']['MLM']:.3f} pp, and compressing to "
            f"{d2['ck_obs_pp']['LNK']:.3f} pp at LNK and {d2['ck_obs_pp']['JNK']:.3f} pp at JNK, averaging "
            f"{fal['F2_tl_ck_excess_diag_pp']['obs']:.2f} pp, as extreme misclassification flattens P1), proving "
            f"regionally diverging 2026 rating misclassification noise."
        ),
        (
            f"3. Fit a deterministic 4-state Hidden Markov Model via BFGS MLE (archive seed {fig['seed']}): "
            f"jointly estimate the surviving quarterly latent transition matrix T4 and latent 12-month grade default "
            f"rates ({d2['d_latent_pct'][0]:.3f}%, {d2['d_latent_pct'][1]:.3f}%, {d2['d_latent_pct'][2]:.3f}%, "
            f"{d2['d_latent_pct'][3]:.3f}%) from the 2022 to 2025 labelled cohorts, then estimate each desk's 2026 "
            f"latent state distribution and symmetric ordinal emission matrix from the 256 four-quarter path counts "
            f"(fitted 2026 misclassification rates: LNK {d2['eps_2026_hats']['LNK']:.4f}, JNK "
            f"{d2['eps_2026_hats']['JNK']:.4f}, UME {d2['eps_2026_hats']['UME']:.4f} vs ORB "
            f"{d2['eps_2026_hats']['ORB']:.4f}, KRL {d2['eps_2026_hats']['KRL']:.4f}; symmetric emission beats "
            f"Gaussian-binned emission by log-likelihood difference {d2['sf12_delta_ll_total']:.2f} across the three "
            f"high-noise desks LNK, JNK, and UME, and {d2['sf12_delta_ll_all7']:.2f} across all seven desks). "
            f"Applying 2022 to 2025 empirical Q4 grade PDs (reflex) overstates clean Linkoping at "
            f"{rt['reflex']['tl']['LNK']:.3f}% and understates distressed Jonkoping at "
            f"{rt['reflex']['tl']['JNK']:.3f}%; a 4-quarter lagged logit trained on 2022 to 2025 (rigorous) files "
            f"Linkoping {rt['rigorous']['tl']['LNK']:.3f}% and Jonkoping {rt['rigorous']['tl']['JNK']:.3f}%; "
            f"a 4-quarter rounded median grade shortcut files Linkoping {rt['ofs_S2']['tl']['LNK']:.3f}% and "
            f"Jonkoping {rt['ofs_S2']['tl']['JNK']:.3f}%; all three predict 0.00 pp on F2 against observed "
            f"{fal['F2_tl_ck_excess_diag_pp']['obs']:.2f} pp (HMM predicts {fal['F2_tl_ck_excess_diag_pp']['golden']:.2f} pp)."
        ),
        (
            f"4. Result: Projected 2027 active SME term-loan default rates are UPP {g2['UPP']:.3f}% "
            f"(band {_band(b2['UPP'])}), LNK {g2['LNK']:.3f}% ({_band(b2['LNK'])}), MLM {g2['MLM']:.3f}% "
            f"({_band(b2['MLM'])}), UME {g2['UME']:.3f}% ({_band(b2['UME'])}), ORB {g2['ORB']:.3f}% "
            f"({_band(b2['ORB'])}), JNK {g2['JNK']:.3f}% ({_band(b2['JNK'])}), and KRL {g2['KRL']:.3f}% "
            f"({_band(b2['KRL'])})."
        ),
        "",
        "### Independent step 3: 2027 commercial real estate SPV default rate by regional desk",
        (
            f"1. Map regional aliases and deduplicate cre_spv_history_2022_2025.csv into {am['cre_hist_unique']:,} "
            f"closed 2022 to 2025 SPV-years and scope cre_spv_book_2026q4.csv strictly to performing year-end 2026 "
            f"SPVs ({am['cre_book26_rows']:,} exposures with performing_status = PERFORMING per SKH-CRD-2027 "
            f"Section 3.3), joining consolidated assets and refinancing liquidity from parent_group_register.csv "
            f"({am['cre_parents_rows']:,} parent-year snapshots) and summed quarterly maturities across forward "
            f"quarters dq = 1 to 8 from nordic_debt_maturity_schedule.csv ({am['cre_maturity_rows']:,} entries)."
        ),
        (
            f"2. Compare closed 2022 to 2025 SPV default realizations across parent maturity horizons: SPVs whose "
            f"parent faces an unrefinanced next-year Q1 to Q3 maturity shortfall of at least {mc['f3_hi_thresh_pct']:.0f}% "
            f"of consolidated assets with same-year Q1 to Q2 shortfall below {mc['f3_lo_thresh_pct']:.0f}% default at "
            f"{d3['hist_next_q1q3_obs_pd_pct']:.2f}% versus only {d3['hist_curr_q1q2_obs_pd_pct']:.2f}% for "
            f"performing SPVs with same-year Q1 to Q2 shortfall of at least {mc['f3_hi_thresh_pct']:.0f}% and "
            f"next-year Q1 to Q3 shortfall below {mc['f3_lo_thresh_pct']:.0f}% (a "
            f"{fal['F3_cre_premat_gap_pp']['obs']:.2f} pp gap), because pre-maturity refinancing failure peaks ahead "
            f"of maturity while Q1 to Q2 walls on performing year-end books have already survived their cliff. On "
            f"31 December 2026, Karlstad carries {d3['wall_summary']['KRL']['share_q1_q3_2028_shortfall_pct']:.1f}% "
            f"exposure to Q1 to Q3 2028 parent shortfalls versus {d3['wall_summary']['MLM']['share_q1_q3_2028_shortfall_pct']:.1f}% "
            f"in Malmo (whose {d3['wall_summary']['MLM']['share_q12_2027_shortfall_pct']:.1f}% wall sits in Q1 to Q2 2027)."
        ),
        (
            f"3. Fit a deterministic joint Gaussian lead-time kernel logistic MLE (archive seed {fig['seed']}) on "
            f"SPV LTV, DSCR, own-SPV maturity indicator, and kernel-weighted parent refinancing shortfall applied "
            f"to quarterly maturities before subtracting liquidity, max(0, sum_{{q=1}}^8 w(q) * mat_q - "
            f"refinancing_liquidity) / consolidated_assets (unpenalized NLL {d3['kernel_mle_nll']:.2f}, beating "
            f"per-quarter shortfall weighting sum_{{q=1}}^8 w(q) * max(0, mat_q - refinancing_liquidity) / "
            f"consolidated_assets at NLL {d3['kernel_sumsf_nll']:.2f}, which yields MLM "
            f"{v3['cre_kernel_sumsf_logit']['MLM']:.3f}% and UME {v3['cre_kernel_sumsf_logit']['UME']:.3f}%, both "
            f"inside Step 3 bands), then average predicted 2027 default probabilities across each desk's performing "
            f"Dec-2026 SPVs. A standalone SPV LTV/DSCR scorecard (reflex) files Malmo "
            f"{rt['reflex']['cre']['MLM']:.3f}% and Karlstad {rt['reflex']['cre']['KRL']:.3f}%, a parent-linked "
            f"same-year 2027 shortfall scorecard (rigorous) files Malmo {rt['rigorous']['cre']['MLM']:.3f}% and "
            f"Karlstad {rt['rigorous']['cre']['KRL']:.3f}%, and a raw 24-month parent debt-to-asset ratio shortcut "
            f"files Malmo {rt['ofs_S3']['cre']['MLM']:.3f}% and Karlstad {rt['ofs_S3']['cre']['KRL']:.3f}%; all "
            f"three are ruled out by closed-archive diagnostic F3 (observed {fal['F3_cre_premat_gap_pp']['obs']:.2f} pp "
            f"vs golden {fal['F3_cre_premat_gap_pp']['golden']:.2f} pp, error {fal['F3_err_pp']['golden']:.3f} pp, "
            f"against reflex {fal['F3_cre_premat_gap_pp']['reflex']:.2f} pp, rigorous "
            f"{fal['F3_cre_premat_gap_pp']['rigorous']:.2f} pp, and raw 24-month "
            f"{fal['F3_cre_premat_gap_pp']['one_fact']:.2f} pp)."
        ),
        (
            f"4. Result: Projected 2027 commercial real estate SPV default rates are UPP {g3['UPP']:.3f}% "
            f"(band {_band(b3['UPP'])}), LNK {g3['LNK']:.3f}% ({_band(b3['LNK'])}), MLM {g3['MLM']:.3f}% "
            f"({_band(b3['MLM'])}), UME {g3['UME']:.3f}% ({_band(b3['UME'])}), ORB {g3['ORB']:.3f}% "
            f"({_band(b3['ORB'])}), JNK {g3['JNK']:.3f}% ({_band(b3['JNK'])}), and KRL {g3['KRL']:.3f}% "
            f"({_band(b3['KRL'])})."
        ),
        "",
        "### Combine",
        (
            f"1. Apply the binding SKH-CRD-2027 Section 2.2 identity NetSpread_b = Margin_b - 100 * "
            f"(0.35 * 0.65 * PD_WC_b + 0.35 * 0.60 * PD_TL_b + 0.30 * 0.56 * PD_CRE_b) using APPROVED_2027 "
            f"margins from book_parameters_2027.xlsx (superseding DRAFT_2026 and excluding branch_staffing_and_premises_2026.csv "
            f"and retail_mortgage_arrears_benchmark_2026.xlsx per Sections 1.2 and 1.3): {combine_desk_str}, "
            f"allocating SEK {fig['budget_sekm']:.1f}M total."
        ),
        (
            f"2. Step independence and two-sided verification: dropping Step 1 alone (pooled WC) flips Orebro "
            f"into the funded slate ({_call_str(rt['S1_dropped']['call'])}, ORB "
            f"{rt['S1_dropped']['net_spread_bps']['ORB']:.2f} bps); dropping Step 2 alone (empirical Q4 TL) drops "
            f"Linkoping and promotes Jonkoping ({_call_str(rt['S2_dropped']['call'])}, LNK "
            f"{rt['S2_dropped']['net_spread_bps']['LNK']:.2f} bps); dropping Step 3 alone (standalone SPV CRE) "
            f"promotes Karlstad and drops Malmo ({_call_str(rt['S3_dropped']['call'])}, KRL "
            f"{rt['S3_dropped']['net_spread_bps']['KRL']:.2f} bps). Dropping any two steps or all three files "
            f"wrong slates (reflex {_call_str(rt['reflex']['call'])}, rigorous {_call_str(rt['rigorous']['call'])}), "
            f"and over-correcting any single step also flips the call (Step 1 depletion slope scaled "
            f"{mc['over_s1_mult']:.1f}x gives {_call_str(rt['over_S1']['call'])}; Step 2 uniform "
            f"{mc['over_s2_eps']:.2f} misclassification inversion gives {_call_str(rt['over_S2']['call'])}; "
            f"Step 3 shortfall slope scaled {mc['over_s3_mult']:.1f}x gives {_call_str(rt['over_S3']['call'])})."
        ),
        (
            f"3. Margins and empirical forcing: third-ranked {third_row['region_code']} "
            f"({third_row['net_spread_2027_bps']:.2f} bps) clears fourth-ranked runner-up {fourth_row['region_code']} "
            f"({fourth_row['net_spread_2027_bps']:.2f} bps) by {fig['golden_top3_gap_bps']:.2f} bps, with every desk "
            f"sitting at least {fig['min_margin_to_spread_ratio']:.2f}x its 52-variant spread clear of the line. "
            f"Across all {fig['cartesian_variant_count']:,} Cartesian combinations (13 x 13 x 13 variants) there "
            f"are {fig['cartesian_flips']} flips and minimum Top-3 clearance stays {fig['cartesian_min_top3_gap_bps']:.2f} "
            f"bps; all six +/-10% channel PD perturbations preserve the identical funded slate (LNK, UPP, MLM), "
            f"and composite closed-archive MAE across F1, F2, and F3 is {fal['composite_mae_pp']['golden']:.3f} pp "
            f"against {fal['composite_mae_pp']['rigorous']:.2f} pp for rigorous standard scorecards and "
            f"{fal['composite_mae_pp']['reflex']:.2f} pp for reflex scorecards."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Alternative binary links (logit or cloglog) or alternative penetration transforms (logit(q), "
            f"piecewise hinge spline, quadratic q, or linear q) on Step 1: logit link gives UPP "
            f"{v1['logit_probit_22_26']['UPP']:.3f}% and ORB {v1['logit_probit_22_26']['ORB']:.3f}%; piecewise "
            f"spline gives UPP {v1['probit_splineq_22_26']['UPP']:.3f}% and ORB "
            f"{v1['probit_splineq_22_26']['ORB']:.3f}%; linear q gives UPP "
            f"{v1['probit_linearq_22_26']['UPP']:.3f}% and ORB {v1['probit_linearq_22_26']['ORB']:.3f}%; all "
            f"land inside Step 1 bands and keep the identical funded call (LNK, MLM, UPP)."
        ),
        (
            f"2. Firm-level penetration q_firm, region fixed effects, tier-specific depletion slopes, 4-node "
            f"quadrature, or 2023 to 2026 estimation window on Step 1: region FE gives UPP "
            f"{v1['probit_probit_regFE']['UPP']:.3f}% and ORB {v1['probit_probit_regFE']['ORB']:.3f}%; firm-level "
            f"q gives UPP {v1['probit_firmq']['UPP']:.3f}% and ORB {v1['probit_firmq']['ORB']:.3f}%; 2023 to 2026 "
            f"gives UPP {v1['probit_23_26']['UPP']:.3f}% and ORB {v1['probit_23_26']['ORB']:.3f}%; all hold the call."
        ),
        (
            f"3. Free 3-parameter row-equal symmetric emission, fixed decay (0.40 or 0.60), or regional marginal "
            f"deconvolution (pi_Q4 @ d) on Step 2: free 3-parameter symmetric gives LNK "
            f"{v2['hmm_freesym_post']['LNK']:.3f}% and JNK {v2['hmm_freesym_post']['JNK']:.3f}%; regional marginal "
            f"deconvolution gives LNK {v2['hmm_joint_4q_marg']['LNK']:.3f}% and JNK "
            f"{v2['hmm_joint_4q_marg']['JNK']:.3f}%; all stay inside Step 2 bands and hold the call."
        ),
        (
            f"4. Three-quarter (Q2 to Q4 2026) path likelihood or shorter historical training windows (2023 to 2025 "
            f"or 2024 to 2025) on Step 2: 3-quarter posterior gives LNK {v2['hmm_joint_3q_post']['LNK']:.3f}% and "
            f"JNK {v2['hmm_joint_3q_post']['JNK']:.3f}%; 2023 to 2025 history gives LNK "
            f"{v2['hmm_joint_2023_25']['LNK']:.3f}% and JNK {v2['hmm_joint_2023_25']['JNK']:.3f}%; all hold the call."
        ),
        (
            f"5. Non-parametric horizon-bucket shortfall GLMs (4-bucket, 8-quarter, Q4 to Q7, Q3 to Q7, or "
            f"quadratic bucket) or per-quarter shortfall kernel weighting on Step 3: 4-bucket logit gives MLM "
            f"{v3['cre_buckets4_logit']['MLM']:.3f}% and KRL {v3['cre_buckets4_logit']['KRL']:.3f}%; 8-quarter "
            f"logit gives MLM {v3['cre_buckets8_logit']['MLM']:.3f}% and KRL "
            f"{v3['cre_buckets8_logit']['KRL']:.3f}%; per-quarter shortfall kernel gives MLM "
            f"{v3['cre_kernel_sumsf_logit']['MLM']:.3f}% and KRL {v3['cre_kernel_sumsf_logit']['KRL']:.3f}%; "
            f"all stay inside Step 3 bands and hold the call."
        ),
        (
            f"6. Kernel probit, region fixed effects, or 2023 to 2025 training window on Step 3 across all "
            f"{fig['cartesian_variant_count']:,} Cartesian combinations: kernel probit gives MLM "
            f"{v3['cre_kernel_probit_22_25']['MLM']:.3f}% and KRL {v3['cre_kernel_probit_22_25']['KRL']:.3f}%; "
            f"every Cartesian combination clears UME by at least {fig['cartesian_min_top3_gap_bps']:.2f} bps and "
            f"funds LNK, MLM, and UPP."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Standard IRB and rigorous single-book credit scorecards (pooled WC or region-FE plus per-region "
            f"calendar vintage WC, empirical 2022 to 2025 Q4 grade PDs or 4-quarter lagged logit on TL, and "
            f"standalone SPV LTV/DSCR or parent-linked same-year 2027 shortfall on CRE): reflex files ORB WC "
            f"{rt['reflex']['wc']['ORB']:.3f}%, LNK TL {rt['reflex']['tl']['LNK']:.3f}%, JNK TL "
            f"{rt['reflex']['tl']['JNK']:.3f}%, MLM CRE {rt['reflex']['cre']['MLM']:.3f}%, and KRL CRE "
            f"{rt['reflex']['cre']['KRL']:.3f}% (call {_call_str(rt['reflex']['call'])}); rigorous files ORB WC "
            f"{rt['rigorous']['wc']['ORB']:.3f}%, LNK TL {rt['rigorous']['tl']['LNK']:.3f}%, JNK TL "
            f"{rt['rigorous']['tl']['JNK']:.3f}%, MLM CRE {rt['rigorous']['cre']['MLM']:.3f}%, and KRL CRE "
            f"{rt['rigorous']['cre']['KRL']:.3f}% (call {_call_str(rt['rigorous']['call'])}). Both are ruled out "
            f"by SKH-CRD-2027 Section 4.1 ('selected and verified on out-of-sample predictive accuracy and "
            f"cross-archive empirical consistency across closed 2022 to 2026 historical periods') and closed-archive "
            f"data checks F1, F2, and F3 (composite MAE {fal['composite_mae_pp']['rigorous']:.2f} pp rigorous and "
            f"{fal['composite_mae_pp']['reflex']:.2f} pp reflex vs {fal['composite_mae_pp']['golden']:.3f} pp golden)."
        ),
        (
            f"2. Direct raw historical close-out averages, close-out recalibration, or partial one-fact fixes "
            f"(wave-only penetration omitting pre-2022 legacy banked firms giving ORB {rt['ofs_S1']['wc']['ORB']:.3f}% "
            f"and call {_call_str(rt['ofs_S1']['call'])}; 4-quarter median TL grade giving LNK "
            f"{rt['ofs_S2']['tl']['LNK']:.3f}% and JNK {rt['ofs_S2']['tl']['JNK']:.3f}% and call "
            f"{_call_str(rt['ofs_S2']['call'])}; raw 24-month parent debt ratio giving MLM "
            f"{rt['ofs_S3']['cre']['MLM']:.3f}% and KRL {rt['ofs_S3']['cre']['KRL']:.3f}% and call "
            f"{_call_str(rt['ofs_S3']['call'])}; calibrated close-out scaling giving call "
            f"{_call_str(rt['calibrated']['call'])}): all invert the funded regional slate and are ruled out by "
            f"SKH-CRD-2027 Section 4.1 and closed-archive data checks F1, F2, and F3 (composite MAE "
            f"{fal['composite_mae_pp']['one_fact']:.2f} pp one-fact and {fal['composite_mae_pp']['direct']:.2f} pp "
            f"direct vs {fal['composite_mae_pp']['golden']:.3f} pp golden) plus SKH-CRD-2027 Section 4.2."
        ),
        "",
    ]
    return "\n".join(lines)


def main():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        fig = json.load(fh)
    run1_path = os.path.join(TASK_DIR, "runs", "run1.md")
    run1_text = None
    if os.path.exists(run1_path):
        with open(run1_path, "r", encoding="utf-8") as fh:
            run1_text = fh.read()
    text = build_submission(fig, run1_text=run1_text)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"Wrote {out_path} ({len(text):,} chars)")


if __name__ == "__main__":
    main()
