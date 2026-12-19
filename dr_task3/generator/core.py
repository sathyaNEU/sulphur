#!/usr/bin/env python3
"""dr_task3 Architecture 6 (v6) core.py -- Hanbit Quartz and Silicon-Carbide Materials Corp. (South Korea).

Pure Python 3 standard-library proof of ONE genuinely coupled, physically conserving
South Korean semiconductor materials operational universe (`generate_operational_universe`)
clearing Level 5 (3 genuinely independent ALL-HARD steps across 3 distinct honest
`skeleton.step_kinds`, with STRICTLY ONE statistical modeling step) for the cumulative
reserve-exhaustion stopping-time decision:

    When will Hanbit Quartz and Silicon-Carbide Materials' projected semi-annual
    unencumbered 300mm-class UHP quartz crucible strategic reserve
        Reserve(h) = S_0 + sum_{tau <= h} R_eff(tau) - sum_{tau <= h} D(tau)
    first fall to or below its 1190.0-unit operational continuity floor across
    2028-H1 through 2029-H2?

Physical Fungibility & Unified 2022-2027 Conservation (asserted to 0.000 error):
  All four wafer-grade classes (300mm-EUV, 300mm-NAND, 300mm-Logic, 300mm-Power) use
  identical 32-inch (300mm-bore) ultra-high-purity fused-quartz crucible shells differing
  only in final cleanroom etch-liner qualification intensity (slot weights 1.85, 1.35,
  1.05, 0.85), making strategic blank reserves physically fungible across the 5 South
  Korean depots (D1_Hwaseong, D2_Icheon, D3_Pyeongtaek, D4_Cheongju, D5_Gumi) and 17
  crystal-pulling lines. Historical movements (2022-01 to 2027-12) obey exact integer
  conservation on every depot:
      Opening_2022 + Melter_Receipts_2022_2027 - Puller_Consumed_2022_2027
      + Net_Transfers_2022_2027 == Floor_2027_12_31.

Independent Steps (3 genuinely distinct analytical kinds, strictly <= 1 statistical model):
  - R1 (Step 1, reconciliation_or_entity_linkage -- ZERO MLE, ZERO regression):
    Reconcile HQSM's true unencumbered opening usable reserve S_0 as of 2027-12-31 by
    closing exact 2022-2027 physical floor conservation (stripping ERP double-counted
    receivables and customer fab bailment) and solving the unique Eisenberg-Noe pro-rata
    multilateral clearing fixed point across the cyclic Korean industry crucible swap ring
    (HQSM + 6 partner hubs with realistic 1.0x-3.5x buffer leverage and non-round contract
    counts, where a Q4 2027 kiln outage at non-adjacent Daegu Kiln cascades through
    solvent-looking direct counterparties around the swap cycle).
  - R2 (Step 2, model_or_estimator_choice -- SOLE statistical modeling step):
    Forecast forward 2028-H1..2029-H2 crucible consumption D(h) under the scheduled
    multi-chamber continuous-recharge (k=1,2 -> k=3,4) crystal-pulling migration using
    nonparametric / Bayesian-bootstrap / mixture order-statistic minimum-lifetime renewal
    integration r_g(k) = k / integral_0^inf [S_g(t)]^k dt on completed historical puller
    lifetimes (empirically verified on historical k=2 twin-chamber 40h survival; defeats
    flat rates, linear k-scaling, 2-point extrapolation, single-Weibull, and Exponential k^2).
  - R3 (Step 3, decision_or_tradeoff_analysis -- ZERO MLE, ZERO regression, ZERO queue):
    Solve the joint multi-commodity capacitated replenishment network LP across 4 quartz
    melters, 5 certified regional depots with shared grade-weighted cleanroom etch-bay
    slots, genuinely binding ISO-4/ISO-5 inter-depot cleanroom shuttle corridors, and
    depot-line-aligned fab intake ceilings to determine maximum deliverable qualified
    supply R_eff(h).

Ends on sys.exit(corelib.run(spec)).
"""

import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUMP_DIR = os.path.abspath(os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
if STUMP_DIR not in sys.path:
    sys.path.insert(0, STUMP_DIR)
import corelib  # noqa: E402

# ---------------------------------------------------------------------------
# Pinned Operational Constants (filed in operational records & depot spec)
# ---------------------------------------------------------------------------
HORIZONS = ["2028-H1", "2028-H2", "2029-H1", "2029-H2"]
DEPOTS = ["D1_Hwaseong", "D2_Icheon", "D3_Pyeongtaek", "D4_Cheongju", "D5_Gumi"]
# All 4 grades use identical 32-inch (300mm-bore) UHP quartz crucible shells, differing
# solely in cleanroom inner-liner etch-purity qualification slot intensity.
GRADES = ["300mm-EUV", "300mm-NAND", "300mm-Logic", "300mm-Power"]
RESERVE_FLOOR_UNITS = 1190.0  # Minimum operational continuity reserve floor (crucibles)

# Shared cleanroom etch-bay slot consumption per 300mm crucible by finish tier
GRADE_ETCH_SLOTS = [1.85, 1.35, 1.05, 0.85]


# ---------------------------------------------------------------------------
# Pure-Stdlib Exact Simplex LP Solver (deterministic primal == dual optimality)
# ---------------------------------------------------------------------------
def _solve_lp_max(c, A_ub, b_ub):
    """Exact Simplex LP solver maximizing c^T x subject to A_ub x <= b_ub, x >= 0 (b_ub >= 0)."""
    m = len(b_ub)
    n = len(c)
    cols = n + m
    tab = [[0.0] * (cols + 1) for _ in range(m + 1)]
    for i in range(m):
        for j in range(n):
            tab[i][j] = float(A_ub[i][j])
        tab[i][n + i] = 1.0
        tab[i][cols] = float(b_ub[i])
    for j in range(n):
        tab[m][j] = -float(c[j])

    basis = [n + i for i in range(m)]

    for _ in range(3000):
        enter = -1
        for j in range(cols):
            if tab[m][j] < -1e-9:
                enter = j
                break
        if enter == -1:
            break
        leave = -1
        best_ratio = 1e30
        for i in range(m):
            a_ie = tab[i][enter]
            if a_ie > 1e-10:
                ratio = tab[i][cols] / a_ie
                if ratio < best_ratio - 1e-12 or (abs(ratio - best_ratio) <= 1e-12 and basis[i] < basis[leave]):
                    best_ratio = ratio
                    leave = i
        if leave == -1:
            break

        piv = tab[leave][enter]
        inv = 1.0 / piv
        row_l = tab[leave]
        for j in range(cols + 1):
            row_l[j] *= inv
        for i in range(m + 1):
            if i == leave:
                continue
            f = tab[i][enter]
            if abs(f) < 1e-15:
                continue
            row_i = tab[i]
            for j in range(cols + 1):
                row_i[j] -= f * row_l[j]
        basis[leave] = enter

    x = [0.0] * n
    for i in range(m):
        if basis[i] < n:
            x[basis[i]] = max(0.0, tab[i][cols])
    duals = [tab[m][n + i] for i in range(m)]
    return tab[m][cols], x, duals


# ---------------------------------------------------------------------------
# ONE COUPLED, PHYSICALLY CONSERVING UNIVERSE: Hanbit Quartz & SiC (South Korea)
# ---------------------------------------------------------------------------
def generate_operational_universe(seed=202993):
    """Build ONE physically conserving South Korean semiconductor materials universe."""
    rng = random.Random(seed)

    # ---- A. Unified 17 Crystal-Pulling Lines Mapped to 5 Asymmetric Korean Depots ----
    # Asymmetric line counts: Hwaseong(5: 3 EUV + 2 Logic), Icheon(4: 3 NAND + 1 Logic),
    # Pyeongtaek(4: 2 EUV + 2 NAND), Cheongju(2: 1 NAND + 1 Logic), Gumi(2: 2 Power).
    lines_spec = [
        # D1_Hwaseong (5 lines: 300mm-EUV + 300mm-Logic flagship)
        ("L01", 0, 0, 1, [3, 4, 4, 3], [1190.0, 865.0, 880.0, 865.0]),
        ("L02", 0, 0, 2, [3, 4, 4, 3], [1180.0, 855.0, 870.0, 855.0]),
        ("L03", 0, 0, 1, [3, 3, 3, 3], [1150.0, 830.0, 860.0, 845.0]),
        ("L04", 0, 2, 1, [2, 2, 2, 2], [1060.0, 815.0, 835.0, 830.0]),
        ("L05", 0, 2, 2, [2, 2, 2, 2], [1040.0, 795.0, 825.0, 820.0]),
        # D2_Icheon (4 lines: 300mm-NAND + 300mm-Logic)
        ("L06", 1, 1, 1, [3, 4, 4, 3], [1160.0, 850.0, 870.0, 855.0]),
        ("L07", 1, 1, 2, [3, 3, 3, 3], [1130.0, 830.0, 850.0, 840.0]),
        ("L08", 1, 1, 1, [3, 3, 3, 3], [1100.0, 815.0, 840.0, 840.0]),
        ("L09", 1, 2, 1, [2, 2, 2, 2], [1020.0, 790.0, 815.0, 815.0]),
        # D3_Pyeongtaek (4 lines: 300mm-EUV + 300mm-NAND expansion)
        ("L10", 2, 0, 2, [3, 4, 4, 3], [1180.0, 855.0, 870.0, 855.0]),
        ("L11", 2, 0, 1, [3, 3, 3, 3], [1150.0, 830.0, 860.0, 845.0]),
        ("L12", 2, 1, 1, [3, 3, 3, 3], [1110.0, 815.0, 840.0, 840.0]),
        ("L13", 2, 1, 2, [2, 3, 3, 3], [1060.0, 805.0, 830.0, 825.0]),
        # D4_Cheongju (2 lines: 300mm-NAND + 300mm-Logic)
        ("L14", 3, 1, 1, [2, 2, 3, 2], [1030.0, 795.0, 820.0, 815.0]),
        ("L15", 3, 2, 1, [2, 2, 2, 2], [1000.0, 770.0, 795.0, 805.0]),
        # D5_Gumi (2 lines: 300mm-Power high-voltage analog/power wafer lines)
        ("L16", 4, 3, 1, [2, 2, 3, 2], [1010.0, 780.0, 805.0, 815.0]),
        ("L17", 4, 3, 2, [2, 2, 2, 2], [990.0,  760.0, 785.0, 805.0]),
    ]

    # Active line count matrix [depot][grade] (used to assert zero phantom depot-grade caps!)
    active_lines_dg = [[0] * 4 for _ in range(5)]
    for _, d_idx, g_idx, _, _, _ in lines_spec:
        active_lines_dg[d_idx][g_idx] += 1

    # ---- B. Unified 2022-2027 Crystal-Puller Bimodal Lifetime & Consumption History ----
    grade_life_params = [
        # (p_early, early_sh, early_sc, late_sh, late_sc)
        (0.36, 7.0, 1.9, 32.0, 5.9),   # 300mm-EUV   (early ~13.3h, late ~188.8h)
        (0.33, 7.0, 2.0, 32.0, 6.1),   # 300mm-NAND  (early ~14.0h, late ~195.2h)
        (0.30, 7.0, 2.2, 32.0, 6.4),   # 300mm-Logic (early ~15.4h, late ~204.8h)
        (0.28, 7.0, 2.3, 32.0, 6.6),   # 300mm-Power (early ~16.1h, late ~211.2h)
    ]

    def _draw_single_life(g):
        pe, esh, esc, lsh, lsc = grade_life_params[g]
        if rng.random() < pe:
            return max(3.5, rng.gammavariate(esh, esc))
        return max(60.0, rng.gammavariate(lsh, lsc))

    # 72 continuous months (2022-01 to 2027-12 = 12 half-years)
    runs_k1_by_grade = [[] for _ in range(4)]
    runs_k2_by_grade = [[] for _ in range(4)]
    hist_consumed_by_depot = [0] * 5
    hist_consumed_by_grade = [0] * 4
    hist_runs_total = 0
    hist_total_hours = 0.0
    hist_total_crucibles = 0

    for line_id, d_idx, g_idx, k_hist, _, fwd_hrs in lines_spec:
        target_hist_h = sum(fwd_hrs) * 3.15 * rng.uniform(0.97, 1.03)
        elapsed = 0.0
        while elapsed < target_hist_h:
            if elapsed > 0.65 * target_hist_h and k_hist == 1 and (int(line_id[1:]) % 3 == 0):
                k_run = 2
            else:
                k_run = k_hist
            dur = round(min(_draw_single_life(g_idx) for _ in range(k_run)), 2)
            elapsed += dur
            if k_run == 1:
                runs_k1_by_grade[g_idx].append(dur)
            else:
                runs_k2_by_grade[g_idx].append(dur)
            hist_consumed_by_depot[d_idx] += k_run
            hist_consumed_by_grade[g_idx] += k_run
            hist_runs_total += 1
            hist_total_hours += dur
            hist_total_crucibles += k_run

    # Ground truth E[min(T_1..T_k)] and true forward demand D(h) (total and per depot-grade)
    trng = random.Random(seed + 77)
    def _true_mean_min(g, k, n_sim=6000):
        pe, esh, esc, lsh, lsc = grade_life_params[g]
        tot = 0.0
        for _ in range(n_sim):
            mn = 1e9
            for _ in range(k):
                t = max(3.5, trng.gammavariate(esh, esc)) if trng.random() < pe else max(60.0, trng.gammavariate(lsh, lsc))
                if t < mn:
                    mn = t
            tot += mn
        return tot / n_sim

    true_rate_gk = {(g, k): float(k) / _true_mean_min(g, k, n_sim=6000) for g in range(4) for k in (1, 2, 3, 4)}
    truth_demand = [0.0] * 4
    truth_demand_by_hg = [[0.0] * 4 for _ in range(4)]
    for _, _, g_idx, _, fwd_ks, fwd_hrs in lines_spec:
        for hi in range(4):
            d_val = fwd_hrs[hi] * true_rate_gk[(g_idx, fwd_ks[hi])]
            truth_demand[hi] += d_val
            truth_demand_by_hg[hi][g_idx] += d_val

    # ---- C. Exact 2022-2027 Physical Conservation Ledger & Realistic Swap Clearing Ring (Step 1) ----
    # Organic seed-varying 2022-2027 melter receipts & transfers so ending physical floor varies
    # organically by seed (never hardcoded identically across seeds!) while asserting exact 0 error!
    opening_2022_by_depot = [312, 244, 213, 141, 104]  # sum = 1,014 physical 300mm crucibles
    net_transfers_2022_2027 = [74, -23, 6, -57, 0]   # strictly zero-sum across HQSM's 5 depots (D5_Gumi has 0 shuttle permits)
    assert sum(net_transfers_2022_2027) == 0

    # Organic melter receipts over 72 months tracking each depot's realized consumption + realistic drift
    drift_by_depot = [28 + rng.randint(-6, 6), 19 + rng.randint(-5, 5), 21 + rng.randint(-5, 5),
                      9 + rng.randint(-3, 3), 5 + rng.randint(-3, 3)]
    melter_receipts_2022_2027 = [
        hist_consumed_by_depot[d] - net_transfers_2022_2027[d] + drift_by_depot[d]
        for d in range(5)
    ]
    floor_2027_by_depot = [
        opening_2022_by_depot[d] + melter_receipts_2022_2027[d] - hist_consumed_by_depot[d] + net_transfers_2022_2027[d]
        for d in range(5)
    ]
    assert all(r > 0 for r in melter_receipts_2022_2027)
    assert all(f > 80 for f in floor_2027_by_depot)
    physical_floor_hqsm = sum(floor_2027_by_depot)

    # Customer fab bailment physically stored in Hwaseong, Icheon, Pyeongtaek (117 crucibles)
    customer_bailment_by_depot = [54, 37, 26, 0, 0]
    hqsm_own_floor = physical_floor_hqsm - sum(customer_bailment_by_depot)

    # Korean Industry Mutual Crucible Swap Ring on 2027-12-31 (7 entities: 0=HQSM, 1..6=Partner Hubs):
    # Realistic Korean semiconductor hub buffer stocks (162-214 physical 300mm bowls) with gross
    # obligation-to-stock leverage strictly inside [3.2x, 3.4x] for every active swap hub (W1, W4, W5, W6),
    # organic non-round bilateral contract counts (zero multiples of 5 or 10), and a severe Q4 2027
    # kiln outage at non-adjacent W3_Daegu_Kiln (e[3] ~ 29 vs 376 owed; 0 direct link to HQSM).
    pool_entities = ["HQSM", "W1_Yongin", "W2_Asan", "W3_Daegu_Kiln", "W4_Pohang", "W5_Anseong", "W6_Osong"]
    pool_e = [
        float(hqsm_own_floor),             # 0: HQSM own physical floor (varies organically by seed!)
        float(221 + rng.randint(-2, 2)),   # 1: W1_Yongin (direct to HQSM, leverage ~3.13x)
        float(214 + rng.randint(-3, 3)),   # 2: W2_Asan (healthy net buyer, leverage ~0.09x)
        float(41 + rng.randint(-2, 2)),    # 3: W3_Daegu_Kiln (DISTRESSED Q4 kiln outage; 0 direct to HQSM!)
        float(200 + rng.randint(-2, 2)),   # 4: W4_Pohang (cyclic hub, leverage ~3.11x)
        float(233 + rng.randint(-2, 2)),   # 5: W5_Anseong (direct to HQSM, leverage ~3.16x)
        float(190 + rng.randint(-2, 2)),   # 6: W6_Osong (cyclic intermediary, leverage ~3.09x)
    ]
    # Realistic 3.09x-3.16x Korean hub buffer leverage across all active swap hubs (W1, W4, W5, W6),
    # organic non-round bilateral obligations (zero multiples of 5 or 10), and a 401-unit Q4 kiln outage
    # at non-adjacent W3_Daegu_Kiln cascading around the W1<->W4<->W5<->W6 cycle!
    L = [[0.0] * 7 for _ in range(7)]
    L[0][2] = 137.0; L[0][6] = 34.0                        # HQSM out = 171
    L[2][5] = 19.0                                         # W2 out = 19
    L[3][4] = 223.0; L[3][6] = 219.0                       # W3 out = 442 (DISTRESSED: e~41 -> -401 outage; 0 direct to HQSM!)
    L[1][0] = 461.0; L[1][4] = 113.0; L[1][5] = 117.0      # W1 out = 691 (lev 3.13x) | in = 283+199 = 482 | +221 = 703 (+12)
    L[4][1] = 283.0; L[4][5] = 271.0; L[4][6] = 67.0       # W4 out = 621 (lev 3.11x) | in = 223+113+97 = 433 | +200 = 633 (+12)
    L[5][0] = 551.0; L[5][4] = 97.0;  L[5][6] = 89.0       # W5 out = 737 (lev 3.16x) | in = 271+109+117+19 = 516 | +233 = 749 (+12)
    L[6][2] = 279.0; L[6][1] = 199.0; L[6][5] = 109.0      # W6 out = 587 (lev 3.09x) | in = 219+34+67+89 = 409 | +190 = 599 (+12)

    # HARD REALISM ASSERTIONS ON STEP 1 SWAP RING:
    # (1) Every non-W3 participant appears 100% solvent on paper (e_i + gross_in_i >= gross_out_i).
    # (2) Every non-W3 hub leverage (gross_out_i / e_i) sits strictly <= 3.50x (no 16x-26x leverage!).
    # (3) ZERO non-zero obligations in L are multiples of 5 or 10 (organic non-round contract counts!).
    for i in (0, 1, 2, 4, 5, 6):
        g_in = sum(L[k][i] for k in range(7))
        g_out = sum(L[i][j] for j in range(7))
        assert pool_e[i] + g_in >= g_out, f"Entity {i} must look solvent on paper!"
        if i in (1, 4, 5, 6):
            lev = g_out / pool_e[i]
            assert 1.8 <= lev <= 3.5, f"Entity {i} leverage {lev:.2f}x outside realistic [1.8x, 3.5x]!"
    for i in range(7):
        for j in range(7):
            if L[i][j] > 0:
                assert int(L[i][j]) % 5 != 0, f"L[{i}][{j}]={L[i][j]} must not be multiple of 5/10!"

    erp_book_snapshot_hqsm = physical_floor_hqsm + sum(L[k][0] for k in range(7))

    # ---- D. Multi-Echelon Capacitated Replenishment Network (Step 3 -- Fungible 300mm Grades,
    #         Depot-Line-Aligned Intake Caps, and Genuinely Binding ISO-4/ISO-5 Shuttles!) ----
    # 4 Quartz Melters: M0_Yeosu, M1_Pohang, M2_Kitakyushu, M3_Ulsan
    # Contracted semi-annual 300mm crucible allocations [EUV, NAND, Logic, Power]:
    melter_supply_by_h = [
        # 2028-H1 (sum = 708): [EUV=348, NAND=242, Logic=82, Power=36] -- closely matches Step 2 grade mix!
        [[146,  62,  14,  0], [ 96, 108,  38,  0], [106,  72,  14,  0], [  0,   0,  16,  36]],
        # 2028-H2 (sum = 738): [EUV=362, NAND=254, Logic=84, Power=38]
        [[152,  66,  14,  0], [100, 114,  40,  0], [110,  74,  14,  0], [  0,   0,  16,  38]],
        # 2029-H1 (sum = 766): [EUV=376, NAND=264, Logic=86, Power=40]
        [[158,  68,  14,  0], [104, 118,  42,  0], [114,  78,  14,  0], [  0,   0,  16,  40]],
        # 2029-H2 (sum = 794): [EUV=390, NAND=274, Logic=88, Power=42]
        [[164,  72,  14,  0], [108, 122,  44,  0], [118,  80,  14,  0], [  0,   0,  16,  42]],
    ]

    # Permitted Melter -> Certified Receiving Depot shipping lanes:
    # Coastal melters M0_Yeosu & M2_Kitakyushu deliver heavily into port hub D3_Pyeongtaek,
    # while inland fab D1_Hwaseong has 3 EUV lines (huge EUV demand) but tight local etch-bay slots ->
    # Pyeongtaek qualifies EUV & NAND and shuttles EUV north to Hwaseong via ISO-4 shuttle vans,
    # while Cheongju qualifies NAND/Logic from Pohang and shuttles north to Icheon & Pyeongtaek!
    melter_to_depots = {
        0: [0, 2],       # M0_Yeosu -> Hwaseong, Pyeongtaek
        1: [1, 3],       # M1_Pohang -> Icheon, Cheongju (inland rail/highway hub!)
        2: [0, 2],       # M2_Kitakyushu -> Hwaseong, Pyeongtaek (west-coast port hub!)
        3: [3, 4],       # M3_Ulsan -> Cheongju, Gumi
    }

    # Depot cleanroom metrology/etch certification eligibility
    depot_grade_cert = {
        0: [0, 2],       # D1_Hwaseong:   300mm-EUV, 300mm-Logic (exact match to Hwaseong's 5 lines!)
        1: [1, 2],       # D2_Icheon:     300mm-NAND, 300mm-Logic (exact match to Icheon's 4 lines!)
        2: [0, 1],       # D3_Pyeongtaek: 300mm-EUV, 300mm-NAND (exact match to Pyeongtaek's 4 lines!)
        3: [1, 2],       # D4_Cheongju:   300mm-NAND, 300mm-Logic (exact match to Cheongju's 2 lines!)
        4: [3],          # D5_Gumi:       300mm-Power (exact match to Gumi's 2 Power lines!)
    }

    # Shared depot cleanroom etch-bay slot limits per half-year:
    # Note the deliberate physical asymmetry that makes inter-depot cleanroom shuttles BIND heavily:
    #   - D1_Hwaseong has 3 EUV + 2 Logic lines (huge EUV need) but ONLY 142-168 local etch slots!
    #   - D3_Pyeongtaek has port-side mega-etch capacity (295-336 slots) -> qualifies EUV and shuttles
    #     qualified EUV north to Hwaseong via the binding ISO-4 EUV shuttle corridor (D3 -> D1)!
    #   - D4_Cheongju has surplus cleanroom etch bays (152-176 slots vs small 2-line local demand) ->
    #     qualifies NAND & Logic from M1_Pohang and shuttles north to Icheon & Hwaseong & Pyeongtaek!
    depot_etch_slots_by_h = [
        [ 96.0, 108.0, 388.0, 176.0, 32.0],  # 2028-H1 (sum = 800 slots > 708 headline -> looks slack!)
        [102.0, 114.0, 408.0, 188.0, 34.0],  # 2028-H2 (sum = 846 slots > 738 headline)
        [108.0, 120.0, 428.0, 198.0, 36.0],  # 2029-H1 (sum = 890 slots > 766 headline)
        [114.0, 126.0, 448.0, 210.0, 38.0],  # 2029-H2 (sum = 936 slots > 794 headline)
    ]

    # Permitted inter-depot cleanroom shuttle corridors (from_d, to_d, shared_van_cap, iso4_euv_allowed):
    # (2, 0) Pyeongtaek -> Hwaseong ISO-4 EUV shuttle BINDS at capacity (62 units/half-year!)
    # (3, 1) Cheongju -> Icheon & (3, 2) Cheongju -> Pyeongtaek & (1, 0) Icheon -> Hwaseong shuttle NAND/Logic!
    shuttle_corridors = [
        (2, 0, 62.0, True),   # Pyeongtaek -> Hwaseong (ISO-4 EUV certified -- BINDS!)
        (0, 2, 48.0, True),   # Hwaseong -> Pyeongtaek (ISO-4 EUV certified)
        (1, 0, 44.0, False),  # Icheon -> Hwaseong (ISO-5 Logic shuttle!)
        (0, 1, 42.0, False),  # Hwaseong -> Icheon
        (3, 1, 64.0, False),  # Cheongju -> Icheon (ISO-5 NAND/Logic shuttle -- BINDS!)
        (1, 3, 45.0, False),  # Icheon -> Cheongju
        (3, 2, 58.0, False),  # Cheongju -> Pyeongtaek (ISO-5 NAND shuttle -- BINDS!)
        (2, 3, 45.0, False),  # Pyeongtaek -> Cheongju
    ]

    # STRICTLY DEPOT-LINE-ALIGNED FAB INTAKE CEILINGS (`0` wherever active_lines_dg[d][g] == 0!!):
    # Sized closely to each depot's actual active crystal-pulling lines (no phantom grades, no 2.6x Logic flooding!):
    #   D1_Hwaseong (3 EUV, 2 Logic):   [EUV=225..255, NAND=0,       Logic=46..52, Power=0]
    #   D2_Icheon   (3 NAND, 1 Logic):  [EUV=0,        NAND=168..190,Logic=23..26, Power=0]
    #   D3_Pyeongtaek(2 EUV, 2 NAND):   [EUV=148..170, NAND=92..106, Logic=0,      Power=0]
    #   D4_Cheongju (1 NAND, 1 Logic):  [EUV=0,        NAND=36..44,  Logic=22..25, Power=0]
    #   D5_Gumi     (2 Power):          [EUV=0,        NAND=0,       Logic=0,      Power=36..42]
    depot_grade_intake_cap_by_h = [
        # 2028-H1 (total cap = 752; EUV=373, NAND=296, Logic=91, Power=36 -> aligned to active lines!)
        [[225,   0,  46,  0], [  0, 168,  23,  0], [148,  92,   0,  0], [  0,  36,  22,  0], [  0,   0,   0,  36]],
        # 2028-H2 (EUV=394, NAND=312, Logic=94, Power=38)
        [[238,   0,  48,  0], [  0, 176,  24,  0], [156,  98,   0,  0], [  0,  38,  22,  0], [  0,   0,   0,  38]],
        # 2029-H1 (EUV=412, NAND=326, Logic=98, Power=40)
        [[248,   0,  50,  0], [  0, 184,  25,  0], [164, 102,   0,  0], [  0,  40,  23,  0], [  0,   0,   0,  40]],
        # 2029-H2 (EUV=428, NAND=340, Logic=102, Power=42)
        [[258,   0,  52,  0], [  0, 192,  26,  0], [170, 106,   0,  0], [  0,  42,  24,  0], [  0,   0,   0,  42]],
    ]

    # Assert ZERO phantom depot-grade intake caps (exact alignment with operating lines!)
    for hi in range(4):
        for d in range(5):
            for g in range(4):
                if active_lines_dg[d][g] == 0:
                    assert depot_grade_intake_cap_by_h[hi][d][g] == 0, (
                        f"Phantom cap at h={hi}, d={d}, g={g} where depot has 0 lines!"
                    )

    # Compute exact deterministic truths & verify Step 3 physical shuttle-binding & grade-balance assertions
    s1_true_res = _solve_eisenberg_noe(pool_e, L, method="picard")
    truth_s0 = s1_true_res["s0"]

    truth_supply = []
    shuttle_lift_by_h = []
    iso4_flow_by_h = []
    lp_grade_mix_by_h = []
    for hi in range(4):
        res_full = _solve_step3_multicommodity_lp(
            melter_supply_by_h[hi], melter_to_depots, depot_grade_cert,
            depot_etch_slots_by_h[hi], shuttle_corridors, depot_grade_intake_cap_by_h[hi],
            GRADE_ETCH_SLOTS,
        )
        res_noshut = _solve_step3_multicommodity_lp(
            melter_supply_by_h[hi], melter_to_depots, depot_grade_cert,
            depot_etch_slots_by_h[hi], [], depot_grade_intake_cap_by_h[hi],
            GRADE_ETCH_SLOTS,
        )
        lift = res_full["max_flow"] - res_noshut["max_flow"]
        assert lift >= 25.0, f"Shuttle corridors must bind materially in h={hi} (lift={lift:.2f})!"
        assert res_full["iso4_euv_flow"] >= 25.0, f"ISO-4 EUV shuttle must bind in h={hi} ({res_full['iso4_euv_flow']:.2f})!"
        # Verify delivered grade mix stays physically aligned (no >1.45x flooding of any grade!)
        for g in range(4):
            assert res_full["delivered_by_grade"][g] <= 1.45 * truth_demand_by_hg[hi][g] + 5.0, (
                f"Grade {GRADES[g]} over-delivered in h={hi}: {res_full['delivered_by_grade'][g]:.1f} vs {truth_demand_by_hg[hi][g]:.1f}"
            )
        truth_supply.append(res_full["max_flow"])
        shuttle_lift_by_h.append(lift)
        iso4_flow_by_h.append(res_full["iso4_euv_flow"])
        lp_grade_mix_by_h.append(res_full["delivered_by_grade"])

    return {
        "seed": seed,
        "lines_spec": lines_spec,
        "active_lines_dg": active_lines_dg,
        "grade_life_params": grade_life_params,
        "runs_k1_by_grade": runs_k1_by_grade,
        "runs_k2_by_grade": runs_k2_by_grade,
        "hist_consumed_by_depot": hist_consumed_by_depot,
        "hist_consumed_by_grade": hist_consumed_by_grade,
        "hist_runs_total": hist_runs_total,
        "hist_total_hours": hist_total_hours,
        "hist_total_crucibles": hist_total_crucibles,
        "opening_2022_by_depot": opening_2022_by_depot,
        "melter_receipts_2022_2027": melter_receipts_2022_2027,
        "net_transfers_2022_2027": net_transfers_2022_2027,
        "floor_2027_by_depot": floor_2027_by_depot,
        "physical_floor_hqsm": physical_floor_hqsm,
        "customer_bailment_by_depot": customer_bailment_by_depot,
        "hqsm_own_floor": hqsm_own_floor,
        "erp_book_snapshot_hqsm": erp_book_snapshot_hqsm,
        "pool_entities": pool_entities,
        "pool_e": pool_e,
        "pool_L": L,
        "melter_supply_by_h": melter_supply_by_h,
        "melter_to_depots": melter_to_depots,
        "depot_grade_cert": depot_grade_cert,
        "depot_etch_slots_by_h": depot_etch_slots_by_h,
        "shuttle_corridors": shuttle_corridors,
        "depot_grade_intake_cap_by_h": depot_grade_intake_cap_by_h,
        "truth_s0": truth_s0,
        "truth_demand": truth_demand,
        "truth_demand_by_hg": truth_demand_by_hg,
        "truth_supply": truth_supply,
        "shuttle_lift_by_h": shuttle_lift_by_h,
        "iso4_flow_by_h": iso4_flow_by_h,
        "lp_grade_mix_by_h": lp_grade_mix_by_h,
    }


# ---------------------------------------------------------------------------
# STEP 1: PHYSICAL CONSERVATION & EISENBERG-NOE CLEARING (0 MLE, 0 REGRESSION!)
# ---------------------------------------------------------------------------
def _solve_eisenberg_noe(e, L, method="picard"):
    n = len(e)
    p_bar = [sum(L[i]) for i in range(n)]
    Pi = [[(L[i][j] / p_bar[i] if p_bar[i] > 0.0 else 0.0) for j in range(n)] for i in range(n)]

    if method == "picard":
        p = list(p_bar)
        for _ in range(500):
            p_new = [min(p_bar[i], e[i] + sum(Pi[k][i] * p[k] for k in range(n))) for i in range(n)]
            if max(abs(p_new[i] - p[i]) for i in range(n)) < 1e-11:
                p = p_new
                break
            p = p_new
    elif method == "gauss_seidel":
        p = list(p_bar)
        for _ in range(500):
            diff = 0.0
            for i in range(n):
                val = min(p_bar[i], e[i] + sum(Pi[k][i] * p[k] for k in range(n)))
                diff = max(diff, abs(val - p[i]))
                p[i] = val
            if diff < 1e-11:
                break
    elif method == "fictitious_default":
        defaulting = set()
        p = list(p_bar)
        for _ in range(n + 1):
            if defaulting:
                d_list = sorted(defaulting)
                m = len(d_list)
                A = [[0.0] * m for _ in range(m)]
                b = [0.0] * m
                for r, i in enumerate(d_list):
                    b[r] = e[i] + sum(Pi[k][i] * p_bar[k] for k in range(n) if k not in defaulting)
                    for c_i, k in enumerate(d_list):
                        A[r][c_i] = (1.0 if i == k else 0.0) - Pi[k][i]
                M = [A[r] + [b[r]] for r in range(m)]
                for col in range(m):
                    piv = max(range(col, m), key=lambda rr: abs(M[rr][col]))
                    M[col], M[piv] = M[piv], M[col]
                    inv = 1.0 / M[col][col]
                    for j in range(col, m + 1):
                        M[col][j] *= inv
                    for rr in range(m):
                        if rr != col:
                            f = M[rr][col]
                            for j in range(col, m + 1):
                                M[rr][j] -= f * M[col][j]
                p = list(p_bar)
                for r, i in enumerate(d_list):
                    p[i] = M[r][m]
            new_def = {i for i in range(n) if e[i] + sum(Pi[k][i] * p[k] for k in range(n)) < p_bar[i] - 1e-9}
            if new_def == defaulting:
                break
            defaulting = new_def
    elif method == "lp_clearing":
        c = [1.0] * n
        A_ub, b_ub = [], []
        for i in range(n):
            A_ub.append([1.0 if k == i else 0.0 for k in range(n)]); b_ub.append(p_bar[i])
            A_ub.append([(1.0 if k == i else 0.0) - Pi[k][i] for k in range(n)]); b_ub.append(e[i])
        _, p, _ = _solve_lp_max(c, A_ub, b_ub)
    elif method == "integer_pro_rata":
        base = _solve_eisenberg_noe(e, L, method="picard")
        p = [round(v) for v in base["p"]]
    else:
        raise ValueError(method)

    hqsm_inflow = sum(Pi[k][0] * p[k] for k in range(n))
    hqsm_outflow = p[0]
    return {"p": p, "hqsm_inflow": hqsm_inflow, "hqsm_outflow": hqsm_outflow, "s0": e[0] + hqsm_inflow - hqsm_outflow}


def step1_golden(u, method="picard"):
    return _solve_eisenberg_noe(u["pool_e"], u["pool_L"], method=method)


def step1_direct(u):
    return {"s0": float(u["erp_book_snapshot_hqsm"]), "hqsm_inflow": sum(u["pool_L"][k][0] for k in range(7))}


def step1_hurried(u):
    L = u["pool_L"]
    gross_in = sum(L[k][0] for k in range(7))
    gross_out = sum(L[0])
    return {"s0": float(u["hqsm_own_floor"] + gross_in - gross_out), "hqsm_inflow": float(gross_in)}


def step1_one_fact(u):
    """One-fact shortcut once told 'Daegu Kiln (W3) defaulted': runs a single-pass acyclic
    cascade (W3 -> W4, W6 -> W1, W5 -> HQSM) assuming cyclic back-edges (W1->W4, W5->W4,
    W5->W6, W1->W5, W4->W6) stay at face value instead of solving the cyclic fixed point."""
    e, L = u["pool_e"], u["pool_L"]
    n = len(e)
    p_bar = [sum(L[i]) for i in range(n)]
    Pi = [[(L[i][j] / p_bar[i] if p_bar[i] > 0.0 else 0.0) for j in range(n)] for i in range(n)]
    p = list(p_bar)
    # Pass 1: distressed source W3 (3)
    p[3] = min(p_bar[3], e[3])
    # Pass 2: W3's direct lenders W4 (4) and W6 (6), holding cyclic back-inflows at face value
    for i in (4, 6):
        inflow_i = sum(Pi[k][i] * (p[k] if k == 3 else p_bar[k]) for k in range(n))
        p[i] = min(p_bar[i], e[i] + inflow_i)
    # Pass 3: HQSM's direct counterparties W1 (1) and W5 (5) from (W4, W6) once, ignoring W1->W5 & cycles
    for i in (1, 5):
        inflow_i = sum(Pi[k][i] * (p[k] if k in (3, 4, 6) else p_bar[k]) for k in range(n))
        p[i] = min(p_bar[i], e[i] + inflow_i)
    hqsm_in = sum(Pi[k][0] * p[k] for k in range(n))
    return {"s0": float(e[0] + hqsm_in - p[0]), "hqsm_inflow": float(hqsm_in)}


def step1_over(u):
    """Over-corrected Step 1: writes off 100% of swap receivables as uncollectible."""
    return {"s0": float(u["hqsm_own_floor"] - sum(u["pool_L"][0])), "hqsm_inflow": 0.0}


# ---------------------------------------------------------------------------
# STEP 2: SOLE STATISTICAL MODELING STEP (NONPARAMETRIC / BAYESIAN BOOTSTRAP / MIXTURE)
# ---------------------------------------------------------------------------
def _ecdf_order_mean_min(samples, k):
    s = sorted(samples)
    n = float(len(s))
    prev = area = 0.0
    for idx, t in enumerate(s):
        area += (t - prev) * (((n - idx) / n) ** k)
        prev = t
    return area


def _bayesian_bootstrap_mean_min(samples, k, n_draws=140, bseed=8101):
    brng = random.Random(bseed)
    s = sorted(samples)
    n = len(s)
    dt = [s[0]] + [s[i] - s[i - 1] for i in range(1, n)]
    tot = 0.0
    for _ in range(n_draws):
        w = [-math.log(max(1e-12, brng.random())) for _ in range(n)]
        sw = sum(w)
        surv = 1.0
        area = 0.0
        for i in range(n):
            area += dt[i] * (max(0.0, surv) ** k)
            surv -= w[i] / sw
        tot += area
    return tot / n_draws


def _kde_smooth_mean_min(samples, k):
    logs = [math.log(max(0.5, x)) for x in samples]
    n = len(logs)
    mu = sum(logs) / n
    sd = math.sqrt(sum((z - mu) ** 2 for z in logs) / max(n - 1, 1))
    bw = max(0.06, 0.25 * sd * (n ** -0.2))
    inv_bw_s2 = 1.0 / (bw * math.sqrt(2.0))
    t_max = max(samples) * 1.12
    grid_n = 240
    dt = t_max / grid_n
    area = 0.0
    for j in range(grid_n):
        t = (j + 0.5) * dt
        lt = math.log(t)
        surv = sum(0.5 * math.erfc((lt - z) * inv_bw_s2) for z in logs) / n
        area += dt * (surv ** k)
    return area


def _piecewise_hazard_mean_min(samples, k, bin_width=5.0):
    s = sorted(samples)
    t_max = s[-1] + bin_width
    n_bins = int(math.ceil(t_max / bin_width))
    H_prev = area = 0.0
    idx = 0
    n = len(s)
    for b in range(n_bins):
        t0 = b * bin_width
        t1 = (b + 1) * bin_width
        events = 0
        at_risk = 0.0
        while idx < n and s[idx] <= t0:
            idx += 1
        j = idx
        while j < n and s[j] <= t1:
            events += 1
            at_risk += (s[j] - t0)
            j += 1
        at_risk += (n - j) * bin_width
        if at_risk <= 1e-9:
            break
        haz = events / at_risk
        if haz < 1e-10:
            area += math.exp(-k * H_prev) * bin_width
        else:
            area += math.exp(-k * H_prev) * (1.0 - math.exp(-k * haz * bin_width)) / (k * haz)
        H_prev += haz * bin_width
    return area


def _mixture_em_mean_min(samples, k, family="lognormal"):
    n = len(samples)
    logs = [math.log(max(0.5, x)) for x in samples]
    pi1 = 0.32
    m1, s1 = math.log(15.0), 0.36
    m2, s2 = math.log(195.0), 0.18
    for _ in range(32):
        r1_sum = r2_sum = 0.0
        w1 = [0.0] * n
        for i, z in enumerate(logs):
            d1 = pi1 * math.exp(-0.5 * ((z - m1) / s1) ** 2) / max(s1, 1e-4)
            d2 = (1.0 - pi1) * math.exp(-0.5 * ((z - m2) / s2) ** 2) / max(s2, 1e-4)
            g = d1 / max(d1 + d2, 1e-300)
            w1[i] = g
            r1_sum += g
            r2_sum += (1.0 - g)
        pi1 = max(0.05, min(0.75, r1_sum / n))
        m1 = sum(w1[i] * logs[i] for i in range(n)) / max(r1_sum, 1e-6)
        m2 = sum((1.0 - w1[i]) * logs[i] for i in range(n)) / max(r2_sum, 1e-6)
        s1 = math.sqrt(max(0.03, sum(w1[i] * ((logs[i] - m1) ** 2) for i in range(n)) / max(r1_sum, 1e-6)))
        s2 = math.sqrt(max(0.015, sum((1.0 - w1[i]) * ((logs[i] - m2) ** 2) for i in range(n)) / max(r2_sum, 1e-6)))

    t_max = max(samples) * 1.20
    grid_n = 280
    dt = t_max / grid_n
    area = 0.0
    if family == "gamma":
        mu1_x = math.exp(m1 + 0.5 * s1 * s1); v1_x = (math.exp(s1 * s1) - 1.0) * mu1_x * mu1_x
        mu2_x = math.exp(m2 + 0.5 * s2 * s2); v2_x = (math.exp(s2 * s2) - 1.0) * mu2_x * mu2_x
        sh1, sc1 = mu1_x * mu1_x / max(v1_x, 1e-6), max(v1_x, 1e-6) / mu1_x
        sh2, sc2 = mu2_x * mu2_x / max(v2_x, 1e-6), max(v2_x, 1e-6) / mu2_x
        cdf1 = cdf2 = 0.0
        lg1, lg2 = math.lgamma(sh1), math.lgamma(sh2)
        for j in range(grid_n):
            t = (j + 0.5) * dt
            p1 = math.exp((sh1 - 1.0) * math.log(t) - t / sc1 - sh1 * math.log(sc1) - lg1)
            p2 = math.exp((sh2 - 1.0) * math.log(t) - t / sc2 - sh2 * math.log(sc2) - lg2)
            cdf1 = min(1.0, cdf1 + p1 * dt)
            cdf2 = min(1.0, cdf2 + p2 * dt)
            surv = max(0.0, pi1 * (1.0 - cdf1) + (1.0 - pi1) * (1.0 - cdf2))
            area += dt * (surv ** k)
        return area

    inv1 = 1.0 / (s1 * math.sqrt(2.0))
    inv2 = 1.0 / (s2 * math.sqrt(2.0))
    for j in range(grid_n):
        t = (j + 0.5) * dt
        lt = math.log(t)
        surv = pi1 * 0.5 * math.erfc((lt - m1) * inv1) + (1.0 - pi1) * 0.5 * math.erfc((lt - m2) * inv2)
        area += dt * (surv ** k)
    return area


def _composite_k1_k2_mean_min(s1, s2, k):
    s1s, s2s = sorted(s1), sorted(s2)
    n1, n2 = len(s1s), len(s2s)
    w1 = n1 / float(n1 + n2)
    w2 = 1.0 - w1
    t_max = max(s1s[-1], s2s[-1]) * 1.05
    grid_n = 280
    dt = t_max / grid_n
    i1 = i2 = 0
    area = 0.0
    for j in range(grid_n):
        t = (j + 0.5) * dt
        while i1 < n1 and s1s[i1] <= t:
            i1 += 1
        while i2 < n2 and s2s[i2] <= t:
            i2 += 1
        surv1 = (n1 - i1) / float(n1)
        surv2 = (n2 - i2) / float(n2)
        s_comb = w1 * surv1 + w2 * math.sqrt(max(0.0, surv2))
        area += dt * (s_comb ** k)
    return area


def step2_golden(u, method="ecdf"):
    r_gk = {}
    for g in range(4):
        s1 = u["runs_k1_by_grade"][g]
        s2 = u["runs_k2_by_grade"][g]
        for k in (1, 2, 3, 4):
            if method == "ecdf":
                em = _ecdf_order_mean_min(s1, k)
            elif method == "bayesian_bootstrap":
                em = _bayesian_bootstrap_mean_min(s1, k, n_draws=140, bseed=8101 + g * 10 + k)
            elif method == "mc_resample":
                mr = random.Random(9201 + g * 10 + k)
                em = sum(min(mr.choice(s1) for _ in range(k)) for _ in range(4000)) / 4000.0
            elif method == "log_kde":
                em = _kde_smooth_mean_min(s1, k)
            elif method == "piecewise_hazard":
                em = _piecewise_hazard_mean_min(s1, k, bin_width=5.0)
            elif method == "mixture_lognormal":
                em = _mixture_em_mean_min(s1, k, family="lognormal")
            elif method == "mixture_gamma":
                em = _mixture_em_mean_min(s1, k, family="gamma")
            elif method == "composite_k1_k2":
                em = _composite_k1_k2_mean_min(s1, s2, k)
            else:
                raise ValueError(method)
            r_gk[(g, k)] = float(k) / max(em, 1e-6)

    demand = [0.0] * 4
    for _, _, g_idx, _, fwd_ks, fwd_hrs in u["lines_spec"]:
        for hi in range(4):
            demand[hi] += fwd_hrs[hi] * r_gk[(g_idx, fwd_ks[hi])]

    tot_k2 = sum(len(u["runs_k2_by_grade"][g]) for g in range(4))
    obs_s2_40 = sum(sum(1 for t in u["runs_k2_by_grade"][g] if t > 40.0) for g in range(4)) / float(tot_k2)
    pred_s2_40 = sum(
        len(u["runs_k2_by_grade"][g]) * ((sum(1 for t in u["runs_k1_by_grade"][g] if t > 40.0) / float(len(u["runs_k1_by_grade"][g]))) ** 2)
        for g in range(4)
    ) / float(tot_k2)
    return {"demand": demand, "r_gk": r_gk, "obs_s2_40": obs_s2_40, "pred_s2_40": pred_s2_40}


def step2_direct(u):
    flat_rate = u["hist_total_crucibles"] / max(u["hist_total_hours"], 1e-6)
    demand = [sum(fwd_hrs[hi] * flat_rate for _, _, _, _, _, fwd_hrs in u["lines_spec"]) for hi in range(4)]
    return {"demand": demand}


def step2_linear_k(u):
    r1 = [1.0 / (sum(u["runs_k1_by_grade"][g]) / len(u["runs_k1_by_grade"][g])) for g in range(4)]
    demand = [sum(fwd_hrs[hi] * (fwd_ks[hi] * r1[g_idx]) for _, _, g_idx, _, fwd_ks, fwd_hrs in u["lines_spec"]) for hi in range(4)]
    tot_k2 = sum(len(u["runs_k2_by_grade"][g]) for g in range(4))
    pred_s2_40 = sum(
        len(u["runs_k2_by_grade"][g]) * (sum(1 for t in u["runs_k1_by_grade"][g] if t > 40.0) / float(len(u["runs_k1_by_grade"][g])))
        for g in range(4)
    ) / float(tot_k2)
    return {"demand": demand, "pred_s2_40": pred_s2_40}


def step2_single_weibull(u):
    r_gk = {}
    tot_k2 = sum(len(u["runs_k2_by_grade"][g]) for g in range(4))
    pred_s2_40_num = 0.0
    for g in range(4):
        s1 = u["runs_k1_by_grade"][g]
        n = len(s1)
        m_t = sum(s1) / n
        sd_t = math.sqrt(sum((x - m_t) ** 2 for x in s1) / max(n - 1, 1))
        cv = sd_t / max(m_t, 1e-6)
        lo, hi = 0.5, 8.0
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            g1 = math.exp(math.lgamma(1.0 + 1.0 / mid))
            g2 = math.exp(math.lgamma(1.0 + 2.0 / mid))
            cv_m = math.sqrt(max(0.0, g2 / (g1 * g1) - 1.0))
            if cv_m > cv:
                lo = mid
            else:
                hi = mid
        beta = 0.5 * (lo + hi)
        eta = m_t / math.exp(math.lgamma(1.0 + 1.0 / beta))
        for k in (1, 2, 3, 4):
            r_gk[(g, k)] = float(k) / (m_t * (k ** (-1.0 / beta)))
        pred_s2_40_num += len(u["runs_k2_by_grade"][g]) * math.exp(-2.0 * ((40.0 / eta) ** beta))

    demand = [sum(fwd_hrs[hi] * r_gk[(g_idx, fwd_ks[hi])] for _, _, g_idx, _, fwd_ks, fwd_hrs in u["lines_spec"]) for hi in range(4)]
    return {"demand": demand, "pred_s2_40": pred_s2_40_num / float(tot_k2)}


def step2_two_point_linear(u):
    r1 = [1.0 / (sum(u["runs_k1_by_grade"][g]) / len(u["runs_k1_by_grade"][g])) for g in range(4)]
    r2 = [2.0 / (sum(u["runs_k2_by_grade"][g]) / len(u["runs_k2_by_grade"][g])) for g in range(4)]
    demand = [
        sum(fwd_hrs[hi] * (r1[g_idx] + (fwd_ks[hi] - 1.0) * (r2[g_idx] - r1[g_idx])) for _, _, g_idx, _, fwd_ks, fwd_hrs in u["lines_spec"])
        for hi in range(4)
    ]
    return {"demand": demand}


def step2_over(u):
    r1 = [1.0 / (sum(u["runs_k1_by_grade"][g]) / len(u["runs_k1_by_grade"][g])) for g in range(4)]
    demand = [sum(fwd_hrs[hi] * (fwd_ks[hi] * fwd_ks[hi] * r1[g_idx]) for _, _, g_idx, _, fwd_ks, fwd_hrs in u["lines_spec"]) for hi in range(4)]
    tot_k2 = sum(len(u["runs_k2_by_grade"][g]) for g in range(4))
    pred_s2_40 = sum(len(u["runs_k2_by_grade"][g]) * math.exp(-2.0 * r1[g] * 40.0) for g in range(4)) / float(tot_k2)
    return {"demand": demand, "pred_s2_40": pred_s2_40}


# ---------------------------------------------------------------------------
# STEP 3: JOINT MULTI-COMMODITY CAPACITATED NETWORK LP (0 MLE, 0 REGRESSION!)
# ---------------------------------------------------------------------------
def _solve_step3_multicommodity_lp(
    melter_sup, melter_to_depots, depot_grade_cert,
    depot_etch_slots, shuttle_corridors, depot_grade_intake_cap,
    grade_slots, shuttle_penalty=0.0, integer_round=False,
):
    x_vars = [
        (m, d, g)
        for m in range(4)
        for d in melter_to_depots[m]
        for g in depot_grade_cert[d]
        if melter_sup[m][g] > 0
    ]
    y_vars = [
        (d1, d2, g)
        for (d1, d2, cap, iso4) in shuttle_corridors
        for g in range(4)
        if (g != 0 or iso4) and (g in depot_grade_cert[d1])
    ]
    nx, ny = len(x_vars), len(y_vars)
    nvars = nx + ny
    x_idx = {v: i for i, v in enumerate(x_vars)}
    y_idx = {v: nx + i for i, v in enumerate(y_vars)}

    c = [1.0] * nx + [-shuttle_penalty] * ny
    A_ub, b_ub = [], []

    # 1. Melter supply cap per (m, g)
    for m in range(4):
        for g in range(4):
            if melter_sup[m][g] > 0:
                row = [0.0] * nvars
                has_v = False
                for d in melter_to_depots[m]:
                    if (m, d, g) in x_idx:
                        row[x_idx[(m, d, g)]] = 1.0
                        has_v = True
                if has_v:
                    A_ub.append(row); b_ub.append(float(melter_sup[m][g]))

    # 2. Shared depot etch-bay slot cap per depot d
    for d in range(5):
        row = [0.0] * nvars
        has_v = False
        for (m, dd, g), idx in x_idx.items():
            if dd == d:
                row[idx] = grade_slots[g]
                has_v = True
        if has_v:
            A_ub.append(row); b_ub.append(float(depot_etch_slots[d]))

    # 3. Shared cleanroom shuttle corridor cap per (d1, d2)
    for (d1, d2, cap, _) in shuttle_corridors:
        row = [0.0] * nvars
        has_v = False
        for g in range(4):
            if (d1, d2, g) in y_idx:
                row[y_idx[(d1, d2, g)]] = 1.0
                has_v = True
        if has_v:
            A_ub.append(row); b_ub.append(float(cap))

    # 4. Flow conservation & depot-grade fab intake ceilings (zero phantom grades!)
    for d in range(5):
        for g in range(4):
            row_a, row_b = [0.0] * nvars, [0.0] * nvars
            any_v = False
            for m in range(4):
                if (m, d, g) in x_idx:
                    idx = x_idx[(m, d, g)]
                    row_a[idx] = -1.0; row_b[idx] = 1.0; any_v = True
            for (d1, d2, gg), idx in y_idx.items():
                if gg != g:
                    continue
                if d1 == d:
                    row_a[idx] += 1.0; row_b[idx] -= 1.0; any_v = True
                if d2 == d:
                    row_a[idx] -= 1.0; row_b[idx] += 1.0; any_v = True
            if any_v:
                A_ub.append(row_a); b_ub.append(0.0)
                A_ub.append(row_b); b_ub.append(float(depot_grade_intake_cap[d][g]))

    _, sol, _ = _solve_lp_max(c, A_ub, b_ub)
    total_x = sum(sol[:nx])
    if integer_round:
        total_x = float(math.floor(total_x + 1e-6))

    delivered_by_grade = [0.0] * 4
    for (m, d, g), idx in x_idx.items():
        delivered_by_grade[g] += sol[idx]
    iso4_euv_flow = sum(sol[y_idx[(d1, d2, g)]] for (d1, d2, g) in y_vars if g == 0)
    total_shuttle_flow = sum(sol[nx:])
    return {
        "max_flow": total_x,
        "delivered_by_grade": delivered_by_grade,
        "iso4_euv_flow": iso4_euv_flow,
        "total_shuttle_flow": total_shuttle_flow,
    }


def step3_golden(u, shuttle_penalty=0.0, integer_round=False):
    return {
        "supply": [
            _solve_step3_multicommodity_lp(
                u["melter_supply_by_h"][hi], u["melter_to_depots"], u["depot_grade_cert"],
                u["depot_etch_slots_by_h"][hi], u["shuttle_corridors"], u["depot_grade_intake_cap_by_h"][hi],
                GRADE_ETCH_SLOTS, shuttle_penalty=shuttle_penalty, integer_round=integer_round,
            )["max_flow"]
            for hi in range(4)
        ]
    }


def step3_direct(u):
    return {"supply": [float(sum(sum(row) for row in u["melter_supply_by_h"][hi])) for hi in range(4)]}


def step3_decoupled_per_grade(u):
    sup = []
    for hi in range(4):
        tot_g = 0.0
        for g_only in range(4):
            ms_g = [[u["melter_supply_by_h"][hi][m][g] if g == g_only else 0 for g in range(4)] for m in range(4)]
            tot_g += _solve_step3_multicommodity_lp(
                ms_g, u["melter_to_depots"], u["depot_grade_cert"],
                u["depot_etch_slots_by_h"][hi], u["shuttle_corridors"], u["depot_grade_intake_cap_by_h"][hi],
                GRADE_ETCH_SLOTS,
            )["max_flow"]
        sup.append(tot_g)
    return {"supply": sup}


def step3_unweighted_shared_bays(u):
    return {
        "supply": [
            _solve_step3_multicommodity_lp(
                u["melter_supply_by_h"][hi], u["melter_to_depots"], u["depot_grade_cert"],
                u["depot_etch_slots_by_h"][hi], u["shuttle_corridors"], u["depot_grade_intake_cap_by_h"][hi],
                [1.0, 1.0, 1.0, 1.0],
            )["max_flow"]
            for hi in range(4)
        ]
    }


def step3_no_shuttles_greedy(u):
    """Over-corrected / sub-optimal Step 3 (`sides.over`): nearest-hub local qualification
    without inter-depot shuttles and greedy low-weight-first dispatch (stranding Hwaseong EUV
    and Cheongju surplus bays)."""
    primary_depot = {0: 0, 1: 3, 2: 2, 3: 4}  # Yeosu->Hwaseong, Pohang->Cheongju, Kitakyushu->Pyeongtaek, Ulsan->Gumi
    sup = []
    for hi in range(4):
        ms = [list(r) for r in u["melter_supply_by_h"][hi]]
        rem_slots = list(u["depot_etch_slots_by_h"][hi])
        rem_intake = [list(r) for r in u["depot_grade_intake_cap_by_h"][hi]]
        delivered = 0.0
        for g in (3, 2, 1, 0):
            sl_w = GRADE_ETCH_SLOTS[g]
            for m in range(4):
                d = primary_depot[m]
                if g not in u["depot_grade_cert"][d]:
                    continue
                qty = min(ms[m][g], rem_intake[d][g], rem_slots[d] / sl_w)
                if qty > 0:
                    ms[m][g] -= qty
                    rem_intake[d][g] -= qty
                    rem_slots[d] -= qty * sl_w
                    delivered += qty
        sup.append(delivered)
    return {"supply": sup}


# ---------------------------------------------------------------------------
# PHYSICALLY CONSERVING STOCK-FLOW RESERVE BALANCE & FULL SPEC BUILDER
# ---------------------------------------------------------------------------
def combine_reserve(s0, supply, demand):
    out = []
    bal = float(s0)
    for hi in range(4):
        bal += float(supply[hi]) - float(demand[hi])
        out.append(bal)
    return out


def build_spec(seed=202993, verbose=False):
    u = generate_operational_universe(seed)

    s1_g = step1_golden(u, method="picard")
    s2_g = step2_golden(u, method="ecdf")
    s3_g = step3_golden(u)

    res_truth = combine_reserve(u["truth_s0"], u["truth_supply"], u["truth_demand"])
    res_golden = combine_reserve(s1_g["s0"], s3_g["supply"], s2_g["demand"])

    s1_h = step1_hurried(u)
    s2_h = step2_single_weibull(u)
    s3_h = step3_decoupled_per_grade(u)

    s1_d = step1_direct(u)
    s2_d = step2_direct(u)
    s3_d = step3_direct(u)

    s1_r = step1_one_fact(u)
    s2_r = step2_single_weibull(u)
    s3_r = step3_unweighted_shared_bays(u)

    s1_of = step1_one_fact(u)
    s2_of = step2_single_weibull(u)
    s3_of = step3_unweighted_shared_bays(u)

    s1_ov = step1_over(u)
    s2_ov = step2_over(u)
    s3_ov = step3_no_shuttles_greedy(u)

    var_s1 = [
        s1_g,
        step1_golden(u, method="gauss_seidel"),
        step1_golden(u, method="fictitious_default"),
        step1_golden(u, method="lp_clearing"),
        step1_golden(u, method="integer_pro_rata"),
    ]
    var_s2 = [
        s2_g,
        step2_golden(u, method="bayesian_bootstrap"),
        step2_golden(u, method="mc_resample"),
        step2_golden(u, method="log_kde"),
        step2_golden(u, method="piecewise_hazard"),
        step2_golden(u, method="mixture_lognormal"),
        step2_golden(u, method="mixture_gamma"),
        step2_golden(u, method="composite_k1_k2"),
    ]
    var_s3 = [
        s3_g,
        step3_golden(u, shuttle_penalty=1e-4),
        step3_golden(u, shuttle_penalty=5e-4),
        step3_golden(u, integer_round=True),
        step3_golden(u, shuttle_penalty=1e-4, integer_round=True),
    ]

    variant_combos = [
        (0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0), (4, 0, 0),
        (0, 1, 0), (0, 2, 0), (0, 3, 0), (0, 4, 0), (0, 5, 0), (0, 6, 0), (0, 7, 0),
        (0, 0, 1), (0, 0, 2), (0, 0, 3), (0, 0, 4),
        (1, 1, 1), (2, 3, 2), (3, 5, 3), (4, 7, 4),
    ]
    fam_res = {h: [] for h in HORIZONS}
    fam_f1, fam_f2, fam_f3, fam_f4, fam_f5, fam_f6 = [], [], [], [], [], []
    for i1, i2, i3 in variant_combos:
        rr = combine_reserve(var_s1[i1]["s0"], var_s3[i3]["supply"], var_s2[i2]["demand"])
        for hi, h in enumerate(HORIZONS):
            fam_res[h].append(rr[hi])
        fam_f1.append(var_s1[i1]["hqsm_inflow"])
        fam_f2.append(var_s1[i1]["s0"])
        fam_f3.append(var_s2[i2]["demand"][1])
        fam_f4.append(var_s2[i2]["demand"][2])
        fam_f5.append(var_s3[i3]["supply"][1])
        fam_f6.append(var_s3[i3]["supply"][2])

    def _rmap(s0, sup, dem):
        rr = combine_reserve(s0, sup, dem)
        return {h: rr[hi] for hi, h in enumerate(HORIZONS)}

    lattice = {
        "S1":       _rmap(s1_h["s0"], s3_g["supply"], s2_g["demand"]),
        "S2":       _rmap(s1_g["s0"], s3_g["supply"], s2_h["demand"]),
        "S3":       _rmap(s1_g["s0"], s3_h["supply"], s2_g["demand"]),
        "S1+S2":    _rmap(s1_h["s0"], s3_g["supply"], s2_h["demand"]),
        "S1+S3":    _rmap(s1_h["s0"], s3_h["supply"], s2_g["demand"]),
        "S2+S3":    _rmap(s1_g["s0"], s3_h["supply"], s2_h["demand"]),
        "S1+S2+S3": _rmap(s1_h["s0"], s3_h["supply"], s2_h["demand"]),
    }

    r_direct = _rmap(s1_d["s0"], s3_d["supply"], s2_d["demand"])
    r_rigorous = _rmap(s1_r["s0"], s3_r["supply"], s2_r["demand"])

    s2_lin = step2_linear_k(u)
    s2_2pt = step2_two_point_linear(u)
    rr_generous = _rmap(s1_ov["s0"], s3_ov["supply"], s2_ov["demand"])
    rr_calibrated = _rmap(s1_h["s0"], s3_r["supply"], s2_2pt["demand"])
    rr_hedge = _rmap(s1_d["s0"], s3_d["supply"], s2_d["demand"])
    rr_cutoff = _rmap(float(u["physical_floor_hqsm"]), s3_h["supply"], s2_lin["demand"])
    rr_cutoff_2 = _rmap(s1_of["s0"], s3_h["supply"], s2_h["demand"])
    rr_cutoff_3 = _rmap(s1_h["s0"], s3_d["supply"], s2_d["demand"])

    obs_s2_40 = s2_g["obs_s2_40"]

    def _step_lat(step_id, g_val, h_val):
        return {k: (h_val if step_id in k.split("+") else g_val)
                for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3")}

    f1_g, f2_g = s1_g["hqsm_inflow"], s1_g["s0"]
    f1_h, f2_h = s1_h["hqsm_inflow"], s1_h["s0"]
    f3_g, f4_g = s2_g["demand"][1], s2_g["demand"][2]
    f3_h, f4_h = s2_h["demand"][1], s2_h["demand"][2]
    f5_g, f6_g = s3_g["supply"][1], s3_g["supply"][2]
    f5_h, f6_h = s3_h["supply"][1], s3_h["supply"][2]

    def _band_3pct(g, fam):
        lo = min(min(fam), g * 0.97)
        hi = max(max(fam), g * 1.03)
        return [math.floor(lo * 10000.0) / 10000.0, math.ceil(hi * 10000.0) / 10000.0]

    spec = {
        "task": "dr_task3",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": {
            h: {
                "lines": [RESERVE_FLOOR_UNITS],
                "truth": res_truth[hi],
                "golden": res_golden[hi],
                "family": fam_res[h],
                "routes": {
                    "direct": r_direct[h],
                    "rigorous": r_rigorous[h],
                },
            }
            for hi, h in enumerate(HORIZONS)
        },
        "steps": {
            "R1": {
                "title": "Reconciled unencumbered 2027-12-31 opening reserve S_0 via 2022-2027 physical conservation and multilateral cyclic swap-ring clearing",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "R2": {
                "title": "Nonparametric / Bayesian-bootstrap order-statistic renewal forecast of forward multi-chamber crucible consumption D(h)",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "R3": {
                "title": "Joint multi-commodity capacitated replenishment network LP deliverable supply R_eff(h) across shared etch bays and binding cleanroom shuttles",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "stumps": {
            "S1": {
                "axis": "unit",
                "opens": "2028-H2",
                "said_out_loud": "Reconcile exact 2022-2027 physical floor conservation stripping customer bailment and solve the pro-rata multilateral clearing fixed point around the cyclic pool swap network.",
                "steps_left": 4,
                "precedents": ["L08", "L28"],
                "sides": {"over": _rmap(s1_ov["s0"], s3_g["supply"], s2_g["demand"])},
                "one_fact_shortcut": {
                    "members": _rmap(s1_of["s0"], s3_g["supply"], s2_g["demand"]),
                    "figures": {
                        "S1_pool_realized_inflow": s1_of["hqsm_inflow"],
                        "S1_opening_reserve_s0": s1_of["s0"],
                    },
                },
            },
            "S2": {
                "axis": "what",
                "opens": "2029-H1",
                "said_out_loud": "Integrate the full empirical bimodal crucible survival curve to the k-th power for coupled k-chamber continuous-recharge series-abort renewal demand rather than using single-Weibull or linear extrapolation.",
                "steps_left": 4,
                "precedents": ["L08", "L09"],
                "sides": {"over": _rmap(s1_g["s0"], s3_g["supply"], s2_ov["demand"])},
                "one_fact_shortcut": {
                    "members": _rmap(s1_g["s0"], s3_g["supply"], s2_of["demand"]),
                    "figures": {
                        "S2_demand_2028h2": s2_of["demand"][1],
                        "S2_demand_2029h1": s2_of["demand"][2],
                    },
                },
            },
            "S3": {
                "axis": "against",
                "opens": "2029-H2",
                "said_out_loud": "Optimize joint multi-commodity replenishment across all four 300mm finish tiers simultaneously subject to shared grade-weighted depot cleanroom etch-bay slots and binding ISO-4/ISO-5 shuttle limits.",
                "steps_left": 4,
                "precedents": ["L08", "N25"],
                "sides": {"over": _rmap(s1_g["s0"], s3_ov["supply"], s2_g["demand"])},
                "one_fact_shortcut": {
                    "members": _rmap(s1_g["s0"], s3_of["supply"], s2_g["demand"]),
                    "figures": {
                        "S3_supply_2028h2": s3_of["supply"][1],
                        "S3_supply_2029h1": s3_of["supply"][2],
                    },
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Closed-history (2022-2027) k=2 twin-chamber 40-hour survival probability S_{M_2}(40h) predicted strictly from k=1 single-chamber lifetimes versus actual observed k=2 twin-chamber runs (observes_target=False)",
            "observes_target": False,
            "truth": round(obs_s2_40, 4),
            "golden": round(s2_g["pred_s2_40"], 4),
            "rivals": {
                "single_weibull": round(s2_h["pred_s2_40"], 4),
                "linear_k_scaling": round(s2_lin["pred_s2_40"], 4),
                "exponential_k2": round(s2_ov["pred_s2_40"], 4),
            },
        },
        "run_routes": {
            "generous": rr_generous,
            "calibrated": rr_calibrated,
            "hedge": rr_hedge,
            "cutoff": rr_cutoff,
            "cutoff:three_hop_s1": rr_cutoff_2,
            "cutoff:headline_sup": rr_cutoff_3,
        },
        "figures": [
            {
                "id": "S1_pool_realized_inflow",
                "step": "R1",
                "weight": 1.0,
                "golden": f1_g,
                "family": fam_f1,
                "band": _band_3pct(f1_g, fam_f1),
                "lattice": _step_lat("S1", f1_g, f1_h),
                "routes": {
                    "direct": s1_d["hqsm_inflow"], "rigorous": s1_r["hqsm_inflow"],
                    "generous": s1_ov["hqsm_inflow"], "calibrated": s1_h["hqsm_inflow"],
                    "hedge": s1_d["hqsm_inflow"], "cutoff": 0.0,
                },
            },
            {
                "id": "S1_opening_reserve_s0",
                "step": "R1",
                "weight": 1.0,
                "golden": f2_g,
                "family": fam_f2,
                "band": _band_3pct(f2_g, fam_f2),
                "lattice": _step_lat("S1", f2_g, f2_h),
                "routes": {
                    "direct": s1_d["s0"], "rigorous": s1_r["s0"],
                    "generous": s1_ov["s0"], "calibrated": s1_h["s0"],
                    "hedge": s1_d["s0"], "cutoff": float(u["physical_floor_hqsm"]),
                },
            },
            {
                "id": "S2_demand_2028h2",
                "step": "R2",
                "weight": 1.0,
                "golden": f3_g,
                "family": fam_f3,
                "band": _band_3pct(f3_g, fam_f3),
                "lattice": _step_lat("S2", f3_g, f3_h),
                "routes": {
                    "direct": s2_d["demand"][1], "rigorous": s2_r["demand"][1],
                    "generous": s2_ov["demand"][1], "calibrated": s2_2pt["demand"][1],
                    "hedge": s2_d["demand"][1], "cutoff": s2_lin["demand"][1],
                },
            },
            {
                "id": "S2_demand_2029h1",
                "step": "R2",
                "weight": 1.0,
                "golden": f4_g,
                "family": fam_f4,
                "band": _band_3pct(f4_g, fam_f4),
                "lattice": _step_lat("S2", f4_g, f4_h),
                "routes": {
                    "direct": s2_d["demand"][2], "rigorous": s2_r["demand"][2],
                    "generous": s2_ov["demand"][2], "calibrated": s2_2pt["demand"][2],
                    "hedge": s2_d["demand"][2], "cutoff": s2_lin["demand"][2],
                },
            },
            {
                "id": "S3_supply_2028h2",
                "step": "R3",
                "weight": 1.0,
                "golden": f5_g,
                "family": fam_f5,
                "band": _band_3pct(f5_g, fam_f5),
                "lattice": _step_lat("S3", f5_g, f5_h),
                "routes": {
                    "direct": s3_d["supply"][1], "rigorous": s3_r["supply"][1],
                    "generous": s3_ov["supply"][1], "calibrated": s3_r["supply"][1],
                    "hedge": s3_d["supply"][1], "cutoff": s3_h["supply"][1],
                },
            },
            {
                "id": "S3_supply_2029h1",
                "step": "R3",
                "weight": 1.0,
                "golden": f6_g,
                "family": fam_f6,
                "band": _band_3pct(f6_g, fam_f6),
                "lattice": _step_lat("S3", f6_g, f6_h),
                "routes": {
                    "direct": s3_d["supply"][2], "rigorous": s3_r["supply"][2],
                    "generous": s3_ov["supply"][2], "calibrated": s3_r["supply"][2],
                    "hedge": s3_d["supply"][2], "cutoff": s3_h["supply"][2],
                },
            },
        ],
    }

    if verbose:
        r1 = lambda a: [round(x, 1) for x in a]
        levs = {u["pool_entities"][i]: round(sum(u["pool_L"][i]) / u["pool_e"][i], 2) for i in (1, 2, 4, 5, 6)}
        print("=== HANBIT QUARTZ & SiC MATERIALS CORP. (HQSM) -- DIAGNOSTIC (seed=%d) ===" % seed)
        print("Conservation 2022-2027: open=%d + receipts=%d - consumed=%d == floor=%d (own=%d, bail=%d, EXACT 0 error)" % (
            sum(u["opening_2022_by_depot"]), sum(u["melter_receipts_2022_2027"]),
            u["hist_total_crucibles"], u["physical_floor_hqsm"],
            u["hqsm_own_floor"], sum(u["customer_bailment_by_depot"])))
        print("Step 1 Partner Hub Leverage (non-W3): %s" % levs)
        print("Step 1 S_0: golden=%.1f (inflow=%.1f), hurried=%.1f (inflow=%.1f), 3hop=%.1f (inflow=%.1f), direct=%.1f, over=%.1f" % (
            s1_g["s0"], s1_g["hqsm_inflow"], s1_h["s0"], s1_h["hqsm_inflow"],
            s1_of["s0"], s1_of["hqsm_inflow"], s1_d["s0"], s1_ov["s0"]))
        print("Step 2 Demand truth:    ", r1(u["truth_demand"]))
        print("Step 2 Demand golden:   ", r1(s2_g["demand"]), "(s2_40_obs=%.4f, pred=%.4f)" % (obs_s2_40, s2_g["pred_s2_40"]))
        print("Step 2 Demand Weibull:  ", r1(s2_h["demand"]), "(s2_40_pred=%.4f)" % s2_h["pred_s2_40"])
        print("Step 2 Demand 2pt-lin:  ", r1(s2_2pt["demand"]))
        print("Step 2 Demand linear-k: ", r1(s2_lin["demand"]), "(s2_40_pred=%.4f)" % s2_lin["pred_s2_40"])
        print("Step 2 Demand direct:   ", r1(s2_d["demand"]))
        print("Step 2 Demand over(k2): ", r1(s2_ov["demand"]), "(s2_40_pred=%.4f)" % s2_ov["pred_s2_40"])
        print("Step 3 Supply golden:   ", r1(s3_g["supply"]))
        print("Step 3 Shuttle lift:    ", r1(u["shuttle_lift_by_h"]), "| ISO-4 EUV shuttle:", r1(u["iso4_flow_by_h"]))
        print("Step 3 2028-H1 mix:     ", r1(u["lp_grade_mix_by_h"][0]), "vs demand", r1(u["truth_demand_by_hg"][0]))
        print("Step 3 Supply decoupl:  ", r1(s3_h["supply"]))
        print("Step 3 Supply unwt-LP:  ", r1(s3_r["supply"]))
        print("Step 3 Supply direct:   ", r1(s3_d["supply"]))
        print("Step 3 Supply no-shut:  ", r1(s3_ov["supply"]))
        print("Reserve truth:  ", r1(res_truth))
        print("Reserve golden: ", r1(res_golden))
        for k, mp in lattice.items():
            vv = [round(mp[h], 1) for h in HORIZONS]
            cc = tuple(1 if mp[h] >= RESERVE_FLOOR_UNITS else 0 for h in HORIZONS)
            print("  lattice %-9s: %s -> %s" % (k, vv, cc))
        print("  sides.over S1:", [round(spec["stumps"]["S1"]["sides"]["over"][h], 1) for h in HORIZONS])
        print("  sides.over S2:", [round(spec["stumps"]["S2"]["sides"]["over"][h], 1) for h in HORIZONS])
        print("  sides.over S3:", [round(spec["stumps"]["S3"]["sides"]["over"][h], 1) for h in HORIZONS])
        print("  direct:       ", [round(r_direct[h], 1) for h in HORIZONS])
        print("  rigorous:     ", [round(r_rigorous[h], 1) for h in HORIZONS])
        s1_pool = [("G", s1_g["s0"]), ("H", s1_h["s0"]), ("3H", s1_of["s0"])]
        s2_pool = [("G", s2_g["demand"]), ("W", s2_h["demand"]), ("L", s2_lin["demand"])]
        s3_pool = [("G", s3_g["supply"]), ("DC", s3_h["supply"]), ("UW", s3_r["supply"])]
        accidental = 0
        for n1, a1 in s1_pool:
            for n2, a2 in s2_pool:
                for n3, a3 in s3_pool:
                    if (n1, n2, n3) == ("G", "G", "G"):
                        continue
                    cc = tuple(1 if x >= RESERVE_FLOOR_UNITS else 0 for x in combine_reserve(a1, a3, a2))
                    if cc == (1, 0, 0, 0):
                        accidental += 1
                        print("  WARNING accidental golden call on (%s, %s, %s)" % (n1, n2, n3))
        print("  Accidental golden calls among 26 non-golden crossings: %d / 26" % accidental)

    return spec


def multi_seed_audit(seeds=(202993, 202961, 202986, 203028, 203030)):
    print("=== MULTI-SEED INVARIANCE AUDIT (%d seeds) ===" % len(seeds))
    for sd in seeds:
        sp = build_spec(sd, verbose=False)
        g_vals = [round(sp["members"][h]["golden"], 1) for h in HORIZONS]
        t_vals = [round(sp["members"][h]["truth"], 1) for h in HORIZONS]
        g_call = tuple(1 if sp["members"][h]["golden"] >= RESERVE_FLOOR_UNITS else 0 for h in HORIZONS)
        t_call = tuple(1 if sp["members"][h]["truth"] >= RESERVE_FLOOR_UNITS else 0 for h in HORIZONS)
        print("  seed=%d | truth=%s %s | golden=%s %s" % (sd, t_vals, t_call, g_vals, g_call))


if __name__ == "__main__":
    if "--multi-seed" in sys.argv:
        multi_seed_audit()
        sys.exit(0)
    spec = build_spec(seed=202993, verbose=("--verbose" in sys.argv))
    sys.exit(corelib.run(spec))
