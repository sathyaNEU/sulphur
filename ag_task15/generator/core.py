#!/usr/bin/env python3
"""ag_task15/generator/core.py -- Architecture v5 (Bramley Flex Ltd, UK GBP, as of 2026-10-31).

Pure Python stdlib unified coupled UK flexible workspace enterprise universe (~680 persistent
corporate org_id accounts across 16 UK regional hubs over 30 months, 2024-05 to 2026-10, plus
scheduled contractual renewal waves across Q1 FY2027 to Q4 FY2028).

Single-Enterprise Cumulative Payback Quarter Decision:
  In which exact quarter of FY2027-FY2028 (Q1 FY2027 through Q4 FY2028, or Beyond FY2028) does
  Bramley Flex's nationwide Flex-Plus subscription expansion and metered drop-in pod rollout
  recover its single enterprise upfront buildout and lease-conversion capital outlay (GBP 1,645k,
  grounded physically in 16 hubs' refit capex, 64 pod badge readers, and billing rollout)?

Three genuinely independent hard steps of strictly distinct analytical kinds (at most ONE model step):
  Step 1 (reconciliation_or_entity_linkage | lot_size_cycle_stock | axis: unit | 25 pts):
    Account-level physical structural bay-module floorplate reconciliation across ~680 persistent
    corporate org_ids. PRIVATE_SUITE tenants occupy discrete indivisible structural bays
    ceil(seats_i / M_h) * M_h (where M_h = structural_bay_sqft / desk_density_sqft sits inside a
    14-column UK commercial property lease schedule), while COWORKING_FLEX memberships occupy 1.0x
    desks. Larger legacy corporate tenants (~32 seats) dominate historical floorplate audits,
    making aggregate hub-month ledgers look near-linear (Hub-FE slope ~1.03x, R^2 ~ 0.99; pooled
    ratio ~1.16x), masking the ~1.44x physical bay footprint of smaller SME/mid-market accounts
    scheduled for nationwide Flex-Plus renewal across FY2027-FY2028. Zero OLS gamma_hat fit;
    refuted strictly by physical bay conservation.
  Step 2 (attribution_or_causal_analysis | post_enrollment_mediator_collider_bias | axis: against | 25 pts):
    Longitudinal causal attribution of Flex-Plus net subscription revenue and expansion lift from the
    2024-2026 staggered pilot (~240 enrolled of ~680 persistent org_ids). Positive selection on pre-
    enrollment growth momentum biases unadjusted DiD upward (+35-45%, pulling payback early to
    Q4 FY2027). Conversely, kitchen-sink TWFE / AIPW (and even 1-month lagged X_{t-1}) conditioning
    on concurrent post-enrollment operational telemetry (monthly_tue_thu_badge_rate,
    meeting_room_overage_gbp, account_nps_pulse) blocks true mediated uplift and opens collider bias
    through unobserved account growth energy U_i, crushing ATT by >60% and pushing payback late to
    Beyond FY2028. Event-study lead-lag tests (k = -3..-1 vs k = 0..+2) expose the post-enrollment
    descendants without any RMSE contest; strictly pre-enrollment causal estimators recover true ATT.
  Step 3 (model_or_estimator_choice [sole model step] | boolean_coverage_coalescing_clump_inversion | axis: what | 25 pts):
    Time-stratified Boolean coverage vacant-gap hazard inversion (N_starts / T_vacant) on GDPR-
    anonymous ceiling PIR occupancy intervals for shared 6-seat drop-in pods, driven directly by
    each hub's actual active corporate seat base B_{h,m} and UK office seasonality (with realistic
    bank-holiday closures and ~2.5% sensor maintenance outages). Raw episode counting and
    occupied_hours / solo_duration miss concurrent overlap (p_0 = exp(-rho)), pushing payback late.
"""
import math
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUMP_DIR = os.path.abspath(os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
if STUMP_DIR not in sys.path:
    sys.path.insert(0, STUMP_DIR)
import corelib  # noqa: E402

PRIMARY_SEED = 20261031
SEEDS_5 = [20261031, 20261032, 20261033, 20261034, 20261035]

# Four sequential cumulative payback milestone checkpoints spanning the Q1 FY2028 payback bracket
# and the board's 6-quarter (Q2 FY2028) payback horizon; full 8-quarter curve tracked internally.
CHECKPOINTS = ["Q3_FY2027", "Q4_FY2027", "Q1_FY2028", "Q2_FY2028"]
ALL_QUARTERS = ["Q1_FY2027", "Q2_FY2027", "Q3_FY2027", "Q4_FY2027", "Q1_FY2028", "Q2_FY2028", "Q3_FY2028", "Q4_FY2028"]

# Physical UK hub lease schedule (organic mix of heritage and modern commercial towers across UK cities)
HUB_SCHEDULE = [
    {"hub_id": "BRI_HAR", "name": "Bristol Harbourside", "city": "Bristol", "postcode": "BS1",
     "epc": "B", "bay_sqft": 1280, "desk_sqft": 80, "landlord_cost": 154.0, "pods": 5, "pod_wave": 0,
     "refit_capex_k": 77.0, "workdays": 250, "init_orgs": 48, "hub_tier": 1},
    {"hub_id": "LEE_AIR", "name": "Leeds Aire Wharf", "city": "Leeds", "postcode": "LS1",
     "epc": "B", "bay_sqft": 1280, "desk_sqft": 80, "landlord_cost": 146.0, "pods": 4, "pod_wave": 0,
     "refit_capex_k": 73.0, "workdays": 248, "init_orgs": 46, "hub_tier": 1},
    {"hub_id": "MAN_DEA", "name": "Manchester Deansgate", "city": "Manchester", "postcode": "M3",
     "epc": "A", "bay_sqft": 1280, "desk_sqft": 80, "landlord_cost": 158.0, "pods": 5, "pod_wave": 0,
     "refit_capex_k": 83.0, "workdays": 251, "init_orgs": 52, "hub_tier": 1},
    {"hub_id": "EDI_NEW", "name": "Edinburgh New Town", "city": "Edinburgh", "postcode": "EH2",
     "epc": "C", "bay_sqft": 640, "desk_sqft": 80, "landlord_cost": 150.0, "pods": 4, "pod_wave": 0,
     "refit_capex_k": 66.0, "workdays": 247, "init_orgs": 44, "hub_tier": 1},
    {"hub_id": "BIR_COL", "name": "Birmingham Colmore", "city": "Birmingham", "postcode": "B3",
     "epc": "B", "bay_sqft": 1280, "desk_sqft": 80, "landlord_cost": 150.0, "pods": 5, "pod_wave": 0,
     "refit_capex_k": 79.0, "workdays": 249, "init_orgs": 49, "hub_tier": 1},
    {"hub_id": "GLA_BLY", "name": "Glasgow Blythswood", "city": "Glasgow", "postcode": "G2",
     "epc": "B", "bay_sqft": 960, "desk_sqft": 80, "landlord_cost": 142.0, "pods": 4, "pod_wave": 0,
     "refit_capex_k": 69.0, "workdays": 246, "init_orgs": 43, "hub_tier": 1},
    {"hub_id": "CAR_CEN", "name": "Cardiff Central", "city": "Cardiff", "postcode": "CF10",
     "epc": "B", "bay_sqft": 1280, "desk_sqft": 80, "landlord_cost": 138.0, "pods": 4, "pod_wave": 0,
     "refit_capex_k": 66.0, "workdays": 248, "init_orgs": 41, "hub_tier": 0},
    {"hub_id": "NOT_LAC", "name": "Nottingham Lace Market", "city": "Nottingham", "postcode": "NG1",
     "epc": "C", "bay_sqft": 1280, "desk_sqft": 80, "landlord_cost": 136.0, "pods": 4, "pod_wave": 0,
     "refit_capex_k": 68.0, "workdays": 247, "init_orgs": 42, "hub_tier": 0},
    {"hub_id": "NEW_QUA", "name": "Newcastle Quayside", "city": "Newcastle", "postcode": "NE1",
     "epc": "B", "bay_sqft": 1280, "desk_sqft": 80, "landlord_cost": 134.0, "pods": 4, "pod_wave": 0,
     "refit_capex_k": 66.0, "workdays": 246, "init_orgs": 40, "hub_tier": 0},
    {"hub_id": "SHE_KEL", "name": "Sheffield Kelham", "city": "Sheffield", "postcode": "S3",
     "epc": "B", "bay_sqft": 1280, "desk_sqft": 80, "landlord_cost": 132.0, "pods": 4, "pod_wave": 0,
     "refit_capex_k": 64.0, "workdays": 249, "init_orgs": 39, "hub_tier": 0},
    {"hub_id": "LIV_DOC", "name": "Liverpool Docklands", "city": "Liverpool", "postcode": "L3",
     "epc": "B", "bay_sqft": 1280, "desk_sqft": 80, "landlord_cost": 138.0, "pods": 4, "pod_wave": 1,
     "refit_capex_k": 66.0, "workdays": 248, "init_orgs": 41, "hub_tier": 0},
    {"hub_id": "YOR_STA", "name": "York Station Quarter", "city": "York", "postcode": "YO1",
     "epc": "C", "bay_sqft": 960, "desk_sqft": 80, "landlord_cost": 140.0, "pods": 3, "pod_wave": 1,
     "refit_capex_k": 59.0, "workdays": 247, "init_orgs": 36, "hub_tier": 0},
    {"hub_id": "EXE_QUA", "name": "Exeter Quay", "city": "Exeter", "postcode": "EX2",
     "epc": "C", "bay_sqft": 960, "desk_sqft": 80, "landlord_cost": 136.0, "pods": 3, "pod_wave": 1,
     "refit_capex_k": 58.0, "workdays": 248, "init_orgs": 35, "hub_tier": 0},
    {"hub_id": "BAT_ABB", "name": "Bath Abbey Green", "city": "Bath", "postcode": "BA1",
     "epc": "C", "bay_sqft": 640, "desk_sqft": 80, "landlord_cost": 146.0, "pods": 3, "pod_wave": 1,
     "refit_capex_k": 59.0, "workdays": 249, "init_orgs": 34, "hub_tier": 0},
    {"hub_id": "CAM_MIL", "name": "Cambridge Mill Road", "city": "Cambridge", "postcode": "CB1",
     "epc": "A", "bay_sqft": 1280, "desk_sqft": 80, "landlord_cost": 160.0, "pods": 4, "pod_wave": 1,
     "refit_capex_k": 79.0, "workdays": 250, "init_orgs": 45, "hub_tier": 1},
    {"hub_id": "REA_THA", "name": "Reading Thames Valley", "city": "Reading", "postcode": "RG1",
     "epc": "A", "bay_sqft": 1280, "desk_sqft": 80, "landlord_cost": 156.0, "pods": 4, "pod_wave": 1,
     "refit_capex_k": 77.0, "workdays": 249, "init_orgs": 44, "hub_tier": 1},
]

# Physical enterprise upfront buildout outlay:
#   sum(refit_capex_k) = 1,109k + 64 pods * 6.5k/pod (416k) + 120k portal/billing rollout = GBP 1,645.0k
POD_HARDWARE_CAPEX_K = 6.5
PORTAL_ROLLOUT_CAPEX_K = 120.0
ENTERPRISE_CAPEX_GBPK = (
    sum(h["refit_capex_k"] for h in HUB_SCHEDULE)
    + sum(h["pods"] for h in HUB_SCHEDULE) * POD_HARDWARE_CAPEX_K
    + PORTAL_ROLLOUT_CAPEX_K
)

POD_NET_CONTRIB_PER_VISIT = 8.40   # GBP net contribution per metered drop-in pod visit (ex-VAT, net of ops)
BASE_SEAT_RATE_GBP = 325.0         # Baseline monthly seat rate (GBP/seat-mo)
FLEXPLUS_ADOPTION_SHARE = 0.85     # Expected Flex-Plus opt-in share across scheduled FY27-28 renewals

VERTICALS = ["FinTech_Legal", "Engineering_Consult", "Creative_Media", "Health_LifeSci", "Regional_Services"]
VERT_SEL_EFF = [0.68, 0.46, -0.38, 0.20, -0.52]
VERT_REV_EFF = [9.0, 5.5, -6.2, 2.5, -7.5]

POD_MEAN_DUR_HR = 0.80  # 48 min mean individual drop-in huddle duration
POD_GAMMA_SHAPE = 3.0
BLOCK_EDGES = [0.0, 2.0, 7.0, 10.0]
BLOCK_WIDTHS = [2.0, 5.0, 3.0]
POD_REL_MULT = [
    [0.24, 0.42, 0.22],  # SHOULDER Mon/Fri
    [0.34, 1.00, 0.35],  # PEAK Tue-Thu
]
UK_SEASON_12 = [1.06, 0.82, 0.98, 1.05, 1.08, 1.02, 1.07, 1.06, 0.96, 0.84, 1.06, 1.08]
POD_SEAT_ARRIVAL_COEFF = 0.00830  # Peak Tue-Thu midday arrival intensity per active corporate seat per pod


def _sigmoid(x):
    if x > 35.0:
        return 1.0 - 1e-15
    if x < -35.0:
        return 1e-15
    return 1.0 / (1.0 + math.exp(-x))


def _softplus(x, scale=32.0):
    z = x / scale
    if z > 35.0:
        return x
    if z < -35.0:
        return scale * math.exp(z)
    return scale * math.log1p(math.exp(z))


def _poisson(rng, lam):
    if lam <= 0.0:
        return 0
    if lam < 25.0:
        L = math.exp(-lam)
        k = 0
        p = 1.0
        while p > L:
            k += 1
            p *= rng.random()
        return k - 1
    return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))


def _solve_linear(A, b):
    n = len(b)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        piv = col
        best = abs(M[col][col])
        for r in range(col + 1, n):
            v = abs(M[r][col])
            if v > best:
                best = v
                piv = r
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        if abs(diag) < 1e-12:
            diag = 1e-12
        inv_d = 1.0 / diag
        row_c = M[col]
        for j in range(col, n + 1):
            row_c[j] *= inv_d
        for r in range(n):
            if r != col:
                f = M[r][col]
                if f != 0.0:
                    row_r = M[r]
                    for j in range(col, n + 1):
                        row_r[j] -= f * row_c[j]
    return [M[i][n] for i in range(n)]


def _ols(X, y, l2=1e-8):
    p = len(X[0])
    XtX = [[0.0] * p for _ in range(p)]
    Xty = [0.0] * p
    for row, yi in zip(X, y):
        for i in range(p):
            xi = row[i]
            if xi == 0.0:
                continue
            Xty[i] += xi * yi
            ra = XtX[i]
            for j in range(i, p):
                xj = row[j]
                if xj != 0.0:
                    ra[j] += xi * xj
    for i in range(p):
        for j in range(i):
            XtX[i][j] = XtX[j][i]
        XtX[i][i] += l2 if i > 0 else 1e-10
    return _solve_linear(XtX, Xty)


def _fit_logit_dense(X, y, max_iter=25, l2=1e-4):
    p = len(X[0])
    beta = [0.0] * p
    for _ in range(max_iter):
        H = [[0.0] * p for _ in range(p)]
        g = [0.0] * p
        for row, yi in zip(X, y):
            eta = sum(beta[j] * row[j] for j in range(p))
            pr = _sigmoid(eta)
            w = max(pr * (1.0 - pr), 1e-7)
            res = yi - pr
            for i in range(p):
                xi = row[i]
                if xi == 0.0:
                    continue
                g[i] += xi * res
                wxi = w * xi
                Hi = H[i]
                for j in range(i, p):
                    xj = row[j]
                    if xj != 0.0:
                        Hi[j] += wxi * xj
        for i in range(p):
            for j in range(i):
                H[i][j] = H[j][i]
            if i > 0:
                H[i][i] += l2
                g[i] -= l2 * beta[i]
            else:
                H[i][i] += 1e-9
        step = _solve_linear(H, g)
        max_s = 0.0
        for i in range(p):
            si = max(-1.5, min(1.5, step[i]))
            beta[i] += si
            if abs(si) > max_s:
                max_s = abs(si)
        if max_s < 1e-6:
            break
    return beta


def _merge_intervals_1d(intervals):
    if not intervals:
        return []
    intervals.sort()
    merged = [list(intervals[0])]
    for s, e in intervals[1:]:
        if s <= merged[-1][1]:
            if e > merged[-1][1]:
                merged[-1][1] = e
        else:
            merged.append([s, e])
    return merged


def _payback_quarter_label(full_traj):
    for q in ALL_QUARTERS:
        if full_traj[q] >= ENTERPRISE_CAPEX_GBPK:
            return q
    return "Beyond_FY2028"


def build_bramley_enterprise(seed=PRIMARY_SEED, collect_episodes=False):
    """Build ONE truly coupled persistent entity universe for Bramley Flex Ltd:
      - 16 UK hubs with real commercial property specs (M_h = bay_sqft / desk_sqft)
      - ~680 persistent corporate tenants (org_id) across three real commercial lease cohorts:
        (a) long-term anchor enterprise leases (3-5 yr terms expiring post-2028, avg ~38 seats),
        (b) early 2024-2026 Flex-Plus pilot adopters (~235 orgs, organic positive selection),
        (c) FY2027-FY2028 scheduled Flex-Plus renewal & SME upgrade wave (~315 orgs, skewed SME
            sizes 4-24 seats, median ~9 seats -- organically smaller than long-term anchors!)
      - Monthly hub floorplate audit ledger built directly from all active org_id seats
        (~3.2% organic missing surveyor audits, ~3.4% rolling void/refit bays, ~1.2% tolerance)
      - Monthly tenant operational telemetry (pre-enrollment confounders + post-enrollment
        mediators/colliders moved by Flex-Plus and latent growth energy U_i)
      - Trailing 12-month GDPR-anonymous drop-in pod ceiling PIR episodes driven directly by
        each hub's actual active corporate seat base B_{h,m} and UK seasonality (~2.5% outages).
    """
    rng = random.Random(seed)
    n_hubs = len(HUB_SCHEDULE)
    n_months = 30  # m = 0..29 (2024-05 .. 2026-10)

    orgs = []
    org_counter = 1001
    for hi, h in enumerate(HUB_SCHEDULE):
        n_o = h["init_orgs"] + rng.randint(-1, 2)
        # Hub-specific commercial passing seat rate anchored to hub landlord cost (GBP 280-445/seat-mo)
        hub_base_rate = round(0.95 * h["landlord_cost"] + 165.0, 0)
        hub_start_idx = len(orgs)
        for _ in range(n_o):
            org_id = "ORG-%04d" % org_counter
            org_counter += 1
            vert = rng.choices(range(5), weights=[0.24, 0.22, 0.20, 0.16, 0.18])[0]
            # Realistic commercial tenant mix:
            # ~32% large enterprise multi-year anchor leases (28-72 seats, expiring 2029+)
            # ~68% SME & mid-market flex-eligible corporate accounts (skewed lognormal 4-24 seats)
            is_long_anchor = (rng.random() < 0.32)
            if is_long_anchor:
                init_seats = max(28, min(72, int(round(math.exp(rng.gauss(3.78, 0.26))))))
                suite_type = "PRIVATE_SUITE" if rng.random() < 0.94 else "COWORKING_FLEX"
                tenure_m0 = rng.randint(24, 54)
            else:
                init_seats = max(4, min(24, int(round(math.exp(rng.gauss(2.14, 0.42))))))
                suite_type = "PRIVATE_SUITE" if rng.random() < 0.68 else "COWORKING_FLEX"
                tenure_m0 = rng.randint(4, 34)

            u_energy = rng.gauss(0.0, 1.0)
            pre_growth = 0.04 + 0.052 * u_energy + 0.015 * VERT_SEL_EFF[vert] + rng.gauss(0.0, 0.028)
            base_util_pre = 0.22 + 0.68 * _sigmoid(0.0 + 0.34 * u_energy + rng.gauss(0.0, 0.30))
            base_overage_pre = max(220.0, 740.0 - 90.0 * u_energy + 7.5 * init_seats + rng.gauss(0.0, 80.0))
            base_nps_pre = 16.0 + 76.0 * _sigmoid(0.10 + 0.36 * u_energy + rng.gauss(0.0, 0.32))

            # Contractual seat rate by hub tier, suite type, anchor volume tier, and account negotiation
            suite_mult = 1.07 if suite_type == "PRIVATE_SUITE" else 0.93
            cohort_mult = 0.92 if is_long_anchor else 1.00
            neg_mult = 0.94 + 0.12 * _sigmoid(rng.gauss(0.0, 0.85))
            base_contract_rate = round(hub_base_rate * suite_mult * cohort_mult * neg_mult, 2)
            anniv_m = rng.randint(0, 11)

            if is_long_anchor:
                in_pilot = False
                enroll_m = None
                ren_q = None
                lease_cohort = "LOCKED_ANCHOR"
            else:
                sel_eta = (
                    -0.78
                    + 6.8 * pre_growth
                    + 0.10 * (init_seats - 11.0)
                    + 0.018 * (tenure_m0 - 16.0)
                    + 1.7 * (base_util_pre - 0.56)
                    + 0.85 * VERT_SEL_EFF[vert]
                    + 0.15 * h["hub_tier"]
                )
                in_pilot = rng.random() < _sigmoid(sel_eta)
                enroll_m = rng.randint(8, 21) if in_pilot else None
                ren_q = None
                lease_cohort = "PILOT_FLEX_ELIGIBLE" if in_pilot else "SCHEDULED_RENEWAL"

            seats_path = []
            rate_path = []
            rev_path = []
            badge_path = []
            overage_path = []
            nps_path = []

            eta_b0 = math.log((base_util_pre - 0.12) / (0.97 - base_util_pre))
            eta_n0 = math.log((base_nps_pre - 3.0) / (99.5 - base_nps_pre))
            cur_s = float(init_seats)
            z_m = 0.0
            cf_rev_post_diff = 0.0
            cf_exp_post_diff = 0.0

            for m in range(n_months):
                treated_now = 1.0 if (in_pilot and m >= enroll_m) else 0.0
                if m > 0:
                    # Smooth AR(1) latent business momentum from m=0..29 (zero step-function cliff)
                    z_m = 0.85 * z_m + 0.15 * u_energy + rng.gauss(0.0, 0.075)
                    drift = (pre_growth / 10.0) * (0.42 + 0.36 * math.exp(-m / 9.0))
                    cur_s = max(2.0, cur_s * (1.0 + drift + 0.0012 * z_m + rng.gauss(0.0, 0.0045)))

                # Annual contractual CPI step (+3.2%/yr on contract anniversary month)
                cpi_steps = (m + 11 - anniv_m) // 12
                rate_m = round(base_contract_rate * (1.032 ** cpi_steps), 2)
                rate_path.append(rate_m)

                # Smoothly bounded operational telemetry (zero hard clipping walls)
                eps_b = rng.gauss(0.0, 0.12)
                eta_b_ctrl = eta_b0 + 0.0032 * m + 0.50 * z_m + eps_b
                badge_ctrl = 0.12 + 0.85 * _sigmoid(eta_b_ctrl)
                badge_m = 0.12 + 0.85 * _sigmoid(eta_b_ctrl + 0.74 * treated_now)

                eps_o = rng.gauss(0.0, 58.0)
                raw_ov_ctrl = base_overage_pre - 155.0 * z_m + eps_o
                overage_ctrl = _softplus(raw_ov_ctrl, 32.0)
                overage_m = _softplus(raw_ov_ctrl - 375.0 * treated_now, 32.0)

                eps_n = rng.gauss(0.0, 0.14)
                eta_n_ctrl = eta_n0 + 0.52 * z_m + eps_n
                nps_ctrl = 3.0 + 96.5 * _sigmoid(eta_n_ctrl)
                nps_m = 3.0 + 96.5 * _sigmoid(eta_n_ctrl + 0.78 * treated_now)

                badge_path.append(badge_m)
                overage_path.append(overage_m)
                nps_path.append(nps_m)

                # Seat expansion mediated smoothly by badge utilization & NPS
                # Scaled on baseline init_seats so ATT, ATE, and ATU stay tightly aligned
                exp_med_ctrl = 0.80 * (badge_ctrl - base_util_pre) + 0.0046 * (nps_ctrl - base_nps_pre)
                exp_med = 0.80 * (badge_m - base_util_pre) + 0.0046 * (nps_m - base_nps_pre)
                s_ctrl = max(2.0, cur_s + float(init_seats) * exp_med_ctrl)
                s_obs = max(2, int(round(cur_s + float(init_seats) * exp_med)))
                seats_path.append(s_obs)

                # Economically reconciled net monthly revenue per baseline seat:
                # contractual billed seat revenue per initial seat + Flex-Plus bundle/ancillary net contribution
                eps_r = rng.gauss(0.0, 13.0)
                common_trend = (
                    0.26 * m
                    + 7.8 * (pre_growth * 100.0) * (m / 24.0)
                    + 1.20 * VERT_REV_EFF[vert] * (m / 24.0)
                    + 0.42 * (tenure_m0 - 16.0) * (m / 24.0)
                    + 48.0 * z_m
                    + eps_r
                )
                contract_rev_per_base = rate_m * (float(s_obs) / float(init_seats))
                anc_flex_and_med = (
                    224.0 * (badge_m - base_util_pre)
                    + 1.26 * (nps_m - base_nps_pre)
                    - 0.058 * (overage_m - base_overage_pre)
                    + common_trend
                )
                floor_r = 0.25 * rate_m
                y_rev_m = floor_r + _softplus(contract_rev_per_base + anc_flex_and_med - floor_r, 14.0)
                rev_path.append(y_rev_m)

                if m >= 24:
                    raw_ctrl_y = (
                        rate_m * (s_ctrl / float(init_seats))
                        + 224.0 * (badge_ctrl - base_util_pre)
                        + 1.26 * (nps_ctrl - base_nps_pre)
                        - 0.058 * (overage_ctrl - base_overage_pre)
                        + common_trend
                    )
                    y_ctrl_m = floor_r + _softplus(raw_ctrl_y - floor_r, 14.0)
                    cf_rev_post_diff += (y_rev_m - y_ctrl_m) / 6.0
                    cf_exp_post_diff += (float(s_obs) - s_ctrl) / 6.0

            pre_s_avg = sum(seats_path[2:7]) / 5.0
            post_s_avg = sum(seats_path[24:30]) / 6.0
            exp_rate_12m = (post_s_avg - pre_s_avg) / max(pre_s_avg, 1.0)
            true_att_rev_i = cf_rev_post_diff if in_pilot else 0.0
            true_att_exp_i = (cf_exp_post_diff / max(pre_s_avg, 1.0)) if in_pilot else 0.0

            orgs.append({
                "org_id": org_id,
                "hub_idx": hi,
                "hub_id": h["hub_id"],
                "hub_tier": h["hub_tier"],
                "bay_desks": h["bay_sqft"] // h["desk_sqft"],
                "landlord_cost": h["landlord_cost"],
                "vert": vert,
                "suite_type": suite_type,
                "lease_cohort": lease_cohort,
                "is_long_anchor": is_long_anchor,
                "entry_m": 0,
                "exit_m": n_months - 1,
                "tenure_m0": tenure_m0,
                "init_seats": init_seats,
                "u_energy": u_energy,
                "pre_growth": pre_growth,
                "base_util_pre": base_util_pre,
                "base_overage_pre": base_overage_pre,
                "base_nps_pre": base_nps_pre,
                "in_pilot": in_pilot,
                "enroll_m": enroll_m,
                "ren_q": ren_q,
                "seats_path": seats_path,
                "rate_path": rate_path,
                "rev_path": rev_path,
                "badge_path": badge_path,
                "overage_path": overage_path,
                "nps_path": nps_path,
                "current_seats": seats_path[-1],
                "exp_rate_12m": exp_rate_12m,
                "true_att_rev": true_att_rev_i,
                "true_att_exp": true_att_exp_i,
            })

        # Assign FY2027-FY2028 contractual renewal quarters along each hub's staggered lease maturity ladder
        hub_ren = [o for o in orgs[hub_start_idx:] if o["lease_cohort"] == "SCHEDULED_RENEWAL"]
        q_weights = [0.15, 0.16, 0.17, 0.16, 0.13, 0.10, 0.07, 0.06]
        counts = []
        cum_w = 0.0
        for qw in q_weights:
            prev_n = int(round(cum_w * len(hub_ren)))
            cum_w += qw
            next_n = int(round(cum_w * len(hub_ren)))
            counts.append(max(0, next_n - prev_n))
        while sum(counts) < len(hub_ren):
            counts[rng.choices(range(8), weights=q_weights)[0]] += 1
        while sum(counts) > len(hub_ren):
            mx = max(range(8), key=lambda i: counts[i])
            counts[mx] -= 1
        # Even fractional-rank interleaving so every renewal quarter has identical small/large size mix
        slots = []
        for q_idx, cnt in enumerate(counts):
            for k in range(cnt):
                slots.append(((k + 0.5) / cnt, rng.random(), q_idx))
        slots.sort()
        ladder = [q_idx for _, _, q_idx in slots]
        hub_ren_sorted = sorted(hub_ren, key=lambda o: (o["current_seats"], rng.random()))
        for o_r, q_val in zip(hub_ren_sorted, ladder):
            o_r["ren_q"] = q_val

        # Add organic mid-window churned tenants (EXITED_PRIOR) and recent post-2024 signups (NEW_SIGNUP_FY26)
        # so the corporate contract & telemetry panel is naturally unbalanced while conserving physical bays
        for kind_extra in ("EXITED_PRIOR", "NEW_SIGNUP_FY26"):
            n_ex = rng.randint(1, 2)
            for _ in range(n_ex):
                org_id = "ORG-%04d" % org_counter
                org_counter += 1
                vert = rng.choices(range(5), weights=[0.24, 0.22, 0.20, 0.16, 0.18])[0]
                init_seats = max(4, min(26, int(round(math.exp(rng.gauss(2.25, 0.42))))))
                suite_type = "PRIVATE_SUITE" if rng.random() < 0.65 else "COWORKING_FLEX"
                entry_m = 0 if kind_extra == "EXITED_PRIOR" else rng.randint(4, 24)
                exit_m = rng.randint(5, 25) if kind_extra == "EXITED_PRIOR" else (n_months - 1)
                tenure_m0 = rng.randint(12, 36) if kind_extra == "EXITED_PRIOR" else 1
                u_energy = rng.gauss(-0.35 if kind_extra == "EXITED_PRIOR" else 0.25, 0.85)
                pre_growth = 0.02 + 0.045 * u_energy + rng.gauss(0.0, 0.025)
                base_util_pre = 0.22 + 0.68 * _sigmoid(0.0 + 0.34 * u_energy + rng.gauss(0.0, 0.30))
                base_overage_pre = max(140.0, 580.0 + 120.0 * u_energy + 8.0 * init_seats + rng.gauss(0.0, 80.0))
                base_nps_pre = 16.0 + 76.0 * _sigmoid(0.05 + 0.36 * u_energy + rng.gauss(0.0, 0.32))
                suite_mult = 1.09 if suite_type == "PRIVATE_SUITE" else 0.91
                neg_mult = 0.92 + 0.16 * _sigmoid(rng.gauss(0.0, 0.85))
                base_contract_rate = round(hub_base_rate * suite_mult * neg_mult, 2)
                anniv_m = rng.randint(0, 11)
                eta_b0 = math.log((base_util_pre - 0.12) / (0.97 - base_util_pre))
                eta_n0 = math.log((base_nps_pre - 3.0) / (99.5 - base_nps_pre))
                cur_s = float(init_seats)
                z_m = 0.0
                seats_path, rate_path, rev_path, badge_path, overage_path, nps_path = [], [], [], [], [], []
                for m in range(n_months):
                    if m < entry_m or m > exit_m:
                        seats_path.append(0)
                        rate_path.append(0.0)
                        rev_path.append(0.0)
                        badge_path.append(0.0)
                        overage_path.append(0.0)
                        nps_path.append(0.0)
                        continue
                    if m > entry_m:
                        z_m = 0.86 * z_m + 0.14 * u_energy + rng.gauss(0.0, 0.20)
                        cur_s = max(4.0, cur_s * (1.0 + (pre_growth / 10.0) + rng.gauss(0.0, 0.012)))
                    cpi_steps = (m + 11 - anniv_m) // 12
                    rate_m = round(base_contract_rate * (1.032 ** cpi_steps), 2)
                    badge_m = 0.12 + 0.85 * _sigmoid(eta_b0 + 0.003 * m + 0.34 * z_m + rng.gauss(0.0, 0.13))
                    raw_ov = base_overage_pre - 95.0 * z_m + rng.gauss(0.0, 48.0)
                    overage_m = _softplus(raw_ov, 32.0)
                    nps_m = 3.0 + 96.5 * _sigmoid(eta_n0 + 0.36 * z_m + rng.gauss(0.0, 0.15))
                    s_obs = max(4, int(round(cur_s)))
                    contract_rev_per_base = rate_m * (float(s_obs) / float(init_seats))
                    anc_base = (overage_m / float(init_seats)) * 0.38
                    floor_e = 0.68 * rate_m
                    y_rev_m = floor_e + _softplus(contract_rev_per_base + anc_base + 14.0 * z_m + rng.gauss(0.0, 15.0) - floor_e, 14.0)
                    seats_path.append(s_obs)
                    rate_path.append(rate_m)
                    rev_path.append(y_rev_m)
                    badge_path.append(badge_m)
                    overage_path.append(overage_m)
                    nps_path.append(nps_m)

                orgs.append({
                    "org_id": org_id,
                    "hub_idx": hi,
                    "hub_id": h["hub_id"],
                    "hub_tier": h["hub_tier"],
                    "bay_desks": h["bay_sqft"] // h["desk_sqft"],
                    "landlord_cost": h["landlord_cost"],
                    "vert": vert,
                    "suite_type": suite_type,
                    "lease_cohort": kind_extra,
                    "is_long_anchor": False,
                    "entry_m": entry_m,
                    "exit_m": exit_m,
                    "tenure_m0": tenure_m0,
                    "init_seats": init_seats,
                    "u_energy": u_energy,
                    "pre_growth": pre_growth,
                    "base_util_pre": base_util_pre,
                    "base_overage_pre": base_overage_pre,
                    "base_nps_pre": base_nps_pre,
                    "in_pilot": False,
                    "enroll_m": None,
                    "ren_q": None,
                    "seats_path": seats_path,
                    "rate_path": rate_path,
                    "rev_path": rev_path,
                    "badge_path": badge_path,
                    "overage_path": overage_path,
                    "nps_path": nps_path,
                    "current_seats": seats_path[-1],
                    "exp_rate_12m": 0.0,
                    "true_att_rev": 0.0,
                    "true_att_exp": 0.0,
                })

    # 2. Coupled Hub-Month Floorplate Audit Ledger built directly from all active org_id seats in month m
    audit_ledger = []
    hub_month_active_seats = [[0.0] * n_months for _ in range(n_hubs)]
    for m in range(n_months):
        for hi, h in enumerate(HUB_SCHEDULE):
            M = h["bay_sqft"] // h["desk_sqft"]
            h_orgs = [o for o in orgs if o["hub_idx"] == hi and o["entry_m"] <= m <= o["exit_m"]]
            billed_tot = 0.0
            priv_exact_desks = 0.0
            flex_desks = 0.0
            n_priv = 0
            for o in h_orgs:
                s = float(o["seats_path"][m])
                billed_tot += s
                if o["suite_type"] == "PRIVATE_SUITE":
                    priv_exact_desks += math.ceil(s / M) * M
                    n_priv += 1
                else:
                    flex_desks += s
            hub_month_active_seats[hi][m] = billed_tot
            if rng.random() < 0.032:  # Organic ~3.2% delayed/missing surveyor audit months
                continue
            exact_net_desks = priv_exact_desks + flex_desks
            net_obs_desks = float(int(round(exact_net_desks * (1.0 + rng.gauss(0.0, 0.012)))))
            void_refit_desks = float(int(round(exact_net_desks * max(0.01, rng.gauss(0.034, 0.008)))))
            audit_ledger.append({
                "hub_idx": hi,
                "hub_id": h["hub_id"],
                "month": m,
                "bay_desks": float(M),
                "billed_seats": billed_tot,
                "n_priv_accts": n_priv,
                "exact_net_desks": exact_net_desks,
                "net_occupied_desks": net_obs_desks,
                "refit_void_desks": void_refit_desks,
                "allocated_physical_desks": net_obs_desks + void_refit_desks,
            })

    # 3. Coupled Drop-In Pod Ceiling PIR Episodes driven directly by each hub's active corporate seats!
    pod_hub_data = {}
    all_pod_episodes = [] if collect_episodes else None
    all_pod_active_days = {} if collect_episodes else None
    n_fine = 20
    gamma_scale = POD_MEAN_DUR_HR / POD_GAMMA_SHAPE

    for hi, h in enumerate(HUB_SCHEDULE):
        n_pods = h["pods"]
        n_days = h["workdays"]
        lam_peak_m12 = [
            POD_SEAT_ARRIVAL_COEFF * (hub_month_active_seats[hi][18 + mo12] / float(n_pods)) * UK_SEASON_12[mo12]
            for mo12 in range(12)
        ]

        starts_grid = [[[[0.0] * n_fine for _ in range(5)] for _ in range(12)] for _ in range(n_pods)]
        occ_grid = [[[[0.0] * n_fine for _ in range(5)] for _ in range(12)] for _ in range(n_pods)]
        open_grid = [[[[0.0] * n_fine for _ in range(5)] for _ in range(12)] for _ in range(n_pods)]

        ep_counts_dt_blk = [[0.0] * 3 for _ in range(2)]
        ep_dur_sum_dt_blk = [[0.0] * 3 for _ in range(2)]
        total_raw_episodes = 0.0
        total_occ_hours = 0.0
        long_ep_split_48 = 0.0
        short_ep_count = 0.0
        true_exp_visits_full_yr = 0.0
        obs_pod_days = 0
        total_pod_days = n_days * n_pods
        if collect_episodes:
            all_pod_active_days[hi] = set()

        for d_idx in range(n_days):
            wd = d_idx % 5
            dt = 1 if wd in (1, 2, 3) else 0
            mo12 = (d_idx * 12) // n_days
            lam_pk = lam_peak_m12[mo12]
            rates_blk = [lam_pk * POD_REL_MULT[dt][b] for b in range(3)]
            true_exp_visits_full_yr += n_pods * sum(rates_blk[b] * BLOCK_WIDTHS[b] for b in range(3))

            for pi in range(n_pods):
                if rng.random() < 0.025:  # Organic ~2.5% sensor maintenance / closure outage days
                    continue
                obs_pod_days += 1
                if collect_episodes:
                    all_pod_active_days[hi].add((pi, d_idx))
                og_row = open_grid[pi][mo12][wd]
                for bb in range(n_fine):
                    og_row[bb] += 0.5
                raw_iv = []
                for bi in range(3):
                    k_arr = _poisson(rng, rates_blk[bi] * BLOCK_WIDTHS[bi])
                    lo_e, hi_e = BLOCK_EDGES[bi], BLOCK_EDGES[bi + 1]
                    for _ in range(k_arr):
                        st = rng.uniform(lo_e, hi_e)
                        dur = rng.gammavariate(POD_GAMMA_SHAPE, gamma_scale)
                        en = min(10.0, st + dur)
                        raw_iv.append((st, en))
                if not raw_iv:
                    continue
                merged = _merge_intervals_1d(raw_iv)
                total_raw_episodes += len(merged)
                st_row = starts_grid[pi][mo12][wd]
                oc_row = occ_grid[pi][mo12][wd]
                for s_val, e_val in merged:
                    if collect_episodes:
                        all_pod_episodes.append((hi, pi, d_idx, wd, mo12, s_val, e_val))
                    d_val = e_val - s_val
                    total_occ_hours += d_val
                    long_ep_split_48 += max(1.0, round(d_val / 0.80))
                    if d_val < 0.25:
                        short_ep_count += 1.0
                    b_start = min(n_fine - 1, int(s_val * 2.0))
                    st_row[b_start] += 1.0
                    blk = 0 if s_val < 2.0 else (1 if s_val < 7.0 else 2)
                    ep_counts_dt_blk[dt][blk] += 1.0
                    ep_dur_sum_dt_blk[dt][blk] += d_val
                    b_lo = int(s_val * 2.0)
                    b_hi = min(n_fine - 1, int(math.floor((e_val - 1e-12) * 2.0)))
                    for bb in range(b_lo, b_hi + 1):
                        ov = min(e_val, (bb + 1) * 0.5) - max(s_val, bb * 0.5)
                        if ov > 0.0:
                            oc_row[bb] += ov

        avail_frac = obs_pod_days / float(total_pod_days)
        pod_hub_data[hi] = {
            "hub_id": h["hub_id"],
            "n_pods": n_pods,
            "n_days": n_days,
            "pod_wave": h["pod_wave"],
            "avail_frac": avail_frac,
            "mean_lam_peak_true": sum(lam_peak_m12) / 12.0,
            "true_exp_visits": true_exp_visits_full_yr,
            "starts_grid": starts_grid,
            "occ_grid": occ_grid,
            "open_grid": open_grid,
            "ep_counts_dt_blk": ep_counts_dt_blk,
            "ep_dur_sum_dt_blk": ep_dur_sum_dt_blk,
            "total_raw_episodes": total_raw_episodes / avail_frac,
            "total_occ_hours": total_occ_hours / avail_frac,
            "long_ep_split_48": long_ep_split_48 / avail_frac,
            "short_ep_count": short_ep_count / avail_frac,
        }

    out = {
        "seed": seed,
        "orgs": orgs,
        "audit_ledger": audit_ledger,
        "hub_month_active_seats": hub_month_active_seats,
        "pod_hub_data": pod_hub_data,
    }
    if collect_episodes:
        out["pod_episodes"] = all_pod_episodes
        out["pod_active_days"] = all_pod_active_days
    return out


# ---------------------------------------------------------------------------
# STEP 1: Account-Level Physical Structural Bay-Module Floorplate Reconciliation
# (100% honest reconciliation_or_entity_linkage -- ZERO OLS gamma_hat regression!)
# ---------------------------------------------------------------------------
def run_step1(world, mode="golden"):
    orgs = world["orgs"]
    ledger = world["audit_ledger"]
    n_hubs = len(HUB_SCHEDULE)

    # Scheduled FY2027-FY2028 non-pilot corporate renewal wave (excludes locked anchors, exited, and new FY26 signups)
    renewing = [o for o in orgs if o["lease_cohort"] == "SCHEDULED_RENEWAL"]

    B_led = [r["billed_seats"] for r in ledger]
    D_led = [r["net_occupied_desks"] for r in ledger]
    d_mean = sum(D_led) / len(D_led)
    sst = sum((d - d_mean) ** 2 for d in D_led)
    X_fe = []
    for r in ledger:
        rv = [0.0] * (n_hubs + 1)
        rv[r["hub_idx"]] = 1.0
        rv[n_hubs] = r["billed_seats"]
        X_fe.append(rv)
    b_fe = _ols(X_fe, D_led)
    slope_fe = b_fe[n_hubs]
    r2_fe = 1.0 - sum((d - (b_fe[r["hub_idx"]] + slope_fe * r["billed_seats"])) ** 2 for r, d in zip(ledger, D_led)) / sst
    pooled_hist_ratio = sum(D_led) / sum(B_led)
    hub_hist_ratio = {}
    hub_audit_comp = {}
    hub_audit_comp_t12 = {}
    for hi in range(n_hubs):
        hr = [r for r in ledger if r["hub_idx"] == hi]
        hr12 = [r for r in hr if r["month"] >= 18]
        hub_hist_ratio[hi] = sum(r["net_occupied_desks"] for r in hr) / sum(r["billed_seats"] for r in hr)
        hub_audit_comp[hi] = sum(r["net_occupied_desks"] for r in hr) / sum(r["exact_net_desks"] for r in hr)
        hub_audit_comp_t12[hi] = sum(r["net_occupied_desks"] for r in hr12) / sum(r["exact_net_desks"] for r in hr12)

    net_exact_sum = sum(r["exact_net_desks"] for r in ledger)
    net_obs_sum = sum(r["net_occupied_desks"] for r in ledger)
    conservation_gap_pct = 100.0 * abs(net_exact_sum - net_obs_sum) / net_obs_sum
    mean_bay = sum(h["bay_sqft"] // h["desk_sqft"] for h in HUB_SCHEDULE) / float(n_hubs)

    def _org_phys_desks(o, seats_val):
        M = o["bay_desks"]
        hi = o["hub_idx"]
        is_priv = (o["suite_type"] == "PRIVATE_SUITE")

        if mode in ("golden", "truth"):
            return (math.ceil(seats_val / M) * M) if is_priv else seats_val

        elif mode == "audit_calibrated":
            base = (math.ceil(seats_val / M) * M) if is_priv else seats_val
            return base * hub_audit_comp[hi]

        elif mode == "audit_calibrated_t12":
            base = (math.ceil(seats_val / M) * M) if is_priv else seats_val
            return base * hub_audit_comp_t12[hi]

        elif mode == "partition_flex_1desk":
            if not is_priv:
                return seats_val
            eff_s = max(1.0, seats_val - 1.0) if seats_val > M else seats_val
            return math.ceil(eff_s / M) * M

        elif mode == "void_buffer_half":
            base = (math.ceil(seats_val / M) * M) if is_priv else seats_val
            return base * 1.015

        elif mode == "half_bay_expectation":
            return (seats_val + 0.5 * (M - 1.0)) if is_priv else seats_val

        elif mode == "hub_weighted_comp":
            g_comp = net_obs_sum / net_exact_sum
            base = (math.ceil(seats_val / M) * M) if is_priv else seats_val
            return base * g_comp

        elif mode == "naive_hist_ratio":
            return seats_val * hub_hist_ratio[hi]

        elif mode == "rigorous_fe_slope":
            return seats_val * slope_fe

        elif mode == "one_fact_all_accts_rounded":
            # Post-hint 1-step shortcut: applies discrete bay rounding blindly to ALL accounts (including COWORKING_FLEX!)
            return math.ceil(seats_val / M) * M

        elif mode == "one_fact_pooled_bay":
            # Cutoff shortcut: uses uniform 8-desk heritage bay guess across all hubs
            return (math.ceil(seats_val / 8.0) * 8.0) if is_priv else seats_val

        elif mode == "over_double_bay":
            return ((math.ceil(seats_val / M) + 1) * M) if is_priv else (seats_val * 1.15)

        else:
            raise ValueError("Unknown Step 1 mode: %s" % mode)

    all_billed_tot = sum(float(o["current_seats"]) for o in renewing)
    all_phys_tot = sum(_org_phys_desks(o, float(o["current_seats"])) for o in renewing)
    all_ratio = all_phys_tot / all_billed_tot

    # Annualized unbillable structural bay-slack lease cost across the full scheduled FY27-28 renewal wave (GBP k/yr)
    excess_lease_yr_gbpk = sum(
        (_org_phys_desks(o, float(o["current_seats"])) - float(o["current_seats"])) * o["landlord_cost"] * 12.0 / 1000.0
        for o in renewing
    )

    q_bay_overhead_mo_gbpk = [0.0] * 8
    q_eff_cost_per_exp_seat_mo = [0.0] * 8
    for rq in range(8):
        q_orgs = [o for o in renewing if o["ren_q"] == rq]
        if not q_orgs:
            continue
        q_bay_overhead_mo_gbpk[rq] = sum(
            (_org_phys_desks(o, float(o["current_seats"])) - float(o["current_seats"]))
            * o["landlord_cost"] * FLEXPLUS_ADOPTION_SHARE / 1000.0
            for o in q_orgs
        )
        tot_b = sum(float(o["current_seats"]) for o in q_orgs)
        tot_cost = sum(
            (_org_phys_desks(o, float(o["current_seats"])) / float(o["current_seats"]))
            * float(o["current_seats"]) * o["landlord_cost"]
            for o in q_orgs
        )
        q_eff_cost_per_exp_seat_mo[rq] = tot_cost / max(tot_b, 1.0)

    return {
        "all_phys_desks": all_phys_tot,
        "all_ratio": all_ratio,
        "excess_lease_yr_gbpk": excess_lease_yr_gbpk,
        "q_bay_overhead_mo_gbpk": q_bay_overhead_mo_gbpk,
        "q_eff_cost_per_exp_seat_mo": q_eff_cost_per_exp_seat_mo,
        "r2_fe": r2_fe,
        "slope_fe": slope_fe,
        "pooled_hist_ratio": pooled_hist_ratio,
        "conservation_gap_pct": conservation_gap_pct,
        "mean_ren_seats": all_billed_tot / max(len(renewing), 1),
    }


# ---------------------------------------------------------------------------
# STEP 2: Longitudinal Causal Attribution (Pre-Enrollment vs Post-Enrollment Mediator/Collider Bias)
# ---------------------------------------------------------------------------
def run_step2(world, mode="golden"):
    # Causal pilot sample: flex-eligible corporate accounts active across full pilot window
    elig_orgs = [o for o in world["orgs"] if o["lease_cohort"] in ("PILOT_FLEX_ELIGIBLE", "SCHEDULED_RENEWAL")]
    renewing = [o for o in elig_orgs if o["lease_cohort"] == "SCHEDULED_RENEWAL"]

    Y_rev, Y_exp, D_treat = [], [], []
    X_pre, X_kitchen, X_lag1 = [], [], []
    es_badge_pre, es_badge_post = [], []
    es_over_pre, es_over_post = [], []
    es_nps_pre, es_nps_post = [], []

    for o in elig_orgs:
        pre_rev = sum(o["rev_path"][2:7]) / 5.0
        post_rev = sum(o["rev_path"][24:30]) / 6.0
        Y_rev.append(post_rev - pre_rev)
        Y_exp.append(100.0 * o["exp_rate_12m"])
        D_treat.append(1.0 if o["in_pilot"] else 0.0)

        pre_b = sum(o["badge_path"][2:7]) / 5.0
        pre_o = sum(o["overage_path"][2:7]) / 5.0
        pre_n = sum(o["nps_path"][2:7]) / 5.0
        v_dums = [1.0 if o["vert"] == k else 0.0 for k in range(1, 5)]
        is_priv = 1.0 if o["suite_type"] == "PRIVATE_SUITE" else 0.0
        x_p = [
            1.0,
            o["pre_growth"] * 100.0,
            (o["init_seats"] - 11.0) / 5.0,
            (o["tenure_m0"] - 16.0) / 10.0,
            pre_b,
            pre_o / 500.0,
            pre_n / 50.0,
            is_priv,
            float(o["hub_tier"]),
        ] + v_dums
        X_pre.append(x_p)

        post_b = sum(o["badge_path"][24:30]) / 6.0
        post_o = sum(o["overage_path"][24:30]) / 6.0
        post_n = sum(o["nps_path"][24:30]) / 6.0
        X_kitchen.append(x_p + [post_b, post_o / 500.0, post_n / 50.0])

        lag_b = sum(o["badge_path"][23:29]) / 6.0
        lag_o = sum(o["overage_path"][23:29]) / 6.0
        lag_n = sum(o["nps_path"][23:29]) / 6.0
        X_lag1.append(x_p + [lag_b, lag_o / 500.0, lag_n / 50.0])

        if o["in_pilot"]:
            em = o["enroll_m"]
            es_badge_pre.append(sum(o["badge_path"][em - 3:em]) / 3.0)
            es_badge_post.append(sum(o["badge_path"][em:em + 3]) / 3.0)
            es_over_pre.append(sum(o["overage_path"][em - 3:em]) / 3.0)
            es_over_post.append(sum(o["overage_path"][em:em + 3]) / 3.0)
            es_nps_pre.append(sum(o["nps_path"][em - 3:em]) / 3.0)
            es_nps_post.append(sum(o["nps_path"][em:em + 3]) / 3.0)

    n = len(elig_orgs)
    idx_t = [i for i in range(n) if D_treat[i] > 0.5]
    idx_c = [i for i in range(n) if D_treat[i] < 0.5]

    def _fit_dr_aipw(X_mat, y_vec, subset_t=None, trim=(0.05, 0.95), l2_out=1e-3):
        beta_ps = _fit_logit_dense(X_mat, D_treat, l2=2e-2)
        p_dim = len(X_mat[0])
        ps = [min(trim[1], max(trim[0], _sigmoid(sum(beta_ps[j] * row[j] for j in range(p_dim))))) for row in X_mat]
        Xc = [X_mat[i] for i in idx_c]
        yc = [y_vec[i] for i in idx_c]
        beta_c = _ols(Xc, yc, l2=l2_out)
        mu0 = [sum(beta_c[j] * row[j] for j in range(p_dim)) for row in X_mat]
        t_use = subset_t if subset_t is not None else idx_t
        t_term = sum(y_vec[i] - mu0[i] for i in t_use) / len(t_use)
        w_c = [ps[i] / (1.0 - ps[i]) for i in idx_c]
        c_term = sum(wc * (y_vec[i] - mu0[i]) for wc, i in zip(w_c, idx_c)) / max(sum(w_c), 1e-9)
        return t_term - c_term

    def _fit_ols_reg_adj(X_mat, y_vec, l2=1e-4):
        X_full = [[D_treat[i]] + X_mat[i] for i in range(n)]
        return _ols(X_full, y_vec, l2=l2)[0]

    def _fit_ipw_hajek(X_mat, y_vec, trim=(0.08, 0.92)):
        beta_ps = _fit_logit_dense(X_mat, D_treat, l2=2e-2)
        p_dim = len(X_mat[0])
        ps = [min(trim[1], max(trim[0], _sigmoid(sum(beta_ps[j] * row[j] for j in range(p_dim))))) for row in X_mat]
        y1 = sum(y_vec[i] for i in idx_t) / len(idx_t)
        w_c = [ps[i] / (1.0 - ps[i]) for i in idx_c]
        y0 = sum(wc * y_vec[i] for wc, i in zip(w_c, idx_c)) / sum(w_c)
        return y1 - y0

    def _fit_stratified_ps(X_mat, y_vec, n_bins=5):
        beta_ps = _fit_logit_dense(X_mat, D_treat, l2=2e-2)
        p_dim = len(X_mat[0])
        ps = [_sigmoid(sum(beta_ps[j] * row[j] for j in range(p_dim))) for row in X_mat]
        ps_t_sorted = sorted(ps[i] for i in idx_t)
        cuts = [ps_t_sorted[(k * len(ps_t_sorted)) // n_bins] for k in range(1, n_bins)]
        edges = [-1.0] + cuts + [2.0]
        num, den = 0.0, 0.0
        for b in range(n_bins):
            bt = [i for i in idx_t if edges[b] < ps[i] <= edges[b + 1]]
            bc = [i for i in idx_c if edges[b] < ps[i] <= edges[b + 1]]
            if bt and bc:
                diff = (sum(y_vec[i] for i in bt) / len(bt)) - (sum(y_vec[i] for i in bc) / len(bc))
                num += len(bt) * diff
                den += len(bt)
        return num / max(den, 1.0)

    def _fit_aipw_ate(X_mat, y_vec, trim=(0.10, 0.90), l2_out=0.5):
        beta_ps = _fit_logit_dense(X_mat, D_treat, l2=2e-2)
        p_dim = len(X_mat[0])
        ps = [min(trim[1], max(trim[0], _sigmoid(sum(beta_ps[j] * row[j] for j in range(p_dim))))) for row in X_mat]
        Xt = [X_mat[i] for i in idx_t]
        yt = [y_vec[i] for i in idx_t]
        Xc = [X_mat[i] for i in idx_c]
        yc = [y_vec[i] for i in idx_c]
        beta_t = _ols(Xt, yt, l2=l2_out)
        beta_c = _ols(Xc, yc, l2=l2_out)
        mu1 = [sum(beta_t[j] * row[j] for j in range(p_dim)) for row in X_mat]
        mu0 = [sum(beta_c[j] * row[j] for j in range(p_dim)) for row in X_mat]
        psi = [
            (mu1[i] - mu0[i])
            + (D_treat[i] * (y_vec[i] - mu1[i]) / ps[i])
            - ((1.0 - D_treat[i]) * (y_vec[i] - mu0[i]) / (1.0 - ps[i]))
            for i in range(n)
        ]
        return sum(psi) / len(psi)

    def _fit_dr_atu(X_mat, y_vec, trim=(0.10, 0.90), l2_out=0.5):
        beta_ps = _fit_logit_dense(X_mat, D_treat, l2=2e-2)
        p_dim = len(X_mat[0])
        ps = [min(trim[1], max(trim[0], _sigmoid(sum(beta_ps[j] * row[j] for j in range(p_dim))))) for row in X_mat]
        Xt = [X_mat[i] for i in idx_t]
        yt = [y_vec[i] for i in idx_t]
        beta_t = _ols(Xt, yt, l2=l2_out)
        mu1 = [sum(beta_t[j] * row[j] for j in range(p_dim)) for row in X_mat]
        c_term = sum(mu1[i] - y_vec[i] for i in idx_c) / len(idx_c)
        w_t = [(1.0 - ps[i]) / ps[i] for i in idx_t]
        t_corr = sum(wt * (y_vec[i] - mu1[i]) for wt, i in zip(w_t, idx_t)) / max(sum(w_t), 1e-9)
        return c_term + t_corr

    X_kf = [[D_treat[i]] + X_kitchen[i] for i in range(n)]
    b_kf = _ols(X_kf, Y_rev, l2=1e-4)
    y_bar = sum(Y_rev) / n
    sst_y = sum((yi - y_bar) ** 2 for yi in Y_rev)
    r2_kitchen = 1.0 - sum((yi - sum(b_kf[j] * row[j] for j in range(len(b_kf)))) ** 2 for row, yi in zip(X_kf, Y_rev)) / sst_y

    if mode == "truth":
        att_rev = sum(o["true_att_rev"] for o in elig_orgs if o["in_pilot"]) / len(idx_t)
        att_exp_pp = 100.0 * sum(o["true_att_exp"] for o in elig_orgs if o["in_pilot"]) / len(idx_t)

    elif mode == "golden":
        att_rev = _fit_dr_aipw(X_pre, Y_rev)
        att_exp_pp = _fit_dr_aipw(X_pre, Y_exp)

    elif mode == "pre_ols_did":
        att_rev = _fit_ols_reg_adj(X_pre, Y_rev, l2=1e-4)
        att_exp_pp = _fit_ols_reg_adj(X_pre, Y_exp, l2=1e-4)

    elif mode == "pre_ridge_did":
        att_rev = _fit_ols_reg_adj(X_pre, Y_rev, l2=2.0)
        att_exp_pp = _fit_ols_reg_adj(X_pre, Y_exp, l2=2.0)

    elif mode == "pre_ipw_hajek":
        att_rev = _fit_ipw_hajek(X_pre, Y_rev)
        att_exp_pp = _fit_ipw_hajek(X_pre, Y_exp)

    elif mode == "pre_ps_strat5":
        att_rev = _fit_stratified_ps(X_pre, Y_rev, n_bins=5)
        att_exp_pp = _fit_stratified_ps(X_pre, Y_exp, n_bins=5)

    elif mode == "pre_dr_trim10":
        att_rev = _fit_dr_aipw(X_pre, Y_rev, trim=(0.08, 0.92))
        att_exp_pp = _fit_dr_aipw(X_pre, Y_exp, trim=(0.08, 0.92))

    elif mode == "callaway_santanna_cohorts":
        early_t = [i for i in idx_t if elig_orgs[i]["enroll_m"] <= 14]
        late_t = [i for i in idx_t if elig_orgs[i]["enroll_m"] >= 15]
        r_e = _fit_dr_aipw(X_pre, Y_rev, subset_t=early_t)
        r_l = _fit_dr_aipw(X_pre, Y_rev, subset_t=late_t)
        e_e = _fit_dr_aipw(X_pre, Y_exp, subset_t=early_t)
        e_l = _fit_dr_aipw(X_pre, Y_exp, subset_t=late_t)
        att_rev = (len(early_t) * r_e + len(late_t) * r_l) / len(idx_t)
        att_exp_pp = (len(early_t) * e_e + len(late_t) * e_l) / len(idx_t)

    elif mode == "pre_winsorized":
        sr = sorted(Y_rev)
        lo_r, hi_r = sr[int(0.02 * n)], sr[int(0.98 * n)]
        Yw = [min(hi_r, max(lo_r, v)) for v in Y_rev]
        att_rev = _fit_dr_aipw(X_pre, Yw)
        att_exp_pp = _fit_dr_aipw(X_pre, Y_exp)

    elif mode == "pre_aipw_ate":
        att_rev = _fit_aipw_ate(X_pre, Y_rev)
        att_exp_pp = _fit_aipw_ate(X_pre, Y_exp)

    elif mode == "pre_dr_atu":
        att_rev = _fit_dr_atu(X_pre, Y_rev)
        att_exp_pp = _fit_dr_atu(X_pre, Y_exp)

    elif mode == "kitchen_sink_twfe":
        att_rev = _fit_ols_reg_adj(X_kitchen, Y_rev, l2=1e-4)
        att_exp_pp = _fit_ols_reg_adj(X_kitchen, Y_exp, l2=1e-4)

    elif mode == "kitchen_sink_dr":
        att_rev = _fit_dr_aipw(X_kitchen, Y_rev)
        att_exp_pp = _fit_dr_aipw(X_kitchen, Y_exp)

    elif mode == "one_fact_lagged_x":
        att_rev = _fit_ols_reg_adj(X_lag1, Y_rev, l2=1e-4)
        att_exp_pp = _fit_ols_reg_adj(X_lag1, Y_exp, l2=1e-4)

    elif mode == "naive_unadjusted_did":
        att_rev = (sum(Y_rev[i] for i in idx_t) / len(idx_t)) - (sum(Y_rev[i] for i in idx_c) / len(idx_c))
        att_exp_pp = (sum(Y_exp[i] for i in idx_t) / len(idx_t)) - (sum(Y_exp[i] for i in idx_c) / len(idx_c))

    elif mode == "cutoff_high_util":
        # Cutoff route: filters strictly to high-utilization / post-enrollment active accounts and fits TWFE
        keep = [i for i in range(n) if sum(elig_orgs[i]["badge_path"][24:30]) / 6.0 >= 0.58]
        X_sub = [[D_treat[i]] + X_kitchen[i] for i in keep]
        att_rev = _ols(X_sub, [Y_rev[i] for i in keep], l2=1e-4)[0]
        att_exp_pp = _ols(X_sub, [Y_exp[i] for i in keep], l2=1e-4)[0]

    else:
        raise ValueError("Unknown Step 2 mode: %s" % mode)

    q_active_enrolled_seats = [0.0] * 8
    q_rev_uplift_gbpk = [0.0] * 8
    q_exp_seats_by_rq = [0.0] * 8
    cum_seats = 0.0
    for q in range(8):
        newly_enrolling_seats = sum(
            float(o["current_seats"]) * FLEXPLUS_ADOPTION_SHARE for o in renewing if o["ren_q"] == q
        )
        cum_seats += newly_enrolling_seats
        q_active_enrolled_seats[q] = cum_seats
        q_rev_uplift_gbpk[q] = cum_seats * att_rev * 3.0 / 1000.0
        q_exp_seats_by_rq[q] = newly_enrolling_seats * max(0.0, att_exp_pp / 100.0)

    return {
        "att_rev_per_seat_mo": att_rev,
        "att_exp_pp": att_exp_pp,
        "q_active_enrolled_seats": q_active_enrolled_seats,
        "q_rev_uplift_gbpk": q_rev_uplift_gbpk,
        "q_exp_seats_by_rq": q_exp_seats_by_rq,
        "cum_2yr_gross_sub_rev_gbpk": sum(q_rev_uplift_gbpk),
        "r2_kitchen": r2_kitchen,
        "es_badge_jump_pp": 100.0 * (sum(es_badge_post) / len(es_badge_post) - sum(es_badge_pre) / len(es_badge_pre)),
        "es_overage_jump_gbp": sum(es_over_post) / len(es_over_post) - sum(es_over_pre) / len(es_over_pre),
        "es_nps_jump_pts": sum(es_nps_post) / len(es_nps_post) - sum(es_nps_pre) / len(es_nps_pre),
    }


# ---------------------------------------------------------------------------
# STEP 3: Boolean Coverage Coalescing Clump Inversion on Shared Drop-In Pods
# ---------------------------------------------------------------------------
def _grid_sum(grid, pods, months, wds, bins):
    tot = 0.0
    for pi in pods:
        g_p = grid[pi]
        for mo in months:
            g_m = g_p[mo]
            for wd in wds:
                g_w = g_m[wd]
                for bb in bins:
                    tot += g_w[bb]
    return tot


def run_step3(world, mode="golden"):
    pod_data = world["pod_hub_data"]
    n_hubs = len(HUB_SCHEDULE)
    hub_annual_visits = [0.0] * n_hubs
    hub_peak_lam = [0.0] * n_hubs

    blk_bins = [range(0, 4), range(4, 14), range(14, 20)]
    sh_wds = (0, 4)
    pk_wds = (1, 2, 3)
    all_mos = range(12)

    low_ep_cnt = sum(pd["ep_counts_dt_blk"][0][0] + pd["ep_counts_dt_blk"][0][2] for pd in pod_data.values())
    low_ep_dur = sum(pd["ep_dur_sum_dt_blk"][0][0] + pd["ep_dur_sum_dt_blk"][0][2] for pd in pod_data.values())
    solo_dur_est = low_ep_dur / max(low_ep_cnt, 1.0)

    for hi, pd in pod_data.items():
        sg, og, op = pd["starts_grid"], pd["occ_grid"], pd["open_grid"]
        all_pods = range(pd["n_pods"])
        af = pd["avail_frac"]

        nst_pk = _grid_sum(sg, all_pods, all_mos, pk_wds, blk_bins[1])
        t_op_pk = _grid_sum(op, all_pods, all_mos, pk_wds, blk_bins[1])
        t_occ_pk = _grid_sum(og, all_pods, all_mos, pk_wds, blk_bins[1])
        lam_pk_bool = nst_pk / max(t_op_pk - t_occ_pk, 1e-6)

        if mode == "truth":
            v = pd["true_exp_visits"]
            hub_peak_lam[hi] = pd["mean_lam_peak_true"]

        elif mode == "golden":
            v = 0.0
            for wds in (sh_wds, pk_wds):
                for bb in blk_bins:
                    nst = _grid_sum(sg, all_pods, all_mos, wds, bb)
                    t_op = _grid_sum(op, all_pods, all_mos, wds, bb)
                    t_occ = _grid_sum(og, all_pods, all_mos, wds, bb)
                    v += (nst / max(t_op - t_occ, 1e-6)) * t_op
            v /= af
            hub_peak_lam[hi] = lam_pk_bool

        elif mode == "hourly_bins":
            v = 0.0
            for wds in (sh_wds, pk_wds):
                for hr in range(10):
                    bb = range(2 * hr, 2 * hr + 2)
                    nst = _grid_sum(sg, all_pods, all_mos, wds, bb)
                    t_op = _grid_sum(op, all_pods, all_mos, wds, bb)
                    t_occ = _grid_sum(og, all_pods, all_mos, wds, bb)
                    v += (nst / max(t_op - t_occ, 1e-6)) * t_op
            v /= af
            hub_peak_lam[hi] = lam_pk_bool

        elif mode == "two_hour_bins":
            v = 0.0
            for wds in (sh_wds, pk_wds):
                for b2 in range(5):
                    bb = range(4 * b2, 4 * b2 + 4)
                    nst = _grid_sum(sg, all_pods, all_mos, wds, bb)
                    t_op = _grid_sum(op, all_pods, all_mos, wds, bb)
                    t_occ = _grid_sum(og, all_pods, all_mos, wds, bb)
                    v += (nst / max(t_op - t_occ, 1e-6)) * t_op
            v /= af
            hub_peak_lam[hi] = lam_pk_bool

        elif mode == "weekday_block":
            v = 0.0
            for wd in range(5):
                for bb in blk_bins:
                    nst = _grid_sum(sg, all_pods, all_mos, (wd,), bb)
                    t_op = _grid_sum(op, all_pods, all_mos, (wd,), bb)
                    t_occ = _grid_sum(og, all_pods, all_mos, (wd,), bb)
                    v += (nst / max(t_op - t_occ, 1e-6)) * t_op
            v /= af
            hub_peak_lam[hi] = lam_pk_bool

        elif mode == "pod_level":
            v = 0.0
            for pi in all_pods:
                for wds in (sh_wds, pk_wds):
                    for bb in blk_bins:
                        nst = _grid_sum(sg, (pi,), all_mos, wds, bb)
                        t_op = _grid_sum(op, (pi,), all_mos, wds, bb)
                        t_occ = _grid_sum(og, (pi,), all_mos, wds, bb)
                        v += (nst / max(t_op - t_occ, 1e-6)) * t_op
            v /= af
            hub_peak_lam[hi] = lam_pk_bool

        elif mode == "monthly_stratified":
            v = 0.0
            for mo in all_mos:
                for wds in (sh_wds, pk_wds):
                    for bb in blk_bins:
                        nst = _grid_sum(sg, all_pods, (mo,), wds, bb)
                        t_op = _grid_sum(op, all_pods, (mo,), wds, bb)
                        t_occ = _grid_sum(og, all_pods, (mo,), wds, bb)
                        v += (nst / max(t_op - t_occ, 1e-6)) * t_op
            v /= af
            hub_peak_lam[hi] = lam_pk_bool

        elif mode == "log_vacancy_moment":
            t_op_sh = _grid_sum(op, all_pods, all_mos, sh_wds, range(20))
            t_occ_sh = _grid_sum(og, all_pods, all_mos, sh_wds, range(20))
            u_sh = min(max(t_occ_sh / t_op_sh, 1e-4), 0.98)
            lam_c_sh = _grid_sum(sg, all_pods, all_mos, sh_wds, range(20)) / t_op_sh
            mu_hat = -(1.0 - u_sh) * math.log(1.0 - u_sh) / max(lam_c_sh, 1e-6)
            v = 0.0
            for wds in (sh_wds, pk_wds):
                for bb in blk_bins:
                    t_op = _grid_sum(op, all_pods, all_mos, wds, bb)
                    u_s = min(max(_grid_sum(og, all_pods, all_mos, wds, bb) / t_op, 1e-6), 0.995)
                    v += (-math.log(1.0 - u_s) / mu_hat) * t_op
            v /= af
            u_pk = min(max(t_occ_pk / t_op_pk, 1e-6), 0.995)
            hub_peak_lam[hi] = -math.log(1.0 - u_pk) / mu_hat

        elif mode == "naive_raw_episodes":
            v = pd["total_raw_episodes"]
            hub_peak_lam[hi] = nst_pk / max(t_op_pk, 1e-6)

        elif mode == "one_fact_occ_div_dur":
            v = pd["total_occ_hours"] / solo_dur_est
            hub_peak_lam[hi] = (t_occ_pk / max(t_op_pk, 1e-6)) / solo_dur_est

        elif mode == "cutoff_split_long":
            v = pd["long_ep_split_48"] - 0.5 * pd["short_ep_count"]
            hub_peak_lam[hi] = (t_occ_pk / max(t_op_pk, 1e-6)) / 0.80

        elif mode == "over_peak_uniform":
            t_op_all = _grid_sum(op, all_pods, all_mos, range(5), range(20))
            v = (lam_pk_bool * t_op_all * 0.72) / af
            hub_peak_lam[hi] = lam_pk_bool * 1.25

        else:
            raise ValueError("Unknown Step 3 mode: %s" % mode)

        hub_annual_visits[hi] = v

    q_pod_contrib_gbpk = [0.0] * 8
    for q in range(8):
        tot_v_q = sum(hub_annual_visits[hi] / 4.0 for hi, h in enumerate(HUB_SCHEDULE) if q >= h["pod_wave"])
        q_pod_contrib_gbpk[q] = tot_v_q * POD_NET_CONTRIB_PER_VISIT / 1000.0

    obs_pk_dur_min = 60.0 * sum(pd["ep_dur_sum_dt_blk"][1][1] for pd in pod_data.values()) / max(
        sum(pd["ep_counts_dt_blk"][1][1] for pd in pod_data.values()), 1.0
    )
    if mode in ("golden", "hourly_bins", "two_hour_bins", "weekday_block", "pod_level", "monthly_stratified", "log_vacancy_moment", "truth"):
        num_d, den_d = 0.0, 0.0
        for hi, pd in pod_data.items():
            ap = range(pd["n_pods"])
            t_op = _grid_sum(pd["open_grid"], ap, all_mos, pk_wds, blk_bins[1])
            t_occ = _grid_sum(pd["occ_grid"], ap, all_mos, pk_wds, blk_bins[1])
            nst = _grid_sum(pd["starts_grid"], ap, all_mos, pk_wds, blk_bins[1])
            lam = nst / max(t_op - t_occ, 1e-6)
            u = t_occ / t_op
            mu = -(1.0 - u) * math.log(1.0 - u) / max(nst / t_op, 1e-6)
            pred_h = 60.0 * (math.exp(lam * mu) - 1.0) / max(lam, 1e-6)
            num_d += nst * pred_h
            den_d += nst
        pred_pk_dur_min = num_d / max(den_d, 1.0)
    elif mode == "naive_raw_episodes":
        pred_pk_dur_min = 60.0 * solo_dur_est
    elif mode == "one_fact_occ_div_dur":
        num_d, den_d = 0.0, 0.0
        for hi, pd in pod_data.items():
            ap = range(pd["n_pods"])
            t_op = _grid_sum(pd["open_grid"], ap, all_mos, pk_wds, blk_bins[1])
            t_occ = _grid_sum(pd["occ_grid"], ap, all_mos, pk_wds, blk_bins[1])
            nst = _grid_sum(pd["starts_grid"], ap, all_mos, pk_wds, blk_bins[1])
            lam_lin = (t_occ / max(t_op, 1e-6)) / max(solo_dur_est, 1e-6)
            pred_h = 60.0 * (math.exp(lam_lin * solo_dur_est) - 1.0) / max(lam_lin, 1e-6)
            num_d += nst * pred_h
            den_d += nst
        pred_pk_dur_min = num_d / max(den_d, 1.0)
    else:
        pred_pk_dur_min = 60.0 * solo_dur_est * 1.32

    tier1_hi = [i for i, h in enumerate(HUB_SCHEDULE) if h["hub_tier"] == 1]
    mean_tier1_peak_lam = sum(hub_peak_lam[i] for i in tier1_hi) / len(tier1_hi)

    return {
        "hub_annual_visits": hub_annual_visits,
        "total_annual_visits_k": sum(hub_annual_visits) / 1000.0,
        "annual_pod_contrib_gbpk": sum(hub_annual_visits) * POD_NET_CONTRIB_PER_VISIT / 1000.0,
        "mean_tier1_peak_lam": mean_tier1_peak_lam,
        "q_pod_contrib_gbpk": q_pod_contrib_gbpk,
        "solo_dur_est_min": solo_dur_est * 60.0,
        "obs_pk_dur_min": obs_pk_dur_min,
        "pred_pk_dur_min": pred_pk_dur_min,
    }


def combine_payback_trajectory(s1, s2, s3):
    """Non-additive cumulative enterprise net incremental cash flow across Q1 FY2027..Q4 FY2028 (GBP k)."""
    cum_cf = 0.0
    cum_bay_overhead_mo = 0.0
    cum_exp_lease_mo = 0.0
    full_traj = {}

    for q in range(8):
        cum_bay_overhead_mo += s1["q_bay_overhead_mo_gbpk"][q]
        cum_exp_lease_mo += s2["q_exp_seats_by_rq"][q] * s1["q_eff_cost_per_exp_seat_mo"][q] / 1000.0
        cf_q = s2["q_rev_uplift_gbpk"][q] - (cum_bay_overhead_mo + cum_exp_lease_mo) * 3.0 + s3["q_pod_contrib_gbpk"][q]
        cum_cf += cf_q
        full_traj[ALL_QUARTERS[q]] = cum_cf

    return full_traj


def _to_checkpoints(full_traj):
    return {q: full_traj[q] for q in CHECKPOINTS}


def extract_graded_figures(s1, s2, s3):
    return {
        # Step 1: Total renewing physical desks, renewing physical-to-billed ratio, annual bay-slack lease cost (GBPk)
        "F1a": s1["all_phys_desks"],
        "F1b": s1["all_ratio"],
        "F1c": s1["excess_lease_yr_gbpk"],
        # Step 2: Causal ATT rev/seat-mo (GBP), causal ATT 12m expansion (pp), 2-yr gross Flex-Plus sub rev (GBPk)
        "F2a": s2["att_rev_per_seat_mo"],
        "F2b": s2["att_exp_pp"],
        "F2c": s2["cum_2yr_gross_sub_rev_gbpk"],
        # Step 3: Annualized true drop-in visits (k/yr), Tier-1 peak midday arrival rate (/pod-hr), annual pod contrib (GBPk)
        "F3a": s3["total_annual_visits_k"],
        "F3b": s3["mean_tier1_peak_lam"],
        "F3c": s3["annual_pod_contrib_gbpk"],
    }


def evaluate_seed(seed=PRIMARY_SEED):
    world = build_bramley_enterprise(seed)

    s1_t, s2_t, s3_t = run_step1(world, "truth"), run_step2(world, "truth"), run_step3(world, "truth")
    s1_g, s2_g, s3_g = run_step1(world, "golden"), run_step2(world, "golden"), run_step3(world, "golden")

    s1_h = run_step1(world, "naive_hist_ratio")
    s2_h = run_step2(world, "kitchen_sink_twfe")
    s3_h = run_step3(world, "naive_raw_episodes")

    s1_rig = run_step1(world, "rigorous_fe_slope")
    s2_rig = run_step2(world, "kitchen_sink_dr")
    s3_rig = run_step3(world, "one_fact_occ_div_dur")

    s1_ofs = run_step1(world, "one_fact_all_accts_rounded")
    s2_ofs = run_step2(world, "one_fact_lagged_x")
    s3_ofs = run_step3(world, "one_fact_occ_div_dur")

    s1_over = run_step1(world, "over_double_bay")
    s2_over = run_step2(world, "naive_unadjusted_did")
    s3_over = run_step3(world, "over_peak_uniform")

    s1_cut = run_step1(world, "one_fact_pooled_bay")
    s2_cut = run_step2(world, "cutoff_high_util")
    s3_cut = run_step3(world, "cutoff_split_long")

    s1_vars = [run_step1(world, m) for m in (
        "audit_calibrated", "audit_calibrated_t12", "partition_flex_1desk",
        "void_buffer_half", "half_bay_expectation", "hub_weighted_comp"
    )]
    s2_vars = [run_step2(world, m) for m in (
        "pre_ols_did", "pre_ridge_did", "pre_ipw_hajek", "pre_ps_strat5",
        "pre_dr_trim10", "callaway_santanna_cohorts", "pre_winsorized",
        "pre_aipw_ate", "pre_dr_atu",
    )]
    s3_vars = [run_step3(world, m) for m in (
        "hourly_bins", "two_hour_bins", "weekday_block", "pod_level",
        "monthly_stratified", "log_vacancy_moment"
    )]

    variant_triples = (
        [(v1, s2_g, s3_g) for v1 in s1_vars]
        + [(s1_g, v2, s3_g) for v2 in s2_vars]
        + [(s1_g, s2_g, v3) for v3 in s3_vars]
        + [(s1_vars[0], s2_vars[0], s3_vars[0]), (s1_vars[2], s2_vars[5], s3_vars[4])]
    )

    truth_full = combine_payback_trajectory(s1_t, s2_t, s3_t)
    golden_full = combine_payback_trajectory(s1_g, s2_g, s3_g)
    truth_m = _to_checkpoints(truth_full)
    golden_m = _to_checkpoints(golden_full)
    fam_m = {q: [] for q in CHECKPOINTS}
    fam_f = {fid: [] for fid in ("F1a", "F1b", "F1c", "F2a", "F2b", "F2c", "F3a", "F3b", "F3c")}

    for v1, v2, v3 in variant_triples:
        cm = _to_checkpoints(combine_payback_trajectory(v1, v2, v3))
        cf = extract_graded_figures(v1, v2, v3)
        for q in CHECKPOINTS:
            fam_m[q].append(cm[q])
        for fid, val in cf.items():
            fam_f[fid].append(val)

    lattice_triples = {
        "S1": (s1_h, s2_g, s3_g),
        "S2": (s1_g, s2_h, s3_g),
        "S3": (s1_g, s2_g, s3_h),
        "S1+S2": (s1_h, s2_h, s3_g),
        "S1+S3": (s1_h, s2_g, s3_h),
        "S2+S3": (s1_g, s2_h, s3_h),
        "S1+S2+S3": (s1_h, s2_h, s3_h),
    }
    lat_full = {k: combine_payback_trajectory(*tr) for k, tr in lattice_triples.items()}
    lat_m = {k: _to_checkpoints(v) for k, v in lat_full.items()}
    lat_f = {k: extract_graded_figures(*tr) for k, tr in lattice_triples.items()}

    # Direct face-value route (hist ratio + kitchen-sink TWFE + raw episodes)
    direct_full = lat_full["S1+S2+S3"]
    direct_m = _to_checkpoints(direct_full)
    rigorous_full = combine_payback_trajectory(s1_rig, s2_rig, s3_rig)
    rigorous_m = _to_checkpoints(rigorous_full)
    rigorous_f = extract_graded_figures(s1_rig, s2_rig, s3_rig)

    generous_full = combine_payback_trajectory(s1_over, s2_over, s3_over)
    generous_m = _to_checkpoints(generous_full)
    generous_f = extract_graded_figures(s1_over, s2_over, s3_over)

    def _blend_dicts(d_face, d_gold, w):
        return {k: (1.0 - w) * d_face[k] + w * d_gold[k] for k in d_face}

    gold_f = extract_graded_figures(s1_g, s2_g, s3_g)
    hedge_m = _blend_dicts(direct_m, golden_m, 0.25)
    hedge_f = _blend_dicts(lat_f["S1+S2+S3"], gold_f, 0.25)
    hedge_15_m = _blend_dicts(direct_m, golden_m, 0.15)
    hedge_35_m = _blend_dicts(direct_m, golden_m, 0.35)

    cutoff_full = combine_payback_trajectory(s1_cut, s2_cut, s3_cut)
    cutoff_m = _to_checkpoints(cutoff_full)
    cutoff_f = extract_graded_figures(s1_cut, s2_cut, s3_cut)
    cutoff_strict_m = _to_checkpoints(combine_payback_trajectory(s1_h, s2_cut, s3_h))

    ofs_s1_full = combine_payback_trajectory(s1_ofs, s2_g, s3_g)
    ofs_s1_m = _to_checkpoints(ofs_s1_full)
    ofs_s1_f = extract_graded_figures(s1_ofs, s2_g, s3_g)
    ofs_s2_full = combine_payback_trajectory(s1_g, s2_ofs, s3_g)
    ofs_s2_m = _to_checkpoints(ofs_s2_full)
    ofs_s2_f = extract_graded_figures(s1_g, s2_ofs, s3_g)
    ofs_s3_full = combine_payback_trajectory(s1_g, s2_g, s3_ofs)
    ofs_s3_m = _to_checkpoints(ofs_s3_full)
    ofs_s3_f = extract_graded_figures(s1_g, s2_g, s3_ofs)

    over_s1_full = combine_payback_trajectory(s1_over, s2_g, s3_g)
    over_s1_m = _to_checkpoints(over_s1_full)
    over_s2_full = combine_payback_trajectory(s1_g, s2_over, s3_g)
    over_s2_m = _to_checkpoints(over_s2_full)
    over_s3_full = combine_payback_trajectory(s1_g, s2_g, s3_over)
    over_s3_m = _to_checkpoints(over_s3_full)

    fig_step_map = {
        "F1a": "step1", "F1b": "step1", "F1c": "step1",
        "F2a": "step2", "F2b": "step2", "F2c": "step2",
        "F3a": "step3", "F3b": "step3", "F3c": "step3",
    }
    figures = []
    for fid, st_id in fig_step_map.items():
        figures.append({
            "id": fid,
            "step": st_id,
            "weight": 1.0,
            "golden": gold_f[fid],
            "family": fam_f[fid],
            "lattice": {k: lat_f[k][fid] for k in lattice_triples},
            "routes": {
                "rigorous": rigorous_f[fid],
                "generous": generous_f[fid],
                "hedge": hedge_f[fid],
                "cutoff": cutoff_f[fid],
            },
        })

    falsif = {
        "check": (
            "Network-wide peak Tue-Thu midday (10:00-15:00) shared-pod sensor episode mean duration (min): "
            "Boolean coverage inversion reproduces clump inflation directly from observed vacancy fraction, "
            "whereas raw-episode and occupied-hours/solo-duration shortcuts miss by >25 min"
        ),
        "observes_target": False,
        "truth": s3_g["obs_pk_dur_min"],
        "golden": s3_g["pred_pk_dur_min"],
        "rivals": {
            "naive_raw_episodes": s3_h["pred_pk_dur_min"],
            "occ_hours_div_solo_dur": s3_ofs["pred_pk_dur_min"],
            "cutoff_split_long": s3_cut["pred_pk_dur_min"],
        },
    }

    spec = {
        "task": "ag_task15",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": {
            q: {
                "lines": [ENTERPRISE_CAPEX_GBPK],
                "truth": truth_m[q],
                "golden": golden_m[q],
                "family": fam_m[q],
                "routes": {
                    "direct": direct_m[q],
                    "rigorous": rigorous_m[q],
                },
            }
            for q in CHECKPOINTS
        },
        "steps": {
            "step1": {
                "title": "Account-level structural bay-module floorplate reconciliation",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "step2": {
                "title": "Pre-enrollment causal attribution of Flex-Plus uplift excluding post-enrollment mediators",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "step3": {
                "title": "Boolean coverage coalescing clump inversion on shared drop-in collaboration pods",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "stumps": {
            "S1": {
                "axis": "unit",
                "opens": "Q4_FY2027",
                "said_out_loud": (
                    "Private-suite corporate renewals consume indivisible whole hub structural bays "
                    "ceil(seats / M_h) * M_h derived from bay square footage while coworking flex accounts occupy 1.0x desks."
                ),
                "steps_left": 4,
                "precedents": ["L28", "N30"],
                "sides": {"over": over_s1_m},
                "one_fact_shortcut": {
                    "members": ofs_s1_m,
                    "figures": {k: ofs_s1_f[k] for k in ("F1a", "F1b", "F1c")},
                },
            },
            "S2": {
                "axis": "against",
                "opens": "Q2_FY2028",
                "said_out_loud": (
                    "Monthly badge utilization, room overages, and account NPS shift upon Flex-Plus enrollment "
                    "and act as post-enrollment mediators and colliders, so causal adjustment must use pre-enrollment baselines only."
                ),
                "steps_left": 4,
                "precedents": ["L01", "N01"],
                "sides": {"over": over_s2_m},
                "one_fact_shortcut": {
                    "members": ofs_s2_m,
                    "figures": {k: ofs_s2_f[k] for k in ("F2a", "F2b", "F2c")},
                },
            },
            "S3": {
                "axis": "what",
                "opens": "Q1_FY2028",
                "said_out_loud": (
                    "GDPR-anonymous ceiling PIR occupancy episodes on shared 6-seat drop-in pods merge overlapping "
                    "visitors into contiguous clumps, so arrival intensity must be inverted from vacant time."
                ),
                "steps_left": 4,
                "precedents": ["L08", "N35"],
                "sides": {"over": over_s3_m},
                "one_fact_shortcut": {
                    "members": ofs_s3_m,
                    "figures": {k: ofs_s3_f[k] for k in ("F3a", "F3b", "F3c")},
                },
            },
        },
        "lattice": lat_m,
        "falsification": falsif,
        "run_routes": {
            "generous": generous_m,
            "calibrated": {
                "none": (
                    "No shipped file observes FY2027-FY2028 cumulative payback cash flows, exact net tenant bay "
                    "consumption without rolling refit voids, counterfactual untreated pilot trajectories, or "
                    "unmerged individual pod visitor counts; zero validation handle exists."
                )
            },
            "hedge": hedge_m,
            "hedge:15pct": hedge_15_m,
            "hedge:35pct": hedge_35_m,
            "cutoff": cutoff_m,
            "cutoff:strict": cutoff_strict_m,
        },
        "figures": figures,
    }

    diag = {
        "seed": seed,
        "n_orgs": len(world["orgs"]),
        "n_pilot": sum(1 for o in world["orgs"] if o["lease_cohort"] == "PILOT_FLEX_ELIGIBLE"),
        "n_ren": sum(1 for o in world["orgs"] if o["lease_cohort"] == "SCHEDULED_RENEWAL"),
        "n_anchor": sum(1 for o in world["orgs"] if o["lease_cohort"] == "LOCKED_ANCHOR"),
        "n_exited": sum(1 for o in world["orgs"] if o["lease_cohort"] == "EXITED_PRIOR"),
        "n_new_signup": sum(1 for o in world["orgs"] if o["lease_cohort"] == "NEW_SIGNUP_FY26"),
        "n_ledger": len(world["audit_ledger"]),
        "s1_g": s1_g, "s1_h": s1_h, "s1_rig": s1_rig, "s1_ofs": s1_ofs,
        "s2_g": s2_g, "s2_h": s2_h, "s2_rig": s2_rig, "s2_ofs": s2_ofs, "s2_over": s2_over,
        "s3_g": s3_g, "s3_h": s3_h, "s3_ofs": s3_ofs, "s3_cut": s3_cut,
        "golden_full": golden_full, "truth_full": truth_full, "lat_full": lat_full,
        "rigorous_full": rigorous_full, "direct_full": direct_full,
        "generous_full": generous_full, "cutoff_full": cutoff_full,
        "ofs_full": {"S1": ofs_s1_full, "S2": ofs_s2_full, "S3": ofs_s3_full},
        "over_full": {"S1": over_s1_full, "S2": over_s2_full, "S3": over_s3_full},
        "gold_f": gold_f, "fam_f": fam_f, "lat_f": lat_f,
        "rigorous_f": rigorous_f, "ofs_f": {"S1": ofs_s1_f, "S2": ofs_s2_f, "S3": ofs_s3_f},
        "n_variants": len(variant_triples),
    }
    return spec, diag


def main():
    print("=== Bramley Flex Ltd (ag_task15 Architecture v5): Single-Enterprise Payback Quarter 5-Seed Check ===")
    print("  Enterprise Upfront Capex = GBP %.1fk (16 hub refits + 64 pod readers + portal rollout)" % ENTERPRISE_CAPEX_GBPK)
    all_ok = True
    primary_spec = None
    primary_diag = None
    for sd in SEEDS_5:
        sp, dg = evaluate_seed(sd)
        rows, lvl = corelib.check(sp)
        fails = [r for r in rows if r[1] == "FAIL"]
        g_q = _payback_quarter_label(dg["golden_full"])
        r_q = _payback_quarter_label(dg["lat_full"]["S1+S2+S3"])
        s1_q = _payback_quarter_label(dg["lat_full"]["S1"])
        s2_q = _payback_quarter_label(dg["lat_full"]["S2"])
        s3_q = _payback_quarter_label(dg["lat_full"]["S3"])
        print(
            "  seed=%d | orgs=%d (anch=%d, pilot=%d, ren=%d) | led=%d | lvl=%d | fails=%d | gold=%s (Q4_27=%.0f, Q1_28=%.0f) | S1=%s S2=%s S3=%s ref=%s"
            % (
                sd, dg["n_orgs"], dg["n_anchor"], dg["n_pilot"], dg["n_ren"], dg["n_ledger"],
                lvl, len(fails), g_q, dg["golden_full"]["Q4_FY2027"], dg["golden_full"]["Q1_FY2028"],
                s1_q, s2_q, s3_q, r_q,
            )
        )
        if fails:
            all_ok = False
            for fn, st, det in fails:
                print("    FAIL: %s -- %s" % (fn, det))
        if sd == PRIMARY_SEED:
            primary_spec, primary_diag = sp, dg

    dg = primary_diag
    print("\n=== Primary Seed (%d) Diagnostic Summary ===" % PRIMARY_SEED)
    print("  Step 1 (reconciliation_or_entity_linkage | lot_size_cycle_stock): Hub-FE R^2=%.4f (slope=%.3fx) | Hist pooled=%.3fx | Mean ren seats=%.1f | Conserv gap=%.2f%%" % (
        dg["s1_g"]["r2_fe"], dg["s1_g"]["slope_fe"], dg["s1_g"]["pooled_hist_ratio"],
        dg["s1_g"]["mean_ren_seats"], dg["s1_g"]["conservation_gap_pct"]
    ))
    print("    All renewing physical desks: golden=%.1f vs hist_ratio=%.1f vs Hub-FE=%.1f vs OFS_all_rounded=%.1f" % (
        dg["s1_g"]["all_phys_desks"], dg["s1_h"]["all_phys_desks"], dg["s1_rig"]["all_phys_desks"], dg["s1_ofs"]["all_phys_desks"]
    ))
    print("    Renewing phys/billed ratio: golden=%.3fx vs hist_ratio=%.3fx vs Hub-FE=%.3fx vs OFS=%.3fx | Annual excess bay lease (GBPk): golden=%.1f vs hist=%.1f vs OFS=%.1f" % (
        dg["s1_g"]["all_ratio"], dg["s1_h"]["all_ratio"], dg["s1_rig"]["all_ratio"], dg["s1_ofs"]["all_ratio"],
        dg["s1_g"]["excess_lease_yr_gbpk"], dg["s1_h"]["excess_lease_yr_gbpk"], dg["s1_ofs"]["excess_lease_yr_gbpk"]
    ))

    print("\n  Step 2 (attribution_or_causal_analysis | post_enrollment_mediator_collider_bias): Kitchen-Sink R^2=%.4f | Event-study jumps at k=0: badge=%+.2f pp, overage=%+.1f GBP, NPS=%+.2f pts" % (
        dg["s2_g"]["r2_kitchen"], dg["s2_g"]["es_badge_jump_pp"], dg["s2_g"]["es_overage_jump_gbp"], dg["s2_g"]["es_nps_jump_pts"]
    ))
    print("    ATT rev/seat-mo (GBP): golden=%.2f vs kitchen_TWFE=%.2f vs kitchen_DR=%.2f vs OFS_lag1=%.2f vs unadj_DiD=%.2f" % (
        dg["s2_g"]["att_rev_per_seat_mo"], dg["s2_h"]["att_rev_per_seat_mo"], dg["s2_rig"]["att_rev_per_seat_mo"],
        dg["s2_ofs"]["att_rev_per_seat_mo"], dg["s2_over"]["att_rev_per_seat_mo"]
    ))
    print("    ATT 12m exp (pp): golden=%.2f vs kitchen_TWFE=%.2f vs OFS_lag1=%.2f | 2yr gross sub rev (GBPk): golden=%.1f vs kitchen=%.1f" % (
        dg["s2_g"]["att_exp_pp"], dg["s2_h"]["att_exp_pp"], dg["s2_ofs"]["att_exp_pp"],
        dg["s2_g"]["cum_2yr_gross_sub_rev_gbpk"], dg["s2_h"]["cum_2yr_gross_sub_rev_gbpk"]
    ))

    print("\n  Step 3 (model_or_estimator_choice | boolean_coverage_coalescing_clump_inversion): Solo dur est=%.1f min | Peak midday dur: obs=%.1f vs golden=%.1f vs raw=%.1f vs occ/dur=%.1f" % (
        dg["s3_g"]["solo_dur_est_min"], dg["s3_g"]["obs_pk_dur_min"], dg["s3_g"]["pred_pk_dur_min"],
        dg["s3_h"]["pred_pk_dur_min"], dg["s3_ofs"]["pred_pk_dur_min"]
    ))
    print("    Annual visits (k/yr): golden=%.2f vs raw=%.2f vs occ/dur=%.2f | Tier-1 peak lam: golden=%.3f vs raw=%.3f | Annual contrib (GBPk): golden=%.1f vs raw=%.1f vs occ/dur=%.1f" % (
        dg["s3_g"]["total_annual_visits_k"], dg["s3_h"]["total_annual_visits_k"], dg["s3_ofs"]["total_annual_visits_k"],
        dg["s3_g"]["mean_tier1_peak_lam"], dg["s3_h"]["mean_tier1_peak_lam"],
        dg["s3_g"]["annual_pod_contrib_gbpk"], dg["s3_h"]["annual_pod_contrib_gbpk"], dg["s3_ofs"]["annual_pod_contrib_gbpk"]
    ))

    print("\n=== Primary Seed (%d) Payback Quarter Routes (Q3_27..Q4_28) ===" % PRIMARY_SEED)
    for tag, d in [
        ("golden", dg["golden_full"]), ("truth", dg["truth_full"]),
        ("S1_alone", dg["lat_full"]["S1"]), ("S2_alone", dg["lat_full"]["S2"]), ("S3_alone", dg["lat_full"]["S3"]),
        ("S1+S2", dg["lat_full"]["S1+S2"]), ("S1+S3", dg["lat_full"]["S1+S3"]), ("S2+S3", dg["lat_full"]["S2+S3"]),
        ("reflex", dg["lat_full"]["S1+S2+S3"]), ("rigorous", dg["rigorous_full"]),
        ("S1_ofs", dg["ofs_full"]["S1"]), ("S2_ofs", dg["ofs_full"]["S2"]), ("S3_ofs", dg["ofs_full"]["S3"]),
        ("S1_over", dg["over_full"]["S1"]), ("S2_over", dg["over_full"]["S2"]), ("S3_over", dg["over_full"]["S3"]),
    ]:
        print("  %-10s -> %-13s | %s" % (tag, _payback_quarter_label(d), {q: round(d[q], 0) for q in ALL_QUARTERS[2:]}))

    print("\n=== Primary Seed (%d) corelib.run(spec) ===" % PRIMARY_SEED)
    rc = corelib.run(primary_spec)
    if not all_ok:
        print("5-SEED STABILITY CHECK FAILED!")
        sys.exit(1)
    sys.exit(rc)


if __name__ == "__main__":
    main()
