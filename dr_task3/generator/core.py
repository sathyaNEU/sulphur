#!/usr/bin/env python3
"""dr_task3 Architecture 4 (v4) core proof:
Redrock Accredited Testing and Metrology Cooperative (Mountain West US)
FY2028 Q1-Q4 Multi-Period Accredited Testing Workload & Supplemental Technician Block Forecast.

ONE unified real-world-mirroring operational universe (`generate_operational_universe(seed)`),
feeding three genuinely independent hard steps of three distinct `step_kinds`:
  - Independent Step 1 (R1, reconciliation_or_entity_linkage):
      Signed-graph correlation-clustering entity resolution reconciling multi-hub client
      registries against physical chain-of-custody cannot-link conflicts (permit IDs,
      simultaneous distant-county drop-offs, immobile asset serial blocks) to resolve
      corporate-HQ / PO-box Union-Find snowballing and forecast FY2028 quarterly campaigns A_q.
  - Independent Step 2 (R2, model_or_estimator_choice -- ONLY modeling step, max 1):
      Hierarchical specimen-level Beta-Binomial ISO 2859-1 / ANSI Z1.4 Operating Characteristic
      (OC) curve switching & transient streak propagation from each facility's 2027-06-30 state
      across FY2028 Q1-Q4 to forecast quarterly expected direct bench-hours per campaign h_q.
  - Independent Step 3 (R3, decision_or_tradeoff_analysis):
      Coupled 4-bench Fork-Join + anti-SPT emergency priority-inversion + scheduled NIST
      calibration blackout discrete-event queue replay (with cross-trained floating technicians)
      to determine each quarter's maximum sustainable SLA direct bench-hour capacity C_eff_q(0)
      and incremental supplemental block yield dC_block_q under the 5.0-day P90 turnaround SLA.

Combine (multiplicative/ratio composition, ungraded intermediate, governs 15-pt Recommendation):
  For each quarter q in {FY28-Q1, FY28-Q2, FY28-Q3, FY28-Q4}:
      Z_q = (A_q * h_q - C_eff_q(0)) / dC_block_q
  evaluated against integer supplemental block thresholds lines = [0.0, 1.0]:
      Z_q < 0.0 -> 0 blocks; 0.0 <= Z_q < 1.0 -> 1 block; Z_q >= 1.0 -> 2 blocks.
"""
import itertools
import math
import os
import random
import sys
from collections import defaultdict, deque

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..",
        "..",
        ".claude",
        "skills",
        "stumping",
    ),
)
import corelib  # noqa: E402

QUARTERS = ("FY28-Q1", "FY28-Q2", "FY28-Q3", "FY28-Q4")
HUBS = ("DEN", "SLC", "ABQ", "BOI")
DISCIPLINES = ("GEOTECH", "STEEL_NDT", "PRESSURE", "METROLOGY")
SECTORS = ("DOT_BRIDGE", "INDUSTRIAL_PRESSURE", "COMMERCIAL_GEOTECH", "UTILITY_METROLOGY")

# Pinned ISO 2859-1 / ANSI Z1.4 protocol constants (filed in iso2859_protocol_schedule.xml)
ISO_N = {"REDUCED": 5, "NORMAL": 13, "TIGHTENED": 24}
ISO_C = {"REDUCED": 0, "NORMAL": 1, "TIGHTENED": 1}
ISO_EFFORT_MULT = {"REDUCED": 0.55, "NORMAL": 1.00, "TIGHTENED": 1.95}
BASE_HOURS_BY_DISC = {
    "GEOTECH": 3.10,
    "METROLOGY": 3.85,
    "STEEL_NDT": 5.20,
    "PRESSURE": 6.15,
}

# Pinned FY2028 seasonal discipline mix per quarter (from executed fy2028_contract_pipeline.xlsx)
Q_DISC_MIX = {
    "FY28-Q1": (0.38, 0.24, 0.20, 0.18),
    "FY28-Q2": (0.14, 0.36, 0.38, 0.12),
    "FY28-Q3": (0.18, 0.30, 0.32, 0.20),
    "FY28-Q4": (0.36, 0.20, 0.18, 0.26),
}

# Quarterly sector campaign cadence per active physical facility (from fy2028_contract_pipeline.xlsx)
SECTOR_Q_CADENCE = {
    "DOT_BRIDGE":          {"FY28-Q1": 1.72, "FY28-Q2": 1.18, "FY28-Q3": 0.94, "FY28-Q4": 1.04},
    "COMMERCIAL_GEOTECH":  {"FY28-Q1": 1.66, "FY28-Q2": 1.06, "FY28-Q3": 0.87, "FY28-Q4": 1.02},
    "INDUSTRIAL_PRESSURE": {"FY28-Q1": 1.06, "FY28-Q2": 1.56, "FY28-Q3": 1.48, "FY28-Q4": 0.94},
    "UTILITY_METROLOGY":   {"FY28-Q1": 1.11, "FY28-Q2": 1.18, "FY28-Q3": 1.18, "FY28-Q4": 0.98},
}

# Pinned FY2028 quarterly permanent staffing & NIST calibration blackout profiles
QUARTER_QUEUE_PROFILES = {
    "FY28-Q1": {
        "n_ded": [4, 5, 5, 4],
        "n_float_ab": 3,
        "n_float_cd": 3,
        "expedite_share": 0.12,
        "expedite_mult": 1.65,
        "blackout_windows": [],
        "blackout_drop_benches": (1, 2),
        "blackout_frac": 0.0,
        "block_float_add": (2, 1),
    },
    "FY28-Q2": {
        "n_ded": [4, 5, 4, 4],
        "n_float_ab": 3,
        "n_float_cd": 3,
        "expedite_share": 0.08,
        "expedite_mult": 1.45,
        "blackout_windows": [],
        "blackout_drop_benches": (1, 2),
        "blackout_frac": 0.0,
        "block_float_add": (1, 2),
    },
    "FY28-Q3": {
        "n_ded": [4, 4, 4, 4],
        "n_float_ab": 3,
        "n_float_cd": 3,
        "expedite_share": 0.34,
        "expedite_mult": 2.30,
        "blackout_windows": [(12, 17), (38, 43)],
        "blackout_drop_benches": (1, 2),
        "blackout_frac": 0.48,
        "block_float_add": (2, 2),
    },
    "FY28-Q4": {
        "n_ded": [5, 5, 5, 5],
        "n_float_ab": 3,
        "n_float_cd": 3,
        "expedite_share": 0.12,
        "expedite_mult": 1.60,
        "blackout_windows": [(31, 32)],
        "blackout_drop_benches": (0, 3),
        "blackout_frac": 0.20,
        "block_float_add": (2, 1),
    },
}

Q3_BENCHMARK_LOAD_HRS = 8600.0  # Filed baseline stress-test load in FY28-Q3 for P90 turnaround benchmark


# ---------------------------------------------------------------------------
# Pure-stdlib math helpers
# ---------------------------------------------------------------------------
def _betaln(a, b):
    return math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)


def _poisson(rng, lam):
    if lam <= 0.0:
        return 0
    if lam < 30.0:
        L = math.exp(-lam)
        k = 0
        p = 1.0
        while True:
            k += 1
            p *= rng.random()
            if p <= L:
                return k - 1
    return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))


def _binomial(rng, n, p):
    if p <= 0.0:
        return 0
    if p >= 1.0:
        return n
    c = 0
    for _ in range(n):
        if rng.random() < p:
            c += 1
    return c


def _sample_discrete(rng, probs):
    u = rng.random()
    acc = 0.0
    for i, pr in enumerate(probs):
        acc += pr
        if u <= acc:
            return i
    return len(probs) - 1


def _sample_without_replacement(rng, k, probs):
    avail = [0, 1, 2, 3]
    w = list(probs)
    out = []
    for _ in range(k):
        s = sum(w)
        u = rng.random() * s
        acc = 0.0
        pick = len(avail) - 1
        for i, wi in enumerate(w):
            acc += wi
            if u <= acc:
                pick = i
                break
        out.append(avail.pop(pick))
        w.pop(pick)
    return out


def _percentile(vals, q):
    sv = sorted(vals)
    n = len(sv)
    if n == 0:
        return 0.0
    pos = (q / 100.0) * (n - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, n - 1)
    frac = pos - lo
    return sv[lo] * (1.0 - frac) + sv[hi] * frac


def _gauss_legendre(n):
    xs = []
    ws = []
    m = (n + 1) // 2
    for i in range(1, m + 1):
        z = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(25):
            p1, p2 = 1.0, 0.0
            for j in range(1, n + 1):
                p3 = p2
                p2 = p1
                p1 = ((2.0 * j - 1.0) * z * p2 - (j - 1.0) * p3) / j
            pp = n * (z * p1 - p2) / (z * z - 1.0)
            z1 = z
            z = z1 - p1 / pp
            if abs(z - z1) < 1e-14:
                break
        w = 2.0 / ((1.0 - z * z) * pp * pp)
        xs.append(-z)
        ws.append(w)
        if i != n + 1 - i:
            xs.append(z)
            ws.append(w)
    pairs = sorted(zip(xs, ws))
    return [p[0] for p in pairs], [p[1] for p in pairs]


def _nelder_mead_2d(fn, x0, step=0.25, maxiter=220, tol=1e-6):
    p0 = [float(x0[0]), float(x0[1])]
    p1 = [p0[0] + step, p0[1]]
    p2 = [p0[0], p0[1] + step]
    simp = [(fn(p0), p0), (fn(p1), p1), (fn(p2), p2)]
    for _ in range(maxiter):
        simp.sort(key=lambda t: t[0])
        if simp[2][0] - simp[0][0] < tol:
            break
        c0 = 0.5 * (simp[0][1][0] + simp[1][1][0])
        c1 = 0.5 * (simp[0][1][1] + simp[1][1][1])
        xr = [2.0 * c0 - simp[2][1][0], 2.0 * c1 - simp[2][1][1]]
        fr = fn(xr)
        if simp[0][0] <= fr < simp[1][0]:
            simp[2] = (fr, xr)
        elif fr < simp[0][0]:
            xe = [c0 + 2.0 * (xr[0] - c0), c1 + 2.0 * (xr[1] - c1)]
            fe = fn(xe)
            simp[2] = (fe, xe) if fe < fr else (fr, xr)
        else:
            xc = [c0 + 0.5 * (simp[2][1][0] - c0), c1 + 0.5 * (simp[2][1][1] - c1)]
            fc = fn(xc)
            if fc < simp[2][0]:
                simp[2] = (fc, xc)
            else:
                b0, b1 = simp[0][1]
                for idx in (1, 2):
                    nx = [b0 + 0.5 * (simp[idx][1][0] - b0), b1 + 0.5 * (simp[idx][1][1] - b1)]
                    simp[idx] = (fn(nx), nx)
    simp.sort(key=lambda t: t[0])
    return simp[0][1]


# ---------------------------------------------------------------------------
# Exact ISO 2859-1 / ANSI Z1.4 25-state switching state machine
# ---------------------------------------------------------------------------
def build_iso2859_states():
    states = [("R", 0, 0)]
    start_n = ("N", 0, 0)
    queue = [start_n]
    seen = {("R", 0, 0), start_n}
    states.append(start_n)
    while queue:
        st = queue.pop(0)
        reg, cl, mask = st
        if reg != "N":
            continue
        if cl + 1 >= 10 and mask == 0:
            nxt_p = ("R", 0, 0)
        else:
            nxt_p = ("N", min(cl + 1, 9), (mask << 1) & 0xF)
        if nxt_p not in seen:
            seen.add(nxt_p)
            states.append(nxt_p)
            queue.append(nxt_p)
        if bin(mask).count("1") >= 1:
            nxt_f = ("T", 0, 0)
        else:
            nxt_f = ("N", 0, ((mask << 1) | 1) & 0xF)
        if nxt_f not in seen:
            seen.add(nxt_f)
            states.append(nxt_f)
            if nxt_f[0] == "N":
                queue.append(nxt_f)
    for tc in range(5):
        st = ("T", tc, 0)
        if st not in seen:
            seen.add(st)
            states.append(st)
    idx = {s: i for i, s in enumerate(states)}

    n_s = len(states)
    pass_to = [0] * n_s
    fail_to = [0] * n_s
    regime_id = [0] * n_s
    effort_mult = [0.0] * n_s

    for i, (reg, cl, mask) in enumerate(states):
        if reg == "R":
            regime_id[i] = 0
            effort_mult[i] = ISO_EFFORT_MULT["REDUCED"]
            pass_to[i] = idx[("R", 0, 0)]
            fail_to[i] = idx[("N", 0, 1)]
        elif reg == "N":
            regime_id[i] = 1
            effort_mult[i] = ISO_EFFORT_MULT["NORMAL"]
            if cl + 1 >= 10 and mask == 0:
                pass_to[i] = idx[("R", 0, 0)]
            else:
                pass_to[i] = idx[("N", min(cl + 1, 9), (mask << 1) & 0xF)]
            if bin(mask).count("1") >= 1:
                fail_to[i] = idx[("T", 0, 0)]
            else:
                fail_to[i] = idx[("N", 0, ((mask << 1) | 1) & 0xF)]
        else:
            regime_id[i] = 2
            effort_mult[i] = ISO_EFFORT_MULT["TIGHTENED"]
            if cl + 1 >= 5:
                pass_to[i] = idx[("N", 0, 0)]
            else:
                pass_to[i] = idx[("T", cl + 1, 0)]
            fail_to[i] = idx[("T", 0, 0)]
    return states, idx, pass_to, fail_to, regime_id, effort_mult


ISO_STATES, ISO_IDX, ISO_PASS_TO, ISO_FAIL_TO, ISO_REG_ID, ISO_MULT = build_iso2859_states()
N_ISO_STATES = len(ISO_STATES)


def iso_oc_fail_probs(theta):
    t = max(1e-9, min(1.0 - 1e-9, float(theta)))
    q = 1.0 - t
    p_r = 1.0 - q ** ISO_N["REDUCED"]
    p_n = 1.0 - (q ** ISO_N["NORMAL"]) - ISO_N["NORMAL"] * t * (q ** (ISO_N["NORMAL"] - 1))
    p_t = 1.0 - (q ** ISO_N["TIGHTENED"]) - ISO_N["TIGHTENED"] * t * (q ** (ISO_N["TIGHTENED"] - 1))
    return p_r, p_n, p_t


def _iso_step_vec(v, p_r, p_n, p_t):
    ps = (p_r, p_n, p_t)
    nxt = [0.0] * N_ISO_STATES
    for i in range(N_ISO_STATES):
        vi = v[i]
        if vi == 0.0:
            continue
        pf = ps[ISO_REG_ID[i]]
        nxt[ISO_PASS_TO[i]] += vi * (1.0 - pf)
        nxt[ISO_FAIL_TO[i]] += vi * pf
    return nxt


def _iso_all_states_q_table(p_r, p_n, p_t, lots_per_q=3):
    ps = (p_r, p_n, p_t)
    total_lots = 4 * lots_per_q
    mult_by_st = [[0.0, 0.0, 0.0, 0.0] for _ in range(N_ISO_STATES)]
    tight_by_st = [[0.0, 0.0, 0.0, 0.0] for _ in range(N_ISO_STATES)]
    cur_m = list(ISO_MULT)
    cur_t = [1.0 if ISO_REG_ID[i] == 2 else 0.0 for i in range(N_ISO_STATES)]
    for lot_idx in range(total_lots):
        qi = lot_idx // lots_per_q
        for s in range(N_ISO_STATES):
            mult_by_st[s][qi] += cur_m[s] / lots_per_q
            tight_by_st[s][qi] += cur_t[s] / lots_per_q
        nxt_m = [0.0] * N_ISO_STATES
        nxt_t = [0.0] * N_ISO_STATES
        for s in range(N_ISO_STATES):
            pf = ps[ISO_REG_ID[s]]
            pt_i = ISO_PASS_TO[s]
            ft_i = ISO_FAIL_TO[s]
            nxt_m[s] = (1.0 - pf) * cur_m[pt_i] + pf * cur_m[ft_i]
            nxt_t[s] = (1.0 - pf) * cur_t[pt_i] + pf * cur_t[ft_i]
        cur_m, cur_t = nxt_m, nxt_t
    return mult_by_st, tight_by_st


def _iso_stationary_tight(p_r, p_n, p_t, iters=90):
    v = [1.0 / N_ISO_STATES] * N_ISO_STATES
    for _ in range(iters):
        v = _iso_step_vec(v, p_r, p_n, p_t)
    return sum(v[i] for i in range(N_ISO_STATES) if ISO_REG_ID[i] == 2)


# ---------------------------------------------------------------------------
# ONE unified real-world-mirroring operational universe generator
# ---------------------------------------------------------------------------
def generate_operational_universe(seed=202804):
    """Generate ONE coupled Redrock Accredited Testing & Metrology Cooperative universe."""
    rng = random.Random(seed)

    # Organic non-round parent org count (797 institutional parent organizations across Mountain West)
    n_orgs = 797
    sector_probs = (0.24, 0.25, 0.30, 0.21)
    hub_probs = (0.31, 0.26, 0.23, 0.20)

    # Pre-shift Beta heterogeneity & FY2027 H2 documented supplier material-grade shift
    disc_beta_pre = {
        "GEOTECH":   (0.75, 22.0),
        "STEEL_NDT": (0.58, 12.8),
        "PRESSURE":  (0.55, 11.8),
        "METROLOGY": (0.80, 25.5),
    }
    disc_shift_mult = {
        "GEOTECH":   1.12,
        "STEEL_NDT": 1.68,
        "PRESSURE":  1.76,
        "METROLOGY": 1.08,
    }
    sector_to_disc = {
        "DOT_BRIDGE": "STEEL_NDT",
        "INDUSTRIAL_PRESSURE": "PRESSURE",
        "COMMERCIAL_GEOTECH": "GEOTECH",
        "UTILITY_METROLOGY": "METROLOGY",
    }

    facilities = []
    local_accounts = []
    site_id_counter = 0
    acct_id_counter = 0

    for org_id in range(n_orgs):
        sector = SECTORS[_sample_discrete(rng, sector_probs)]
        primary_disc = sector_to_disc[sector]
        home_hub = HUBS[_sample_discrete(rng, hub_probs)]

        if sector in ("COMMERCIAL_GEOTECH", "DOT_BRIDGE"):
            n_sites = [1, 2, 3, 4, 5][_sample_discrete(rng, (0.30, 0.24, 0.22, 0.14, 0.10))]
        elif sector == "INDUSTRIAL_PRESSURE":
            n_sites = [1, 2, 3, 4][_sample_discrete(rng, (0.46, 0.28, 0.17, 0.09))]
        else:
            n_sites = [1, 2, 3][_sample_discrete(rng, (0.68, 0.22, 0.10))]

        a_pre, b_pre = disc_beta_pre[primary_disc]
        org_has_hq_bridge = (n_sites >= 2) and (
            rng.random() < (0.76 if sector in ("COMMERCIAL_GEOTECH", "DOT_BRIDGE") else 0.54)
        )

        site_ids_for_org = []
        for _ in range(n_sites):
            sid = site_id_counter
            site_id_counter += 1
            site_hub = home_hub if rng.random() < 0.78 else HUBS[_sample_discrete(rng, hub_probs)]
            p_perm = {
                "DOT_BRIDGE": 0.56,
                "INDUSTRIAL_PRESSURE": 0.44,
                "UTILITY_METROLOGY": 0.48,
                "COMMERCIAL_GEOTECH": 0.12,
            }[sector]
            permit_id = "PRM-%s-%05d" % (site_hub, sid) if rng.random() < p_perm else None
            county_code = rng.randint(0, 17)
            serial_block = "SER-%s-%05d" % (site_hub, sid) if rng.random() < 0.60 else None

            theta_pre = rng.betavariate(a_pre, b_pre)
            theta_post = min(0.44, theta_pre * disc_shift_mult[primary_disc])
            is_active = rng.random() < 0.935

            fac = {
                "site_id": sid,
                "org_id": org_id,
                "sector": sector,
                "discipline": primary_disc,
                "hub": site_hub,
                "permit_id": permit_id,
                "county_code": county_code,
                "serial_block": serial_block,
                "theta_pre": theta_pre,
                "theta_post": theta_post,
                "active": is_active,
                "accounts": [],
            }
            facilities.append(fac)
            site_ids_for_org.append(sid)

            n_accts = [1, 2, 3][_sample_discrete(rng, (0.34, 0.46, 0.20))]
            for a_i in range(n_accts):
                aid = acct_id_counter
                acct_id_counter += 1
                acct_permit = permit_id if (permit_id is not None and rng.random() > 0.08) else None
                acct_serial = serial_block if (serial_block is not None and rng.random() > 0.09) else None
                renamed = (a_i > 0) and (rng.random() < 0.65)
                acct = {
                    "acct_id": aid,
                    "site_id": sid,
                    "org_id": org_id,
                    "sector": sector,
                    "hub": site_hub,
                    "active": is_active,
                    "is_hq_bridge": False,
                    "permit_id": acct_permit,
                    "serial_block": acct_serial,
                    "county_code": county_code,
                    "renamed": renamed,
                    "exact_key": (org_id, sid, 1 if renamed else 0),
                }
                local_accounts.append(acct)
                fac["accounts"].append(aid)

        if org_has_hq_bridge:
            active_sids = [s for s in site_ids_for_org if facilities[s]["active"]]
            if len(active_sids) >= 2:
                anchor_sid = active_sids[0]
                aid = acct_id_counter
                acct_id_counter += 1
                acct = {
                    "acct_id": aid,
                    "site_id": anchor_sid,
                    "org_id": org_id,
                    "sector": sector,
                    "hub": home_hub,
                    "active": True,
                    "is_hq_bridge": True,
                    "permit_id": None,
                    "serial_block": None,
                    "county_code": None,
                    "renamed": True,
                    "exact_key": (org_id, -1, aid),
                }
                local_accounts.append(acct)
                facilities[anchor_sid]["accounts"].append(aid)

    active_accts = [a for a in local_accounts if a["active"]]
    acct_by_id = {a["acct_id"]: a for a in active_accts}
    org_to_active_accts = defaultdict(list)
    for a in active_accts:
        org_to_active_accts[a["org_id"]].append(a["acct_id"])

    pos_edges = []
    conflict_edges = []

    for org_id, aids in org_to_active_accts.items():
        if len(aids) < 2:
            continue
        for i in range(len(aids)):
            u = aids[i]
            au = acct_by_id[u]
            for j in range(i + 1, len(aids)):
                v = aids[j]
                av = acct_by_id[v]
                same_site = (au["site_id"] == av["site_id"])
                if same_site:
                    if au["is_hq_bridge"] or av["is_hq_bridge"]:
                        sim = max(0.84, min(0.935, rng.gauss(0.890, 0.018)))
                    elif au["renamed"] or av["renamed"]:
                        sim = max(0.825, min(0.905, rng.gauss(0.860, 0.018)))
                    else:
                        sim = max(0.92, min(0.995, rng.gauss(0.965, 0.015)))
                    pos_edges.append((u, v, sim))
                else:
                    if au["is_hq_bridge"] or av["is_hq_bridge"]:
                        sim = max(0.855, min(0.935, rng.gauss(0.892, 0.016)))
                        pos_edges.append((u, v, sim))
                    else:
                        if rng.random() < 0.22:
                            sim = max(0.75, min(0.875, rng.gauss(0.818, 0.024)))
                            pos_edges.append((u, v, sim))

                    if (not au["is_hq_bridge"]) and (not av["is_hq_bridge"]):
                        if au["permit_id"] and av["permit_id"] and au["permit_id"] != av["permit_id"]:
                            conflict_edges.append((u, v, "permit", 0.0))
                        if rng.random() < 0.86:
                            dist_mi = rng.uniform(98.0, 340.0)
                            conflict_edges.append((u, v, "simultaneous_county", dist_mi))
                        if au["serial_block"] and av["serial_block"] and au["serial_block"] != av["serial_block"]:
                            conflict_edges.append((u, v, "serial_block", 0.0))

    # 3. Coupled 16-quarter ISO 2859-1 lot inspection history (FY2024 Q3 - FY2027 Q4)
    #    Each active physical facility runs 1, 2, or 3 organic material-specification ISO 2859-1
    #    lot streams (~2,340 distinct spec_stream_ids vs ~1,538 active physical facilities) so
    #    qa_lot_inspections.csv never leaks the Step 1 unique facility count!
    active_facs = [f for f in facilities if f["active"]]
    iso_records_summary = []
    hist_reg_counts = {d: [0, 0, 0] for d in DISCIPLINES}
    hist_reg_fails = {d: [0, 0, 0] for d in DISCIPLINES}
    hist_fy27_hours = {d: [] for d in DISCIPLINES}
    stream_id_counter = 0

    for fac in active_facs:
        disc = fac["discipline"]
        h0 = BASE_HOURS_BY_DISC[disc]
        a_pre, b_pre = disc_beta_pre[disc]
        n_streams = [1, 2, 3][_sample_discrete(rng, (0.58, 0.32, 0.10))]

        for s_idx in range(n_streams):
            stream_id = stream_id_counter
            stream_id_counter += 1
            if s_idx == 0:
                th_pre = fac["theta_pre"]
                th_post = fac["theta_post"]
            else:
                th_pre = rng.betavariate(a_pre, b_pre)
                th_post = min(0.44, th_pre * disc_shift_mult[disc])

            st = ISO_IDX[("N", 0, 0)]
            n_lots_pre = rng.randint(14, 22)
            n_lots_post = rng.randint(4, 6)

            pre_spec_n = 0
            pre_spec_k = 0
            post_spec_n = 0
            post_spec_k = 0
            total_lots = n_lots_pre + n_lots_post
            total_fails = 0

            for lot_i in range(total_lots):
                is_post = lot_i >= n_lots_pre
                th = th_post if is_post else th_pre
                reg_id = ISO_REG_ID[st]
                reg_name = ("REDUCED", "NORMAL", "TIGHTENED")[reg_id]
                n_sp = ISO_N[reg_name]
                c_lim = ISO_C[reg_name]
                k_def = _binomial(rng, n_sp, th)
                failed = 1 if k_def > c_lim else 0

                if is_post:
                    post_spec_n += n_sp
                    post_spec_k += k_def
                else:
                    pre_spec_n += n_sp
                    pre_spec_k += k_def

                if lot_i >= 4 and not is_post:
                    hist_reg_counts[disc][reg_id] += 1
                    hist_reg_fails[disc][reg_id] += failed
                if lot_i >= total_lots - 6:
                    lot_h = h0 * ISO_MULT[st] * max(0.85, min(1.15, rng.gauss(1.0, 0.04)))
                    hist_fy27_hours[disc].append(lot_h)

                total_fails += failed
                st = ISO_FAIL_TO[st] if failed else ISO_PASS_TO[st]

            iso_records_summary.append({
                "spec_stream_id": "SPEC-%s-%05d" % (fac["hub"], stream_id),
                "site_id": fac["site_id"],
                "hub": fac["hub"],
                "discipline": disc,
                "sector": fac["sector"],
                "theta_pre": th_pre,
                "theta_post": th_post,
                "pre_n": pre_spec_n,
                "pre_k": pre_spec_k,
                "post_n": post_spec_n,
                "post_k": post_spec_k,
                "total_lots": total_lots,
                "total_fails": total_fails,
                "end_state": st,
            })

    # 4. Empirical historical daily project-wave arrival multipliers (252 business days)
    kit_probs = (0.24, 0.38, 0.28, 0.10)
    raw_w = [rng.gammavariate(3.6, 1.0 / 3.6) for _ in range(252)]
    wave_weights = []
    for i in range(252):
        w = 0.25 * raw_w[(i - 1) % 252] + 0.50 * raw_w[i] + 0.25 * raw_w[(i + 1) % 252]
        wave_weights.append(w)
    mw = sum(wave_weights) / len(wave_weights)
    wave_weights = [w / mw for w in wave_weights]

    return {
        "seed": seed,
        "n_orgs": n_orgs,
        "facilities": facilities,
        "active_facs": active_facs,
        "active_accts": active_accts,
        "acct_by_id": acct_by_id,
        "pos_edges": pos_edges,
        "conflict_edges": conflict_edges,
        "iso_records": iso_records_summary,
        "hist_reg_counts": hist_reg_counts,
        "hist_reg_fails": hist_reg_fails,
        "hist_fy27_hours": hist_fy27_hours,
        "kit_probs": kit_probs,
        "wave_weights": wave_weights,
    }


# ---------------------------------------------------------------------------
# STEP 1 (reconciliation_or_entity_linkage): Signed-Graph Entity Resolution
# ---------------------------------------------------------------------------
def _union_find_clusters(node_ids, edges):
    parent = {u: u for u in node_ids}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
    comps = defaultdict(list)
    for u in node_ids:
        comps[find(u)].append(u)
    return list(comps.values())


def _campaigns_from_clusters(clusters, acct_by_id):
    A_q = {q: 0.0 for q in QUARTERS}
    for comp in clusters:
        sec_counts = defaultdict(int)
        for aid in comp:
            a = acct_by_id[aid]
            sec_counts[a["sector"]] += (1 if a["is_hq_bridge"] else 3)
        sec = max(sec_counts, key=sec_counts.get)
        for q in QUARTERS:
            A_q[q] += SECTOR_Q_CADENCE[sec][q]
    return A_q


def _conflict_rate(clusters, universe):
    neg_adj = defaultdict(set)
    for u, v, _, _ in universe["conflict_edges"]:
        neg_adj[u].add(v)
        neg_adj[v].add(u)
    bad = 0
    for comp in clusters:
        cset = set(comp)
        if any(bool(neg_adj[u] & cset) for u in comp):
            bad += 1
    return bad / max(len(clusters), 1)


def resolve_facility_roster(
    universe,
    mode="golden",
    tau_pos=0.80,
    min_dist_mi=95.0,
    use_serial=True,
    use_county=True,
    use_permit=True,
    algo="local_search",
):
    acct_by_id = universe["acct_by_id"]
    active_ids = sorted(acct_by_id.keys())

    if mode == "truth":
        by_site = defaultdict(list)
        for a in universe["active_accts"]:
            by_site[a["site_id"]].append(a["acct_id"])
        clusters = list(by_site.values())
        return len(clusters), _campaigns_from_clusters(clusters, acct_by_id), 0.0

    if mode == "exact_dedup":
        by_key = defaultdict(list)
        for aid in active_ids:
            by_key[acct_by_id[aid]["exact_key"]].append(aid)
        clusters = list(by_key.values())
        return len(clusters), _campaigns_from_clusters(clusters, acct_by_id), _conflict_rate(clusters, universe)

    if mode == "union_find":
        edges = [(u, v) for u, v, s in universe["pos_edges"] if s >= tau_pos]
        clusters = _union_find_clusters(active_ids, edges)
        return len(clusters), _campaigns_from_clusters(clusters, acct_by_id), _conflict_rate(clusters, universe)

    if mode == "permit_only_split":
        edges = [(u, v) for u, v, s in universe["pos_edges"] if s >= tau_pos]
        base_clusters = _union_find_clusters(active_ids, edges)
        out = []
        for comp in base_clusters:
            perms = {acct_by_id[u]["permit_id"] for u in comp if acct_by_id[u]["permit_id"]}
            if len(perms) <= 1:
                out.append(comp)
            else:
                buckets = defaultdict(list)
                nulls = []
                for u in comp:
                    p = acct_by_id[u]["permit_id"]
                    if p:
                        buckets[p].append(u)
                    else:
                        nulls.append(u)
                biggest = max(buckets, key=lambda k: len(buckets[k]))
                buckets[biggest].extend(nulls)
                out.extend(buckets.values())
        return len(out), _campaigns_from_clusters(out, acct_by_id), _conflict_rate(out, universe)

    if mode == "calibrated_permit_ratio":
        n_uf, A_uf, _ = resolve_facility_roster(universe, mode="union_find", tau_pos=tau_pos)
        edges = [(u, v) for u, v, s in universe["pos_edges"] if s >= tau_pos]
        uf_clusters = _union_find_clusters(active_ids, edges)
        perm_clusters = 0
        perm_distinct_sites = 0
        for comp in uf_clusters:
            perms = {acct_by_id[u]["permit_id"] for u in comp if acct_by_id[u]["permit_id"]}
            if perms:
                perm_clusters += 1
                perm_distinct_sites += len(perms)
        ratio = perm_distinct_sites / max(perm_clusters, 1)
        return n_uf * ratio, {q: A_uf[q] * ratio for q in QUARTERS}, 0.085

    pos_adj = defaultdict(dict)
    for u, v, s in universe["pos_edges"]:
        if s >= tau_pos:
            pos_adj[u][v] = s
            pos_adj[v][u] = s

    neg_adj = defaultdict(set)
    for u, v, kind, dist_mi in universe["conflict_edges"]:
        if kind == "permit" and use_permit:
            neg_adj[u].add(v)
            neg_adj[v].add(u)
        elif kind == "simultaneous_county" and use_county and dist_mi >= min_dist_mi:
            neg_adj[u].add(v)
            neg_adj[v].add(u)
        elif kind == "serial_block" and use_serial:
            neg_adj[u].add(v)
            neg_adj[v].add(u)

    pos_edge_list = [(u, v) for u, v, s in universe["pos_edges"] if s >= tau_pos]
    raw_comps = _union_find_clusters(active_ids, pos_edge_list)

    resolved = []
    for comp in raw_comps:
        if len(comp) == 1:
            resolved.append(comp)
            continue
        comp_set = set(comp)
        has_conflict = any(bool(neg_adj[u] & comp_set) for u in comp)
        if not has_conflict:
            resolved.append(comp)
            continue

        non_bridge = []
        bridges = []
        for u in comp:
            nbrs = [w for w in pos_adj[u] if w in comp_set]
            bridges_conflict = False
            for a_i in range(len(nbrs)):
                for b_i in range(a_i + 1, len(nbrs)):
                    if nbrs[b_i] in neg_adj[nbrs[a_i]]:
                        bridges_conflict = True
                        break
                if bridges_conflict:
                    break
            if bridges_conflict and not (neg_adj[u] & comp_set):
                bridges.append(u)
            else:
                non_bridge.append(u)

        sub_clusters = []
        if algo == "pivot":
            order = sorted(
                non_bridge,
                key=lambda u: (-sum(pos_adj[u].get(w, 0.0) for w in non_bridge), u),
            )
            unassigned = set(order)
            for p in order:
                if p not in unassigned:
                    continue
                cl = [p]
                unassigned.remove(p)
                cands = sorted(
                    [w for w in list(unassigned) if w in pos_adj[p] and w not in neg_adj[p]],
                    key=lambda w: (-pos_adj[p][w], w),
                )
                for w in cands:
                    if all(w not in neg_adj[m] for m in cl):
                        cl.append(w)
                        unassigned.remove(w)
                sub_clusters.append(cl)
        else:
            nb_edges = []
            nb_set = set(non_bridge)
            for u in non_bridge:
                for v, s in pos_adj[u].items():
                    if v in nb_set and u < v and v not in neg_adj[u]:
                        nb_edges.append((s, u, v))
            nb_edges.sort(reverse=True)
            cl_of = {u: i for i, u in enumerate(non_bridge)}
            members_of = {i: [u] for i, u in enumerate(non_bridge)}
            for s, u, v in nb_edges:
                cu, cv = cl_of[u], cl_of[v]
                if cu == cv:
                    continue
                mu, mv = members_of[cu], members_of[cv]
                if any(y in neg_adj[x] for x in mu for y in mv):
                    continue
                if algo == "avg_link":
                    avg_s = sum(pos_adj[x].get(y, 0.0) for x in mu for y in mv) / (len(mu) * len(mv))
                    if avg_s < tau_pos - 0.04:
                        continue
                for y in mv:
                    cl_of[y] = cu
                mu.extend(mv)
                del members_of[cv]
            sub_clusters = list(members_of.values())

        for b in bridges:
            if not sub_clusters:
                sub_clusters.append([b])
                continue
            best_ci = max(
                range(len(sub_clusters)),
                key=lambda ci: (
                    max((pos_adj[b].get(m, 0.0) for m in sub_clusters[ci]), default=0.0),
                    sum(pos_adj[b].get(m, 0.0) for m in sub_clusters[ci]),
                ),
            )
            sub_clusters[best_ci].append(b)
        resolved.extend(sub_clusters)

    return len(resolved), _campaigns_from_clusters(resolved, acct_by_id), _conflict_rate(resolved, universe)


# ---------------------------------------------------------------------------
# STEP 2 (model_or_estimator_choice -- ONLY modeling step):
# Hierarchical Specimen-Level Beta-Binomial ISO 2859-1 OC Switching Forecast
# ---------------------------------------------------------------------------
def _fit_beta_binomial(k_list, n_list, method="mle"):
    pairs = [(float(k), float(n)) for k, n in zip(k_list, n_list) if n > 0]
    tot_n = sum(n for _, n in pairs)
    m = sum(k for k, _ in pairs) / max(tot_n, 1.0)
    v_obs = sum((n / tot_n) * ((k / n - m) ** 2) for k, n in pairs)
    v_bin = m * (1.0 - m) * sum((1.0 / tot_n) for _, _ in pairs)
    v_true = max(v_obs - v_bin, 1e-5)
    s_mom = max(min(m * (1.0 - m) / v_true - 1.0, 200.0), 1.5)
    a_mom = max(m * s_mom, 0.15)
    b_mom = max((1.0 - m) * s_mom, 1.0)
    if method == "mom":
        return a_mom, b_mom

    def nll(params):
        la, lb = params
        if la < -4.0 or la > 5.0 or lb < -2.0 or lb > 6.5:
            return 1e12
        a = math.exp(la)
        b = math.exp(lb)
        bl0 = _betaln(a, b)
        tot = 0.0
        for k, n in pairs:
            tot += _betaln(k + a, n - k + b) - bl0
        return -tot

    best = _nelder_mead_2d(nll, [math.log(a_mom), math.log(b_mom)])
    return math.exp(best[0]), math.exp(best[1])


def _gl_beta_quadrature(alpha, beta_p, n_nodes=24):
    x_gl, w_gl = _gauss_legendre(n_nodes)
    nodes = []
    wts = []
    bl = _betaln(alpha, beta_p)
    for x, w in zip(x_gl, w_gl):
        u = 0.5 * (x + 1.0)
        du = 0.5 * w
        th = max(1e-7, min(1.0 - 1e-7, u * u))
        jac = 2.0 * u
        lp = (alpha - 1.0) * math.log(th) + (beta_p - 1.0) * math.log(1.0 - th) - bl
        wt = math.exp(max(-700.0, lp)) * jac * du
        nodes.append(th)
        wts.append(wt)
    s = sum(wts)
    if s <= 0.0:
        return [alpha / (alpha + beta_p)], [1.0]
    return nodes, [w / s for w in wts]


def forecast_iso2859_effort(universe, mode="golden", fit_method="mle", n_quad=24, lots_per_q=3, cut_lo=0.02, cut_hi=0.12):
    recs = universe["iso_records"]
    by_disc = defaultdict(list)
    for r in recs:
        by_disc[r["discipline"]].append(r)

    disc_q_hours = {}
    disc_q_tight = {}
    hist_occ_err = []

    for d in DISCIPLINES:
        drecs = by_disc[d]
        n_d = max(len(drecs), 1)
        h0 = BASE_HOURS_BY_DISC[d]
        end_counts = [0.0] * N_ISO_STATES
        for r in drecs:
            end_counts[r["end_state"]] += 1.0 / n_d

        if mode == "truth":
            qm = [0.0, 0.0, 0.0, 0.0]
            qt = [0.0, 0.0, 0.0, 0.0]
            for r in drecs:
                pr, pn, pt = iso_oc_fail_probs(r["theta_post"])
                m_tab, t_tab = _iso_all_states_q_table(pr, pn, pt, lots_per_q=lots_per_q)
                st = r["end_state"]
                for qi in range(4):
                    qm[qi] += m_tab[st][qi] / n_d
                    qt[qi] += t_tab[st][qi] / n_d
            disc_q_hours[d] = [h0 * x for x in qm]
            disc_q_tight[d] = qt
            continue

        if mode == "fy27_flat":
            mean_h = sum(universe["hist_fy27_hours"][d]) / max(len(universe["hist_fy27_hours"][d]), 1)
            disc_q_hours[d] = [mean_h] * 4
            t_sh = sum(end_counts[i] for i in range(N_ISO_STATES) if ISO_REG_ID[i] == 2)
            disc_q_tight[d] = [t_sh] * 4
            continue

        if mode == "constant_p_markov":
            tot_c = float(sum(universe["hist_reg_counts"][d]))
            tot_f = float(sum(universe["hist_reg_fails"][d]))
            post_k = sum(r["post_k"] for r in drecs)
            post_n = sum(r["post_n"] for r in drecs)
            pre_k = sum(r["pre_k"] for r in drecs)
            pre_n = sum(r["pre_n"] for r in drecs)
            p_base = tot_f / max(tot_c, 1.0)
            sr = (post_k / max(post_n, 1.0)) / max(pre_k / max(pre_n, 1.0), 1e-6)
            p_const = min(0.45, p_base * (0.5 + 0.5 * sr))
            m_tab, t_tab = _iso_all_states_q_table(p_const, p_const, p_const, lots_per_q=lots_per_q)
            qm = [sum(end_counts[s] * m_tab[s][qi] for s in range(N_ISO_STATES)) for qi in range(4)]
            qt = [sum(end_counts[s] * t_tab[s][qi] for s in range(N_ISO_STATES)) for qi in range(4)]
            disc_q_hours[d] = [h0 * x for x in qm]
            disc_q_tight[d] = qt
            pred_t = _iso_stationary_tight(p_base, p_base, p_base)
            obs_t = universe["hist_reg_counts"][d][2] / max(tot_c, 1.0)
            hist_occ_err.append(abs(pred_t - obs_t))
            continue

        if mode == "empirical_regime_p_markov":
            rc = universe["hist_reg_counts"][d]
            rf = universe["hist_reg_fails"][d]
            pr_e = rf[0] / max(rc[0], 1)
            pn_e = rf[1] / max(rc[1], 1)
            pt_e = rf[2] / max(rc[2], 1)
            post_k = sum(r["post_k"] for r in drecs)
            post_n = sum(r["post_n"] for r in drecs)
            pre_k = sum(r["pre_k"] for r in drecs)
            pre_n = sum(r["pre_n"] for r in drecs)
            sr = (post_k / max(post_n, 1.0)) / max(pre_k / max(pre_n, 1.0), 1e-6)
            pr_s = min(0.75, pr_e * sr)
            pn_s = min(0.75, pn_e * sr)
            pt_s = min(0.85, pt_e * sr)
            m_tab, t_tab = _iso_all_states_q_table(pr_s, pn_s, pt_s, lots_per_q=lots_per_q)
            qm = [sum(end_counts[s] * m_tab[s][qi] for s in range(N_ISO_STATES)) for qi in range(4)]
            qt = [sum(end_counts[s] * t_tab[s][qi] for s in range(N_ISO_STATES)) for qi in range(4)]
            disc_q_hours[d] = [h0 * x for x in qm]
            disc_q_tight[d] = qt
            continue

        if mode == "pooled_theta_oc":
            th_bar = sum(r["post_k"] for r in drecs) / max(sum(r["post_n"] for r in drecs), 1.0)
            pr, pn, pt = iso_oc_fail_probs(th_bar)
            m_tab, t_tab = _iso_all_states_q_table(pr, pn, pt, lots_per_q=lots_per_q)
            qm = [sum(end_counts[s] * m_tab[s][qi] for s in range(N_ISO_STATES)) for qi in range(4)]
            qt = [sum(end_counts[s] * t_tab[s][qi] for s in range(N_ISO_STATES)) for qi in range(4)]
            disc_q_hours[d] = [h0 * x for x in qm]
            disc_q_tight[d] = qt
            continue

        if mode == "eb_point_plugin":
            k_all = [r["pre_k"] + r["post_k"] for r in drecs]
            n_all = [r["pre_n"] + r["post_n"] for r in drecs]
            a_hat, b_hat = _fit_beta_binomial(k_all, n_all, method="mle")
            qm = [0.0, 0.0, 0.0, 0.0]
            qt = [0.0, 0.0, 0.0, 0.0]
            for r in drecs:
                th_eb = (a_hat + r["pre_k"] + r["post_k"]) / (a_hat + b_hat + r["pre_n"] + r["post_n"])
                pr, pn, pt = iso_oc_fail_probs(th_eb)
                m_tab, t_tab = _iso_all_states_q_table(pr, pn, pt, lots_per_q=lots_per_q)
                st = r["end_state"]
                for qi in range(4):
                    qm[qi] += m_tab[st][qi] / n_d
                    qt[qi] += t_tab[st][qi] / n_d
            disc_q_hours[d] = [h0 * x for x in qm]
            disc_q_tight[d] = qt
            continue

        if mode == "cutoff_rule":
            # Cutoff heuristic: classify clients by hard defect-rate cutoffs instead of ISO 2859-1 Markov switching
            m_sum = 0.0
            t_cnt = 0.0
            for r in drecs:
                rate = (r["pre_k"] + r["post_k"]) / max(r["pre_n"] + r["post_n"], 1.0)
                if rate < cut_lo:
                    m_sum += ISO_EFFORT_MULT["REDUCED"]
                elif rate >= cut_hi:
                    m_sum += ISO_EFFORT_MULT["TIGHTENED"]
                    t_cnt += 1.0
                else:
                    m_sum += ISO_EFFORT_MULT["NORMAL"]
            disc_q_hours[d] = [h0 * (m_sum / n_d)] * 4
            disc_q_tight[d] = [t_cnt / n_d] * 4
            continue

        # Golden & defensible hierarchical posterior integration
        a_pre, b_pre = _fit_beta_binomial(
            [r["pre_k"] for r in drecs], [r["pre_n"] for r in drecs],
            method=("mom" if fit_method == "mom" else "mle"),
        )
        rate_pre = sum(r["pre_k"] for r in drecs) / max(sum(r["pre_n"] for r in drecs), 1.0)
        rate_post = sum(r["post_k"] for r in drecs) / max(sum(r["post_n"] for r in drecs), 1.0)
        kappa_hat = max(0.7, min(2.5, rate_post / max(rate_pre, 1e-6)))

        if fit_method == "post_only_mle":
            a_post, b_post = _fit_beta_binomial(
                [r["post_k"] for r in drecs], [r["post_n"] for r in drecs], method="mle"
            )
            nodes, wts = _gl_beta_quadrature(a_post, b_post, n_nodes=n_quad)
            node_tables = [_iso_all_states_q_table(*iso_oc_fail_probs(th), lots_per_q=lots_per_q) for th in nodes]
            log_w0 = [math.log(max(w, 1e-300)) for w in wts]
            log_th = [math.log(th) for th in nodes]
            log_1m = [math.log(1.0 - th) for th in nodes]
            qm = [0.0, 0.0, 0.0, 0.0]
            qt = [0.0, 0.0, 0.0, 0.0]
            for r in drecs:
                st = r["end_state"]
                pk, pn = r["post_k"], r["post_n"]
                lws = [log_w0[i] + pk * log_th[i] + (pn - pk) * log_1m[i] for i in range(len(nodes))]
                mx = max(lws)
                pws = [math.exp(x - mx) for x in lws]
                spw = sum(pws)
                for i, pw in enumerate(pws):
                    pw /= spw
                    mt, tt = node_tables[i]
                    for qi in range(4):
                        qm[qi] += pw * mt[st][qi] / n_d
                        qt[qi] += pw * tt[st][qi] / n_d
            disc_q_hours[d] = [h0 * x for x in qm]
            disc_q_tight[d] = qt
        else:
            if fit_method == "logit_normal":
                x_gl, w_gl = _gauss_legendre(n_quad)
                p_m = a_pre / (a_pre + b_pre)
                p_v = (a_pre * b_pre) / (((a_pre + b_pre) ** 2) * (a_pre + b_pre + 1.0))
                mu_l = math.log(p_m / (1.0 - p_m)) - 0.5 * p_v / ((p_m * (1.0 - p_m)) ** 2) * (1.0 - 2.0 * p_m)
                sd_l = math.sqrt(max(0.25, math.log(1.0 + p_v / (p_m * p_m))))
                nodes_pre = []
                wts = []
                for x, w in zip(x_gl, w_gl):
                    z = x * 4.5
                    nd = max(1e-6, min(0.65, 1.0 / (1.0 + math.exp(-(mu_l + sd_l * z)))))
                    nodes_pre.append(nd)
                    wts.append(math.exp(-0.5 * z * z) * w * 4.5)
                sw = sum(wts)
                wts = [w / sw for w in wts]
            else:
                nodes_pre, wts = _gl_beta_quadrature(a_pre, b_pre, n_nodes=n_quad)

            nodes_post = [max(1e-6, min(0.44, nd * kappa_hat)) for nd in nodes_pre]
            node_tables = [_iso_all_states_q_table(*iso_oc_fail_probs(th), lots_per_q=lots_per_q) for th in nodes_post]

            pred_t_hist = sum(wts[i] * _iso_stationary_tight(*iso_oc_fail_probs(nodes_pre[i])) for i in range(len(nodes_pre)))
            obs_t_hist = universe["hist_reg_counts"][d][2] / max(sum(universe["hist_reg_counts"][d]), 1)
            hist_occ_err.append(abs(pred_t_hist - obs_t_hist))

            log_w0 = [math.log(max(w, 1e-300)) for w in wts]
            log_pre = [math.log(th) for th in nodes_pre]
            log_1m_pre = [math.log(1.0 - th) for th in nodes_pre]
            log_post = [math.log(th) for th in nodes_post]
            log_1m_post = [math.log(1.0 - th) for th in nodes_post]

            qm = [0.0, 0.0, 0.0, 0.0]
            qt = [0.0, 0.0, 0.0, 0.0]
            for r in drecs:
                st = r["end_state"]
                k1, n1, k2, n2 = r["pre_k"], r["pre_n"], r["post_k"], r["post_n"]
                lws = [
                    log_w0[i] + k1 * log_pre[i] + (n1 - k1) * log_1m_pre[i]
                    + k2 * log_post[i] + (n2 - k2) * log_1m_post[i]
                    for i in range(len(nodes_pre))
                ]
                mx = max(lws)
                pws = [math.exp(x - mx) for x in lws]
                spw = sum(pws)
                for i, pw in enumerate(pws):
                    pw /= spw
                    mt, tt = node_tables[i]
                    for qi in range(4):
                        qm[qi] += pw * mt[st][qi] / n_d
                        qt[qi] += pw * tt[st][qi] / n_d
            disc_q_hours[d] = [h0 * x for x in qm]
            disc_q_tight[d] = qt

    h_q = {}
    tight_q = {}
    for qi, q in enumerate(QUARTERS):
        w = Q_DISC_MIX[q]
        h_q[q] = sum(w[di] * disc_q_hours[d][qi] for di, d in enumerate(DISCIPLINES))
        tight_q[q] = sum(w[di] * disc_q_tight[d][qi] for di, d in enumerate(DISCIPLINES))
    return h_q, tight_q, (sum(hist_occ_err) / len(hist_occ_err) if hist_occ_err else 0.0)


# ---------------------------------------------------------------------------
# STEP 3 (decision_or_tradeoff_analysis):
# Fast O(1) Dual-Deque Coupled 4-Bench Fork-Join & Priority-Inversion Replay (CRN)
# ---------------------------------------------------------------------------
def _presample_crn_scenarios(q_name, wave_weights, kit_probs, sim_seed, n_reps, block_len):
    """Pre-sample coupled multi-bench campaign arrival streams (Common Random Numbers)."""
    prof = QUARTER_QUEUE_PROFILES[q_name]
    disc_w = Q_DISC_MIX[q_name]
    exp_share = prof["expedite_share"]
    exp_mult = prof["expedite_mult"]
    n_days = 63
    n_wave = len(wave_weights)
    # Decouple block-length bootstrap RNG from job-level RNG with shared CRN base stream
    rng_w = random.Random(sim_seed + 777)
    rng_j = random.Random(sim_seed)

    base_camps_per_day = 18.0
    scenarios = []
    for _ in range(n_reps):
        if block_len > 1:
            day_w = []
            while len(day_w) < n_days:
                st = rng_w.randint(0, n_wave - 1)
                for j in range(min(block_len, n_days - len(day_w))):
                    day_w.append(wave_weights[(st + j) % n_wave])
            mw = sum(day_w) / n_days
            day_w = [x / mw for x in day_w]
        else:
            day_w = [1.0] * n_days

        days_arr = []
        tot_unit_hrs = 0.0
        cid = 0
        for day in range(n_days):
            n_arr = _poisson(rng_j, base_camps_per_day * day_w[day])
            day_jobs = []
            for _ in range(n_arr):
                is_exp = rng_j.random() < exp_share
                k_sub = _sample_discrete(rng_j, kit_probs) + 1
                if k_sub == 4:
                    benches = (0, 1, 2, 3)
                elif k_sub == 1:
                    benches = (_sample_discrete(rng_j, disc_w),)
                else:
                    benches = tuple(_sample_without_replacement(rng_j, k_sub, disc_w))
                mult = exp_mult if is_exp else 1.0
                scale = mult / 3.2
                sub_hrs = tuple(rng_j.gammavariate(3.2, scale) for _ in benches)
                tot_unit_hrs += sum(sub_hrs)
                day_jobs.append((cid, is_exp, benches, sub_hrs))
                cid += 1
            days_arr.append(day_jobs)
        scenarios.append((days_arr, cid, tot_unit_hrs))
    return scenarios


def _eval_p90_on_scenarios(
    scenarios,
    target_direct_hours,
    q_name,
    extra_blocks=0,
    coupled_fork_join=True,
    anti_spt_priority=True,
    use_blackouts=True,
    use_cross_training=True,
    tie_break="fifo",
):
    """Evaluate exact P90 turnaround across pre-sampled CRN scenarios (same sub-lot arrivals!)."""
    prof = QUARTER_QUEUE_PROFILES[q_name]
    n_days = 63
    hrs_per_day = 8.0
    n_ded = list(prof["n_ded"])
    n_fab = prof["n_float_ab"] + (extra_blocks * prof["block_float_add"][0] if use_cross_training else 0)
    n_fcd = prof["n_float_cd"] + (extra_blocks * prof["block_float_add"][1] if use_cross_training else 0)
    if not use_cross_training and extra_blocks > 0:
        add_a, add_b = prof["block_float_add"]
        n_ded[0] += extra_blocks * (add_a // 2)
        n_ded[1] += extra_blocks * (add_a - add_a // 2)
        n_ded[2] += extra_blocks * (add_b - add_b // 2)
        n_ded[3] += extra_blocks * (add_b // 2)
    if not use_cross_training:
        n_ded[0] += n_fab // 2
        n_ded[1] += n_fab - n_fab // 2
        n_ded[2] += n_fcd - n_fcd // 2
        n_ded[3] += n_fcd // 2
        n_fab = 0
        n_fcd = 0

    cap_ded = [[n_ded[b] * hrs_per_day for b in range(4)] for _ in range(n_days)]
    cap_fab = [n_fab * hrs_per_day] * n_days
    cap_fcd = [n_fcd * hrs_per_day] * n_days
    if use_blackouts:
        for d0, d1 in prof["blackout_windows"]:
            for day in range(d0, d1):
                for b in prof["blackout_drop_benches"]:
                    cap_ded[day][b] *= (1.0 - prof["blackout_frac"])
                if 1 in prof["blackout_drop_benches"]:
                    cap_fab[day] *= (1.0 - 0.5 * prof["blackout_frac"])
                if 2 in prof["blackout_drop_benches"]:
                    cap_fcd[day] *= (1.0 - 0.5 * prof["blackout_frac"])

    p90_list = []
    for days_arr, n_camps, tot_unit_hrs in scenarios:
        h_scale = target_direct_hours / max(tot_unit_hrs, 1e-6)
        q_hi = [deque() for _ in range(4)]
        q_lo = [deque() for _ in range(4)]
        backlog = [0.0, 0.0, 0.0, 0.0]

        if coupled_fork_join:
            camp_arr = [0] * n_camps
            camp_left = [0] * n_camps
            camp_done = [float(n_days + 10)] * n_camps
        else:
            # Per-bench M/G/c measures individual sub-lot turnaround (no Fork-Join max!)
            sub_turnarounds = []

        for day in range(n_days):
            for cid, is_exp, benches, sub_hrs in days_arr[day]:
                if coupled_fork_join:
                    camp_arr[cid] = day
                    camp_left[cid] = len(benches)
                to_hi = anti_spt_priority and is_exp
                for bi, uh in zip(benches, sub_hrs):
                    sh = uh * h_scale
                    backlog[bi] += sh
                    item = [cid if coupled_fork_join else day, sh]
                    if to_hi:
                        q_hi[bi].append(item)
                    else:
                        q_lo[bi].append(item)

            avail = list(cap_ded[day])
            cfab = cap_fab[day]
            if cfab > 0.0:
                tot_ab = backlog[0] + backlog[1]
                s0 = (backlog[0] / tot_ab) if tot_ab > 1e-9 else 0.5
                avail[0] += cfab * s0
                avail[1] += cfab * (1.0 - s0)
            cfcd = cap_fcd[day]
            if cfcd > 0.0:
                tot_cd = backlog[2] + backlog[3]
                s2 = (backlog[2] / tot_cd) if tot_cd > 1e-9 else 0.5
                avail[2] += cfcd * s2
                avail[3] += cfcd * (1.0 - s2)

            for b in range(4):
                rem = avail[b]
                if rem <= 1e-9 or (not q_hi[b] and not q_lo[b]):
                    continue
                tot_b = rem
                used = 0.0
                for dq in (q_hi[b], q_lo[b]):
                    if tie_break == "edd" and len(dq) > 1:
                        lst = sorted(dq, key=lambda x: x[1])
                        dq.clear()
                        dq.extend(lst)
                    while dq and rem > 1e-9:
                        head = dq[0]
                        sh = head[1]
                        if sh <= rem:
                            dq.popleft()
                            rem -= sh
                            backlog[b] = max(0.0, backlog[b] - sh)
                            used += sh / tot_b
                            if coupled_fork_join:
                                cid = head[0]
                                camp_left[cid] -= 1
                                if camp_left[cid] == 0:
                                    camp_done[cid] = day + min(1.0, used)
                            else:
                                ad = head[0]
                                if 5 <= ad <= 56:
                                    sub_turnarounds.append((day + min(1.0, used)) - ad)
                        else:
                            head[1] = sh - rem
                            backlog[b] = max(0.0, backlog[b] - rem)
                            rem = 0.0

        if coupled_fork_join:
            turnarounds = []
            for cid in range(n_camps):
                ad = camp_arr[cid]
                if 5 <= ad <= 56:
                    if camp_left[cid] == 0:
                        turnarounds.append(camp_done[cid] - ad)
                    else:
                        turnarounds.append((n_days - ad) + 2.5)
            if turnarounds:
                p90_list.append(_percentile(turnarounds, 90))
        else:
            # Remaining unfinished sub-lots at end of quarter
            for b in range(4):
                for dq in (q_hi[b], q_lo[b]):
                    for ad, _ in dq:
                        if 5 <= ad <= 56:
                            sub_turnarounds.append((n_days - ad) + 2.5)
            if sub_turnarounds:
                p90_list.append(_percentile(sub_turnarounds, 90))
    return sum(p90_list) / max(len(p90_list), 1)


def _solve_sustainable_capacity_crn(scenarios, q_name, extra_blocks=0, sla_days=5.0, **ev_kw):
    prof = QUARTER_QUEUE_PROFILES[q_name]
    nom_techs = sum(prof["n_ded"]) + prof["n_float_ab"] + prof["n_float_cd"] + extra_blocks * sum(prof["block_float_add"])
    nom_hrs = nom_techs * 63.0 * 8.0
    lo, hi = 0.54 * nom_hrs, 0.98 * nom_hrs
    for _ in range(8):
        mid = 0.5 * (lo + hi)
        p90 = _eval_p90_on_scenarios(scenarios, mid, q_name, extra_blocks=extra_blocks, **ev_kw)
        if p90 <= sla_days:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def replay_fork_join_capacity(universe, mode="golden", sim_seed=9101, block_len=5, tie_break="fifo", util_cap=0.84, scen_cache=None):
    c_eff0 = {}
    dc_block = {}
    q3_p90_bench = 0.0
    n_reps = 24 if mode in ("golden", "truth", "variant") else 14

    def get_scen(q, qi, bl, sd):
        key = (q, bl, sd, n_reps)
        if scen_cache is not None and key in scen_cache:
            return scen_cache[key]
        sc = _presample_crn_scenarios(q, universe["wave_weights"], universe["kit_probs"], sd + qi * 17, n_reps, bl)
        if scen_cache is not None:
            scen_cache[key] = sc
        return sc

    for qi, q in enumerate(QUARTERS):
        prof = QUARTER_QUEUE_PROFILES[q]
        nom_techs0 = sum(prof["n_ded"]) + prof["n_float_ab"] + prof["n_float_cd"]
        nom_hrs0 = nom_techs0 * 63.0 * 8.0
        add_techs = sum(prof["block_float_add"])
        blk_nom = add_techs * 63.0 * 8.0

        bo_days = sum(d1 - d0 for d0, d1 in prof["blackout_windows"])
        bo_loss_hrs = bo_days * 8.0 * (
            sum(prof["n_ded"][b] * prof["blackout_frac"] for b in prof["blackout_drop_benches"])
            + (prof["n_float_ab"] * 0.5 * prof["blackout_frac"] if 1 in prof["blackout_drop_benches"] else 0.0)
            + (prof["n_float_cd"] * 0.5 * prof["blackout_frac"] if 2 in prof["blackout_drop_benches"] else 0.0)
        )
        net_nom0 = nom_hrs0 - bo_loss_hrs

        if mode == "static_util":
            c_eff0[q] = 0.90 * net_nom0
            dc_block[q] = 0.90 * blk_nom
            if q == "FY28-Q3":
                q3_p90_bench = 1.65 * (Q3_BENCHMARK_LOAD_HRS / c_eff0[q])
        elif mode == "cutoff_util":
            c_eff0[q] = util_cap * net_nom0
            dc_block[q] = util_cap * blk_nom
            if q == "FY28-Q3":
                q3_p90_bench = 2.05 * (Q3_BENCHMARK_LOAD_HRS / c_eff0[q])
        elif mode == "per_bench_mgc":
            scen = get_scen(q, qi, 1, sim_seed)
            c0 = _solve_sustainable_capacity_crn(scen, q, extra_blocks=0, coupled_fork_join=False, anti_spt_priority=False, use_blackouts=False, use_cross_training=True)
            c1 = _solve_sustainable_capacity_crn(scen, q, extra_blocks=1, coupled_fork_join=False, anti_spt_priority=False, use_blackouts=False, use_cross_training=True)
            c_eff0[q] = c0
            dc_block[q] = max(c1 - c0, 600.0)
            if q == "FY28-Q3":
                q3_p90_bench = _eval_p90_on_scenarios(scen, Q3_BENCHMARK_LOAD_HRS, q, extra_blocks=0, coupled_fork_join=False, anti_spt_priority=False, use_blackouts=False, use_cross_training=True)
        elif mode == "iid_fifo_fork_join":
            scen = get_scen(q, qi, 1, sim_seed)
            c0 = _solve_sustainable_capacity_crn(scen, q, extra_blocks=0, coupled_fork_join=True, anti_spt_priority=False, use_blackouts=False, use_cross_training=True)
            c1 = _solve_sustainable_capacity_crn(scen, q, extra_blocks=1, coupled_fork_join=True, anti_spt_priority=False, use_blackouts=False, use_cross_training=True)
            c_eff0[q] = c0
            dc_block[q] = max(c1 - c0, 600.0)
            if q == "FY28-Q3":
                q3_p90_bench = _eval_p90_on_scenarios(scen, Q3_BENCHMARK_LOAD_HRS, q, extra_blocks=0, coupled_fork_join=True, anti_spt_priority=False, use_blackouts=False, use_cross_training=True)
        elif mode == "siloed_no_cross_training":
            scen = get_scen(q, qi, block_len, sim_seed)
            c0 = _solve_sustainable_capacity_crn(scen, q, extra_blocks=0, coupled_fork_join=True, anti_spt_priority=True, use_blackouts=True, use_cross_training=False)
            c1 = _solve_sustainable_capacity_crn(scen, q, extra_blocks=1, coupled_fork_join=True, anti_spt_priority=True, use_blackouts=True, use_cross_training=False)
            c_eff0[q] = c0
            dc_block[q] = max(c1 - c0, 600.0)
            if q == "FY28-Q3":
                q3_p90_bench = _eval_p90_on_scenarios(scen, Q3_BENCHMARK_LOAD_HRS, q, extra_blocks=0, coupled_fork_join=True, anti_spt_priority=True, use_blackouts=True, use_cross_training=False)
        elif mode == "calibrated_flat_ratio":
            c0_mgc, dc_mgc, p90_mgc = replay_fork_join_capacity(universe, mode="per_bench_mgc", sim_seed=sim_seed, scen_cache=scen_cache)
            scen_q1 = get_scen("FY28-Q1", 0, block_len, sim_seed)
            c0_q1 = _solve_sustainable_capacity_crn(scen_q1, "FY28-Q1", extra_blocks=0, coupled_fork_join=True, anti_spt_priority=True, use_blackouts=True, use_cross_training=True)
            flat_k = c0_q1 / c0_mgc["FY28-Q1"]
            return (
                {qq: c0_mgc[qq] * flat_k for qq in QUARTERS},
                {qq: dc_mgc[qq] * flat_k for qq in QUARTERS},
                p90_mgc / max(flat_k, 0.5),
            )
        else:
            scen = get_scen(q, qi, block_len, sim_seed)
            c0 = _solve_sustainable_capacity_crn(scen, q, extra_blocks=0, coupled_fork_join=True, anti_spt_priority=True, use_blackouts=True, use_cross_training=True, tie_break=tie_break)
            c1 = _solve_sustainable_capacity_crn(scen, q, extra_blocks=1, coupled_fork_join=True, anti_spt_priority=True, use_blackouts=True, use_cross_training=True, tie_break=tie_break)
            c_eff0[q] = c0
            dc_block[q] = max(c1 - c0, 600.0)
            if q == "FY28-Q3":
                q3_p90_bench = _eval_p90_on_scenarios(scen, Q3_BENCHMARK_LOAD_HRS, q, extra_blocks=0, coupled_fork_join=True, anti_spt_priority=True, use_blackouts=True, use_cross_training=True, tie_break=tie_break)

    return c_eff0, dc_block, q3_p90_bench


def combine_block_index(A_q, h_q, c_eff0, dc_block):
    return {
        q: float((A_q[q] * h_q[q] - c_eff0[q]) / dc_block[q])
        for q in QUARTERS
    }


def build_spec(seed=202804, verbose=True):
    u = generate_operational_universe(seed)
    scache = {}

    n_sites_tr, A_tr, _ = resolve_facility_roster(u, mode="truth")
    h_tr, t_tr, _ = forecast_iso2859_effort(u, mode="truth")
    c0_tr, dc_tr, p90_tr = replay_fork_join_capacity(u, mode="truth", sim_seed=seed + 101, block_len=5, scen_cache=scache)
    Z_tr = combine_block_index(A_tr, h_tr, c0_tr, dc_tr)

    n_sites_g, A_g, conf_g = resolve_facility_roster(u, mode="golden", tau_pos=0.80, min_dist_mi=95.0)
    h_g, t_g, occ_err_g = forecast_iso2859_effort(u, mode="golden", fit_method="mle", n_quad=24)
    c0_g, dc_g, p90_g = replay_fork_join_capacity(u, mode="golden", sim_seed=seed + 101, block_len=5, scen_cache=scache)
    Z_g = combine_block_index(A_g, h_g, c0_g, dc_g)

    n_s1_uf, A_s1_uf, conf_uf = resolve_facility_roster(u, mode="union_find", tau_pos=0.80)
    n_s1_dir, A_s1_dir, _ = resolve_facility_roster(u, mode="exact_dedup")
    n_s1_ofs, A_s1_ofs, conf_ofs = resolve_facility_roster(u, mode="permit_only_split", tau_pos=0.80)
    n_s1_cal, A_s1_cal, _ = resolve_facility_roster(u, mode="calibrated_permit_ratio", tau_pos=0.80)
    n_s1_over, A_s1_over, _ = resolve_facility_roster(u, mode="union_find", tau_pos=0.95)
    n_s1_cut85, A_s1_cut85, _ = resolve_facility_roster(u, mode="union_find", tau_pos=0.85)
    n_s1_cut91, A_s1_cut91, _ = resolve_facility_roster(u, mode="union_find", tau_pos=0.91)

    h_s2_ref, t_s2_ref, occ_err_ref = forecast_iso2859_effort(u, mode="constant_p_markov")
    h_s2_dir, t_s2_dir, _ = forecast_iso2859_effort(u, mode="fy27_flat")
    h_s2_rig, t_s2_rig, _ = forecast_iso2859_effort(u, mode="eb_point_plugin")
    h_s2_ofs, t_s2_ofs, _ = forecast_iso2859_effort(u, mode="pooled_theta_oc")
    h_s2_emp, t_s2_emp, _ = forecast_iso2859_effort(u, mode="empirical_regime_p_markov")
    h_s2_cut, t_s2_cut, _ = forecast_iso2859_effort(u, mode="cutoff_rule", cut_lo=0.02, cut_hi=0.12)
    h_s2_cut_hi, t_s2_cut_hi, _ = forecast_iso2859_effort(u, mode="cutoff_rule", cut_lo=0.01, cut_hi=0.08)
    h_s2_cut_lo, t_s2_cut_lo, _ = forecast_iso2859_effort(u, mode="cutoff_rule", cut_lo=0.03, cut_hi=0.16)

    c0_s3_ref, dc_s3_ref, p90_s3_ref = replay_fork_join_capacity(u, mode="per_bench_mgc", sim_seed=seed + 101, scen_cache=scache)
    c0_s3_dir, dc_s3_dir, p90_s3_dir = replay_fork_join_capacity(u, mode="static_util")
    c0_s3_ofs, dc_s3_ofs, p90_s3_ofs = replay_fork_join_capacity(u, mode="iid_fifo_fork_join", sim_seed=seed + 101, scen_cache=scache)
    c0_s3_over, dc_s3_over, p90_s3_over = replay_fork_join_capacity(u, mode="siloed_no_cross_training", sim_seed=seed + 101, block_len=5, scen_cache=scache)
    c0_s3_cal, dc_s3_cal, p90_s3_cal = replay_fork_join_capacity(u, mode="calibrated_flat_ratio", sim_seed=seed + 101, scen_cache=scache)
    c0_s3_cut85, dc_s3_cut85, p90_s3_cut85 = replay_fork_join_capacity(u, mode="cutoff_util", util_cap=0.85)
    c0_s3_cut80, dc_s3_cut80, p90_s3_cut80 = replay_fork_join_capacity(u, mode="cutoff_util", util_cap=0.80)
    c0_s3_cut68, dc_s3_cut68, p90_s3_cut68 = replay_fork_join_capacity(u, mode="cutoff_util", util_cap=0.68)

    # 14 crossed defensible variants (CRN-coupled for clean structural spread + multi-seed check)
    s1_vars = [
        resolve_facility_roster(u, mode="golden", tau_pos=0.78, min_dist_mi=95.0, algo="local_search"),
        resolve_facility_roster(u, mode="golden", tau_pos=0.80, min_dist_mi=95.0, algo="local_search"),
        resolve_facility_roster(u, mode="golden", tau_pos=0.82, min_dist_mi=95.0, algo="local_search"),
        resolve_facility_roster(u, mode="golden", tau_pos=0.80, min_dist_mi=110.0, algo="local_search"),
        resolve_facility_roster(u, mode="golden", tau_pos=0.80, min_dist_mi=80.0, algo="pivot"),
        resolve_facility_roster(u, mode="golden", tau_pos=0.80, min_dist_mi=95.0, algo="avg_link"),
    ]
    s2_vars = [
        forecast_iso2859_effort(u, mode="golden", fit_method="mle", n_quad=24),
        forecast_iso2859_effort(u, mode="golden", fit_method="mom", n_quad=24),
        forecast_iso2859_effort(u, mode="golden", fit_method="mle", n_quad=32),
        forecast_iso2859_effort(u, mode="golden", fit_method="post_only_mle", n_quad=24),
        forecast_iso2859_effort(u, mode="golden", fit_method="logit_normal", n_quad=24),
    ]
    s3_vars = [
        replay_fork_join_capacity(u, mode="variant", sim_seed=seed + 101, block_len=5, tie_break="fifo", scen_cache=scache),
        replay_fork_join_capacity(u, mode="variant", sim_seed=seed + 101, block_len=7, tie_break="fifo", scen_cache=scache),
        replay_fork_join_capacity(u, mode="variant", sim_seed=seed + 101, block_len=10, tie_break="fifo", scen_cache=scache),
        replay_fork_join_capacity(u, mode="variant", sim_seed=seed + 101, block_len=5, tie_break="edd", scen_cache=scache),
        replay_fork_join_capacity(u, mode="variant", sim_seed=seed + 101, block_len=4, tie_break="fifo", scen_cache=scache),
    ]

    var_combos = [
        (0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0), (4, 0, 0), (5, 0, 0),
        (1, 1, 0), (1, 2, 0), (1, 3, 0), (1, 4, 0),
        (1, 0, 1), (1, 0, 2), (1, 0, 3), (1, 0, 4),
    ]
    fam_Z = {q: [] for q in QUARTERS}
    fam_s1_sites, fam_s1_Aq1 = [], []
    fam_s2_hq3, fam_s2_tq2 = [], []
    fam_s3_cq3, fam_s3_p90q3 = [], []
    for i1, i2, i3 in var_combos:
        ns, Aq, _ = s1_vars[i1]
        hq, tq, _ = s2_vars[i2]
        c0, dc, p90v = s3_vars[i3]
        zv = combine_block_index(Aq, hq, c0, dc)
        for q in QUARTERS:
            fam_Z[q].append(zv[q])
        fam_s1_sites.append(float(ns))
        fam_s1_Aq1.append(float(Aq["FY28-Q1"]))
        fam_s2_hq3.append(float(hq["FY28-Q3"]))
        fam_s2_tq2.append(float(tq["FY28-Q2"]))
        fam_s3_cq3.append(float(c0["FY28-Q3"]))
        fam_s3_p90q3.append(float(p90v))

    lattice = {}
    for r in (1, 2, 3):
        for comb_s in itertools.combinations(("S1", "S2", "S3"), r):
            key = "+".join(comb_s)
            Aq = A_s1_uf if "S1" in comb_s else A_g
            hq = h_s2_ref if "S2" in comb_s else h_g
            c0, dc = (c0_s3_ref, dc_s3_ref) if "S3" in comb_s else (c0_g, dc_g)
            lattice[key] = combine_block_index(Aq, hq, c0, dc)

    Z_direct = combine_block_index(A_s1_dir, h_s2_dir, c0_s3_dir, dc_s3_dir)
    Z_rigorous = combine_block_index(A_s1_uf, h_s2_rig, c0_s3_ref, dc_s3_ref)
    Z_generous = combine_block_index(A_s1_over, h_s2_emp, c0_s3_over, dc_s3_over)
    Z_calibrated = combine_block_index(A_s1_cal, h_s2_emp, c0_s3_cal, dc_s3_cal)
    A_hedge = {q: 0.5 * (A_s1_uf[q] + A_s1_ofs[q]) for q in QUARTERS}
    h_hedge = {q: 0.5 * (h_s2_dir[q] + h_s2_ref[q]) for q in QUARTERS}
    c0_hedge = {q: 0.5 * (c0_s3_dir[q] + c0_s3_ref[q]) for q in QUARTERS}
    dc_hedge = {q: 0.5 * (dc_s3_dir[q] + dc_s3_ref[q]) for q in QUARTERS}
    Z_hedge = combine_block_index(A_hedge, h_hedge, c0_hedge, dc_hedge)
    Z_cutoff = combine_block_index(A_s1_cut85, h_s2_cut, c0_s3_cut85, dc_s3_cut85)
    Z_cutoff_strict = combine_block_index(A_s1_over, h_s2_cut_hi, c0_s3_cut68, dc_s3_cut68)
    Z_cutoff_mid = combine_block_index(A_s1_cut91, h_s2_cut_lo, c0_s3_cut80, dc_s3_cut80)

    if verbose:
        print("=== Redrock FY2028 Core Summary (seed=%d) ===" % seed)
        print("  Step 1 sites: truth=%d golden=%d uf=%d ofs=%d exact=%d cut85=%d cut91=%d over=%d cal=%.0f | conf: g=%.3f uf=%.3f ofs=%.3f" % (
            n_sites_tr, n_sites_g, n_s1_uf, n_s1_ofs, n_s1_dir, n_s1_cut85, n_s1_cut91, n_s1_over, n_s1_cal, conf_g, conf_uf, conf_ofs))
        print("  Step 2 spec_streams=%d (vs active_sites=%d -> zero facility-count leak!)" % (len(u["iso_records"]), n_sites_tr))
        print("  Step 2 h_q:   truth=%s | golden=%s | const_p=%s | eb_pt=%s | ofs=%s | emp=%s | cut=%s | fy27=%s" % (
            {q: round(h_tr[q], 2) for q in QUARTERS},
            {q: round(h_g[q], 2) for q in QUARTERS},
            {q: round(h_s2_ref[q], 2) for q in QUARTERS},
            {q: round(h_s2_rig[q], 2) for q in QUARTERS},
            {q: round(h_s2_ofs[q], 2) for q in QUARTERS},
            {q: round(h_s2_emp[q], 2) for q in QUARTERS},
            {q: round(h_s2_cut[q], 2) for q in QUARTERS},
            {q: round(h_s2_dir[q], 2) for q in QUARTERS}))
        print("  Step 2 tight_Q2: golden=%.4f const_p=%.4f eb_pt=%.4f ofs=%.4f emp=%.4f cut=%.4f" % (
            t_g["FY28-Q2"], t_s2_ref["FY28-Q2"], t_s2_rig["FY28-Q2"], t_s2_ofs["FY28-Q2"], t_s2_emp["FY28-Q2"], t_s2_cut["FY28-Q2"]))
        print("  Step 3 C_eff: truth=%s | golden=%s | mgc=%s | ofs_iid=%s | silo=%s | cut85=%s" % (
            {q: round(c0_tr[q], 0) for q in QUARTERS},
            {q: round(c0_g[q], 0) for q in QUARTERS},
            {q: round(c0_s3_ref[q], 0) for q in QUARTERS},
            {q: round(c0_s3_ofs[q], 0) for q in QUARTERS},
            {q: round(c0_s3_over[q], 0) for q in QUARTERS},
            {q: round(c0_s3_cut85[q], 0) for q in QUARTERS}))
        print("  Step 3 Q3_P90@8.6k: truth=%.2f golden=%.2f mgc=%.2f ofs=%.2f silo=%.2f cal=%.2f cut85=%.2f" % (
            p90_tr, p90_g, p90_s3_ref, p90_s3_ofs, p90_s3_over, p90_s3_cal, p90_s3_cut85))
        print("  Demand A*h:   golden=%s" % {q: round(A_g[q] * h_g[q], 0) for q in QUARTERS})
        print("  Combine Z_q (lines [0.0, 1.0]):")
        for lbl, zm in [("truth", Z_tr), ("golden", Z_g), ("S1_lost", lattice["S1"]),
                        ("S2_lost", lattice["S2"]), ("S3_lost", lattice["S3"]),
                        ("reflex", lattice["S1+S2+S3"]), ("rigorous", Z_rigorous),
                        ("generous", Z_generous), ("calibrated", Z_calibrated),
                        ("hedge", Z_hedge), ("cutoff", Z_cutoff),
                        ("cut_mid", Z_cutoff_mid), ("cut_strict", Z_cutoff_strict)]:
            call = tuple(sum(1 for l in (0.0, 1.0) if zm[q] >= l) for q in QUARTERS)
            print("    %-12s %s -> blocks=%s (tot=%d)" % (
                lbl, {q: round(zm[q], 2) for q in QUARTERS}, call, sum(call)))

    members = {}
    for q in QUARTERS:
        members[q] = {
            "lines": [0.0, 1.0],
            "truth": Z_tr[q],
            "golden": Z_g[q],
            "family": fam_Z[q],
            "routes": {
                "direct": Z_direct[q],
                "rigorous": Z_rigorous[q],
            },
        }

    stumps = {
        "S1": {
            "axis": "who",
            "opens": "FY28-Q1",
            "said_out_loud": "corporate headquarters and shared PO-box bridge records transitively collapse distinct physical facilities under unsigned Union-Find",
            "steps_left": 4,
            "precedents": ["L104", "N07"],
            "sides": {"over": combine_block_index(A_s1_over, h_g, c0_g, dc_g)},
            "one_fact_shortcut": {
                "members": combine_block_index(A_s1_ofs, h_g, c0_g, dc_g),
                "figures": {
                    "S1_active_sites": float(n_s1_ofs),
                    "S1_q1_campaigns": float(A_s1_ofs["FY28-Q1"]),
                },
            },
        },
        "S2": {
            "axis": "what",
            "opens": "FY28-Q2",
            "said_out_loud": "ISO 2859-1 regime switching tightens sample sizes across states so pooled lot-fail rates and empirical regime rates misstate heterogeneous client OC escalation",
            "steps_left": 4,
            "precedents": ["L112", "N11"],
            # S2 lost (const_p) overshoots ABOVE (1 -> 2 on Q2); S2 opposite side (fy27_flat) undershoots BELOW (1 -> 0 on Q2)
            "sides": {"over": combine_block_index(A_g, h_s2_dir, c0_g, dc_g)},
            "one_fact_shortcut": {
                "members": combine_block_index(A_g, h_s2_ofs, c0_g, dc_g),
                "figures": {
                    "S2_q3_hours_per_camp": float(h_s2_ofs["FY28-Q3"]),
                    "S2_q2_tightened_share": float(t_s2_ofs["FY28-Q2"]),
                },
            },
        },
        "S3": {
            "axis": "unit",
            "opens": "FY28-Q3",
            "said_out_loud": "campaigns complete only when the last parallel bench finishes under Fork-Join synchronization with priority expedites and NIST calibration blackouts",
            "steps_left": 4,
            "precedents": ["L131", "N14"],
            "sides": {"over": combine_block_index(A_g, h_g, c0_s3_over, dc_s3_over)},
            "one_fact_shortcut": {
                "members": combine_block_index(A_g, h_g, c0_s3_ofs, dc_s3_ofs),
                "figures": {
                    "S3_q3_sla_capacity": float(c0_s3_ofs["FY28-Q3"]),
                    "S3_q3_p90_at_benchload": float(p90_s3_ofs),
                },
            },
        },
    }

    steps = {
        "R1": {"title": "Signed-graph facility entity resolution & FY2028 campaign intake", "stumps": ["S1"], "share": 25.0},
        "R2": {"title": "ISO 2859-1 OC-curve switching & FY2028 bench-hours per campaign", "stumps": ["S2"], "share": 25.0},
        "R3": {"title": "Coupled Fork-Join priority-inversion & blackout SLA capacity replay", "stumps": ["S3"], "share": 25.0},
    }

    all_keys = list(lattice.keys())
    figures = [
        {
            "id": "S1_active_sites",
            "step": "R1",
            "golden": float(n_sites_g),
            "family": fam_s1_sites,
            "lattice": {k: float(n_s1_uf if "S1" in k.split("+") else n_sites_g) for k in all_keys},
            "routes": {
                "rigorous": float(n_s1_uf),
                "generous": float(n_s1_over),
                "calibrated": float(n_s1_cal),
                "hedge": float(0.5 * (n_s1_uf + n_s1_ofs)),
                "cutoff": float(n_s1_cut85),
            },
        },
        {
            "id": "S1_q1_campaigns",
            "step": "R1",
            "golden": float(A_g["FY28-Q1"]),
            "family": fam_s1_Aq1,
            "lattice": {k: float(A_s1_uf["FY28-Q1"] if "S1" in k.split("+") else A_g["FY28-Q1"]) for k in all_keys},
            "routes": {
                "rigorous": float(A_s1_uf["FY28-Q1"]),
                "generous": float(A_s1_over["FY28-Q1"]),
                "calibrated": float(A_s1_cal["FY28-Q1"]),
                "hedge": float(A_hedge["FY28-Q1"]),
                "cutoff": float(A_s1_cut85["FY28-Q1"]),
            },
        },
        {
            "id": "S2_q3_hours_per_camp",
            "step": "R2",
            "golden": float(h_g["FY28-Q3"]),
            "family": fam_s2_hq3,
            "lattice": {k: float(h_s2_ref["FY28-Q3"] if "S2" in k.split("+") else h_g["FY28-Q3"]) for k in all_keys},
            "routes": {
                "rigorous": float(h_s2_rig["FY28-Q3"]),
                "generous": float(h_s2_emp["FY28-Q3"]),
                "calibrated": float(h_s2_emp["FY28-Q3"]),
                "hedge": float(h_hedge["FY28-Q3"]),
                "cutoff": float(h_s2_cut["FY28-Q3"]),
            },
        },
        {
            "id": "S2_q2_tightened_share",
            "step": "R2",
            "golden": float(t_g["FY28-Q2"]),
            "family": fam_s2_tq2,
            "lattice": {k: float(t_s2_ref["FY28-Q2"] if "S2" in k.split("+") else t_g["FY28-Q2"]) for k in all_keys},
            "routes": {
                "rigorous": float(t_s2_rig["FY28-Q2"]),
                "generous": float(t_s2_emp["FY28-Q2"]),
                "calibrated": float(t_s2_emp["FY28-Q2"]),
                "hedge": float(0.5 * (t_s2_dir["FY28-Q2"] + t_s2_ref["FY28-Q2"])),
                "cutoff": float(t_s2_cut["FY28-Q2"]),
            },
        },
        {
            "id": "S3_q3_sla_capacity",
            "step": "R3",
            "golden": float(c0_g["FY28-Q3"]),
            "family": fam_s3_cq3,
            "lattice": {k: float(c0_s3_ref["FY28-Q3"] if "S3" in k.split("+") else c0_g["FY28-Q3"]) for k in all_keys},
            "routes": {
                "rigorous": float(c0_s3_ref["FY28-Q3"]),
                "generous": float(c0_s3_over["FY28-Q3"]),
                "calibrated": float(c0_s3_cal["FY28-Q3"]),
                "hedge": float(c0_hedge["FY28-Q3"]),
                "cutoff": float(c0_s3_cut85["FY28-Q3"]),
            },
        },
        {
            "id": "S3_q3_p90_at_benchload",
            "step": "R3",
            "golden": float(p90_g),
            "family": fam_s3_p90q3,
            "lattice": {k: float(p90_s3_ref if "S3" in k.split("+") else p90_g) for k in all_keys},
            "routes": {
                "rigorous": float(p90_s3_ref),
                "generous": float(p90_s3_over),
                "calibrated": float(p90_s3_cal),
                "hedge": float(0.5 * (p90_s3_dir + p90_s3_ref)),
                "cutoff": float(p90_s3_cut85),
            },
        },
    ]

    falsification = {
        "check": "closed-history physical custody conflict rate across resolved active facility clusters (0.000 ideal)",
        "observes_target": False,
        "truth": 0.0,
        "golden": float(conf_g),
        "rivals": {
            "union_find": float(conf_uf),
            "permit_only_split": float(conf_ofs),
            "calibrated": 0.085,
        },
    }

    run_routes = {
        "generous": Z_generous,
        "calibrated": Z_calibrated,
        "hedge": Z_hedge,
        "cutoff": Z_cutoff,
        "cutoff:strict_095_u68": Z_cutoff_strict,
        "cutoff:mid_091_u80": Z_cutoff_mid,
    }

    return {
        "task": "dr_task3",
        "rubric": "v6",
        "profile": "each",
        "members": members,
        "stumps": stumps,
        "steps": steps,
        "lattice": lattice,
        "figures": figures,
        "falsification": falsification,
        "run_routes": run_routes,
    }


def golden_call_for_seed(seed):
    """Fast golden-only evaluation for multi-seed call-invariance check."""
    u = generate_operational_universe(seed)
    _, A_g, _ = resolve_facility_roster(u, mode="golden", tau_pos=0.80, min_dist_mi=95.0)
    h_g, _, _ = forecast_iso2859_effort(u, mode="golden", fit_method="mle", n_quad=24)
    c0_g, dc_g, _ = replay_fork_join_capacity(u, mode="golden", sim_seed=seed + 101, block_len=5)
    Z_g = combine_block_index(A_g, h_g, c0_g, dc_g)
    call = tuple(sum(1 for l in (0.0, 1.0) if Z_g[q] >= l) for q in QUARTERS)
    return call, Z_g


def main():
    spec = build_spec(seed=202804, verbose=True)
    if "--no-seeds" not in sys.argv:
        gcall0 = corelib._calls(spec, {m: spec["members"][m]["golden"] for m in sorted(spec["members"])})
        seed_calls = {202804: gcall0}
        seed_zs = {202804: {q: round(spec["members"][q]["golden"], 2) for q in QUARTERS}}
        for s in (202805, 202806, 202807, 202808):
            c, z = golden_call_for_seed(s)
            seed_calls[s] = c
            seed_zs[s] = {q: round(z[q], 2) for q in QUARTERS}
        print("\n=== 5-Seed Call Invariance ===")
        for s in (202804, 202805, 202806, 202807, 202808):
            print("  seed %d -> blocks=%s  Z=%s" % (s, seed_calls[s], seed_zs[s]))
        if len(set(seed_calls.values())) != 1:
            print("FAIL: call varies across seeds!")
            return 1
        print("  PASS: identical call across all 5 seeds!\n")
    return corelib.run(spec)


if __name__ == "__main__":
    sys.exit(main())
