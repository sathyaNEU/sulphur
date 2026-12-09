#!/usr/bin/env python3
"""ag_task10 v4 core model: Wisla Transport Indemnity S.A. (Warsaw, Poland, PLN).

2027 commercial road-freight fleet growth capacity allocation under a fixed PLN 60.0M
Solvency II economic capital cap (priority-ranked top 3 admitted books).

Three strictly independent analytical subsystems (all 3 zero-build open lessons):
  - Step 1 (open_follow_up_censoring, axis 'when'): Berquist-Sherman operational-time
    claim disposal-rate development correcting 2024-2026 ultimate gross indemnity loss cost
    per earned vehicle-year when regional claims disposal speed and case-reserve adequacy shift.
  - Step 2 (intensive_margin_response, axis 'who'): Two-part extensive policy renewal
    elasticity plus mid-term fleet-endorsement intensive vehicle shedding/expansion under
    each book's filed 2027 tariff revision (nonlinear in rate_change x multi-unit fleet share).
  - Step 3 (competing_risks, axis 'unit'): Competing-risks cumulative incidence (Aalen-Johansen
    and cause-specific competing hazards) estimating 2027 ultimate third-party subrogation
    recovery offset per vehicle-year against fast counterparty-insolvency abandonment exits.

Ends on sys.exit(corelib.run(spec)) and verifies the ae23e84 multi-unit setting-grid guard.
"""
import os
import sys
import numpy as np
from scipy.optimize import minimize
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 1723
CAP_PLN_M = 60.0
HURDLE_ROAC = 12.0
TOP_K = 3
SUBROG_LIMIT_MO = 36.0

BOOKS = [
    "SLAS-HAUL",
    "POMO-PORT",
    "WIEL-AGRI",
    "MALO-COLD",
    "MAZO-DIST",
    "DOLN-CONS",
    "LODZ-TRAN",
]

# True generative world parameters (PLN, Poland commercial road-freight books, 2019-2026 -> 2027)
# Every book requires 18.8M-19.8M PLN economic capital so ANY 3 books fit <= 60.0M and NO 4 fit >= 75.2M.
BOOK_META = {
    "SLAS-HAUL": dict(
        name="Silesia Heavy Freight & Cross-Border Haulage",
        legacy_code="WTI-R1",
        req_cap_m=19.5,
        rate_2026=5750.0,
        rate_chg_2027=0.02,       # +2% modest filing
        comm_pct=0.130,
        fixed_oh_m=8.15,
        exp_units_2026=6400,
        fleet_probs=(0.35, 0.35, 0.30),  # (single=1, small=2-4, large=6-20)
        # Step 1: post-2024 true LC dropped 4850 -> 3450, disposal speed ACCELERATED + case reserve +80%
        s1_freq=0.112,
        s1_lc_pre24=4850.0,
        s1_lc_post24=3450.0,
        s1_c_pre=(0.35, 0.65, 0.85, 1.00),
        s1_c_post=(0.75, 0.92, 0.98, 1.00),
        s1_res_adeq_post=1.80,
        # Step 3: clean low-insolvency regional counterparties
        s3_face_per_evy=1600.0,
        s3_eta1=17.5,
        s3_h2_pre=0.010,
        s3_h2_post=0.012,
    ),
    "POMO-PORT": dict(
        name="Pomerania Port & Intermodal Container Fleet",
        legacy_code="WTI-R2",
        req_cap_m=19.0,
        rate_2026=6150.0,
        rate_chg_2027=0.01,       # +1%
        comm_pct=0.135,
        fixed_oh_m=7.05,
        exp_units_2026=6100,
        fleet_probs=(0.35, 0.35, 0.30),
        # Step 1: stable speed & reserves
        s1_freq=0.108,
        s1_lc_pre24=4350.0,
        s1_lc_post24=4350.0,
        s1_c_pre=(0.48, 0.74, 0.89, 1.00),
        s1_c_post=(0.48, 0.74, 0.89, 1.00),
        s1_res_adeq_post=1.00,
        # Step 3: large maritime-container recovery face, slow arbitration + moderate insolvency
        s3_face_per_evy=3300.0,
        s3_eta1=24.0,
        s3_h2_pre=0.009,
        s3_h2_post=0.036,
    ),
    "WIEL-AGRI": dict(
        name="Greater Poland Agri-Logistics & Regional Fleet",
        legacy_code="WTI-R3",
        req_cap_m=19.5,
        rate_2026=6200.0,
        rate_chg_2027=-0.12,      # -12% targeted rate cut on multi-unit fleets -> strong intensive expansion!
        comm_pct=0.125,
        fixed_oh_m=10.35,
        exp_units_2026=6500,
        fleet_probs=(0.05, 0.13, 0.82),  # heavily multi-unit commercial fleets!
        # Step 1: stable speed & reserves
        s1_freq=0.102,
        s1_lc_pre24=3750.0,
        s1_lc_post24=3750.0,
        s1_c_pre=(0.50, 0.76, 0.90, 1.00),
        s1_c_post=(0.50, 0.76, 0.90, 1.00),
        s1_res_adeq_post=1.00,
        # Step 3: clean low-insolvency regional counterparties
        s3_face_per_evy=1550.0,
        s3_eta1=17.0,
        s3_h2_pre=0.009,
        s3_h2_post=0.011,
    ),
    "MALO-COLD": dict(
        name="Lesser Poland Cold-Chain & Pharma Fleet",
        legacy_code="WTI-R4",
        req_cap_m=19.2,
        rate_2026=5600.0,
        rate_chg_2027=-0.10,      # -10% cut on SINGLE-UNIT / small fleets -> minimal intensive expansion!
        comm_pct=0.130,
        fixed_oh_m=6.95,
        exp_units_2026=6400,
        fleet_probs=(0.82, 0.15, 0.03),  # predominantly single-unit & 2-van operators
        # Step 1: stable
        s1_freq=0.105,
        s1_lc_pre24=4100.0,
        s1_lc_post24=4100.0,
        s1_c_pre=(0.50, 0.75, 0.90, 1.00),
        s1_c_post=(0.50, 0.75, 0.90, 1.00),
        s1_res_adeq_post=1.00,
        # Step 3: slow cross-border cold-chain arbitration hitting 36m statutory time-bar, low insolvency
        # Closed-cases-only (ofs) ignores pending time-bar exits and OVERSTATES by +28% (falsely admits MALO!)
        s3_face_per_evy=3100.0,
        s3_eta1=37.5,
        s3_h2_pre=0.004,
        s3_h2_post=0.0055,
    ),
    "MAZO-DIST": dict(
        name="Mazovia Metro Distribution & Express Vans",
        legacy_code="WTI-R5",
        req_cap_m=19.2,
        rate_2026=6250.0,
        rate_chg_2027=0.03,       # +3%
        comm_pct=0.135,
        fixed_oh_m=6.40,
        exp_units_2026=6100,
        fleet_probs=(0.35, 0.35, 0.30),
        # Step 1: post-2024 true LC SURGED 3950 -> 5650, disposal speed SLOWED (backlog) + case reserve -54%
        s1_freq=0.125,
        s1_lc_pre24=3950.0,
        s1_lc_post24=5650.0,
        s1_c_pre=(0.56, 0.80, 0.93, 1.00),
        s1_c_post=(0.24, 0.48, 0.70, 1.00),
        s1_res_adeq_post=0.46,
        # Step 3: stable
        s3_face_per_evy=1650.0,
        s3_eta1=17.0,
        s3_h2_pre=0.010,
        s3_h2_post=0.013,
    ),
    "DOLN-CONS": dict(
        name="Lower Silesia Construction & Tipper Fleet",
        legacy_code="WTI-R6",
        req_cap_m=19.4,
        rate_2026=5850.0,
        rate_chg_2027=0.16,       # +16% steep hike on heavy multi-unit fleets -> sharp intensive shedding!
        comm_pct=0.130,
        fixed_oh_m=11.40,
        exp_units_2026=7000,
        fleet_probs=(0.04, 0.12, 0.84),  # heavily multi-unit construction tipper fleets!
        # Step 1: stable
        s1_freq=0.110,
        s1_lc_pre24=4100.0,
        s1_lc_post24=4100.0,
        s1_c_pre=(0.48, 0.74, 0.89, 1.00),
        s1_c_post=(0.48, 0.74, 0.89, 1.00),
        s1_res_adeq_post=1.00,
        # Step 3: stable
        s3_face_per_evy=1550.0,
        s3_eta1=17.0,
        s3_h2_pre=0.010,
        s3_h2_post=0.012,
    ),
    "LODZ-TRAN": dict(
        name="Lodz Central Transit & Charter Fleet",
        legacy_code="WTI-R7",
        req_cap_m=18.8,
        rate_2026=5650.0,
        rate_chg_2027=0.02,       # +2%
        comm_pct=0.130,
        fixed_oh_m=7.15,
        exp_units_2026=6200,
        fleet_probs=(0.35, 0.35, 0.30),
        # Step 1: stable
        s1_freq=0.114,
        s1_lc_pre24=4180.0,
        s1_lc_post24=4180.0,
        s1_c_pre=(0.50, 0.75, 0.90, 1.00),
        s1_c_post=(0.50, 0.75, 0.90, 1.00),
        s1_res_adeq_post=1.00,
        # Step 3: 2024-2026 regional haulage insolvency wave -> h2 jumps 11x!
        s3_face_per_evy=3500.0,
        s3_eta1=20.0,
        s3_h2_pre=0.008,
        s3_h2_post=0.090,
    ),
}

# Universal mathematical laws (identical across all 7 regional books)
S1_TRUE = dict(
    gamma_op=1.85,          # Operational-time cumulative payout curve G(c) = c^1.85 (small claims close first)
    sev_cv=0.55,            # Claim-level dispersion
    cell_cv=0.045,          # Realistic accident-year / lag process dispersion
)

S2_TRUE = dict(
    # Extensive policy renewal probability: logit(P_ren) = a0 + a_r * dr + a_u * log(u)
    ext_a0=1.75,
    ext_ar=-3.20,
    ext_au=0.28,
    # Intensive earned-exposure ratio among renewers:
    # E[EVY / u_exp | ren, dr, u] = exp(b0 - b1 * dr * phi(u) - b2 * max(0, dr - 0.04)^2 * phi(u))
    # where phi(u) = (u - 1) / (u + 1.5)  (0 for single-unit u=1, -> 1 for large commercial fleets)
    int_b0=0.004,
    int_b1=1.68,
    int_b2=7.20,
    int_phi_k=1.50,
    int_noise_sd=0.052,
)

S3_TRUE = dict(
    k1_rec=2.00,            # Cause 1 (RECOVERED) Weibull shape (arbitration hazard rises with duration)
    k2_abn=0.85,            # Cause 2 (ABANDONED_INSOLVENT) Weibull shape (fast early insolvency exits)
    payout_ratio=0.845,     # Settled / claimed ratio conditional on RECOVERED
    payout_sd=0.065,
)


def _phi_u(u):
    u_a = np.asarray(u, dtype=float)
    return np.maximum(u_a - 1.0, 0.0) / (u_a + S2_TRUE["int_phi_k"])


def _true_cif_rec(eta1, h2_rate, t_max=SUBROG_LIMIT_MO, n_grid=720):
    """Exact numerical integral of competing-risks CIF for Cause 1 (RECOVERED) up to t_max months."""
    k1 = S3_TRUE["k1_rec"]
    k2 = S3_TRUE["k2_abn"]
    # Cause 2 cumulative hazard H2(t) = (h2_rate * t)^k2 -> hazard h2(t) = k2 * h2_rate * (h2_rate * t)^(k2 - 1)
    dt = t_max / float(n_grid)
    ts = (np.arange(n_grid) + 0.5) * dt
    H1 = (ts / eta1) ** k1
    H2 = (h2_rate * ts) ** k2
    S_all = np.exp(-(H1 + H2))
    h1 = (k1 / eta1) * ((ts / eta1) ** (k1 - 1.0))
    return float(np.sum(S_all * h1) * dt)


def _roac_from_components(s1_lc, s2_evy, s3_sub):
    """Compute exact 2027 RoAC (%) per book from the three independent step outputs."""
    roac = {}
    for b in BOOKS:
        m = BOOK_META[b]
        rate27 = m["rate_2026"] * (1.0 + m["rate_chg_2027"])
        unit_contrib = rate27 * (1.0 - m["comm_pct"]) - s1_lc[b] + s3_sub[b]
        net_margin_m = (s2_evy[b] * unit_contrib) / 1e6 - m["fixed_oh_m"]
        roac[b] = 100.0 * net_margin_m / m["req_cap_m"]
    return roac


def simulate_world(seed=SEED):
    """Simulate realistic raw operational records for all 3 independent actuarial subsystems."""
    rng = np.random.default_rng(seed)

    # =========================================================================
    # STEP 1 WORLD: 2019-2026 accident-year x dev-year triangles (8 AY x 4 lags)
    # =========================================================================
    # Accident years 2019..2026; observed as of 2026-12-31 -> max lag = min(4, 2027 - ay)
    ays = list(range(2019, 2027))
    s1_cells = {}
    s1_truth = {}
    gamma_true = S1_TRUE["gamma_op"]
    for b in BOOKS:
        m = BOOK_META[b]
        s1_truth[b] = m["s1_lc_post24"]
        evy_base = float(m["exp_units_2026"])
        for ay in ays:
            is_post = (ay >= 2024)
            evy = evy_base * (0.92 + 0.012 * (ay - 2019)) * float(rng.uniform(0.98, 1.02))
            n_ult = int(rng.poisson(evy * m["s1_freq"]))
            lc_true = m["s1_lc_post24"] if is_post else m["s1_lc_pre24"]
            # Realized ultimate loss for this (book, ay) with Gamma process noise (CV ~ 4.2%)
            ult_paid_true = evy * lc_true * float(rng.gamma(1.0 / (S1_TRUE["cell_cv"] ** 2), S1_TRUE["cell_cv"] ** 2))
            c_sched = m["s1_c_post"] if is_post else m["s1_c_pre"]
            res_adeq = m["s1_res_adeq_post"] if is_post else 1.00
            max_dev = min(4, 2027 - ay)
            prev_c = 0.0
            prev_paid = 0.0
            for dev in range(1, max_dev + 1):
                if dev == 4:
                    c_val = 1.0
                    cum_paid = ult_paid_true
                    n_closed = n_ult
                    case_res = 0.0
                else:
                    # Realistic jitter on disposal fraction & incremental payment
                    c_target = c_sched[dev - 1]
                    c_val = float(np.clip(c_target + rng.normal(0.0, 0.012), prev_c + 0.03, 0.992))
                    n_closed = int(round(c_val * n_ult))
                    c_val = n_closed / float(n_ult)
                    g_val = c_val ** gamma_true
                    cum_paid = ult_paid_true * g_val * float(np.clip(rng.normal(1.0, 0.022), 0.90, 1.10))
                    cum_paid = max(cum_paid, prev_paid + 1e3)
                    # Open case reserve reflects remaining unpaid x regional case-reserve adequacy factor!
                    rem_unpaid = max(ult_paid_true - cum_paid, 0.0)
                    case_res = rem_unpaid * res_adeq * float(np.clip(rng.normal(1.0, 0.035), 0.85, 1.18))
                s1_cells[(b, ay, dev)] = dict(
                    evy=evy, n_ult=n_ult, n_closed=n_closed, c=c_val,
                    cum_paid=cum_paid, case_res=case_res, cum_inc=cum_paid + case_res,
                    ult_true=ult_paid_true,
                )
                prev_c = c_val
                prev_paid = cum_paid

    # =========================================================================
    # STEP 2 WORLD: 2021-2026 policy renewal + mid-term endorsement panel + 2026 expiring roster
    # =========================================================================
    # Sample ~18,000 policy-years across 2021-2026 + 2026 expiring portfolio for 2027 projection
    s2_panel = []
    s2_exp26 = {}
    s2_truth = {}
    for b in BOOKS:
        m = BOOK_META[b]
        p_s, p_m, p_l = m["fleet_probs"]
        # Generate 2,400 historical renewal offers per book (400/yr x 6 yrs = 16,800 total policies)
        for yr in range(2021, 2027):
            n_pol = 420
            tiers = rng.choice([0, 1, 2], size=n_pol, p=[p_s, p_m, p_l])
            u_exp = np.where(
                tiers == 0, 1,
                np.where(tiers == 1, rng.integers(2, 5, size=n_pol), rng.integers(6, 21, size=n_pol)),
            ).astype(float)
            # Rich historical rate-change variation [-12%, +19%] across all books and years
            dr = rng.uniform(-0.12, 0.19, size=n_pol)
            # Extensive retention
            lin_ext = S2_TRUE["ext_a0"] + S2_TRUE["ext_ar"] * dr + S2_TRUE["ext_au"] * np.log(u_exp)
            p_ren = 1.0 / (1.0 + np.exp(-lin_ext))
            ren = (rng.random(n_pol) < p_ren).astype(int)
            # Intensive earned exposure ratio among renewers
            phi = _phi_u(u_exp)
            log_mult = (
                S2_TRUE["int_b0"]
                - S2_TRUE["int_b1"] * dr * phi
                - S2_TRUE["int_b2"] * (np.maximum(dr - 0.04, 0.0) ** 2) * phi
            )
            noise = np.where(u_exp > 1.0, rng.normal(0.0, S2_TRUE["int_noise_sd"], size=n_pol), 0.0)
            evy_ratio = np.where(ren == 1, np.where(u_exp > 1.0, np.clip(np.exp(log_mult + noise), 0.35, 1.45), 1.0), 0.0)
            for i in range(n_pol):
                s2_panel.append((b, yr, float(u_exp[i]), float(dr[i]), int(ren[i]), float(evy_ratio[i])))

        # Generate Dec-2026 expiring portfolio whose total expiring units match exp_units_2026
        u_list = []
        tot_u = 0
        target_u = m["exp_units_2026"]
        while tot_u < target_u:
            t_i = int(rng.choice([0, 1, 2], p=[p_s, p_m, p_l]))
            u_v = 1 if t_i == 0 else (int(rng.integers(2, 5)) if t_i == 1 else int(rng.integers(6, 21)))
            if tot_u + u_v > target_u:
                u_v = target_u - tot_u
            u_list.append(float(u_v))
            tot_u += u_v
        u_arr = np.array(u_list, dtype=float)
        s2_exp26[b] = u_arr
        dr27 = m["rate_chg_2027"]
        p_ren27 = 1.0 / (1.0 + np.exp(-(S2_TRUE["ext_a0"] + S2_TRUE["ext_ar"] * dr27 + S2_TRUE["ext_au"] * np.log(u_arr))))
        phi27 = _phi_u(u_arr)
        int27 = np.where(
            u_arr > 1.0,
            np.exp(
                S2_TRUE["int_b0"]
                - S2_TRUE["int_b1"] * dr27 * phi27
                - S2_TRUE["int_b2"] * (max(dr27 - 0.04, 0.0) ** 2) * phi27
                + 0.5 * (S2_TRUE["int_noise_sd"] ** 2)
            ),
            1.0,
        )
        s2_truth[b] = float(np.sum(u_arr * p_ren27 * int27))

    # =========================================================================
    # STEP 3 WORLD: 2021-2026 third-party subrogation recovery case files (observed as of 2026-12-31)
    # =========================================================================
    # Cause 1 = RECOVERED (Weibull k1=1.68, eta1), Cause 2 = ABANDONED_INSOLVENT (Weibull k2=0.88, h2)
    # Statutory cap at 36.0 months = TIME_BARRED_CLOSED; censored at (72.0 - open_m) = OPEN!
    s3_cases = []
    s3_truth = {}
    for b in BOOKS:
        m = BOOK_META[b]
        cif_true = _true_cif_rec(m["s3_eta1"], m["s3_h2_post"])
        s3_truth[b] = m["s3_face_per_evy"] * cif_true * S3_TRUE["payout_ratio"]
        # 360 cases/year x 6 years (months 0..71) = 2,160 cases/book (15,120 total)
        for yr in range(2021, 2027):
            is_post = (yr >= 2024)
            h2 = m["s3_h2_post"] if is_post else m["s3_h2_pre"]
            n_cases = 380
            open_m = (yr - 2021) * 12.0 + rng.uniform(0.0, 12.0, size=n_cases)
            follow_m = 72.0 - open_m
            # Draw latent competing times T1 (RECOVERED) and T2 (ABANDONED_INSOLVENT)
            t1 = m["s3_eta1"] * ((-np.log(np.clip(rng.random(n_cases), 1e-12, 1.0))) ** (1.0 / S3_TRUE["k1_rec"]))
            t2 = (1.0 / h2) * ((-np.log(np.clip(rng.random(n_cases), 1e-12, 1.0))) ** (1.0 / S3_TRUE["k2_abn"]))
            t_ev = np.minimum(t1, t2)
            pay_r = np.clip(rng.normal(S3_TRUE["payout_ratio"], S3_TRUE["payout_sd"], size=n_cases), 0.55, 0.99)
            # Claimed face amount around book mean (exact total face/evy scaled cleanly)
            face_mult = rng.gamma(6.0, 1.0 / 6.0, size=n_cases)
            face_mult = face_mult / float(np.mean(face_mult))
            for i in range(n_cases):
                te = float(t_ev[i])
                fm = float(follow_m[i])
                if te <= min(fm, SUBROG_LIMIT_MO):
                    status = 1 if t1[i] <= t2[i] else 2  # 1=RECOVERED, 2=ABANDONED_INSOLVENT
                    dur = te
                elif fm >= SUBROG_LIMIT_MO:
                    status = 3  # TIME_BARRED_CLOSED
                    dur = SUBROG_LIMIT_MO
                else:
                    status = 0  # OPEN (right-censored at 2026-12-31)
                    dur = fm
                s3_cases.append((b, yr, float(open_m[i]), dur, status, float(face_mult[i]), float(pay_r[i])))

    return dict(
        s1_cells=s1_cells, s1_truth=s1_truth,
        s2_panel=s2_panel, s2_exp26=s2_exp26, s2_truth=s2_truth,
        s3_cases=s3_cases, s3_truth=s3_truth,
    )


# =============================================================================
# STEP 1 ESTIMATORS (GOLDEN, VARIANTS, SHORTCUTS, FALSIFICATION)
# =============================================================================

def _fit_s1_gamma(cells_dict, max_ay=2023):
    """Fit universal operational-time curve G(c) = c^gamma on mature AYs (2019..max_ay)."""
    cs, gs = [], []
    for b in BOOKS:
        for ay in range(2019, max_ay + 1):
            if (b, ay, 4) not in cells_dict:
                continue
            ult = cells_dict[(b, ay, 4)]["cum_paid"]
            for dev in (1, 2, 3):
                rec = cells_dict[(b, ay, dev)]
                cs.append(rec["c"])
                gs.append(rec["cum_paid"] / max(ult, 1.0))
    cs = np.array(cs, dtype=float)
    gs = np.array(gs, dtype=float)
    res = minimize(lambda p: float(np.mean((gs - cs ** p[0]) ** 2)), [1.8], bounds=[(0.5, 4.0)], method="L-BFGS-B")
    return float(res.x[0]), cs, gs


def fit_s1_all(world):
    cells = world["s1_cells"]
    gam_hat, cs_m, gs_m = _fit_s1_gamma(cells, max_ay=2023)

    # Golden: Berquist-Sherman operational-time disposal development on post-2024 book (AY 2024-2026)
    def _eval_op_curve(g_fn, ays_use=(2024, 2025, 2026), weighted=True):
        out = {}
        for b in BOOKS:
            num = den = 0.0
            vals = []
            for ay in ays_use:
                dev = min(4, 2027 - ay)
                rec = cells[(b, ay, dev)]
                g_val = float(np.clip(g_fn(rec["c"]), 0.02, 1.0))
                u_lc = (rec["cum_paid"] / g_val) / rec["evy"]
                num += u_lc * rec["evy"]
                den += rec["evy"]
                vals.append(u_lc)
            out[b] = num / den if weighted else float(np.mean(vals))
        return out

    s1_gold = _eval_op_curve(lambda c: c ** gam_hat, ays_use=(2024, 2025, 2026), weighted=True)

    # 12+ defensible operational-time / Berquist-Sherman variants
    # 1. Equal-weighted AY 2024-2026
    v_eq = _eval_op_curve(lambda c: c ** gam_hat, (2024, 2025, 2026), weighted=False)
    # 2. AY 2025-2026 only
    v_2526 = _eval_op_curve(lambda c: c ** gam_hat, (2025, 2026), weighted=True)
    # 3. AY 2024-2025 only
    v_2425 = _eval_op_curve(lambda c: c ** gam_hat, (2024, 2025), weighted=True)
    # 4. Log-linear OLS fit of log(G) on log(c)
    gam_log = float(np.sum(np.log(cs_m) * np.log(np.maximum(gs_m, 1e-6))) / np.sum(np.log(cs_m) ** 2))
    v_log = _eval_op_curve(lambda c: c ** gam_log)
    # 5. L1 / LAD fit of G(c) = c^gamma
    gam_l1 = float(minimize(lambda p: float(np.mean(np.abs(gs_m - cs_m ** p[0]))), [1.8], bounds=[(0.5, 4.0)], method="L-BFGS-B").x[0])
    v_l1 = _eval_op_curve(lambda c: c ** gam_l1)
    # 6. Two-parameter polynomial G(c) = a*c + (1-a)*c^2
    res_poly = minimize(lambda p: float(np.mean((gs_m - (p[0] * cs_m + (1.0 - p[0]) * cs_m ** 2)) ** 2)), [0.2], method="BFGS")
    a_p = float(res_poly.x[0])
    v_poly = _eval_op_curve(lambda c: max(a_p * c + (1.0 - a_p) * (c ** 2), 0.02))
    # 7. Beta CDF operational-time curve I_c(a, b)
    res_beta = minimize(lambda p: float(np.mean((gs_m - stats.beta.cdf(cs_m, np.exp(p[0]), np.exp(p[1]))) ** 2)), [np.log(1.8), 0.0], method="Nelder-Mead")
    ba, bb = float(np.exp(res_beta.x[0])), float(np.exp(res_beta.x[1]))
    v_beta = _eval_op_curve(lambda c: float(stats.beta.cdf(c, ba, bb)))
    # 8. Non-parametric piecewise-linear interpolation on mature (c, G) bins
    b_edges = np.linspace(0.20, 1.00, 9)
    bx, by = [0.0], [0.0]
    for k in range(len(b_edges) - 1):
        mk = (cs_m >= b_edges[k]) & (cs_m < b_edges[k + 1])
        if np.any(mk):
            bx.append(float(np.mean(cs_m[mk])))
            by.append(float(np.mean(gs_m[mk])))
    bx.append(1.0); by.append(1.0)
    v_interp = _eval_op_curve(lambda c: float(np.interp(c, bx, by)))
    # 9. Quadratic-log flexible curve exp(b1*log(c) + b2*log(c)^2)
    lc_m = np.log(cs_m)
    X_ql = np.column_stack([lc_m, lc_m ** 2])
    b_ql, *_ = np.linalg.lstsq(X_ql, np.log(np.maximum(gs_m, 1e-6)), rcond=None)
    v_qlog = _eval_op_curve(lambda c: float(np.exp(b_ql[0] * np.log(c) + b_ql[1] * (np.log(c) ** 2))))
    # 10. Mature 2020-2023 only calibration
    gam_2023, _, _ = _fit_s1_gamma({k: v for k, v in cells.items() if k[1] >= 2020}, max_ay=2023)
    v_2023 = _eval_op_curve(lambda c: c ** gam_2023)
    # 11. Weighted by exposure on mature AYs
    ws_m = []
    for b in BOOKS:
        for ay in range(2019, 2024):
            for dev in (1, 2, 3):
                ws_m.append(cells[(b, ay, dev)]["evy"])
    ws_m = np.array(ws_m)
    gam_w = float(minimize(lambda p: float(np.sum(ws_m * (gs_m - cs_m ** p[0]) ** 2)), [1.8], bounds=[(0.5, 4.0)], method="L-BFGS-B").x[0])
    v_wgam = _eval_op_curve(lambda c: c ** gam_w)
    # 12. Berquist-Sherman adequacy-adjusted Incurred development (adjust open case reserves using realized 2024-2026 diagonal reserve redundancy/deficiency!)
    v_adj_inc = {}
    for b in BOOKS:
        # Measure empirical reserve adequacy on 2024-2026 transitions using AY 2024 dev 2->3 and AY 2025 dev 1->2 vs operational-time implied remaining unpaid
        ratios = []
        for ay in (2024, 2025):
            dev = min(4, 2027 - ay)
            rec = cells[(b, ay, dev)]
            implied_ult = rec["cum_paid"] / (rec["c"] ** gam_hat)
            implied_rem = max(implied_ult - rec["cum_paid"], 1.0)
            ratios.append(rec["case_res"] / implied_rem)
        adeq_hat = float(np.mean(ratios))
        num = den = 0.0
        for ay in (2024, 2025, 2026):
            dev = min(4, 2027 - ay)
            rec = cells[(b, ay, dev)]
            adj_ult = rec["cum_paid"] + rec["case_res"] / max(adeq_hat, 0.35)
            num += adj_ult
            den += rec["evy"]
        v_adj_inc[b] = num / den

    variants = [s1_gold, v_eq, v_2526, v_2425, v_log, v_l1, v_poly, v_beta, v_interp, v_qlog, v_2023, v_wgam, v_adj_inc]

    # Shortcuts (ALL wrong!)
    # 1. Rigorous standard actuarial method: Paid Chain-Ladder (book-specific LDFs from 2019-2025 -> AY 2024-2026)
    s1_paid_cl = {}
    s1_inc_cl = {}
    s1_direct = {}
    s1_ofs = {}
    s1_over = {}
    s1_cutoff = {}
    # Pooled calendar LDF across all books (one-fact shortcut: knows pooling helps, still uses calendar lag!)
    pool_ldf = {}
    for d in (1, 2, 3):
        n_s = sum(cells[(b, ay, d + 1)]["cum_paid"] for b in BOOKS for ay in range(2019, 2027 - d))
        d_s = sum(cells[(b, ay, d)]["cum_paid"] for b in BOOKS for ay in range(2019, 2027 - d))
        pool_ldf[d] = n_s / d_s
    pool_cum_ldf = {1: pool_ldf[1] * pool_ldf[2] * pool_ldf[3], 2: pool_ldf[2] * pool_ldf[3], 3: pool_ldf[3], 4: 1.0}

    for b in BOOKS:
        # Book-specific Paid CL
        pldf = {}
        ildf = {}
        for d in (1, 2, 3):
            pldf[d] = sum(cells[(b, ay, d + 1)]["cum_paid"] for ay in range(2019, 2027 - d)) / sum(cells[(b, ay, d)]["cum_paid"] for ay in range(2019, 2027 - d))
            ildf[d] = sum(cells[(b, ay, d + 1)]["cum_inc"] for ay in range(2019, 2027 - d)) / sum(cells[(b, ay, d)]["cum_inc"] for ay in range(2019, 2027 - d))
        pcum = {1: pldf[1] * pldf[2] * pldf[3], 2: pldf[2] * pldf[3], 3: pldf[3], 4: 1.0}
        icum = {1: ildf[1] * ildf[2] * ildf[3], 2: ildf[2] * ildf[3], 3: ildf[3], 4: 1.0}
        # Evaluate on AY 2024-2026
        s1_paid_cl[b] = sum(cells[(b, ay, 2027 - ay)]["cum_paid"] * pcum[2027 - ay] for ay in (2024, 2025, 2026)) / sum(cells[(b, ay, 2027 - ay)]["evy"] for ay in (2024, 2025, 2026))
        s1_inc_cl[b] = sum(cells[(b, ay, 2027 - ay)]["cum_inc"] * icum[2027 - ay] for ay in (2024, 2025, 2026)) / sum(cells[(b, ay, 2027 - ay)]["evy"] for ay in (2024, 2025, 2026))
        # Direct: raw reported incurred per EVY on AY 2024-2026 (no development!)
        s1_direct[b] = sum(cells[(b, ay, 2027 - ay)]["cum_inc"] for ay in (2024, 2025, 2026)) / sum(cells[(b, ay, 2027 - ay)]["evy"] for ay in (2024, 2025, 2026))
        # OFS (one-fact shortcut): knows disposal speed matters so uses LINEAR closed-claim completion P_cum / c (gamma = 1.0, ignoring small-claims-close-first convexity!)
        s1_ofs[b] = sum((cells[(b, ay, 2027 - ay)]["cum_paid"] / cells[(b, ay, 2027 - ay)]["c"]) for ay in (2024, 2025, 2026)) / sum(cells[(b, ay, 2027 - ay)]["evy"] for ay in (2024, 2025, 2026))
        # Cutoff: uses only mature AY 2019-2023 (throws away immature 2024-2026!)
        s1_cutoff[b] = sum(cells[(b, ay, 4)]["cum_paid"] for ay in range(2019, 2024)) / sum(cells[(b, ay, 4)]["evy"] for ay in range(2019, 2024))
        # Over-correction: extreme convexity gamma = 3.4 (over-penalizes slower-closing books and blows up MAZO!)
        s1_over[b] = sum((cells[(b, ay, 2027 - ay)]["cum_paid"] / (cells[(b, ay, 2027 - ay)]["c"] ** 3.4)) for ay in (2024, 2025, 2026)) / sum(cells[(b, ay, 2027 - ay)]["evy"] for ay in (2024, 2025, 2026))

    # Out-of-time Falsification F1: train on 2019-2023, predict 2025->2026 incremental paid development on AY 2024 (dev 2->3) & AY 2025 (dev 1->2)!
    # Operational-time ratio G(c_{d+1}) / G(c_d) vs Paid CL LDF vs linear c_{d+1}/c_d vs flat!
    def _f1_mae(pred_fn):
        errs = []
        for b in BOOKS:
            for ay, d_cur in ((2024, 2), (2025, 1)):
                r0 = cells[(b, ay, d_cur)]
                r1 = cells[(b, ay, d_cur + 1)]
                actual_inc_lc = (r1["cum_paid"] - r0["cum_paid"]) / r0["evy"]
                pred_inc_lc = pred_fn(b, ay, d_cur, r0, r1)
                errs.append(abs(pred_inc_lc - actual_inc_lc))
        return float(np.mean(errs))

    pldf_hist = {}
    for b in BOOKS:
        for d in (1, 2):
            pldf_hist[(b, d)] = sum(cells[(b, ay, d + 1)]["cum_paid"] for ay in range(2019, 2024)) / sum(cells[(b, ay, d)]["cum_paid"] for ay in range(2019, 2024))

    f1 = dict(
        golden=_f1_mae(lambda b, ay, d, r0, r1: (r0["cum_paid"] / r0["evy"]) * ((r1["c"] ** gam_hat) / (r0["c"] ** gam_hat) - 1.0)),
        rigorous=_f1_mae(lambda b, ay, d, r0, r1: (r0["cum_paid"] / r0["evy"]) * (pldf_hist[(b, d)] - 1.0)),
        direct=_f1_mae(lambda b, ay, d, r0, r1: 0.0),
        ofs=_f1_mae(lambda b, ay, d, r0, r1: (r0["cum_paid"] / r0["evy"]) * (r1["c"] / r0["c"] - 1.0)),
        cutoff=_f1_mae(lambda b, ay, d, r0, r1: (r0["cum_paid"] / r0["evy"]) * (pool_ldf[d] - 1.0)),
        over=_f1_mae(lambda b, ay, d, r0, r1: (r0["cum_paid"] / r0["evy"]) * ((r1["c"] ** 3.4) / (r0["c"] ** 3.4) - 1.0)),
    )
    return dict(
        gold=s1_gold, variants=variants, gam_hat=gam_hat,
        rigorous=s1_paid_cl, inc_cl=s1_inc_cl, direct=s1_direct, ofs=s1_ofs, cutoff=s1_cutoff, over=s1_over,
        f1=f1,
    )


# =============================================================================
# STEP 2 ESTIMATORS (GOLDEN, VARIANTS, SHORTCUTS, FALSIFICATION)
# =============================================================================

def fit_s2_all(world):
    panel = world["s2_panel"]
    exp26 = world["s2_exp26"]
    u_a = np.array([r[2] for r in panel])
    dr_a = np.array([r[3] for r in panel])
    ren_a = np.array([r[4] for r in panel], dtype=float)
    evy_r = np.array([r[5] for r in panel], dtype=float)
    b_a = np.array([r[0] for r in panel])
    yr_a = np.array([r[1] for r in panel])

    # Fit extensive logit
    def _fit_ext(mask):
        u_m, dr_m, y_m = u_a[mask], dr_a[mask], ren_a[mask]
        X = np.column_stack([np.ones_like(u_m), dr_m, np.log(u_m)])
        res = minimize(
            lambda p: float(np.sum(np.logaddexp(0.0, X @ p) - y_m * (X @ p))),
            [1.5, -3.0, 0.25], method="BFGS",
        )
        return res.x

    p_ext = _fit_ext(np.ones(len(panel), dtype=bool))

    # Fit intensive log-ratio on renewing multi-unit policies (u > 1, ren == 1)
    def _fit_int(mask, form="quad_hinge", phi_k=1.5):
        mk = mask & (ren_a == 1) & (u_a > 1.0)
        u_m, dr_m, r_m = u_a[mk], dr_a[mk], evy_r[mk]
        phi_m = np.maximum(u_m - 1.0, 0.0) / (u_m + phi_k)
        y_log = np.log(np.maximum(r_m, 1e-4))
        if form == "quad_hinge":
            X = np.column_stack([np.ones_like(u_m), dr_m * phi_m, (np.maximum(dr_m - 0.04, 0.0) ** 2) * phi_m])
        elif form == "quad_smooth":
            X = np.column_stack([np.ones_like(u_m), dr_m * phi_m, (dr_m ** 2) * phi_m])
        elif form == "cubic_phi":
            X = np.column_stack([np.ones_like(u_m), dr_m * phi_m, (dr_m ** 2) * phi_m, (dr_m ** 3) * phi_m])
        elif form == "log_u_inter":
            lu = np.log(u_m) / np.log(15.0)
            X = np.column_stack([np.ones_like(u_m), dr_m * lu, (np.maximum(dr_m - 0.04, 0.0) ** 2) * lu])
        elif form == "tier_inter":
            t1 = ((u_m >= 2) & (u_m <= 4)).astype(float)
            t2 = (u_m >= 5).astype(float)
            X = np.column_stack([np.ones_like(u_m), dr_m * t1, dr_m * t2, (dr_m ** 2) * t1, (dr_m ** 2) * t2])
        else:
            raise ValueError(form)
        coef, *_ = np.linalg.lstsq(X, y_log, rcond=None)
        res_sd = float(np.std(y_log - X @ coef, ddof=X.shape[1]))
        return coef, res_sd

    def _predict_s2(p_e, coef_i, sd_i, form="quad_hinge", phi_k=1.5, smearing=True):
        out = {}
        for b in BOOKS:
            u_b = exp26[b]
            dr = BOOK_META[b]["rate_chg_2027"]
            X_e = np.column_stack([np.ones_like(u_b), np.full_like(u_b, dr), np.log(u_b)])
            pr = 1.0 / (1.0 + np.exp(-(X_e @ p_e)))
            phi_b = np.maximum(u_b - 1.0, 0.0) / (u_b + phi_k)
            dr_b = np.full_like(u_b, dr)
            if form == "quad_hinge":
                X_i = np.column_stack([np.ones_like(u_b), dr_b * phi_b, (np.maximum(dr_b - 0.04, 0.0) ** 2) * phi_b])
            elif form == "quad_smooth":
                X_i = np.column_stack([np.ones_like(u_b), dr_b * phi_b, (dr_b ** 2) * phi_b])
            elif form == "cubic_phi":
                X_i = np.column_stack([np.ones_like(u_b), dr_b * phi_b, (dr_b ** 2) * phi_b, (dr_b ** 3) * phi_b])
            elif form == "log_u_inter":
                lu = np.log(u_b) / np.log(15.0)
                X_i = np.column_stack([np.ones_like(u_b), dr_b * lu, (np.maximum(dr_b - 0.04, 0.0) ** 2) * lu])
            elif form == "tier_inter":
                t1 = ((u_b >= 2) & (u_b <= 4)).astype(float)
                t2 = (u_b >= 5).astype(float)
                X_i = np.column_stack([np.ones_like(u_b), dr_b * t1, dr_b * t2, (dr_b ** 2) * t1, (dr_b ** 2) * t2])
            sm = 0.5 * (sd_i ** 2) if smearing else 0.0
            mult = np.where(u_b > 1.0, np.exp(X_i @ coef_i + sm), 1.0)
            out[b] = float(np.sum(u_b * pr * mult))
        return out

    all_mk = np.ones(len(panel), dtype=bool)
    c_g, sd_g = _fit_int(all_mk, "quad_hinge", 1.5)
    s2_gold = _predict_s2(p_ext, c_g, sd_g, "quad_hinge", 1.5, smearing=True)

    # 12+ defensible variants (different functional forms, phi_k, recent window, direct one-step GLM, non-parametric bins, Huber/L1)
    v_nosm = _predict_s2(p_ext, c_g, sd_g, "quad_hinge", 1.5, smearing=False)
    c_qs, sd_qs = _fit_int(all_mk, "quad_smooth", 1.5)
    v_qs = _predict_s2(p_ext, c_qs, sd_qs, "quad_smooth", 1.5)
    c_cb, sd_cb = _fit_int(all_mk, "cubic_phi", 1.5)
    v_cb = _predict_s2(p_ext, c_cb, sd_cb, "cubic_phi", 1.5)
    c_k1, sd_k1 = _fit_int(all_mk, "quad_hinge", 1.0)
    v_k1 = _predict_s2(p_ext, c_k1, sd_k1, "quad_hinge", 1.0)
    c_k2, sd_k2 = _fit_int(all_mk, "quad_hinge", 2.5)
    v_k2 = _predict_s2(p_ext, c_k2, sd_k2, "quad_hinge", 2.5)
    c_lu, sd_lu = _fit_int(all_mk, "log_u_inter", 1.5)
    v_lu = _predict_s2(p_ext, c_lu, sd_lu, "log_u_inter", 1.5)
    c_ti, sd_ti = _fit_int(all_mk, "tier_inter", 1.5)
    v_ti = _predict_s2(p_ext, c_ti, sd_ti, "tier_inter", 1.5)
    # Recent 2023-2026 only
    mk_23 = (yr_a >= 2023)
    p_e23 = _fit_ext(mk_23)
    c_23, sd_23 = _fit_int(mk_23, "quad_hinge", 1.5)
    v_23 = _predict_s2(p_e23, c_23, sd_23, "quad_hinge", 1.5)
    # Exposure-weighted WLS intensive fit
    mk_m = (ren_a == 1) & (u_a > 1.0)
    phi_m = _phi_u(u_a[mk_m])
    X_m = np.column_stack([np.ones(np.sum(mk_m)), dr_a[mk_m] * phi_m, (np.maximum(dr_a[mk_m] - 0.04, 0.0) ** 2) * phi_m])
    sw = np.sqrt(u_a[mk_m])
    c_wls, *_ = np.linalg.lstsq(X_m * sw[:, None], np.log(evy_r[mk_m]) * sw, rcond=None)
    v_wls = _predict_s2(p_ext, c_wls, sd_g, "quad_hinge", 1.5)
    # Direct Gamma-level nonlinear least squares on EVY_ratio (no log transform)
    res_nls = minimize(
        lambda p: float(np.mean((evy_r[mk_m] - np.exp(p[0] + p[1] * dr_a[mk_m] * phi_m + p[2] * (np.maximum(dr_a[mk_m] - 0.04, 0.0) ** 2) * phi_m)) ** 2)),
        c_g, method="BFGS",
    )
    v_nls = _predict_s2(p_ext, res_nls.x, 0.0, "quad_hinge", 1.5, smearing=False)
    # Direct 1-step total earned-ratio model (zeros for lapses + continuous for renewers) via tier x dr quadratic!
    t_all = np.where(u_a == 1, 0, np.where(u_a <= 4, 1, 2))
    v_1step = {}
    t_coefs = {}
    for ti in (0, 1, 2):
        mk_t = (t_all == ti)
        Xt = np.column_stack([np.ones(np.sum(mk_t)), dr_a[mk_t], dr_a[mk_t] ** 2])
        wt = np.sqrt(u_a[mk_t])
        t_coefs[ti], *_ = np.linalg.lstsq(Xt * wt[:, None], evy_r[mk_t] * wt, rcond=None)
    for b in BOOKS:
        u_b = exp26[b]
        dr = BOOK_META[b]["rate_chg_2027"]
        tb = np.where(u_b == 1, 0, np.where(u_b <= 4, 1, 2))
        tot = 0.0
        for ti in (0, 1, 2):
            mk_tb = (tb == ti)
            if np.any(mk_tb):
                pred_r = float(t_coefs[ti] @ np.array([1.0, dr, dr ** 2]))
                tot += float(np.sum(u_b[mk_tb])) * pred_r
        v_1step[b] = tot
    # Non-parametric 2D lookup (3 fleet tiers x 6 rate-change bins)
    dr_edges = np.array([-0.15, -0.06, 0.0, 0.05, 0.10, 0.14, 0.25])
    cell_tbl = {}
    for ti in (0, 1, 2):
        for di in range(len(dr_edges) - 1):
            mk_c = (t_all == ti) & (dr_a >= dr_edges[di]) & (dr_a < dr_edges[di + 1])
            cell_tbl[(ti, di)] = float(np.sum(u_a[mk_c] * evy_r[mk_c]) / max(np.sum(u_a[mk_c]), 1.0))
    v_bin2d = {}
    for b in BOOKS:
        u_b = exp26[b]
        dr = BOOK_META[b]["rate_chg_2027"]
        di = int(np.clip(np.searchsorted(dr_edges, dr, side="right") - 1, 0, len(dr_edges) - 2))
        tb = np.where(u_b == 1, 0, np.where(u_b <= 4, 1, 2))
        v_bin2d[b] = float(sum(np.sum(u_b[tb == ti]) * cell_tbl[(ti, di)] for ti in (0, 1, 2)))

    variants = [s2_gold, v_nosm, v_qs, v_cb, v_k1, v_k2, v_lu, v_ti, v_23, v_wls, v_nls, v_1step, v_bin2d]

    # Shortcuts (ALL wrong!)
    # 1. Rigorous: Extensive-only logistic retention x expiring units (ignores mid-term endorsements!)
    s2_rig = {}
    # 2. Direct: 2026 empirical book earned-exposure retention ratio carried flat
    s2_dir = {}
    # 3. OFS: Extensive logistic x flat historical book-average endorsement ratio (ignores rate_change x fleet interaction!)
    s2_ofs = {}
    # 4. Cutoff: Binary rate_change > 8% flat -10% haircut (misses WIEL-AGRI expansion & over-cuts small-fleet MALO-COLD)
    s2_cut = {}
    # 5. Over-correction: Over-penalize every book by extreme intensive elasticity (2.2x)
    s2_over = {}
    for b in BOOKS:
        u_b = exp26[b]
        dr = BOOK_META[b]["rate_chg_2027"]
        X_e = np.column_stack([np.ones_like(u_b), np.full_like(u_b, dr), np.log(u_b)])
        pr = 1.0 / (1.0 + np.exp(-(X_e @ p_ext)))
        s2_rig[b] = float(np.sum(u_b * pr))
        mk_b26 = (b_a == b) & (yr_a == 2026)
        s2_dir[b] = float(np.sum(u_b) * (np.sum(u_a[mk_b26] * evy_r[mk_b26]) / np.sum(u_a[mk_b26])))
        mk_br = (b_a == b) & (ren_a == 1)
        flat_end = float(np.sum(u_a[mk_br] * evy_r[mk_br]) / np.sum(u_a[mk_br]))
        s2_ofs[b] = float(np.sum(u_b * pr) * flat_end)
        s2_cut[b] = float(np.sum(u_b * pr) * (0.90 if dr >= 0.08 else 1.00))
        # Over-correction: over-extrapolates large-fleet intensive elasticity (phi=1.0, 1.8x slope) to ALL renewing policies (including single-unit MALO-COLD!)
        mult_ov = np.exp(c_g[0] + 1.8 * c_g[1] * dr + 1.8 * c_g[2] * (max(dr - 0.04, 0.0) ** 2))
        s2_over[b] = float(np.sum(u_b * pr * mult_ov))

    # Falsification F2: train on 2021-2024, test on 2025-2026 held-out multi-unit policies split by 4 rate-change quartiles!
    mk_tr = (yr_a <= 2024)
    mk_te = (yr_a >= 2025) & (u_a >= 5.0)
    pe_tr = _fit_ext(mk_tr)
    ci_tr, sdi_tr = _fit_int(mk_tr, "quad_hinge", 1.5)
    dr_te = dr_a[mk_te]
    u_te = u_a[mk_te]
    y_te = evy_r[mk_te]
    Xe_te = np.column_stack([np.ones_like(u_te), dr_te, np.log(u_te)])
    pr_te = 1.0 / (1.0 + np.exp(-(Xe_te @ pe_tr)))
    phi_te = _phi_u(u_te)
    Xi_te = np.column_stack([np.ones_like(u_te), dr_te * phi_te, (np.maximum(dr_te - 0.04, 0.0) ** 2) * phi_te])
    pg_te = pr_te * np.exp(Xi_te @ ci_tr + 0.5 * sdi_tr ** 2)
    flat_tr = float(np.sum(u_a[mk_tr & (ren_a == 1)] * evy_r[mk_tr & (ren_a == 1)]) / np.sum(u_a[mk_tr & (ren_a == 1)]))
    dir_tr = float(np.sum(u_a[mk_tr] * evy_r[mk_tr]) / np.sum(u_a[mk_tr]))
    q_edges = np.quantile(dr_te, [0.0, 0.25, 0.50, 0.75, 1.0])
    q_edges[-1] += 0.01

    def _f2_mae(p_vec):
        errs = []
        for qi in range(4):
            mkq = (dr_te >= q_edges[qi]) & (dr_te < q_edges[qi + 1])
            act = float(np.sum(u_te[mkq] * y_te[mkq]) / np.sum(u_te[mkq]))
            prd = float(np.sum(u_te[mkq] * p_vec[mkq]) / np.sum(u_te[mkq]))
            errs.append(abs(prd - act))
        return float(np.mean(errs))

    f2 = dict(
        golden=_f2_mae(pg_te),
        rigorous=_f2_mae(pr_te),
        direct=_f2_mae(np.full_like(pr_te, dir_tr)),
        ofs=_f2_mae(pr_te * flat_tr),
        cutoff=_f2_mae(pr_te * np.where(dr_te >= 0.08, 0.90, 1.00)),
        over=_f2_mae(pr_te * np.exp(ci_tr[0] + 1.8 * ci_tr[1] * dr_te + 1.8 * ci_tr[2] * (np.maximum(dr_te - 0.04, 0.0) ** 2))),
    )
    return dict(
        gold=s2_gold, variants=variants,
        rigorous=s2_rig, direct=s2_dir, ofs=s2_ofs, cutoff=s2_cut, over=s2_over,
        f2=f2,
    )


# =============================================================================
# STEP 3 ESTIMATORS (GOLDEN, VARIANTS, SHORTCUTS, FALSIFICATION)
# =============================================================================

def _aalen_johansen_cif(durs, stats_arr, t_max=SUBROG_LIMIT_MO, grid_step=0.5):
    """Non-parametric discrete Aalen-Johansen competing-risks CIF for status == 1 up to t_max."""
    edges = np.arange(0.0, t_max + grid_step * 0.5, grid_step)
    s_prev = 1.0
    cif1 = 0.0
    for k in range(len(edges) - 1):
        t0, t1 = edges[k], edges[k + 1]
        at_risk = float(np.sum(durs >= t0))
        if at_risk < 1.0:
            break
        in_bin = (durs >= t0) & (durs < t1)
        d1 = float(np.sum(in_bin & (stats_arr == 1)))
        d2 = float(np.sum(in_bin & (stats_arr == 2)))
        cif1 += s_prev * (d1 / at_risk)
        s_prev *= max(1.0 - (d1 + d2) / at_risk, 0.0)
    return float(cif1)


def _aalen_johansen_exact(durs, stats_arr, t_max=SUBROG_LIMIT_MO):
    """Exact event-time non-parametric Aalen-Johansen competing-risks CIF for status == 1 up to t_max."""
    ev_mask = (stats_arr == 1) | (stats_arr == 2)
    ev_times = np.sort(np.unique(durs[ev_mask & (durs <= t_max)]))
    s_prev = 1.0
    cif1 = 0.0
    for t in ev_times:
        at_risk = float(np.sum(durs >= t))
        if at_risk < 1.0:
            break
        at_t = (durs == t)
        d1 = float(np.sum(at_t & (stats_arr == 1)))
        d2 = float(np.sum(at_t & (stats_arr == 2)))
        cif1 += s_prev * (d1 / at_risk)
        s_prev *= max(1.0 - (d1 + d2) / at_risk, 0.0)
    return float(cif1)


def _cs_weibull_cif(durs, stats_arr, t_max=SUBROG_LIMIT_MO, k1_fixed=None, k2_fixed=None):
    """Cause-specific right-censored Weibull competing-risks CIF for status == 1."""
    d_pos = np.maximum(durs, 1e-3)
    e1 = (stats_arr == 1).astype(float)
    e2 = (stats_arr == 2).astype(float)

    def _fit_wb(ev, k_fix):
        if k_fix is not None:
            k = float(k_fix)
            eta = float((np.sum(d_pos ** k) / max(np.sum(ev), 1.0)) ** (1.0 / k))
            return k, eta
        def nll(p):
            k, eta = float(np.exp(p[0])), float(np.exp(p[1]))
            ll = np.sum(ev * (np.log(k) - k * np.log(eta) + (k - 1.0) * np.log(d_pos)) - (d_pos / eta) ** k)
            return -float(ll)
        res = minimize(nll, [np.log(1.3), np.log(20.0)], method="Nelder-Mead")
        return float(np.exp(res.x[0])), float(np.exp(res.x[1]))

    k1, eta1 = _fit_wb(e1, k1_fixed)
    k2, eta2 = _fit_wb(e2, k2_fixed)
    n_g = 360
    dt = t_max / float(n_g)
    ts = (np.arange(n_g) + 0.5) * dt
    S_all = np.exp(-((ts / eta1) ** k1 + (ts / eta2) ** k2))
    h1 = (k1 / eta1) * ((ts / eta1) ** (k1 - 1.0))
    return float(np.sum(S_all * h1) * dt), (k1, eta1, k2, eta2)


def _cs_pwe_cif(durs, stats_arr, breaks=(0.0, 3.0, 6.0, 12.0, 18.0, 24.0, 36.0)):
    """Piecewise-exponential cause-specific competing-risks CIF."""
    s_prev = 1.0
    cif1 = 0.0
    for k in range(len(breaks) - 1):
        t0, t1 = breaks[k], breaks[k + 1]
        exp_t = float(np.sum(np.clip(durs - t0, 0.0, t1 - t0)))
        if exp_t < 1.0:
            break
        in_b = (durs >= t0) & (durs < t1)
        h1 = float(np.sum(in_b & (stats_arr == 1))) / exp_t
        h2 = float(np.sum(in_b & (stats_arr == 2))) / exp_t
        ht = h1 + h2
        dt = t1 - t0
        if ht > 1e-9:
            cif1 += s_prev * (h1 / ht) * (1.0 - float(np.exp(-ht * dt)))
            s_prev *= float(np.exp(-ht * dt))
    return float(cif1)


def _km_single_event(durs, stats_arr, t_max=SUBROG_LIMIT_MO, grid_step=0.5):
    """WRONG single-event KM treating competing exits (status == 2) as right-censored!"""
    edges = np.arange(0.0, t_max + grid_step * 0.5, grid_step)
    s = 1.0
    for k in range(len(edges) - 1):
        t0, t1 = edges[k], edges[k + 1]
        at_risk = float(np.sum(durs >= t0))
        if at_risk < 1.0:
            break
        d1 = float(np.sum((durs >= t0) & (durs < t1) & (stats_arr == 1)))
        s *= max(1.0 - d1 / at_risk, 0.0)
    return float(1.0 - s)


def fit_s3_all(world):
    cases = world["s3_cases"]
    # Post-2024 current underwriting-book regime (2024-2026)
    s3_gold = {}
    v_maps = {k: {} for k in (
        "aj_exact", "aj_05m", "aj_10m", "aj_025m", "wb_free", "wb_pool_k", "pwe6", "pwe12",
        "wb_rec2126", "wb_face_wt", "wb_2526_h2", "gamma_cs", "lognorm_cs",
    )}
    s3_rig, s3_dir, s3_ofs, s3_cut, s3_over = {}, {}, {}, {}, {}

    # Pooled payout ratio across 2024-2026 recovered cases
    rec_post = [r[6] for r in cases if r[1] >= 2024 and r[4] == 1]
    pay_pool = float(np.mean(rec_post))
    pay_all = float(np.mean([r[6] for r in cases if r[4] == 1]))

    # Pooled Weibull k1, k2 across all 7 books on 2024-2026
    all_d_post = np.array([r[3] for r in cases if r[1] >= 2024])
    all_s_post = np.array([r[4] for r in cases if r[1] >= 2024])
    _, (k1_pool, _, k2_pool, _) = _cs_weibull_cif(all_d_post, all_s_post)

    # Pre-fit LODZ-TRAN's 2024-2026 insolvency hazard for s3_over (over-extrapolating Lodz's insolvency wave across all 7 regional books!)
    c_lodz = [r for r in cases if r[0] == "LODZ-TRAN" and r[1] >= 2024]
    _, (_, _, k2_lodz, eta2_lodz) = _cs_weibull_cif(np.array([r[3] for r in c_lodz]), np.array([r[4] for r in c_lodz]))

    for b in BOOKS:
        face_evy = BOOK_META[b]["s3_face_per_evy"]
        c_post = [r for r in cases if r[0] == b and r[1] >= 2024]
        c_all = [r for r in cases if r[0] == b]
        c_pre = [r for r in cases if r[0] == b and r[1] <= 2023]
        d_p = np.array([r[3] for r in c_post])
        s_p = np.array([r[4] for r in c_post])
        w_p = np.array([r[5] for r in c_post])
        pr_b = float(np.mean([r[6] for r in c_post if r[4] == 1]))

        # Golden: Cause-specific right-censored Weibull competing-risks CIF on 2024-2026
        cif_wb, (k1_b, eta1_b, k2_b, eta2_b) = _cs_weibull_cif(d_p, s_p)
        s3_gold[b] = face_evy * cif_wb * pay_pool

        # 13 defensible competing-risks variants (exact/binned AJ, parametric cause-specific Weibull/Gamma/LogNormal, PWE, face-wt, borrowed C1)
        v_maps["aj_exact"][b] = face_evy * _aalen_johansen_exact(d_p, s_p) * pay_pool
        v_maps["aj_05m"][b] = face_evy * _aalen_johansen_cif(d_p, s_p, grid_step=0.5) * pay_pool
        v_maps["aj_10m"][b] = face_evy * _aalen_johansen_cif(d_p, s_p, grid_step=1.0) * pay_pool
        v_maps["aj_025m"][b] = face_evy * _aalen_johansen_cif(d_p, s_p, grid_step=0.25) * pay_pool
        v_maps["wb_free"][b] = face_evy * cif_wb * pr_b
        cif_pk, _ = _cs_weibull_cif(d_p, s_p, k1_fixed=k1_pool, k2_fixed=k2_pool)
        v_maps["wb_pool_k"][b] = face_evy * cif_pk * pay_pool
        v_maps["pwe6"][b] = face_evy * _cs_pwe_cif(d_p, s_p, (0.0, 3.0, 6.0, 12.0, 18.0, 24.0, 36.0)) * pay_pool
        v_maps["pwe12"][b] = face_evy * _cs_pwe_cif(d_p, s_p, tuple(np.linspace(0.0, 36.0, 13))) * pay_pool
        # Borrowing Cause-1 (recovery) timing from full 2021-2026 while fitting Cause-2 (insolvency) on 2024-2026!
        d_a = np.array([r[3] for r in c_all]); s_a = np.array([r[4] for r in c_all])
        _, (k1_a, eta1_a, _, _) = _cs_weibull_cif(d_a, s_a)
        ts = (np.arange(360) + 0.5) * (36.0 / 360.0)
        S_mix = np.exp(-((ts / eta1_a) ** k1_a + (ts / eta2_b) ** k2_b))
        h1_mix = (k1_a / eta1_a) * ((ts / eta1_a) ** (k1_a - 1.0))
        v_maps["wb_rec2126"][b] = face_evy * float(np.sum(S_mix * h1_mix) * (36.0 / 360.0)) * pay_pool
        # Face-weighted Aalen-Johansen CIF
        edges = np.arange(0.0, 36.5, 0.5)
        sp_w, cif_w = 1.0, 0.0
        for k in range(len(edges) - 1):
            t0, t1 = edges[k], edges[k + 1]
            ar = float(np.sum(w_p[d_p >= t0]))
            if ar < 1.0: break
            ib = (d_p >= t0) & (d_p < t1)
            d1w = float(np.sum(w_p[ib & (s_p == 1)]))
            d2w = float(np.sum(w_p[ib & (s_p == 2)]))
            cif_w += sp_w * (d1w / ar)
            sp_w *= max(1.0 - (d1w + d2w) / ar, 0.0)
        v_maps["wb_face_wt"][b] = face_evy * cif_w * pay_pool
        # Cause-2 from 2025-2026 only + Cause-1 from 2024-2026
        c_25 = [r for r in c_post if r[1] >= 2025]
        _, (_, _, k2_25, eta2_25) = _cs_weibull_cif(np.array([r[3] for r in c_25]), np.array([r[4] for r in c_25]), k2_fixed=k2_pool)
        S_25 = np.exp(-((ts / eta1_b) ** k1_b + (ts / eta2_25) ** k2_25))
        h1_25 = (k1_b / eta1_b) * ((ts / eta1_b) ** (k1_b - 1.0))
        v_maps["wb_2526_h2"][b] = face_evy * float(np.sum(S_25 * h1_25) * (36.0 / 360.0)) * pay_pool
        # Cause-specific Gamma survival (fit Cause-1 Gamma + Cause-2 Weibull)
        e1_p = (s_p == 1).astype(float)
        dp_pos = np.maximum(d_p, 1e-3)
        res_gm = minimize(
            lambda p: -float(np.sum(e1_p * stats.gamma.logpdf(dp_pos, np.exp(p[0]), scale=np.exp(p[1])) + (1.0 - e1_p) * stats.gamma.logsf(dp_pos, np.exp(p[0]), scale=np.exp(p[1])))),
            [np.log(3.0), np.log(7.5)], method="Nelder-Mead",
        )
        ag, sg = float(np.exp(res_gm.x[0])), float(np.exp(res_gm.x[1]))
        S_gm = stats.gamma.sf(ts, ag, scale=sg) * np.exp(-((ts / eta2_b) ** k2_b))
        h1_gm = stats.gamma.pdf(ts, ag, scale=sg) / np.maximum(stats.gamma.sf(ts, ag, scale=sg), 1e-12)
        v_maps["gamma_cs"][b] = face_evy * float(np.sum(S_gm * h1_gm) * (36.0 / 360.0)) * pay_pool
        # Cause-specific Log-Normal survival (fit Cause-1 LogNormal + Cause-2 Weibull)
        res_ln = minimize(
            lambda p: -float(np.sum(e1_p * stats.lognorm.logpdf(dp_pos, np.exp(p[1]), scale=np.exp(p[0])) + (1.0 - e1_p) * stats.lognorm.logsf(dp_pos, np.exp(p[1]), scale=np.exp(p[0])))),
            [np.log(20.0), np.log(0.6)], method="Nelder-Mead",
        )
        mu_ln, sig_ln = float(res_ln.x[0]), float(np.exp(res_ln.x[1]))
        S_ln = stats.lognorm.sf(ts, sig_ln, scale=np.exp(mu_ln)) * np.exp(-((ts / eta2_b) ** k2_b))
        h1_ln = stats.lognorm.pdf(ts, sig_ln, scale=np.exp(mu_ln)) / np.maximum(stats.lognorm.sf(ts, sig_ln, scale=np.exp(mu_ln)), 1e-12)
        v_maps["lognorm_cs"][b] = face_evy * float(np.sum(S_ln * h1_ln) * (36.0 / 360.0)) * pay_pool

        # Shortcuts (ALL wrong!)
        # 1. Rigorous: Single-event Kaplan-Meier treating ABANDONED_INSOLVENT as right-censored!
        s3_rig[b] = face_evy * _km_single_event(d_p, s_p) * pay_pool
        # 2. Direct: Raw full-ledger 2021-2026 closed-cases recovery ratio (no survival model, no 2024 regime break!)
        s3_dir[b] = face_evy * (float(np.sum(s_a == 1)) / max(float(np.sum(s_a > 0)), 1.0)) * pay_all
        # 3. OFS: 2024-2026 closed-cases-only ratio (knows regime break & counts insolvencies, ignores OPEN cases -> understates LODZ, overstates slow-arbitration MALO into top 3!)
        n_cl = float(np.sum(s_p > 0))
        s3_ofs[b] = face_evy * (float(np.sum(s_p == 1)) / max(n_cl, 1.0)) * pay_pool
        # 4. Cutoff: Mature 2021-2023 historical average only (misses 2024-2026 LODZ insolvency wave!)
        s_pre = np.array([r[4] for r in c_pre])
        s3_cut[b] = face_evy * (float(np.sum(s_pre == 1)) / len(s_pre)) * pay_pool
        # 5. Over-correction: Over-extrapolate Lodz's regional insolvency hazard across ALL 7 books (crushes POMO-PORT & WIEL-AGRI below LODZ-TRAN!)
        S_ov = np.exp(-((ts / eta1_b) ** k1_b + (ts / eta2_lodz) ** k2_lodz))
        h1_ov = (k1_b / eta1_b) * ((ts / eta1_b) ** (k1_b - 1.0))
        s3_over[b] = face_evy * float(np.sum(S_ov * h1_ov) * (36.0 / 360.0)) * pay_pool

    variants = [s3_gold] + list(v_maps.values())

    # Falsification F3: As of 2025-12-31 (t_cut = 60.0m), take all 2024-2025 cases STILL OPEN at 60.0m,
    # predict their 2026 conditional recovery probability over [a0, min(a0 + 12, 36)]!
    errs_f3 = {k: [] for k in ("golden", "rigorous", "direct", "ofs", "cutoff", "over")}
    # Fit Lodz 2024-2025 censored insolvency hazard for F3 over-correction
    cl_tr = [r for r in cases if r[0] == "LODZ-TRAN" and 2024 <= r[1] <= 2025]
    dl_tr = np.array([r[3] if (r[3] <= 60.0 - r[2] and r[4] in (1, 2)) else (60.0 - r[2]) for r in cl_tr])
    sl_tr = np.array([r[4] if (r[3] <= 60.0 - r[2] and r[4] in (1, 2)) else 0 for r in cl_tr])
    _, (_, _, k2_lt, eta2_lt) = _cs_weibull_cif(dl_tr, sl_tr, k1_fixed=k1_pool, k2_fixed=k2_pool)
    for b in BOOKS:
        # Train strictly on cases opened 2024-2025 censored at 60.0m
        c_tr = [r for r in cases if r[0] == b and 2024 <= r[1] <= 2025]
        d_tr, s_tr = [], []
        open_25 = []
        for r in c_tr:
            open_m, dur_end, st_end = r[2], r[3], r[4]
            age_60 = 60.0 - open_m
            if dur_end <= age_60 and st_end in (1, 2):
                d_tr.append(dur_end); s_tr.append(st_end)
            else:
                d_tr.append(age_60); s_tr.append(0)
                rec_26 = 1.0 if (st_end == 1 and dur_end <= min(72.0 - open_m, 36.0)) else 0.0
                open_25.append((age_60, min(age_60 + 12.0, 36.0), rec_26))
        d_tr = np.array(d_tr); s_tr = np.array(s_tr)
        _, (k1_t, eta1_t, k2_t, eta2_t) = _cs_weibull_cif(d_tr, s_tr, k1_fixed=k1_pool, k2_fixed=k2_pool)
        act_26 = float(np.mean([x[2] for x in open_25]))
        pg_l, pr_l, po_l = [], [], []
        for a0, a1, _ in open_25:
            ts_w = np.linspace(a0, a1, 49)
            mids = 0.5 * (ts_w[:-1] + ts_w[1:])
            dt_w = (a1 - a0) / 48.0
            S0 = float(np.exp(-((a0 / eta1_t) ** k1_t + (a0 / eta2_t) ** k2_t)))
            Sm = np.exp(-((mids / eta1_t) ** k1_t + (mids / eta2_t) ** k2_t))
            h1m = (k1_t / eta1_t) * ((mids / eta1_t) ** (k1_t - 1.0))
            pg_l.append(float(np.sum(Sm * h1m) * dt_w) / max(S0, 1e-9))
            # Rigorous single-event (ignores Cause 2!)
            pr_l.append(1.0 - float(np.exp(-((a1 / eta1_t) ** k1_t - (a0 / eta1_t) ** k1_t))))
            # Over-corrected (Lodz insolvency hazard applied to every book)
            S0o = float(np.exp(-((a0 / eta1_t) ** k1_t + (a0 / eta2_lt) ** k2_lt)))
            Smo = np.exp(-((mids / eta1_t) ** k1_t + (mids / eta2_lt) ** k2_lt))
            po_l.append(float(np.sum(Smo * h1m) * dt_w) / max(S0o, 1e-9))
        # Direct: full 2021-2025 closed-case recovery rate applied flat to open cases
        c_2125 = [r for r in cases if r[0] == b and r[1] <= 2025]
        s_2125 = np.array([r[4] if (r[3] <= 60.0 - r[2] and r[4] in (1, 2)) else (3 if (60.0 - r[2] >= 36.0 and r[4] == 3) else 0) for r in c_2125])
        dir_p = float(np.sum(s_2125 == 1)) / max(float(np.sum(s_2125 > 0)), 1.0)
        # OFS: 2024-2025 closed-only ratio applied flat to open cases
        ofs_p = float(np.sum(s_tr == 1)) / max(float(np.sum(s_tr > 0)), 1.0)
        # Cutoff: 2021-2023 mature recovery rate applied flat
        c_pre = [r for r in cases if r[0] == b and r[1] <= 2023]
        cut_p = float(np.mean([1.0 if r[4] == 1 else 0.0 for r in c_pre]))

        errs_f3["golden"].append(abs(float(np.mean(pg_l)) - act_26))
        errs_f3["rigorous"].append(abs(float(np.mean(pr_l)) - act_26))
        errs_f3["direct"].append(abs(dir_p - act_26))
        errs_f3["ofs"].append(abs(ofs_p - act_26))
        errs_f3["cutoff"].append(abs(cut_p - act_26))
        errs_f3["over"].append(abs(float(np.mean(po_l)) - act_26))

    f3 = {k: float(np.mean(v)) for k, v in errs_f3.items()}
    return dict(
        gold=s3_gold, variants=variants,
        rigorous=s3_rig, direct=s3_dir, ofs=s3_ofs, cutoff=s3_cut, over=s3_over,
        f3=f3,
    )


def verify_setting_grids(s1_res, s2_res, s3_res, world):
    """ae23e84 multi-unit setting-grid proof: confirm no single shortcut setting lands >= 2 graded units of any step."""
    def _band(vals, g):
        lo = min(min(vals), g * 0.97)
        hi = max(max(vals), g * 1.03)
        return lo, hi

    s1_graded = ["SLAS-HAUL", "MAZO-DIST"]
    s2_graded = ["WIEL-AGRI", "DOLN-CONS"]
    s3_graded = ["LODZ-TRAN", "MALO-COLD"]

    b1 = {b: _band([v[b] for v in s1_res["variants"]], s1_res["gold"][b]) for b in s1_graded}
    b2 = {b: _band([v[b] for v in s2_res["variants"]], s2_res["gold"][b]) for b in s2_graded}
    b3 = {b: _band([v[b] for v in s3_res["variants"]], s3_res["gold"][b]) for b in s3_graded}

    # Grid 1a: Flat Paid-CL scale factor across [0.55 .. 1.55]
    max_g1 = 0
    for mult in np.linspace(0.55, 1.55, 101):
        hits = sum(1 for b in s1_graded if b1[b][0] <= s1_res["rigorous"][b] * mult <= b1[b][1])
        max_g1 = max(max_g1, hits)

    # Grid 1b: Flat Incurred-CL scale factor across [0.55 .. 1.55]
    max_g1_inc = 0
    for mult in np.linspace(0.55, 1.55, 101):
        hits = sum(1 for b in s1_graded if b1[b][0] <= s1_res["inc_cl"][b] * mult <= b1[b][1])
        max_g1_inc = max(max_g1_inc, hits)

    # Grid 2: Flat uniform endorsement multiplier across [0.65 .. 1.35] applied to extensive-only logistic EVY
    max_g2 = 0
    for mult in np.linspace(0.65, 1.35, 141):
        hits = sum(1 for b in s2_graded if b2[b][0] <= s2_res["rigorous"][b] * mult <= b2[b][1])
        max_g2 = max(max_g2, hits)

    # Grid 3a: Flat haircut across [0.20 .. 1.30] applied to single-event KM
    max_g3_km = 0
    for mult in np.linspace(0.20, 1.30, 111):
        hits = sum(1 for b in s3_graded if b3[b][0] <= s3_res["rigorous"][b] * mult <= b3[b][1])
        max_g3_km = max(max_g3_km, hits)

    # Grid 3b: Flat gross-up across [0.60 .. 2.50] applied to 2024-2026 closed-cases-only ratio
    max_g3_cl = 0
    for mult in np.linspace(0.60, 2.50, 191):
        hits = sum(1 for b in s3_graded if b3[b][0] <= s3_res["ofs"][b] * mult <= b3[b][1])
        max_g3_cl = max(max_g3_cl, hits)

    return dict(
        max_S1_paid_cl_scale=max_g1,
        max_S1_inc_cl_scale=max_g1_inc,
        max_S2_flat_mult=max_g2,
        max_S3_km_scale=max_g3_km,
        max_S3_closed_scale=max_g3_cl,
    )


def build_spec(seed=SEED):
    world = simulate_world(seed)
    s1 = fit_s1_all(world)
    s2 = fit_s2_all(world)
    s3 = fit_s3_all(world)

    roac_truth = _roac_from_components(world["s1_truth"], world["s2_truth"], world["s3_truth"])
    roac_gold = _roac_from_components(s1["gold"], s2["gold"], s3["gold"])

    # Family of >= 12 combined defensible rebuilds (varying S1, S2, S3 independently & jointly)
    roac_fam_list = []
    for v1 in s1["variants"]:
        roac_fam_list.append(_roac_from_components(v1, s2["gold"], s3["gold"]))
    for v2 in s2["variants"]:
        roac_fam_list.append(_roac_from_components(s1["gold"], v2, s3["gold"]))
    for v3 in s3["variants"]:
        roac_fam_list.append(_roac_from_components(s1["gold"], s2["gold"], v3))

    # Lattice
    lat = {
        "S1": _roac_from_components(s1["rigorous"], s2["gold"], s3["gold"]),
        "S2": _roac_from_components(s1["gold"], s2["rigorous"], s3["gold"]),
        "S3": _roac_from_components(s1["gold"], s2["gold"], s3["rigorous"]),
        "S1+S2": _roac_from_components(s1["rigorous"], s2["rigorous"], s3["gold"]),
        "S1+S3": _roac_from_components(s1["rigorous"], s2["gold"], s3["rigorous"]),
        "S2+S3": _roac_from_components(s1["gold"], s2["rigorous"], s3["rigorous"]),
        "S1+S2+S3": _roac_from_components(s1["rigorous"], s2["rigorous"], s3["rigorous"]),
    }

    roac_dir = _roac_from_components(s1["direct"], s2["direct"], s3["direct"])
    roac_rig = lat["S1+S2+S3"]
    roac_rig_inc = _roac_from_components(s1["inc_cl"], s2["rigorous"], s3["rigorous"])
    roac_over_s1 = _roac_from_components(s1["over"], s2["gold"], s3["gold"])
    roac_over_s2 = _roac_from_components(s1["gold"], s2["over"], s3["gold"])
    roac_over_s3 = _roac_from_components(s1["gold"], s2["gold"], s3["over"])
    roac_gen = _roac_from_components(s1["over"], s2["over"], s3["over"])
    roac_cut = _roac_from_components(s1["cutoff"], s2["cutoff"], s3["cutoff"])

    def _blend(a, b_d, w):
        return {k: w * a[k] + (1.0 - w) * b_d[k] for k in BOOKS}

    roac_hedge20 = _roac_from_components(_blend(s1["gold"], s1["rigorous"], 0.20), _blend(s2["gold"], s2["rigorous"], 0.20), _blend(s3["gold"], s3["rigorous"], 0.20))
    roac_hedge40 = _roac_from_components(_blend(s1["gold"], s1["rigorous"], 0.40), _blend(s2["gold"], s2["rigorous"], 0.40), _blend(s3["gold"], s3["rigorous"], 0.40))

    roac_ofs_s1 = _roac_from_components(s1["ofs"], s2["gold"], s3["gold"])
    roac_ofs_s2 = _roac_from_components(s1["gold"], s2["ofs"], s3["gold"])
    roac_ofs_s3 = _roac_from_components(s1["gold"], s2["gold"], s3["ofs"])
    roac_inc_cl = _roac_from_components(s1["inc_cl"], s2["gold"], s3["gold"])

    # Composite out-of-time falsification ratio (golden = 1.00; every rival >= 3.0x)
    def _comp(k):
        return (s1["f1"][k] / s1["f1"]["golden"] + s2["f2"][k] / s2["f2"]["golden"] + s3["f3"][k] / s3["f3"]["golden"]) / 3.0

    members = {}
    for b in BOOKS:
        members[b] = dict(
            truth=roac_truth[b],
            golden=roac_gold[b],
            family=[f[b] for f in roac_fam_list],
            routes=dict(direct=roac_dir[b], rigorous=roac_rig[b], rigorous_inc=roac_rig_inc[b]),
        )

    def _step_fig(fid, step_id, book, s_obj, own_sid):
        g = s_obj["gold"][book]
        fam = [v[book] for v in s_obj["variants"]]
        rig_v = s_obj["rigorous"][book]
        lat_f = {}
        for lk in lat:
            lat_f[lk] = rig_v if own_sid in lk.split("+") else g
        return dict(
            id=fid, step=step_id, weight=1.0,
            golden=g, family=fam, lattice=lat_f,
            routes=dict(
                direct=s_obj["direct"][book],
                rigorous=rig_v,
                generous=s_obj["over"][book],
                cutoff=s_obj["cutoff"][book],
                hedge=0.20 * g + 0.80 * rig_v,
                **{"hedge:40_60": 0.40 * g + 0.60 * rig_v},
            ),
        )

    figures = [
        _step_fig("S1_SLAS_lc", "Step1", "SLAS-HAUL", s1, "S1"),
        _step_fig("S1_MAZO_lc", "Step1", "MAZO-DIST", s1, "S1"),
        _step_fig("S2_WIEL_evy", "Step2", "WIEL-AGRI", s2, "S2"),
        _step_fig("S2_DOLN_evy", "Step2", "DOLN-CONS", s2, "S2"),
        _step_fig("S3_LODZ_subrog", "Step3", "LODZ-TRAN", s3, "S3"),
        _step_fig("S3_MALO_subrog", "Step3", "MALO-COLD", s3, "S3"),
    ]

    spec = dict(
        name="ag_task10",
        rubric="v6",
        call="top_k",
        k=TOP_K,
        members=members,
        steps=dict(
            Step1=dict(title="Projected 2027 ultimate gross indemnity loss cost per vehicle-year (operational-time Berquist-Sherman development)", stumps=["S1"], share=25.0),
            Step2=dict(title="Projected 2027 retained earned vehicle-years under filed tariff revisions (extensive + mid-term intensive fleet response)", stumps=["S2"], share=25.0),
            Step3=dict(title="Projected 2027 ultimate third-party subrogation recovery offset per vehicle-year (competing-risks CIF)", stumps=["S3"], share=25.0),
        ),
        stumps=dict(
            S1=dict(
                axis="when",
                opens="SLAS-HAUL",
                said_out_loud="Regional claims disposal speed and case-reserve adequacy shifted in 2024-2026 so immature accident years must be developed on operational closure fraction rather than calendar lag",
                steps_left=4,
                precedents=["L12", "L22", "L61"],
                sides=dict(over=roac_over_s1),
                one_fact_shortcut=dict(
                    members=roac_ofs_s1,
                    figures=dict(S1_SLAS_lc=s1["ofs"]["SLAS-HAUL"], S1_MAZO_lc=s1["ofs"]["MAZO-DIST"]),
                ),
            ),
            S2=dict(
                axis="who",
                opens="WIEL-AGRI",
                said_out_loud="Multi-unit commercial fleets respond to filed tariff revisions along the intensive margin by adding or shedding vehicles mid-term beyond policy-level renewal elasticity",
                steps_left=4,
                precedents=["N01", "L17", "L67"],
                sides=dict(over=roac_over_s2),
                one_fact_shortcut=dict(
                    members=roac_ofs_s2,
                    figures=dict(S2_WIEL_evy=s2["ofs"]["WIEL-AGRI"], S2_DOLN_evy=s2["ofs"]["DOLN-CONS"]),
                ),
            ),
            S3=dict(
                axis="unit",
                opens="LODZ-TRAN",
                said_out_loud="Fast counterparty-insolvency abandonments and the 36-month statutory bar act as competing exits against third-party subrogation recoveries so 2027 recovery requires competing-risks cumulative incidence",
                steps_left=4,
                precedents=["L21", "L14", "L62"],
                sides=dict(over=roac_over_s3),
                one_fact_shortcut=dict(
                    members=roac_ofs_s3,
                    figures=dict(S3_LODZ_subrog=s3["ofs"]["LODZ-TRAN"], S3_MALO_subrog=s3["ofs"]["MALO-COLD"]),
                ),
            ),
        ),
        lattice=lat,
        run_routes=dict(
            generous=roac_gen,
            calibrated=dict(none="No shipped file observes 2027 claim ultimates, 2027 retained fleet vehicle-years, or 2027 subrogation recoveries"),
            hedge=roac_hedge20,
            **{"hedge:40_60": roac_hedge40},
            cutoff=roac_cut,
        ),
        falsification=dict(
            check="Composite out-of-time 2025-2026 validation ratio (F1 incremental paid development MAE, F2 multi-unit rate-quartile earned-exposure MAE, F3 open-case 2026 conditional subrogation recovery MAE)",
            observes_target=False,
            truth=0.0,
            golden=1.0,
            rivals=dict(
                direct=_comp("direct"),
                rigorous=_comp("rigorous"),
                ofs=_comp("ofs"),
                cutoff=_comp("cutoff"),
                over=_comp("over"),
            ),
        ),
        figures=figures,
    )

    grids = verify_setting_grids(s1, s2, s3, world)
    aux = dict(
        world=world, s1=s1, s2=s2, s3=s3,
        roac_gold=roac_gold, roac_truth=roac_truth, roac_rig=roac_rig, roac_dir=roac_dir,
        roac_inc_cl=roac_inc_cl, roac_rig_inc=roac_rig_inc, grids=grids,
    )
    return spec, aux


if __name__ == "__main__":
    spec, aux = build_spec(SEED)
    print("\n--- AG_TASK10 V4 SUMMARY ---")
    order = sorted(BOOKS, key=lambda b: aux["roac_gold"][b], reverse=True)
    for rk, b in enumerate(order, 1):
        print(
            f"  #{rk} {b:10s}: RoAC={aux['roac_gold'][b]:+6.2f}% (truth {aux['roac_truth'][b]:+6.2f}% | "
            f"rig {aux['roac_rig'][b]:+6.2f}% | dir {aux['roac_dir'][b]:+6.2f}% | incCL {aux['roac_inc_cl'][b]:+6.2f}%) "
            f"S1={aux['s1']['gold'][b]:.0f} S2={aux['s2']['gold'][b]:.0f} S3={aux['s3']['gold'][b]:.0f}"
        )
    gold_top3 = tuple(sorted(order[:TOP_K]))
    inc_top3 = tuple(sorted(sorted(BOOKS, key=aux["roac_inc_cl"].get, reverse=True)[:TOP_K]))
    assert inc_top3 != gold_top3, f"Incurred CL alone did NOT flip call! {inc_top3}"
    print(f"  Incurred CL alone top-3: {inc_top3} (flips call vs golden {gold_top3})")
    print("  Setting grids (must be <= 1):", aux["grids"])
    assert all(v <= 1 for v in aux["grids"].values()), f"ae23e84 setting-grid FAIL: {aux['grids']}"
    print("  F1:", aux["s1"]["f1"])
    print("  F2:", aux["s2"]["f2"])
    print("  F3:", aux["s3"]["f3"])
    print()
    sys.exit(corelib.run(spec))
