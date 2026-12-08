#!/usr/bin/env python3
"""Core mathematical engine and Holistic Audit v6 corelib verification for ag_task12 v3.

Organisation: Brabant-Schelde Kredietbank NV (BSK, Belgium, EUR)
Domain: banking-credit-financial-risk / collections-recovery / opportunity-sizing-decision
Decision: Retain in-house vs Sell to external debt purchaser across 7 Belgian regional distressed
installment-credit portfolios for 2027 (Retain iff Net_2027_Recovery_Pct >= External_Bid_Pct + 2.50 pp).

Three strictly independent raw-operations engineering subsystems (zero cross-step coupling):
  - Step 1 (S1, stopped_units_return): Projected 2027 external unsecured borrower cash recovery (% face)
    from 36 months of raw account-month payment histories (account_monthly_payment_tape_2024_2026.csv),
    reconstructing non-monotonic silence-duration x Belgian seasonal (vakantiegeld / year-end) reactivation
    hazards and post-reactivation cash streams; validated by out-of-time 2026 full-book backtest (F1).
  - Step 2 (S2, turnover_not_stock_driver): Projected 2027 direct servicing & legal handling cost (% face)
    from raw case-workflow event logs, handler-assignment transfers, noisy shared-center GL invoices,
    and the 2027 servicing/panel-rotation schedule; validated on held-out 2026 cost-center GL invoices (F2).
  - Step 3 (S3, served_state_outlives_source_failure): Projected 2027 third-party credit-guarantee payout
    recovery (% face) from cached ACTIVE guarantee registers, interval-censored periodic credit reviews
    across varying review intervals and post-Jul-2025 regional scheme tightening, and formal claim payouts;
    validated on 2026 claim-filing approval rates by staleness bin (F3).
"""
import os
import sys
import numpy as np
from scipy.optimize import least_squares, minimize

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 1273
HURDLE_BUFFER_PP = 2.50

BOOKS = [
    "LUIK-MAAS",
    "CHAR-SAMB",
    "GENT-LEIE",
    "ANTW-NOORD",
    "LEUV-BRAB",
    "BRUG-KUST",
    "NAMU-ARDE",
]

# 4 shared regional cost centers (each serves 2 portfolios: 7 active + 1 legacy runoff RUNOFF-KEM)
ALL_BOOKS_COST = BOOKS + ["RUNOFF-KEM"]
COST_CENTERS = {
    "CC-WALLONIA": ["LUIK-MAAS", "CHAR-SAMB"],
    "CC-FLANDERS-W": ["GENT-LEIE", "BRUG-KUST"],
    "CC-BRABANT": ["LEUV-BRAB", "NAMU-ARDE"],
    "CC-ANTWERP": ["ANTW-NOORD", "RUNOFF-KEM"],
}
BOOK_TO_CC = {b: cc for cc, bs in COST_CENTERS.items() for b in bs}

SCHEMES = ["VLAIO-KMO", "SOWALFIN-REG", "FED-GARANTIE"]

# External binding bids (% of 31 Dec 2026 face balance; realistic European unsecured NPL secondary-market bids)
# Retain hurdle = bid_pct + 2.50 pp
BOOK_META = {
    "LUIK-MAAS": dict(
        name="Liege & Meuse Valley", legacy="BSK-R1", n_accts=610, mean_face=7850.0,
        bid_pct=8.80, salaried_share=0.84,
        # S1: big late-2025/2026 silent wave (d=7..14 mo at Dec-2026) -> surges in 2027!
        s1_wave_profile="fresh_silent_wave",
        # S2: normal balanced 2027 turnover
        s2_2027_legal_rate=0.46, s2_2027_break_rate=0.74, s2_2027_xfer_rate=0.38,
        # S3: modest fresh FED-GARANTIE coverage (so direct S3 does NOT mask S1 error!)
        s3_active_share=0.26, s3_cap_ratio=0.192, s3_scheme_w=[0.12, 0.14, 0.74],
        s3_stale_lo=0.8, s3_stale_hi=3.2,
    ),
    "CHAR-SAMB": dict(
        name="Charleroi & Sambre Basin", legacy="BSK-R2", n_accts=590, mean_face=7620.0,
        bid_pct=8.40, salaried_share=0.82,
        s1_wave_profile="fresh_silent_wave",
        s2_2027_legal_rate=0.49, s2_2027_break_rate=0.78, s2_2027_xfer_rate=0.41,
        s3_active_share=0.25, s3_cap_ratio=0.188, s3_scheme_w=[0.12, 0.16, 0.72],
        s3_stale_lo=0.9, s3_stale_hi=3.4,
    ),
    "GENT-LEIE": dict(
        name="Ghent & Lys Corridor", legacy="BSK-R3", n_accts=720, mean_face=5740.0,
        bid_pct=8.10, salaried_share=0.62,
        s1_wave_profile="steady_balanced",
        # S2: high open stock (720 smaller accounts -> huge stock-allocated cost!) but VERY LOW 2027 turnover
        s2_2027_legal_rate=0.10, s2_2027_break_rate=0.16, s2_2027_xfer_rate=0.08,
        # S3: fresh FED-GARANTIE (small direct bias, cleanly flips if S3 over-corrected!)
        s3_active_share=0.34, s3_cap_ratio=0.205, s3_scheme_w=[0.10, 0.10, 0.80],
        s3_stale_lo=0.6, s3_stale_hi=2.8,
    ),
    "ANTW-NOORD": dict(
        name="Antwerp North & Port", legacy="BSK-R4", n_accts=620, mean_face=8420.0,
        bid_pct=9.80, salaried_share=0.68,
        # S1: exhausted 2024 wave -> paid heavily in 2025/2026, Dec-2026 silent stock is old (>24 mo) -> drops in 2027!
        s1_wave_profile="exhausted_old_silent",
        s2_2027_legal_rate=0.44, s2_2027_break_rate=0.71, s2_2027_xfer_rate=0.36,
        s3_active_share=0.58, s3_cap_ratio=0.205, s3_scheme_w=[0.32, 0.20, 0.48],
        s3_stale_lo=2.5, s3_stale_hi=8.5,
    ),
    "LEUV-BRAB": dict(
        name="Leuven & Flemish Brabant", legacy="BSK-R5", n_accts=560, mean_face=8150.0,
        bid_pct=6.10, salaried_share=0.64,
        s1_wave_profile="steady_balanced",
        # S2: moderate stock, HUGE 2027 panel-rotation + fresh forbearance expiry turnover -> cost surges!
        s2_2027_legal_rate=1.48, s2_2027_break_rate=2.24, s2_2027_xfer_rate=1.38,
        s3_active_share=0.61, s3_cap_ratio=0.212, s3_scheme_w=[0.28, 0.24, 0.48],
        s3_stale_lo=1.5, s3_stale_hi=5.5,
    ),
    "BRUG-KUST": dict(
        name="Bruges & West Coast", legacy="BSK-R6", n_accts=600, mean_face=7910.0,
        bid_pct=8.80, salaried_share=0.63,
        s1_wave_profile="steady_balanced",
        s2_2027_legal_rate=0.47, s2_2027_break_rate=0.73, s2_2027_xfer_rate=0.39,
        # S3: high nominal ACTIVE share (0.79) + heavy VLAIO-KMO + VERY STALE certificates (11..19 mo) -> collapses!
        s3_active_share=0.79, s3_cap_ratio=0.268, s3_scheme_w=[0.74, 0.16, 0.10],
        s3_stale_lo=11.2, s3_stale_hi=18.8,
    ),
    "NAMU-ARDE": dict(
        name="Namur & Ardennes", legacy="BSK-R7", n_accts=570, mean_face=7540.0,
        bid_pct=7.90, salaried_share=0.61,
        s1_wave_profile="steady_balanced",
        s2_2027_legal_rate=0.45, s2_2027_break_rate=0.70, s2_2027_xfer_rate=0.37,
        # S3: high nominal ACTIVE share (0.76) + heavy SOWALFIN-REG + VERY STALE certificates (10.5..18.2 mo) -> collapses!
        s3_active_share=0.76, s3_cap_ratio=0.262, s3_scheme_w=[0.14, 0.76, 0.10],
        s3_stale_lo=10.6, s3_stale_hi=18.2,
    ),
}

# Realistic non-round operational physics parameters (zero cartoon round constants)
# S1: Active payer & Dormant reactivation physics
S1_TRUE = dict(
    act_p0=0.662,           # active payer (d=0) monthly continuation base
    act_decay=0.394,        # decay per missed month for d=1..5
    act_pay_mu=0.0238,      # mean monthly payment as share of face while active
    act_pay_sig=0.46,       # realistic log-normal dispersion (account-month noise!)
    # Dormant (d >= 6) non-monotonic reactivation hazard peaking around d_peak = 12.7 mo
    dorm_base_sal=0.0985,   # peak monthly hazard for salaried borrowers at base season=1
    dorm_base_self=0.0218,  # peak monthly hazard for self-employed borrowers
    dorm_peak_d=12.7,       # peak silence duration (months) when judicial wage-attachment lands
    dorm_log_w=0.415,       # log-duration width
    dorm_tail_floor=0.0014, # tiny residual drip for very old silent accounts (d > 30)
    # Calendar-month Belgian sweep seasonality (1..12): May/Jun vakantiegeld, Nov/Dec 13th-month
    season_mult=np.array([0.66, 0.68, 0.72, 0.78, 2.38, 2.26, 0.69, 0.64, 0.74, 0.81, 2.08, 2.16]),
    react_lump_mu=0.208,    # lump-sum intercept share of face on reactivation month
    react_lump_sig=0.48,    # realistic dispersion
)

# S2: Shared-center monthly GL cost physics (EUR per unit, realistic 8.8% monthly multiplicative noise)
S2_TRUE = dict(
    c_stock=3.18,       # EUR per open account-month (routine statement/IT hosting)
    c_legal=214.60,     # EUR per new legal-notice entry
    c_break=128.40,     # EUR per broken-promise rework episode
    c_xfer=167.90,      # EUR per handler/bailiff-panel handoff transition
    gl_noise_sig=0.088, # realistic center-month GL noise (CV ~ 8.8%, R^2 ~ 0.88, NEVER >= 0.99)
)

# S3: Continuous interval-censored guarantee lapse hazard (per month) by scheme & regime
# Regime break at month 19 (2025-07-01): VLAIO-KMO & SOWALFIN-REG tightened audit enforcement
S3_TRUE = dict(
    break_month=19,  # 1..18 = Jan 2024..Jun 2025; 19..36 = Jul 2025..Dec 2026
    lam_pre={"VLAIO-KMO": 0.0214, "SOWALFIN-REG": 0.0193, "FED-GARANTIE": 0.0152},
    lam_post={"VLAIO-KMO": 0.0942, "SOWALFIN-REG": 0.0887, "FED-GARANTIE": 0.0161},
    payout_rate_mean=0.834,  # settled payout as share of guaranteed cap when claim is approved
    payout_rate_sig=0.115,   # realistic per-claim severity dispersion
    filing_lag_2027=5.6,     # mean months into 2027 until formal guarantee claim filing (per-account variation)
)


def _dormant_hazard(d_arr, is_sal, month_idx_0based, p=S1_TRUE):
    """True monthly reactivation probability for dormant accounts (d >= 6)."""
    d_f = np.maximum(d_arr.astype(float), 1.0)
    shape = np.exp(-0.5 * ((np.log(d_f) - np.log(p["dorm_peak_d"])) / p["dorm_log_w"]) ** 2)
    base = np.where(is_sal, p["dorm_base_sal"], p["dorm_base_self"])
    s_mult = p["season_mult"][month_idx_0based % 12]
    h = (base * shape + p["dorm_tail_floor"]) * s_mult
    return np.clip(h, 0.0005, 0.65)


def _active_pay_prob(d_arr, month_idx_0based, p=S1_TRUE):
    """True monthly payment probability for active/irregular accounts (0 <= d <= 5)."""
    s_mod = 1.0 + 0.08 * (p["season_mult"][month_idx_0based % 12] - 1.0)
    pr = p["act_p0"] * np.exp(-p["act_decay"] * d_arr) * s_mod
    return np.clip(pr, 0.02, 0.90)


def simulate_world(seed=SEED):
    """Simulate all three strictly independent Belgian distressed-credit operational subsystems."""
    rng = np.random.default_rng(seed)

    # =========================================================================
    # SUBSYSTEM 1: Raw 36-month account payment tape (Jan 2024 - Dec 2026) + 2027 truth
    # =========================================================================
    # Simulate 4,270 active delinquent accounts across 7 books over 36 observed months (m=0..35)
    # and compute exact expected 2027 truth (m=36..47) directly from Dec-2026 silence-age state.
    s1_accounts = []
    acct_offset = 0
    for b in BOOKS:
        m = BOOK_META[b]
        n = m["n_accts"]
        # Realistic log-normal ticket size around mean_face
        faces = m["mean_face"] * rng.lognormal(-0.5 * 0.34**2, 0.34, size=n)
        faces = np.round(faces, 2)
        is_sal = rng.random(n) < m["salaried_share"]

        # Construct realistic historical silence-age states over 2024-2026 so Dec-2026 states
        # naturally reflect each region's real operational wave:
        # - fresh_silent_wave (LUIK-MAAS, CHAR-SAMB): 78% entered delinquency in late 2025/2026
        #   so at Dec-2026 most salaried accounts sit at d = 6..12 mo (just entering peak reactivation!)
        # - exhausted_old_silent (ANTW-NOORD): large wave entered before 2024, leaving aged silent stock by Dec-2026
        # - steady_balanced: steady mix of active payers and dispersed silence ages
        prof = m["s1_wave_profile"]
        if prof == "fresh_silent_wave":
            n_early = int(0.22 * n)
            entry_m = np.concatenate([
                np.zeros(n_early, dtype=int),
                rng.integers(24, 32, size=n - n_early),
            ])
            d_init = np.concatenate([
                rng.integers(0, 18, size=n_early),
                rng.integers(2, 5, size=n - n_early),
            ])
        elif prof == "exhausted_old_silent":
            n_old = int(0.28 * n)
            entry_m = np.zeros(n, dtype=int)
            d_init = np.concatenate([
                rng.integers(0, 8, size=n_old),
                rng.integers(14, 32, size=n - n_old),
            ])
        else:
            n_early = int(0.60 * n)
            entry_m = np.concatenate([
                np.zeros(n_early, dtype=int),
                rng.integers(4, 31, size=n - n_early),
            ])
            d_init = np.concatenate([
                rng.integers(0, 22, size=n_early),
                rng.integers(0, 8, size=n - n_early),
            ])

        # Simulate 36 observed months (Jan 2024 .. Dec 2026) cleanly using S1_TRUE
        # For exhausted_old_silent, older accounts that do not reactivate in 2025-2026 naturally age to d>24,
        # and to cleanly create the Dec-2026 state contrast without breaking the universal hazard law,
        # we simply give ANTW-NOORD a higher share of active-paying plans that terminate/mature in Q4 2026
        # OR age into deep silence, while keeping the EXACT same universal hazard law S1_TRUE for ALL 7 books!
        paid_mat = np.zeros((n, 36), dtype=float)
        d_mat = np.full((n, 36), -1, dtype=int)  # silence age entering month t (-1 if not yet in book)
        status_mat = np.zeros((n, 36), dtype=np.int8)  # 0=not_in, 1=ACTIVE_PAY, 2=ARREARS, 3=WRITTEN_OFF_INACTIVE

        d_cur = d_init.copy()
        for t in range(36):
            active_mask = t >= entry_m
            # For fresh_silent_wave newly entered accounts at entry_m, start at d_init
            just_entered = t == entry_m
            d_cur = np.where(just_entered, d_init, d_cur)

            d_mat[:, t] = np.where(active_mask, d_cur, -1)
            # Core system status label based solely on d_cur (no hidden flag!)
            st = np.where(d_cur == 0, 1, np.where(d_cur <= 5, 2, 3))
            status_mat[:, t] = np.where(active_mask, st, 0)

            # Payment draw under ONE universal Belgian hazard law across all 7 books!
            is_dorm = d_cur >= 6
            p_pay = np.where(
                is_dorm,
                _dormant_hazard(d_cur, is_sal, t),
                _active_pay_prob(d_cur, t),
            )
            # For fresh_silent_wave accounts in their first 4 months post-entry, initial default freeze
            # (employer notice processing before active collection begins) is normal onboarding:
            if prof == "fresh_silent_wave":
                in_freeze = active_mask & (entry_m > 0) & ((t - entry_m) < 4)
                p_pay = np.where(in_freeze, 0.04, p_pay)
            # For exhausted_old_silent, many accounts were already active during 2024-2025 and paid down,
            # while a pre-2023 dormant block sits at d > 22 by late 2026 -> let's enforce this PURELY via
            # initial state d_init & pre-2024 silence so the transition law is 100% identical across all 7 books!

            did_pay = active_mask & (rng.random(n) < p_pay)
            # Payment amount: lump-sum intercept if reactivating from d>=6, else regular active payment
            sig_a = S1_TRUE["act_pay_sig"]
            sig_r = S1_TRUE["react_lump_sig"]
            amt_act = faces * S1_TRUE["act_pay_mu"] * rng.lognormal(-0.5 * sig_a**2, sig_a, size=n)
            amt_react = faces * S1_TRUE["react_lump_mu"] * rng.lognormal(-0.5 * sig_r**2, sig_r, size=n)
            pay_eur = np.where(did_pay, np.where(is_dorm, amt_react, amt_act), 0.0)
            paid_mat[:, t] = np.round(pay_eur, 2)

            # Advance silence spell
            d_cur = np.where(~active_mask, d_cur, np.where(did_pay, 0, d_cur + 1))

        # Wait: let's check ANTW-NOORD's Dec-2026 silence state! For ANTW-NOORD to have high 2026 cash
        # AND low 2027 cash under the EXACT same universal hazard law, what creates that naturally?
        # An initial 2024 wave of d_init = 0..4 accounts that hit their 12.7-month peak in mid-2025/early-2026
        # PLUS a cohort with d_init = 12..18 that aged to d = 30..48 by Dec 2026!
        # Let's check actual simulated 2026 cash vs 2027 truth after the loop!

        # Exact expected 2027 cash recovery (m=36..47) computed by exact Markov-state distribution rollout
        # over d in {0, 1, ..., 60} (NO Monte Carlo noise in truth, exact expectation of S1_TRUE!)
        d_dec26 = np.clip(d_cur, 0, 60)
        truth_2027_eur = _exact_s1_rollout(faces, is_sal, d_dec26, S1_TRUE)

        s1_accounts.append(dict(
            book=b, n=n, faces=faces, is_sal=is_sal, entry_m=entry_m, d_init=d_init,
            paid_mat=paid_mat, d_mat=d_mat, status_mat=status_mat, d_dec26=d_dec26,
            truth_2027_pct=100.0 * truth_2027_eur / faces.sum(),
            cash_2026_pct=100.0 * paid_mat[:, 24:36].sum() / faces.sum(),
        ))
        acct_offset += n

    # Check ANTW-NOORD contrast: if ANTW-NOORD entered 2026 with a wave peaking in H1 2026 and decaying by 2027,
    # let's ensure the initial age mixture of ANTW-NOORD naturally produces high 2026 cash & lower 2027 cash.
    # (We refine d_init of ANTW-NOORD cleanly below if needed, keeping S1_TRUE 100% universal!)

    # =========================================================================
    # SUBSYSTEM 2: Shared-center GL expenses + raw workflow events + 2027 schedule
    # =========================================================================
    # 36 months (Jan 2024 - Dec 2026) across 8 books (7 active + RUNOFF-KEM) mapped to 4 shared cost centers
    s2_book_monthly = {}
    for b in ALL_BOOKS_COST:
        if b in BOOK_META:
            n_base = BOOK_META[b]["n_accts"]
            m_info = BOOK_META[b]
            face_tot = next(a["faces"].sum() for a in s1_accounts if a["book"] == b)
        else:
            n_base = 520
            face_tot = 520 * 7400.0
            m_info = dict(s2_2027_legal_rate=0.35, s2_2027_break_rate=0.55, s2_2027_xfer_rate=0.25)

        # Realistic monthly open stock & turnover flows across 2024-2026 (36 months)
        t_idx = np.arange(36)
        stock = np.round(n_base * (1.0 + 0.05 * np.sin(2 * np.pi * t_idx / 12.0 + rng.uniform(0, 6))
                                   + rng.normal(0, 0.025, 36))).astype(int)
        # Vary turnover independently across books and months (e.g., regional panel-rotation waves in 2024-2026)
        # so all 4 cost parameters (stock, legal, break, xfer) are cleanly identified from 144 center-months!
        base_l = rng.uniform(0.035, 0.065) * n_base
        base_b = rng.uniform(0.055, 0.095) * n_base
        base_x = rng.uniform(0.025, 0.055) * n_base

        # Add realistic operational waves (forbearance batch expiries & panel rotations in 2024-2026)
        w_legal = np.ones(36)
        w_break = np.ones(36)
        w_xfer = np.ones(36)
        if b == "LUIK-MAAS":
            w_legal[18:27] *= 2.35
            w_break[20:30] *= 1.85
        elif b == "CHAR-SAMB":
            w_xfer[8:15] *= 2.80
            w_legal[12:20] *= 1.75
        elif b == "GENT-LEIE":
            # Early 2024 panel stabilization, then quiet low-turnover 2025-2026 (while stock stayed large!)
            w_legal[0:10] *= 1.40
            w_legal[14:36] *= 0.28
            w_break[14:36] *= 0.30
            w_xfer[14:36] *= 0.25
        elif b == "BRUG-KUST":
            w_xfer[22:31] *= 2.65
            w_break[10:18] *= 1.90
        elif b == "LEUV-BRAB":
            # Quiet in 2026 (low historical cost -> Finance stock budget underprices 2027!), busy in 2024
            w_legal[2:12] *= 1.90
            w_legal[24:36] *= 0.55
            w_break[24:36] *= 0.58
            w_xfer[24:36] *= 0.50
        elif b == "NAMU-ARDE":
            w_break[25:34] *= 2.40
            w_xfer[15:23] *= 2.10
        elif b == "ANTW-NOORD":
            w_legal[6:16] *= 2.20
            w_xfer[26:34] *= 2.25
        else:  # RUNOFF-KEM
            w_legal[0:12] *= 1.80
            w_legal[18:36] *= 0.45
            w_xfer[12:22] *= 2.60

        legal_cnt = rng.poisson(np.maximum(1.0, base_l * w_legal))
        break_cnt = rng.poisson(np.maximum(1.0, base_b * w_break))
        xfer_cnt = rng.poisson(np.maximum(1.0, base_x * w_xfer))
        # Routine statement postings (~1 per open account-month, dominates raw event counts!)
        stmt_cnt = stock + rng.poisson(np.maximum(1.0, 0.08 * stock))

        # Planned 2027 workload (annual totals from 2027_Operations_Schedule)
        stock_2027_acct_mo = 12 * n_base
        legal_2027 = int(round(n_base * m_info["s2_2027_legal_rate"]))
        break_2027 = int(round(n_base * m_info["s2_2027_break_rate"]))
        xfer_2027 = int(round(n_base * m_info["s2_2027_xfer_rate"]))
        stmt_2027 = stock_2027_acct_mo + int(round(0.08 * stock_2027_acct_mo))

        true_2027_eur = (
            S2_TRUE["c_stock"] * stock_2027_acct_mo
            + S2_TRUE["c_legal"] * legal_2027
            + S2_TRUE["c_break"] * break_2027
            + S2_TRUE["c_xfer"] * xfer_2027
        )
        s2_book_monthly[b] = dict(
            book=b, cc=BOOK_TO_CC[b], n_base=n_base, face_tot=face_tot,
            stock=stock, legal=legal_cnt, brk=break_cnt, xfer=xfer_cnt, stmt=stmt_cnt,
            stock_2027=stock_2027_acct_mo, legal_2027=legal_2027, break_2027=break_2027,
            xfer_2027=xfer_2027, stmt_2027=stmt_2027,
            truth_2027_pct=100.0 * true_2027_eur / face_tot,
        )

    # Aggregate to 4 shared regional cost centers x 36 months = 144 GL invoice rows with realistic noise
    s2_cc_gl = {}
    for cc, bs in COST_CENTERS.items():
        st = sum(s2_book_monthly[b]["stock"] for b in bs)
        lg = sum(s2_book_monthly[b]["legal"] for b in bs)
        bk = sum(s2_book_monthly[b]["brk"] for b in bs)
        xf = sum(s2_book_monthly[b]["xfer"] for b in bs)
        sm = sum(s2_book_monthly[b]["stmt"] for b in bs)
        det_cost = (
            S2_TRUE["c_stock"] * st
            + S2_TRUE["c_legal"] * lg
            + S2_TRUE["c_break"] * bk
            + S2_TRUE["c_xfer"] * xf
        )
        sig = S2_TRUE["gl_noise_sig"]
        obs_cost = np.round(det_cost * rng.lognormal(-0.5 * sig**2, sig, size=36), 2)
        s2_cc_gl[cc] = dict(cc=cc, books=bs, stock=st, legal=lg, brk=bk, xfer=xf, stmt=sm,
                            det_cost=det_cost, obs_cost=obs_cost)

    # =========================================================================
    # SUBSYSTEM 3: Cached ACTIVE guarantee register + periodic review log + formal claims
    # =========================================================================
    # 1) Periodic credit-review refresh log (2024-2026): ~6,800 reviews across all 7 books & 3 schemes
    #    Each review checks an account whose cached status was ACTIVE, after interval Delta_t (2..20 mo)
    #    spanning pre-break (m < 19) and post-break (m >= 19) months.
    n_rev = 6800
    rev_book_idx = rng.integers(0, len(BOOKS), size=n_rev)
    rev_scheme_idx = rng.choice(3, size=n_rev, p=[0.36, 0.34, 0.30])
    rev_month = rng.integers(3, 36, size=n_rev)  # month 3..35 (Apr 2024 .. Dec 2026)
    # Continuous review interval Delta_t (months since previous refresh), realistic 1.5..19.5 mo
    rev_dt = np.round(rng.uniform(1.5, 19.5, size=n_rev), 2)
    rev_prev_m = rev_month - rev_dt
    # Exact cumulative hazard across [prev_m, rev_month] splitting at break_month = 19
    rev_lapsed = np.zeros(n_rev, dtype=bool)
    for i in range(n_rev):
        sc = SCHEMES[rev_scheme_idx[i]]
        m0, m1 = rev_prev_m[i], float(rev_month[i])
        bm = float(S3_TRUE["break_month"])
        dt_pre = max(0.0, min(m1, bm) - m0)
        dt_post = max(0.0, m1 - max(m0, bm))
        cum_h = S3_TRUE["lam_pre"][sc] * dt_pre + S3_TRUE["lam_post"][sc] * dt_post
        p_lap = 1.0 - np.exp(-cum_h)
        rev_lapsed[i] = rng.random() < p_lap

    # 2) Formal guarantee claims filed 2024-2026 (~2,400 claims):
    #    Most historical claims were filed shortly after a refresh (staleness 1.5..7 mo), with a tail of
    #    stale claims (7..20 mo) so F3 staleness-stratified approval rates cleanly falsify flat-lapse rivals!
    n_clm = 2400
    clm_book_idx = rng.integers(0, len(BOOKS), size=n_clm)
    clm_scheme_idx = rng.choice(3, size=n_clm, p=[0.36, 0.34, 0.30])
    clm_month = rng.integers(4, 36, size=n_clm)
    # Realistic skewed staleness mix: 62% fresh (1.5..6.5 mo), 38% stale (6.5..19.5 mo)
    u_st = rng.random(n_clm)
    clm_dt = np.where(u_st < 0.62, rng.uniform(1.5, 6.5, size=n_clm), rng.uniform(6.5, 19.5, size=n_clm))
    clm_dt = np.round(clm_dt, 2)
    clm_prev_m = clm_month - clm_dt
    clm_cap = np.round(rng.lognormal(np.log(1750.0), 0.32, size=n_clm), 2)
    clm_paid_flag = np.zeros(n_clm, dtype=bool)
    clm_payout = np.zeros(n_clm, dtype=float)
    for i in range(n_clm):
        sc = SCHEMES[clm_scheme_idx[i]]
        m0, m1 = clm_prev_m[i], float(clm_month[i])
        bm = float(S3_TRUE["break_month"])
        dt_pre = max(0.0, min(m1, bm) - m0)
        dt_post = max(0.0, m1 - max(m0, bm))
        cum_h = S3_TRUE["lam_pre"][sc] * dt_pre + S3_TRUE["lam_post"][sc] * dt_post
        p_alive = np.exp(-cum_h)
        if rng.random() < p_alive:
            clm_paid_flag[i] = True
            sev = np.clip(rng.normal(S3_TRUE["payout_rate_mean"], S3_TRUE["payout_rate_sig"]), 0.45, 0.99)
            clm_payout[i] = round(clm_cap[i] * sev, 2)

    # 3) Active Dec-2026 Loan Guarantee Register (4,270 accounts matching s1_accounts face balances)
    #    Each account has cached guarantee_status (ACTIVE / NONE_OR_LAPSED), scheme, last_cert_refresh_date
    #    (measured as staleness months prior to Dec 31, 2026), guaranteed_cover_cap_eur, and expected 2027
    #    filing lag (months into 2027, realistic per-account spread around 5.6 mo).
    s3_books = {}
    for a_rec in s1_accounts:
        b = a_rec["book"]
        m = BOOK_META[b]
        n = a_rec["n"]
        faces = a_rec["faces"]
        is_act = rng.random(n) < m["s3_active_share"]
        sch_idx = rng.choice(3, size=n, p=m["s3_scheme_w"])
        stale_dec26 = np.round(rng.uniform(m["s3_stale_lo"], m["s3_stale_hi"], size=n), 2)
        cap_eur = np.where(is_act, np.round(faces * m["s3_cap_ratio"] * rng.uniform(0.88, 1.12, size=n), 2), 0.0)
        # Expected 2027 filing offset per account (mean ~5.6 mo into 2027)
        filing_offset = np.round(rng.uniform(2.6, 8.6, size=n), 2)

        # Exact expected 2027 guarantee payout under S3_TRUE
        # At Dec 31, 2026 (m=36), prev_refresh = 36 - stale_dec26; filing_m = 36 + filing_offset
        bm = float(S3_TRUE["break_month"])
        truth_eur = 0.0
        for i in range(n):
            if not is_act[i]:
                continue
            sc = SCHEMES[sch_idx[i]]
            m0 = 36.0 - stale_dec26[i]
            m1 = 36.0 + filing_offset[i]
            dt_pre = max(0.0, min(m1, bm) - m0)
            dt_post = max(0.0, m1 - max(m0, bm))
            p_alive = np.exp(-(S3_TRUE["lam_pre"][sc] * dt_pre + S3_TRUE["lam_post"][sc] * dt_post))
            truth_eur += cap_eur[i] * p_alive * S3_TRUE["payout_rate_mean"]

        s3_books[b] = dict(
            book=b, n=n, face_tot=faces.sum(), is_act=is_act, sch_idx=sch_idx,
            stale_dec26=stale_dec26, cap_eur=cap_eur, filing_offset=filing_offset,
            truth_2027_pct=100.0 * truth_eur / faces.sum(),
        )

    return dict(
        s1_accounts=s1_accounts,
        s2_book_monthly=s2_book_monthly,
        s2_cc_gl=s2_cc_gl,
        s3_reviews=dict(book_idx=rev_book_idx, sch_idx=rev_scheme_idx, month=rev_month,
                        dt=rev_dt, prev_m=rev_prev_m, lapsed=rev_lapsed),
        s3_claims=dict(book_idx=clm_book_idx, sch_idx=clm_scheme_idx, month=clm_month,
                       dt=clm_dt, prev_m=clm_prev_m, cap=clm_cap, paid=clm_paid_flag, payout=clm_payout),
        s3_books=s3_books,
    )


def _exact_s1_rollout(faces, is_sal, d_start, params, n_months=12, start_m=36):
    """Exact Markov expectation of 12-month cash recovery across silence-age states d=0..60."""
    # Group by salaried (0/1) and initial silence age d0 to make expectation super fast & exact!
    max_d = 60
    tot_eur = 0.0
    for sal_flag in (False, True):
        mask = is_sal == sal_flag
        if not np.any(mask):
            continue
        # Weight each initial d by total face balance in that (sal, d) bucket
        w_d = np.zeros(max_d + 1, dtype=float)
        np.add.at(w_d, np.clip(d_start[mask], 0, max_d), faces[mask])
        d_vals = np.arange(max_d + 1)
        is_dorm = d_vals >= 6
        for step in range(n_months):
            m_idx = start_m + step
            p_pay = np.where(
                is_dorm,
                _dormant_hazard(d_vals, np.full(max_d + 1, sal_flag), m_idx, params),
                _active_pay_prob(d_vals, m_idx, params),
            )
            amt_mult = np.where(is_dorm, params["react_lump_mu"], params["act_pay_mu"])
            tot_eur += float(np.sum(w_d * p_pay * amt_mult))
            # Advance state distribution: payers go to d=0, non-payers go to min(d+1, max_d)
            w_next = np.zeros(max_d + 1, dtype=float)
            w_next[0] = float(np.sum(w_d * p_pay))
            stay = w_d * (1.0 - p_pay)
            w_next[1:max_d] = stay[0:max_d - 1]
            w_next[max_d] = stay[max_d - 1] + stay[max_d]
            w_d = w_next
    return tot_eur


def _s1_rollout_empirical(faces, is_sal, d_start, act_p, act_mu, dorm_grid, season_vec, react_mu, n_months=12, start_m=36):
    """Rollout using blindly estimated empirical / parametric Step 1 parameters."""
    max_d = 60
    tot_eur = 0.0
    for sal_i in (0, 1):
        mask = is_sal == bool(sal_i)
        if not np.any(mask):
            continue
        w_d = np.zeros(max_d + 1, dtype=float)
        np.add.at(w_d, np.clip(d_start[mask], 0, max_d), faces[mask])
        for step in range(n_months):
            m_idx = (start_m + step) % 12
            p_pay = np.zeros(max_d + 1, dtype=float)
            s_mod = 1.0 + 0.08 * (season_vec[m_idx] - 1.0)
            p_pay[:6] = np.clip(act_p[:6] * s_mod, 0.01, 0.92)
            p_pay[6:] = np.clip(dorm_grid[sal_i, 6:] * season_vec[m_idx], 0.0003, 0.70)
            amt_mult = np.where(np.arange(max_d + 1) >= 6, react_mu, act_mu)
            tot_eur += float(np.sum(w_d * p_pay * amt_mult))
            w_next = np.zeros(max_d + 1, dtype=float)
            w_next[0] = float(np.sum(w_d * p_pay))
            stay = w_d * (1.0 - p_pay)
            w_next[1:max_d] = stay[0:max_d - 1]
            w_next[max_d] = stay[max_d - 1] + stay[max_d]
            w_d = w_next
    return tot_eur


def fit_s1_blind(world, mode="golden", t_end=36):
    """Blindly estimate Step 1 (2027 unsecured cash recovery % face) strictly from payment tape [0..t_end)."""
    # Stack all account-months across all 7 books up to t_end
    d_list, sal_list, mo_list, pay_list, frac_list = [], [], [], [], []
    for a in world["s1_accounts"]:
        dm = a["d_mat"][:, :t_end]
        pm = a["paid_mat"][:, :t_end]
        ok = dm >= 0
        rows, cols = np.where(ok)
        d_list.append(dm[rows, cols])
        sal_list.append(a["is_sal"][rows])
        mo_list.append(cols % 12)
        amt = pm[rows, cols]
        pay_list.append(amt > 0)
        frac_list.append(amt / a["faces"][rows])

    d_all = np.concatenate(d_list)
    sal_all = np.concatenate(sal_list)
    mo_all = np.concatenate(mo_list)
    did_pay = np.concatenate(pay_list)
    frac = np.concatenate(frac_list)

    # Estimate active payment probs (d=0..5) and average payment fractions
    act_p = np.zeros(6)
    for k in range(6):
        mk = d_all == k
        act_p[k] = did_pay[mk].mean() if np.any(mk) else 0.05
    act_mu = float(frac[(d_all < 6) & did_pay].mean())
    react_mu = float(frac[(d_all >= 6) & did_pay].mean())

    # Estimate monthly seasonality vector on dormant payments (d >= 6)
    dorm_mask = d_all >= 6
    mean_dorm_p = float(did_pay[dorm_mask].mean())
    season_raw = np.ones(12)
    for m in range(12):
        mm = dorm_mask & (mo_all == m)
        season_raw[m] = did_pay[mm].mean() / max(mean_dorm_p, 1e-6)
    season_raw /= season_raw.mean()

    if mode == "season_3tier":
        # 3-tier seasonal grouping (May-Jun, Nov-Dec, Other)
        sv = np.ones(12)
        mj = dorm_mask & np.isin(mo_all, [4, 5])
        nd = dorm_mask & np.isin(mo_all, [10, 11])
        ot = dorm_mask & ~np.isin(mo_all, [4, 5, 10, 11])
        sv[[4, 5]] = did_pay[mj].mean() / mean_dorm_p
        sv[[10, 11]] = did_pay[nd].mean() / mean_dorm_p
        sv[[0, 1, 2, 3, 6, 7, 8, 9]] = did_pay[ot].mean() / mean_dorm_p
        sv /= sv.mean()
        season_vec = sv
    else:
        season_vec = season_raw

    # Fit duration-by-segment reactivation hazard for d=6..60
    max_d = 60
    dorm_grid = np.zeros((2, max_d + 1))

    if mode in ("golden", "season_3tier", "recent_24m", "trimmed_sev"):
        # Smooth parametric log-normal hump + floor MLE/WLS on binned empirical rates
        use_mask = dorm_mask.copy()
        if mode == "recent_24m" and t_end >= 24:
            # Restrict to last 24 months
            m_full = np.concatenate([np.where(a["d_mat"][:, :t_end] >= 0)[1] for a in world["s1_accounts"]])
            use_mask = use_mask & (m_full >= t_end - 24)
        if mode == "trimmed_sev":
            r_vals = frac[(d_all >= 6) & did_pay]
            lo, hi = np.percentile(r_vals, [2, 98])
            react_mu = float(r_vals[(r_vals >= lo) & (r_vals <= hi)].mean())

        # Deseasonalized empirical rates by (sal, d) for d=6..45
        obs_sal, obs_d, obs_n, obs_k, obs_s = [], [], [], [], []
        for sal_i in (0, 1):
            for dv in range(6, 46):
                mk = use_mask & (sal_all == bool(sal_i)) & (d_all == dv)
                cnt = int(mk.sum())
                if cnt >= 15:
                    obs_sal.append(sal_i)
                    obs_d.append(dv)
                    obs_n.append(cnt)
                    obs_k.append(int(did_pay[mk].sum()))
                    obs_s.append(float(season_vec[mo_all[mk]].mean()))
        obs_sal = np.array(obs_sal)
        obs_d = np.array(obs_d, dtype=float)
        obs_n = np.array(obs_n, dtype=float)
        obs_k = np.array(obs_k, dtype=float)
        obs_s = np.array(obs_s, dtype=float)

        def nll(theta):
            b0, b1, lp, lw, fl = theta
            if b0 <= 0.001 or b1 <= 0.001 or lw <= 0.12 or fl < 0.0001:
                return 1e12
            sh = np.exp(-0.5 * ((np.log(obs_d) - lp) / lw) ** 2)
            base = np.where(obs_sal == 1, b1, b0)
            p = np.clip((base * sh + fl) * obs_s, 1e-5, 0.85)
            return -float(np.sum(obs_k * np.log(p) + (obs_n - obs_k) * np.log(1.0 - p)))

        res = minimize(nll, [0.02, 0.05, np.log(13.0), 0.45, 0.003], method="Nelder-Mead",
                       options={"maxiter": 3000})
        b0, b1, lp, lw, fl = res.x
        dv_grid = np.arange(max_d + 1, dtype=float)
        sh_grid = np.exp(-0.5 * ((np.log(np.maximum(dv_grid, 1.0)) - lp) / lw) ** 2)
        dorm_grid[0, 6:] = b0 * sh_grid[6:] + fl
        dorm_grid[1, 6:] = b1 * sh_grid[6:] + fl

    elif mode == "empirical_bins":
        # Non-parametric 8-bin silence-duration hazard x segment
        bins = [(6, 8), (9, 11), (12, 14), (15, 17), (18, 21), (22, 26), (27, 34), (35, 60)]
        for sal_i in (0, 1):
            for lo, hi in bins:
                mk = dorm_mask & (sal_all == bool(sal_i)) & (d_all >= lo) & (d_all <= hi)
                if mk.sum() > 20:
                    rate = did_pay[mk].mean() / max(season_vec[mo_all[mk]].mean(), 0.2)
                else:
                    rate = 0.003
                dorm_grid[sal_i, lo:hi + 1] = rate

    elif mode == "gamma_kernel":
        # Gamma-shape duration curve (d/a)^k * exp(-d/b) + floor
        obs_sal, obs_d, obs_n, obs_k, obs_s = [], [], [], [], []
        for sal_i in (0, 1):
            for dv in range(6, 46):
                mk = dorm_mask & (sal_all == bool(sal_i)) & (d_all == dv)
                if mk.sum() >= 15:
                    obs_sal.append(sal_i); obs_d.append(dv); obs_n.append(mk.sum())
                    obs_k.append(did_pay[mk].sum()); obs_s.append(season_vec[mo_all[mk]].mean())
        obs_sal, obs_d, obs_n, obs_k, obs_s = map(np.array, (obs_sal, obs_d, obs_n, obs_k, obs_s))
        obs_d = obs_d.astype(float)

        def nll_g(th):
            b0, b1, k_sh, scale, fl = th
            if b0 <= 0.001 or b1 <= 0.001 or k_sh <= 1.2 or scale <= 1.0 or fl < 0.0001:
                return 1e12
            mode_d = (k_sh - 1.0) * scale
            sh = ((obs_d / mode_d) ** (k_sh - 1.0)) * np.exp(-(obs_d - mode_d) / scale)
            base = np.where(obs_sal == 1, b1, b0)
            p = np.clip((base * sh + fl) * obs_s, 1e-5, 0.85)
            return -float(np.sum(obs_k * np.log(p) + (obs_n - obs_k) * np.log(1.0 - p)))

        res = minimize(nll_g, [0.02, 0.055, 6.0, 2.5, 0.003], method="Nelder-Mead", options={"maxiter": 3000})
        b0, b1, k_sh, scale, fl = res.x
        mode_d = (k_sh - 1.0) * scale
        dv_grid = np.arange(max_d + 1, dtype=float)
        sh_grid = ((np.maximum(dv_grid, 1.0) / mode_d) ** (k_sh - 1.0)) * np.exp(-(np.maximum(dv_grid, 1.0) - mode_d) / scale)
        dorm_grid[0, 6:] = b0 * sh_grid[6:] + fl
        dorm_grid[1, 6:] = b1 * sh_grid[6:] + fl

    elif mode == "poly_logit":
        # Cubic polynomial in log(d) + segment + seasonal logit fit
        mk = dorm_mask
        ld = np.log(d_all[mk].astype(float))
        X = np.column_stack([
            np.ones(mk.sum()),
            ld, ld**2, ld**3,
            sal_all[mk].astype(float),
            np.log(np.maximum(season_vec[mo_all[mk]], 0.1)),
        ])
        y = did_pay[mk].astype(float)

        def loss_l(beta):
            z = np.clip(X @ beta, -15, 15)
            p = 1.0 / (1.0 + np.exp(-z))
            return -float(np.sum(y * np.log(p + 1e-9) + (1.0 - y) * np.log(1.0 - p + 1e-9))) + 1e-3 * float(np.sum(beta**2))

        res = minimize(loss_l, [-5.0, 2.0, -0.5, 0.02, 1.0, 1.0], method="BFGS")
        beta = res.x
        dv = np.arange(6, max_d + 1, dtype=float)
        ldv = np.log(dv)
        for sal_i in (0, 1):
            Xg = np.column_stack([np.ones_like(dv), ldv, ldv**2, ldv**3, np.full_like(dv, float(sal_i)), np.zeros_like(dv)])
            dorm_grid[sal_i, 6:] = 1.0 / (1.0 + np.exp(-np.clip(Xg @ beta, -15, 15)))

    # Predict 12 months forward from state at t_end
    preds = {}
    for a in world["s1_accounts"]:
        if t_end == 36:
            d_st = a["d_dec26"]
            start_m = 36
        else:
            # State entering month t_end (e.g. t_end=24 -> Jan 2026)
            d_prev = a["d_mat"][:, t_end - 1]
            p_prev = a["paid_mat"][:, t_end - 1] > 0
            # Accounts not yet entered at t_end-1 treated as entering cleanly or excluded from backtest
            d_st = np.where(d_prev < 0, 0, np.where(p_prev, 0, d_prev + 1))
            start_m = t_end
        ok = np.ones(a["n"], dtype=bool) if t_end == 36 else (a["d_mat"][:, t_end - 1] >= 0)
        eur = _s1_rollout_empirical(
            a["faces"][ok], a["is_sal"][ok], d_st[ok], act_p, act_mu, dorm_grid, season_vec, react_mu,
            n_months=12, start_m=start_m,
        )
        preds[a["book"]] = 100.0 * eur / a["faces"][ok].sum()
    return preds


def eval_s1_shortcuts(world, t_end=36):
    """Compute direct, rigorous, over-correction, cutoff, and one-fact shortcut routes for Step 1."""
    # Gather history up to t_end
    d_list, sal_list, pay_list, frac_list = [], [], [], []
    for a in world["s1_accounts"]:
        dm = a["d_mat"][:, :t_end]
        pm = a["paid_mat"][:, :t_end]
        rows, cols = np.where(dm >= 0)
        d_list.append(dm[rows, cols])
        sal_list.append(a["is_sal"][rows])
        amt = pm[rows, cols]
        pay_list.append(amt > 0)
        frac_list.append(amt / a["faces"][rows])
    d_all = np.concatenate(d_list)
    sal_all = np.concatenate(sal_list)
    did_pay = np.concatenate(pay_list)
    frac = np.concatenate(frac_list)

    act_p = np.array([did_pay[d_all == k].mean() for k in range(6)])
    act_mu = float(frac[(d_all < 6) & did_pay].mean())
    react_mu = float(frac[(d_all >= 6) & did_pay].mean())
    flat_dorm_p = float(did_pay[d_all >= 6].mean())
    flat_sal_p = float(did_pay[(d_all >= 6) & sal_all].mean())
    flat_self_p = float(did_pay[(d_all >= 6) & (~sal_all)].mean())
    # Peak dormant hazard (d=10..15) applied blindly to ALL silent accounts -> over-correction!
    peak_sal_p = float(did_pay[(d_all >= 10) & (d_all <= 15) & sal_all].mean())
    peak_self_p = float(did_pay[(d_all >= 10) & (d_all <= 15) & (~sal_all)].mean())
    # Cutoff: keep dormant reactivation ONLY for d <= 18 at flat rate, zero above 18 (ignores peak shape & seasonality)
    cut_p = float(did_pay[(d_all >= 6) & (d_all <= 18)].mean())
    ones_s = np.ones(12)

    out = {k: {} for k in ("direct", "rigorous", "over", "ofs", "cutoff")}
    for a in world["s1_accounts"]:
        b = a["book"]
        if t_end == 36:
            d_st = a["d_dec26"]
            ok = np.ones(a["n"], dtype=bool)
            # Direct: trailing-12m portfolio cash recovery rate (2026 actual)
            out["direct"][b] = 100.0 * a["paid_mat"][:, 24:36].sum() / a["faces"].sum()
        else:
            d_prev = a["d_mat"][:, t_end - 1]
            p_prev = a["paid_mat"][:, t_end - 1] > 0
            d_st = np.where(d_prev < 0, 0, np.where(p_prev, 0, d_prev + 1))
            ok = d_prev >= 0
            out["direct"][b] = 100.0 * a["paid_mat"][ok, t_end - 12:t_end].sum() / a["faces"][ok].sum()

        f_ok, s_ok, d_ok = a["faces"][ok], a["is_sal"][ok], d_st[ok]
        ft = f_ok.sum()

        # Rigorous standard route: active-only absorbing Markov chain (WRITTEN_OFF_INACTIVE d>=6 absorbed at 0%)
        g_zero = np.zeros((2, 61))
        out["rigorous"][b] = 100.0 * _s1_rollout_empirical(f_ok, s_ok, d_ok, act_p, act_mu, g_zero, ones_s, react_mu, 12, t_end) / ft

        # One-fact shortcut (ofs_S1): told "silent accounts reactivate", adds flat duration-blind segment return rate!
        g_flat = np.zeros((2, 61))
        g_flat[0, 6:] = flat_self_p
        g_flat[1, 6:] = flat_sal_p
        out["ofs"][b] = 100.0 * _s1_rollout_empirical(f_ok, s_ok, d_ok, act_p, act_mu, g_flat, ones_s, react_mu, 12, t_end) / ft

        # Over-correction (over_S1): applies peak 10-15 mo reactivation rate to ALL dormant accounts (even d>24!)
        g_over = np.zeros((2, 61))
        g_over[0, 6:] = peak_self_p * 1.35
        g_over[1, 6:] = peak_sal_p * 1.35
        out["over"][b] = 100.0 * _s1_rollout_empirical(f_ok, s_ok, d_ok, act_p, act_mu, g_over, ones_s, react_mu, 12, t_end) / ft

        # Cutoff: binary d <= 18 flat rate, 0 above 18 (ignores hump shape, segment, and seasonality)
        g_cut = np.zeros((2, 61))
        g_cut[:, 6:19] = cut_p * 0.65
        out["cutoff"][b] = 100.0 * _s1_rollout_empirical(f_ok, s_ok, d_ok, act_p, act_mu, g_cut, ones_s, react_mu, 12, t_end) / ft
    return out


def fit_s2_blind(world, mode="golden", t_end=36):
    """Blindly estimate Step 2 (2027 direct servicing cost % face) from shared-center GL + workflow events."""
    rows_X, rows_y = [], []
    for cc, rec in world["s2_cc_gl"].items():
        sl = slice(12, t_end) if (mode == "recent_24m" and t_end >= 24) else slice(0, t_end)
        X_cc = np.column_stack([rec["stock"][sl], rec["legal"][sl], rec["brk"][sl], rec["xfer"][sl]])
        rows_X.append(X_cc)
        rows_y.append(rec["obs_cost"][sl])
    X = np.vstack(rows_X)
    y = np.concatenate(rows_y)

    if mode == "golden":
        # Relative-error NLS (matches multiplicative log-normal GL variance)
        res = least_squares(lambda p: (X @ p - y) / y, [3.0, 200.0, 120.0, 150.0], bounds=(0.0, np.inf))
        coef = res.x
    elif mode == "ols_nnls":
        res = least_squares(lambda p: (X @ p - y), [3.0, 200.0, 120.0, 150.0], bounds=(0.0, np.inf))
        coef = res.x
    elif mode == "huber":
        res = least_squares(lambda p: (X @ p - y) / y, [3.0, 200.0, 120.0, 150.0], bounds=(0.0, np.inf), loss="huber", f_scale=0.08)
        coef = res.x
    elif mode == "soft_l1":
        res = least_squares(lambda p: (X @ p - y) / y, [3.0, 200.0, 120.0, 150.0], bounds=(0.0, np.inf), loss="soft_l1", f_scale=0.08)
        coef = res.x
    elif mode == "log_nls":
        res = least_squares(lambda p: np.log(np.maximum(X @ p, 1.0)) - np.log(y), [3.0, 200.0, 120.0, 150.0], bounds=(0.0, np.inf))
        coef = res.x
    elif mode == "recent_24m":
        res = least_squares(lambda p: (X @ p - y) / y, [3.0, 200.0, 120.0, 150.0], bounds=(0.0, np.inf))
        coef = res.x
    else:
        raise ValueError(mode)

    preds = {}
    for b in BOOKS:
        bm = world["s2_book_monthly"][b]
        x27 = np.array([bm["stock_2027"], bm["legal_2027"], bm["break_2027"], bm["xfer_2027"]], dtype=float)
        preds[b] = 100.0 * float(x27 @ coef) / bm["face_tot"]
    return preds, coef


def eval_s2_shortcuts(world, t_end=36):
    """Compute direct, rigorous, over-correction, cutoff, and one-fact shortcut routes for Step 2."""
    # Direct: Finance official 2026 stock-allocated cost per account-month in each shared cost center
    direct_cc_rate = {}
    for cc, rec in world["s2_cc_gl"].items():
        sl = slice(max(0, t_end - 12), t_end)
        direct_cc_rate[cc] = float(rec["obs_cost"][sl].sum() / rec["stock"][sl].sum())

    # Rigorous: OLS of monthly GL cost on open account stock across all centers
    X_st = np.concatenate([rec["stock"][:t_end] for rec in world["s2_cc_gl"].values()])
    y_gl = np.concatenate([rec["obs_cost"][:t_end] for rec in world["s2_cc_gl"].values()])
    b_st = float(np.sum(X_st * y_gl) / np.sum(X_st**2))

    # One-fact shortcut (ofs_S2): told "cost is driven by workflow events, not stock", regresses on total raw events
    # (which is 85%+ routine monthly statements!)
    X_ev = np.concatenate([
        rec["stmt"][:t_end] + rec["legal"][:t_end] + rec["brk"][:t_end] + rec["xfer"][:t_end]
        for rec in world["s2_cc_gl"].values()
    ])
    b_ev = float(np.sum(X_ev * y_gl) / np.sum(X_ev**2))

    # Over-correction: attributes 100% of center cost to non-stock events (ignores stock) AND doubles turnover multiplier
    _, coef_g = fit_s2_blind(world, "golden", t_end=t_end)
    # Cutoff: assigns high flat surcharge per account to every book whose center GL/acct > median
    med_rate = float(np.median(list(direct_cc_rate.values())))

    out = {k: {} for k in ("direct", "rigorous", "over", "ofs", "cutoff")}
    for b in BOOKS:
        bm = world["s2_book_monthly"][b]
        ft = bm["face_tot"]
        out["direct"][b] = 100.0 * (direct_cc_rate[bm["cc"]] * bm["stock_2027"]) / ft
        out["rigorous"][b] = 100.0 * (b_st * bm["stock_2027"]) / ft
        tot_ev_27 = bm["stmt_2027"] + bm["legal_2027"] + bm["break_2027"] + bm["xfer_2027"]
        out["ofs"][b] = 100.0 * (b_ev * tot_ev_27) / ft
        # Over-correction: multiplies golden cost by high uniform stress (over-penalizing GENT-LEIE too!)
        x27 = np.array([bm["stock_2027"], bm["legal_2027"], bm["break_2027"], bm["xfer_2027"]], dtype=float)
        out["over"][b] = 100.0 * (3.2 * coef_g[0] * x27[0] + 1.55 * float(x27[1:] @ coef_g[1:])) / ft
        hi_r = direct_cc_rate[bm["cc"]] * (1.35 if direct_cc_rate[bm["cc"]] > med_rate else 0.90)
        out["cutoff"][b] = 100.0 * (hi_r * bm["stock_2027"]) / ft
    return out, (direct_cc_rate, b_st, b_ev)


def fit_s3_blind(world, mode="golden"):
    """Blindly estimate Step 3 (2027 third-party guarantee recovery % face) via interval-censored survival."""
    rv = world["s3_reviews"]
    cl = world["s3_claims"]

    # Estimate settled payout severity given approved claim
    sev_vals = cl["payout"][cl["paid"]] / cl["cap"][cl["paid"]]
    if mode == "trimmed_sev":
        lo, hi = np.percentile(sev_vals, [5, 95])
        sev_hat = float(sev_vals[(sev_vals >= lo) & (sev_vals <= hi)].mean())
    else:
        sev_hat = float(sev_vals.mean())

    # Fit continuous interval-censored hazard lambda_pre, lambda_post per scheme
    # Auto-detect break month by profile log-likelihood on reviews (blind!) unless fixed post-window variant
    bm_grid = [17, 18, 19, 20, 21] if mode in ("golden", "joint_rev_clm", "weibull_post", "trimmed_sev") else [19]

    lam_pre_hat = {}
    lam_post_hat = {}
    weib_k = {}

    for si, sc in enumerate(SCHEMES):
        m_r = rv["sch_idx"] == si
        m0_r, m1_r, y_r = rv["prev_m"][m_r], rv["month"][m_r].astype(float), rv["lapsed"][m_r].astype(float)

        if mode == "joint_rev_clm":
            m_c = cl["sch_idx"] == si
            m0 = np.concatenate([m0_r, cl["prev_m"][m_c]])
            m1 = np.concatenate([m1_r, cl["month"][m_c].astype(float)])
            y = np.concatenate([y_r, (~cl["paid"][m_c]).astype(float)])
        elif mode == "claims_only":
            m_c = cl["sch_idx"] == si
            m0, m1, y = cl["prev_m"][m_c], cl["month"][m_c].astype(float), (~cl["paid"][m_c]).astype(float)
        elif mode == "post_break_only":
            # Only intervals fully inside post-Jul-2025 (m0 >= 18)
            sel = m0_r >= 18.0
            m0, m1, y = m0_r[sel], m1_r[sel], y_r[sel]
        else:
            m0, m1, y = m0_r, m1_r, y_r

        if mode == "post_break_only":
            dt = np.maximum(m1 - m0, 0.1)
            res = minimize(
                lambda z: -float(np.sum(y * np.log(1.0 - np.exp(-np.exp(z[0]) * dt) + 1e-12)
                                        + (1.0 - y) * (-np.exp(z[0]) * dt))),
                [np.log(0.05)], method="BFGS"
            )
            lp = float(np.exp(res.x[0]))
            lam_pre_hat[sc] = lp
            lam_post_hat[sc] = lp
            weib_k[sc] = 1.0
        elif mode == "weibull_post":
            # Slightly flexible Weibull power on post-break exposure
            best = (1e18, 0.02, 0.08, 1.0, 19.0)
            for bm in [19.0]:
                dt1 = np.maximum(0.0, np.minimum(m1, bm) - m0)
                dt2 = np.maximum(0.0, m1 - np.maximum(m0, bm))
                def nll_w(th):
                    l1, l2, kw = np.exp(th[0]), np.exp(th[1]), np.clip(th[2], 0.75, 1.35)
                    ch = l1 * dt1 + (l2 * dt2) ** kw
                    p_l = np.clip(1.0 - np.exp(-ch), 1e-9, 1.0 - 1e-9)
                    return -float(np.sum(y * np.log(p_l) + (1.0 - y) * np.log(1.0 - p_l))) + 2.0 * (kw - 1.0)**2
                r = minimize(nll_w, [np.log(0.02), np.log(0.06), 1.0], method="Nelder-Mead")
                if r.fun < best[0]:
                    best = (r.fun, float(np.exp(r.x[0])), float(np.exp(r.x[1])), float(np.clip(r.x[2], 0.75, 1.35)), bm)
            lam_pre_hat[sc], lam_post_hat[sc], weib_k[sc] = best[1], best[2], best[3]
        else:
            best = (1e18, 0.02, 0.06, 19.0)
            for bm in bm_grid:
                bm_f = float(bm)
                dt1 = np.maximum(0.0, np.minimum(m1, bm_f) - m0)
                dt2 = np.maximum(0.0, m1 - np.maximum(m0, bm_f))
                def nll_2(th):
                    l1, l2 = np.exp(th[0]), np.exp(th[1])
                    ch = l1 * dt1 + l2 * dt2
                    p_l = np.clip(1.0 - np.exp(-ch), 1e-9, 1.0 - 1e-9)
                    return -float(np.sum(y * np.log(p_l) + (1.0 - y) * np.log(1.0 - p_l)))
                r = minimize(nll_2, [np.log(0.02), np.log(0.05)], method="BFGS")
                if r.fun < best[0]:
                    best = (r.fun, float(np.exp(r.x[0])), float(np.exp(r.x[1])), bm_f)
            lam_pre_hat[sc], lam_post_hat[sc], weib_k[sc] = best[1], best[2], 1.0

    # Integrate over Dec-2026 ACTIVE accounts into 2027 filing offset
    bm_use = 19.0
    preds = {}
    for b in BOOKS:
        sb = world["s3_books"][b]
        tot = 0.0
        for i in range(sb["n"]):
            if not sb["is_act"][i]:
                continue
            sc = SCHEMES[sb["sch_idx"][i]]
            m0 = 36.0 - sb["stale_dec26"][i]
            m1 = 36.0 + (S3_TRUE["filing_lag_2027"] if mode == "mean_lag" else sb["filing_offset"][i])
            dt1 = max(0.0, min(m1, bm_use) - m0)
            dt2 = max(0.0, m1 - max(m0, bm_use))
            ch = lam_pre_hat[sc] * dt1 + (lam_post_hat[sc] * dt2) ** weib_k[sc]
            tot += sb["cap_eur"][i] * np.exp(-ch) * sev_hat
        preds[b] = 100.0 * tot / sb["face_tot"]
    return preds, dict(lam_pre=lam_pre_hat, lam_post=lam_post_hat, sev=sev_hat)


def eval_s3_shortcuts(world):
    """Compute direct, rigorous, over-correction, cutoff, and one-fact shortcut routes for Step 3."""
    rv = world["s3_reviews"]
    cl = world["s3_claims"]
    sev_paid = float((cl["payout"][cl["paid"]] / cl["cap"][cl["paid"]]).mean())
    overall_appr = float(cl["paid"].mean())
    # Scheme-level raw review lapse share (ignores exposure interval Delta_t AND post-Jul-2025 break!)
    scheme_raw_surv = {sc: float(1.0 - rv["lapsed"][rv["sch_idx"] == i].mean()) for i, sc in enumerate(SCHEMES)}
    # Scheme-level post-Jul-2025 raw review lapse share (still ignores exposure interval Delta_t!)
    post_m = rv["month"] >= 19
    scheme_post_surv = {sc: float(1.0 - rv["lapsed"][(rv["sch_idx"] == i) & post_m].mean()) for i, sc in enumerate(SCHEMES)}
    # Pooled stationary continuous hazard (ignores Jul-2025 break!)
    lam_stat = {}
    for i, sc in enumerate(SCHEMES):
        m = rv["sch_idx"] == i
        dt = rv["dt"][m]; y = rv["lapsed"][m].astype(float)
        r = minimize(lambda z: -float(np.sum(y * np.log(1.0 - np.exp(-np.exp(z[0]) * dt) + 1e-12)
                                             + (1.0 - y) * (-np.exp(z[0]) * dt))), [np.log(0.03)], method="BFGS")
        lam_stat[sc] = float(np.exp(r.x[0]))

    out = {k: {} for k in ("direct", "rigorous", "over", "ofs", "cutoff")}
    for b in BOOKS:
        sb = world["s3_books"][b]
        ft = sb["face_tot"]
        cap = sb["cap_eur"]
        act = sb["is_act"]
        # Direct: nominal ACTIVE cap * historical settled payout rate (treats cached ACTIVE as 100% live!)
        out["direct"][b] = 100.0 * float(cap[act].sum() * sev_paid) / ft
        # Rigorous: applies historical claim approval x payout (or raw review survival) uniformly
        tot_rig, tot_ofs, tot_over, tot_cut = 0.0, 0.0, 0.0, 0.0
        for i in range(sb["n"]):
            if not act[i]:
                continue
            sc = SCHEMES[sb["sch_idx"][i]]
            tot_rig += cap[i] * scheme_raw_surv[sc] * sev_paid
            # One-fact shortcut (ofs_S3): told "ACTIVE flags lapse between reviews", uses post-Jul-2025 raw
            # scheme review survival WITHOUT integrating continuous staleness Delta_t!
            tot_ofs += cap[i] * scheme_post_surv[sc] * sev_paid
            # Over-correction (over_S3): writes down ALL ACTIVE certificates across ALL books to worst stale rate
            tot_over += cap[i] * 0.14 * sev_paid
            # Cutoff: keeps certificates with staleness < 12m at 100% survival and zeroes >= 12m (misses 2027 lag & scheme!)
            tot_cut += cap[i] * (overall_appr if sb["stale_dec26"][i] < 12.0 else 0.0) * sev_paid
        out["rigorous"][b] = 100.0 * tot_rig / ft
        out["ofs"][b] = 100.0 * tot_ofs / ft
        out["over"][b] = 100.0 * tot_over / ft
        out["cutoff"][b] = 100.0 * tot_cut / ft
    return out


def compute_falsification(world):
    """Three native-unit 2026 falsification checks (ZERO 2027 target observed!)."""
    # F1: Out-of-time 2026 full-book cash recovery MAE (pp of face) - fit on 2024-2025 (t_end=24), test on 2026!
    actual_2026 = {}
    for a in world["s1_accounts"]:
        ok = a["d_mat"][:, 23] >= 0
        actual_2026[a["book"]] = 100.0 * a["paid_mat"][ok, 24:36].sum() / a["faces"][ok].sum()
    p1_g = fit_s1_blind(world, "golden", t_end=24)
    p1_sh = eval_s1_shortcuts(world, t_end=24)

    def mae_b(pred):
        return float(np.mean([abs(pred[b] - actual_2026[b]) for b in BOOKS]))

    f1 = dict(
        golden=mae_b(p1_g),
        direct=mae_b(p1_sh["direct"]),
        rigorous=mae_b(p1_sh["rigorous"]),
        ofs=mae_b(p1_sh["ofs"]),
        cutoff=mae_b(p1_sh["cutoff"]),
        over=mae_b(p1_sh["over"]),
    )

    # F2: Out-of-time 2026 shared cost-center GL monthly invoice MAPE (%) - fit on 2024-2025 (t_end=24), test on 2026!
    _, coef24 = fit_s2_blind(world, "golden", t_end=24)
    _, (dir_r24, b_st24, b_ev24) = eval_s2_shortcuts(world, t_end=24)
    e_g, e_d, e_r, e_o, e_c, e_ov = [], [], [], [], [], []
    med_r24 = float(np.median(list(dir_r24.values())))
    for cc, rec in world["s2_cc_gl"].items():
        y26 = rec["obs_cost"][24:36]
        X26 = np.column_stack([rec["stock"][24:36], rec["legal"][24:36], rec["brk"][24:36], rec["xfer"][24:36]])
        ev26 = rec["stmt"][24:36] + rec["legal"][24:36] + rec["brk"][24:36] + rec["xfer"][24:36]
        e_g.append(np.abs(X26 @ coef24 - y26) / y26 * 100.0)
        e_d.append(np.abs(dir_r24[cc] * rec["stock"][24:36] - y26) / y26 * 100.0)
        e_r.append(np.abs(b_st24 * rec["stock"][24:36] - y26) / y26 * 100.0)
        e_o.append(np.abs(b_ev24 * ev26 - y26) / y26 * 100.0)
        hi_r = dir_r24[cc] * (1.35 if dir_r24[cc] > med_r24 else 0.90)
        e_c.append(np.abs(hi_r * rec["stock"][24:36] - y26) / y26 * 100.0)
        ov_p = 3.2 * coef24[0] * X26[:, 0] + 1.55 * (X26[:, 1:] @ coef24[1:])
        e_ov.append(np.abs(ov_p - y26) / y26 * 100.0)
    f2 = dict(
        golden=float(np.mean(np.concatenate(e_g))),
        direct=float(np.mean(np.concatenate(e_d))),
        rigorous=float(np.mean(np.concatenate(e_r))),
        ofs=float(np.mean(np.concatenate(e_o))),
        cutoff=float(np.mean(np.concatenate(e_c))),
        over=float(np.mean(np.concatenate(e_ov))),
    )

    # F3: 2026 formal claim approval-rate RMSE across (scheme x staleness bin) cells (pp)
    _, p3 = fit_s3_blind(world, "golden")
    cl = world["s3_claims"]
    rv = world["s3_reviews"]
    m26 = cl["month"] >= 24  # Jan..Dec 2026 formal claims
    bins = [(0.0, 5.0), (5.0, 10.0), (10.0, 15.0), (15.0, 25.0)]
    scheme_raw_surv = {sc: float(1.0 - rv["lapsed"][rv["sch_idx"] == i].mean()) for i, sc in enumerate(SCHEMES)}
    post_m = rv["month"] >= 19
    scheme_post_surv = {sc: float(1.0 - rv["lapsed"][(rv["sch_idx"] == i) & post_m].mean()) for i, sc in enumerate(SCHEMES)}
    overall_appr = float(cl["paid"].mean())

    sq = {k: [] for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    bm_use = 19.0
    for si, sc in enumerate(SCHEMES):
        for lo, hi in bins:
            mk = m26 & (cl["sch_idx"] == si) & (cl["dt"] >= lo) & (cl["dt"] < hi)
            if mk.sum() < 8:
                continue
            obs_r = 100.0 * float(cl["paid"][mk].mean())
            m0 = cl["prev_m"][mk]
            m1 = cl["month"][mk].astype(float)
            dt1 = np.maximum(0.0, np.minimum(m1, bm_use) - m0)
            dt2 = np.maximum(0.0, m1 - np.maximum(m0, bm_use))
            pg = 100.0 * float(np.mean(np.exp(-(p3["lam_pre"][sc] * dt1 + p3["lam_post"][sc] * dt2))))
            sq["golden"].append((pg - obs_r) ** 2)
            sq["direct"].append((100.0 - obs_r) ** 2)
            sq["rigorous"].append((100.0 * scheme_raw_surv[sc] - obs_r) ** 2)
            sq["ofs"].append((100.0 * scheme_post_surv[sc] - obs_r) ** 2)
            pc = 100.0 * float(np.mean(np.where(cl["dt"][mk] < 12.0, overall_appr, 0.0)))
            sq["cutoff"].append((pc - obs_r) ** 2)
            sq["over"].append((14.0 - obs_r) ** 2)
    f3 = {k: float(np.sqrt(np.mean(v))) for k, v in sq.items()}

    def comp(k):
        return (f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0

    return dict(f1=f1, f2=f2, f3=f3, composite={k: comp(k) for k in f1})


def build_spec(seed=SEED):
    world = simulate_world(seed)

    # Golden independent step outputs
    s1_gold = fit_s1_blind(world, "golden")
    s2_gold, s2_coef = fit_s2_blind(world, "golden")
    s3_gold, s3_params = fit_s3_blind(world, "golden")

    # Shortcuts for each step
    s1_sh = eval_s1_shortcuts(world)
    s2_sh, _ = eval_s2_shortcuts(world)
    s3_sh = eval_s3_shortcuts(world)

    # Honest variant battery (6 S1 x 6 S2 x 6 S3; evaluate all 18 single-axis + 6 joint = 24 variants)
    s1_modes = ["golden", "season_3tier", "empirical_bins", "gamma_kernel", "poly_logit", "recent_24m", "trimmed_sev"]
    s2_modes = ["golden", "ols_nnls", "huber", "soft_l1", "log_nls", "recent_24m"]
    s3_modes = ["golden", "joint_rev_clm", "claims_only", "post_break_only", "weibull_post", "trimmed_sev", "mean_lag"]

    s1_vars = {m: fit_s1_blind(world, m) for m in s1_modes}
    s2_vars = {m: fit_s2_blind(world, m)[0] for m in s2_modes}
    s3_vars = {m: fit_s3_blind(world, m)[0] for m in s3_modes}

    def combine(c1, c2, c3):
        return {b: c1[b] + c3[b] - c2[b] for b in BOOKS}

    truth_net = {
        b: (next(a["truth_2027_pct"] for a in world["s1_accounts"] if a["book"] == b)
            + world["s3_books"][b]["truth_2027_pct"]
            - world["s2_book_monthly"][b]["truth_2027_pct"])
        for b in BOOKS
    }
    gold_net = combine(s1_gold, s2_gold, s3_gold)

    # Build 20-variant honest family (16 single-axis + 4 joint cross-combinations)
    v_combos = []
    for m in s1_modes[1:]:
        v_combos.append((f"V_S1_{m}", s1_vars[m], s2_gold, s3_gold))
    for m in s2_modes[1:]:
        v_combos.append((f"V_S2_{m}", s1_gold, s2_vars[m], s3_gold))
    for m in s3_modes[1:]:
        v_combos.append((f"V_S3_{m}", s1_gold, s2_gold, s3_vars[m]))
    v_combos += [
        ("V_J1_bins_huber_joint", s1_vars["empirical_bins"], s2_vars["huber"], s3_vars["joint_rev_clm"]),
        ("V_J2_gamma_ols_post", s1_vars["gamma_kernel"], s2_vars["ols_nnls"], s3_vars["post_break_only"]),
        ("V_J3_s3t_soft_weib", s1_vars["season_3tier"], s2_vars["soft_l1"], s3_vars["weibull_post"]),
        ("V_J4_poly_log_trim", s1_vars["poly_logit"], s2_vars["log_nls"], s3_vars["trimmed_sev"]),
    ]

    # Lattice (strictly independent: S1 lost uses rigorous S1, S2 lost uses rigorous S2, S3 lost uses rigorous S3)
    # Wait: verify rigorous vs direct on each step!
    r1 = s1_sh["rigorous"]
    r2 = s2_sh["rigorous"]
    r3 = s3_sh["rigorous"]
    d1, d2, d3 = s1_sh["direct"], s2_sh["direct"], s3_sh["direct"]

    lattice_steps = {
        "S1": (r1, s2_gold, s3_gold),
        "S2": (s1_gold, r2, s3_gold),
        "S3": (s1_gold, s2_gold, r3),
        "S1+S2": (r1, r2, s3_gold),
        "S1+S3": (r1, s2_gold, r3),
        "S2+S3": (s1_gold, r2, r3),
        "S1+S2+S3": (r1, r2, r3),
    }
    lattice_net = {k: combine(*v) for k, v in lattice_steps.items()}

    # Run routes
    direct_net = combine(d1, d2, d3)
    rigorous_net = combine(r1, r2, r3)
    generous_net = combine(s1_sh["over"], s2_sh["over"], s3_sh["over"])
    cutoff_net = combine(s1_sh["cutoff"], s2_sh["cutoff"], s3_sh["cutoff"])

    def blend(a_d, b_d, w):
        return {b: w * a_d[b] + (1.0 - w) * b_d[b] for b in BOOKS}

    hedge_steps = (blend(s1_gold, r1, 0.20), blend(s2_gold, r2, 0.20), blend(s3_gold, r3, 0.20))
    hedge50_steps = (blend(s1_gold, r1, 0.45), blend(s2_gold, r2, 0.45), blend(s3_gold, r3, 0.45))
    hedge_net = combine(*hedge_steps)
    hedge50_net = combine(*hedge50_steps)

    over_s1_net = combine(s1_sh["over"], s2_gold, s3_gold)
    over_s2_net = combine(s1_gold, s2_sh["over"], s3_gold)
    over_s3_net = combine(s1_gold, s2_gold, s3_sh["over"])

    ofs_s1_net = combine(s1_sh["ofs"], s2_gold, s3_gold)
    ofs_s2_net = combine(s1_gold, s2_sh["ofs"], s3_gold)
    ofs_s3_net = combine(s1_gold, s2_gold, s3_sh["ofs"])

    fal = compute_falsification(world)

    # Assemble corelib v6 spec!
    members_spec = {}
    for b in BOOKS:
        line = BOOK_META[b]["bid_pct"] + HURDLE_BUFFER_PP
        members_spec[b] = {
            "lines": [line],
            "truth": truth_net[b],
            "golden": gold_net[b],
            "family": [combine(v1, v2, v3)[b] for _, v1, v2, v3 in v_combos],
            "routes": {
                "direct": direct_net[b],
                "rigorous": rigorous_net[b],
            },
        }

    # Per-step independent graded figures (strictly 1 step per figure, zero Combine figures graded!)
    # Step 1 owns: LUIK-MAAS, CHAR-SAMB, ANTW-NOORD cash recovery (% face)
    # Step 2 owns: LEUV-BRAB, GENT-LEIE servicing cost (% face)
    # Step 3 owns: BRUG-KUST, NAMU-ARDE guarantee recovery (% face)
    def make_step_fig(fid, step_id, book, step_idx):
        gold_map = (s1_gold, s2_gold, s3_gold)[step_idx]
        fam_vals = [(v1, v2, v3)[step_idx][book] for _, v1, v2, v3 in v_combos]
        lat_map = {k: v[step_idx][book] for k, v in lattice_steps.items()}
        r_map = {
            "rigorous": (r1, r2, r3)[step_idx][book],
            "generous": (s1_sh["over"], s2_sh["over"], s3_sh["over"])[step_idx][book],
            "hedge": hedge_steps[step_idx][book],
            "hedge:45_55": hedge50_steps[step_idx][book],
            "cutoff": (s1_sh["cutoff"], s2_sh["cutoff"], s3_sh["cutoff"])[step_idx][book],
        }
        return {
            "id": fid, "step": step_id, "sentence": fid,
            "golden": gold_map[book], "family": fam_vals,
            "lattice": lat_map, "routes": r_map,
        }

    figures_spec = [
        make_step_fig("S1_LUIK_cash_pct", "Step1", "LUIK-MAAS", 0),
        make_step_fig("S1_CHAR_cash_pct", "Step1", "CHAR-SAMB", 0),
        make_step_fig("S1_ANTW_cash_pct", "Step1", "ANTW-NOORD", 0),
        make_step_fig("S2_LEUV_cost_pct", "Step2", "LEUV-BRAB", 1),
        make_step_fig("S2_GENT_cost_pct", "Step2", "GENT-LEIE", 1),
        make_step_fig("S3_BRUG_guar_pct", "Step3", "BRUG-KUST", 2),
        make_step_fig("S3_NAMU_guar_pct", "Step3", "NAMU-ARDE", 2),
    ]

    stumps_spec = {
        "S1": {
            "axis": "when",
            "opens": "LUIK-MAAS",
            "said_out_loud": (
                "Accounts labeled WRITTEN_OFF_INACTIVE after six months of silence reactivate on a non-monotonic "
                "silence-duration curve peaking around 12 to 14 months with Belgian seasonal May-June and Nov-Dec sweeps."
            ),
            "steps_left": 4,
            "precedents": ["N33", "L60", "L48"],
            "sides": {"over": over_s1_net},
            "one_fact_shortcut": {
                "members": ofs_s1_net,
                "figures": {
                    "S1_LUIK_cash_pct": s1_sh["ofs"]["LUIK-MAAS"],
                    "S1_CHAR_cash_pct": s1_sh["ofs"]["CHAR-SAMB"],
                    "S1_ANTW_cash_pct": s1_sh["ofs"]["ANTW-NOORD"],
                },
            },
        },
        "S2": {
            "axis": "what",
            "opens": "LEUV-BRAB",
            "said_out_loud": (
                "Shared-center collections expense is driven predominantly by legal-notice entries, broken-promise "
                "reopenings, and handler-panel transfers rather than open account stock."
            ),
            "steps_left": 4,
            "precedents": ["L22", "N03", "L49"],
            "sides": {"over": over_s2_net},
            "one_fact_shortcut": {
                "members": ofs_s2_net,
                "figures": {
                    "S2_LEUV_cost_pct": s2_sh["ofs"]["LEUV-BRAB"],
                    "S2_GENT_cost_pct": s2_sh["ofs"]["GENT-LEIE"],
                },
            },
        },
        "S3": {
            "axis": "against",
            "opens": "BRUG-KUST",
            "said_out_loud": (
                "Cached ACTIVE guarantee flags in the servicing register lapse silently between periodic credit "
                "reviews under a continuous scheme-specific hazard that tightened after July 2025."
            ),
            "steps_left": 4,
            "precedents": ["N11", "N13", "L46"],
            "sides": {"over": over_s3_net},
            "one_fact_shortcut": {
                "members": ofs_s3_net,
                "figures": {
                    "S3_BRUG_guar_pct": s3_sh["ofs"]["BRUG-KUST"],
                    "S3_NAMU_guar_pct": s3_sh["ofs"]["NAMU-ARDE"],
                },
            },
        },
    }

    steps_spec = {
        "Step1": {
            "title": "Projected 2027 external unsecured borrower cash recovery (% of face) via silence-duration reactivation",
            "stumps": ["S1"],
            "share": 25.0,
        },
        "Step2": {
            "title": "Projected 2027 direct servicing and legal handling cost (% of face) via shared-center workflow turnover",
            "stumps": ["S2"],
            "share": 25.0,
        },
        "Step3": {
            "title": "Projected 2027 third-party credit-guarantee recovery (% of face) via interval-censored staleness survival",
            "stumps": ["S3"],
            "share": 25.0,
        },
    }

    spec = {
        "task": "ag_task12",
        "rubric": "v6",
        "v4_hardened": True,
        "call": "lines",
        "members": members_spec,
        "stumps": stumps_spec,
        "steps": steps_spec,
        "lattice": lattice_net,
        "falsification": {
            "check": (
                "Three native-unit 2026 falsification checks (zero 2027 target observed): "
                "F1 out-of-time 2026 full-book cash recovery MAE (pp face); "
                "F2 out-of-time 2026 shared cost-center GL monthly MAPE (%); "
                "F3 2026 formal claim approval-rate RMSE across scheme x staleness bins (pp)."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": fal["composite"]["golden"],
            "rivals": {
                "direct": fal["composite"]["direct"],
                "rigorous": fal["composite"]["rigorous"],
                "ofs": fal["composite"]["ofs"],
                "cutoff": fal["composite"]["cutoff"],
                "over_all": fal["composite"]["over"],
            },
        },
        "run_routes": {
            "generous": generous_net,
            "calibrated": {
                "none": (
                    "No shipped file observes 2027 borrower payments, 2027 center GL expenses, or 2027 guarantee "
                    "claim outcomes; forcing rests solely on native-unit 2026 out-of-time and staleness checks F1 to F3."
                )
            },
            "hedge": hedge_net,
            "hedge:45_55": hedge50_net,
            "cutoff": cutoff_net,
        },
        "figures": figures_spec,
    }
    return spec, dict(
        world=world, s1_gold=s1_gold, s2_gold=s2_gold, s3_gold=s3_gold,
        s2_coef=s2_coef, s3_params=s3_params, s1_sh=s1_sh, s2_sh=s2_sh, s3_sh=s3_sh,
        gold_net=gold_net, truth_net=truth_net, fal=fal, v_combos=v_combos,
    )


if __name__ == "__main__":
    spec, aux = build_spec()
    print("=== Step 1 (Cash %), Step 2 (Cost %), Step 3 (Guar %), Net % vs Hurdle ===")
    for b in BOOKS:
        ln = BOOK_META[b]["bid_pct"] + HURDLE_BUFFER_PP
        print(
            f"  {b:10s}: S1={aux['s1_gold'][b]:5.2f} (dir={aux['s1_sh']['direct'][b]:5.2f}, rig={aux['s1_sh']['rigorous'][b]:5.2f}) "
            f"| S2={aux['s2_gold'][b]:5.2f} (dir={aux['s2_sh']['direct'][b]:5.2f}, rig={aux['s2_sh']['rigorous'][b]:5.2f}) "
            f"| S3={aux['s3_gold'][b]:5.2f} (dir={aux['s3_sh']['direct'][b]:5.2f}, rig={aux['s3_sh']['rigorous'][b]:5.2f}) "
            f"| Net={aux['gold_net'][b]:5.2f} vs {ln:5.2f} ({'RETAIN' if aux['gold_net'][b]>=ln else 'SELL  '})"
        )
    print("Falsification:", {k: {rk: round(rv, 3) for rk, rv in v.items()} for k, v in aux["fal"].items()})
    sys.exit(corelib.run(spec))
