#!/usr/bin/env python3
"""Core mathematical engine and v4-hardened corelib verification for ag_task7.

Organisation: Pacific Cascade Health Authority (British Columbia, Canada, CAD)
Domain: healthcare-delivery-health-economics / provider-quality-risk-adjustment / comparative-explanation (Shape 03)
Decision: True 2027 risk-adjusted acute inpatient cost per episode (CAD) across 7 British Columbia hospitals:
  - Remediation Required (>= CAD 11,500 / episode)
  - Peer Watchlist (CAD 9,800 to < 11,500 / episode)
  - Benchmark Efficient (< CAD 9,800 / episode)

Zero artificial pins: every figure is literal CAD per acute episode from exact double-entry hospital cost
accounting across 6 tightly interlinked production datasets (D1..D6):
  TrueCost_h = BaseDirectCost_h + C1_h (Hub Diagnostic GL Conservation) + C2_h (Referral Transfer & ALC Congestion)
               + C3_h (Bipartite Travelling-Auditor EHR Coding Adjustment)
  - C1 (S1: conservation_residual_attribution): Reconciles 156 hub-week regional diagnostic GL statements (D4,
    which report total tests, flat chargebacks, and actual GL spend WITHOUT modality breakdown) 1:1 against
    hospital modality requisitions (D2) linked via D1 & crosswalk to recover true unit modality costs
    (MRI_3T, PET_CT, MOLECULAR_PATH, ROUTINE_LAB) and attribute true diagnostic hub costs per episode.
  - C2 (S2: position_on_network_effect): Links inter-hospital acute-to-step-down transfer chains (D3) to
    receiving-site 2026 daily step-down occupancy (D6) and inpatient discharge episodes (D1) to estimate the
    nonlinear >91% occupancy ALC bed-block cliff and evaluate budgeted 2027 receiving-site step-down occupancy
    (where PG-NORTH rises from 2026 mean ~0.892 to 0.972 after the 2027 northern transitional ward consolidation,
    defeating both 2026 empirical hospital averages and linear occupancy models!).
  - C3 (S3: local_standards_linked_by_shared_raters): Solves the connected bipartite hospital-by-travelling-auditor
    fixed-effects model (D5, linked by episode_id to D1) anchored to the Provincial Reference Consensus Panel
    (which audits only VICT-GEN and KELO-MED) to strip auditor severity bias and recover true hospital EHR
    upcoding cost adjustments.
"""
import os
import sys
import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 7077
TIER_LINES = [9800.0, 11500.0]  # Benchmark < 9800 | Watchlist 9800..11500 | Remediation >= 11500 CAD/episode

HOSPITALS = ["VICT-GEN", "NANA-REG", "KELO-MED", "KAML-RIV", "PG-NORTH", "VERN-VAL", "COUR-BAY"]
MODALITIES = ["MRI_3T", "PET_CT", "MOLECULAR_PATH", "ROUTINE_LAB"]
HUB_NAMES = ["HUB-VAN-ISL", "HUB-OKAN-THOMP", "HUB-NORTH-BC"]

# Real BC hospital step-down ALC bed-day cost & inter-facility ambulance rate (in D6 hospital GL)
ALC_BED_DAY_CAD = 640.0
TRANSFER_TRANSPORT_CAD = 820.0

# True diagnostic hub modality unit costs (CAD per test - unobserved in any schedule, recovered by closing D2+D4 GL!)
TRUE_MOD_COSTS = np.array([690.0, 1540.0, 520.0, 26.0], dtype=float)
NOMINAL_FLAT_CHARGEBACK = 305.0  # Legacy flat internal transfer charge per diagnostic order unit in D2 & D4

# True nonlinear step-down ALC congestion bed-block physics (recovered blindly from D3 + D6):
# ALC_wait_days = a0 + a1 * max(0, receiver_occ - occ_thresh)^gamma (classic >91% hospital bed-block cliff!)
TRUE_ALC_A0 = 0.85
TRUE_ALC_A1 = 6800.0
TRUE_ALC_THRESH = 0.912
TRUE_ALC_GAMMA = 2.40

# Travelling physician auditors (AUD-01..AUD-12) + Provincial Reference Consensus Panel (PROV-REF-PANEL, bias = 0.0!)
# PROV-REF-PANEL only audits VICT-GEN and KELO-MED (never touches VERN-VAL!).
# Lenient auditors (+0.18..+0.22) heavily audit VERN-VAL so raw VERN-VAL audit gap looks near 0.04!
# Strict auditors (-0.16..-0.19) heavily audit VICT-GEN & KELO-MED so raw audit gaps look inflated (+0.21)!
AUDITORS = [
    ("PROV-REF-PANEL", 0.00, ["VICT-GEN", "KELO-MED"]),
    ("AUD-01", -0.19, ["VICT-GEN", "NANA-REG"]),
    ("AUD-02", -0.18, ["VICT-GEN", "KELO-MED"]),
    ("AUD-03", -0.16, ["KELO-MED", "COUR-BAY"]),
    ("AUD-04", -0.05, ["VICT-GEN", "KAML-RIV"]),
    ("AUD-05", +0.02, ["KELO-MED", "PG-NORTH"]),
    ("AUD-06", +0.06, ["NANA-REG", "COUR-BAY"]),
    ("AUD-07", +0.08, ["KAML-RIV", "PG-NORTH"]),
    ("AUD-08", +0.18, ["KELO-MED", "VERN-VAL"]),
    ("AUD-09", +0.21, ["KAML-RIV", "VERN-VAL"]),
    ("AUD-10", +0.22, ["PG-NORTH", "VERN-VAL"]),
    ("AUD-11", +0.20, ["NANA-REG", "VERN-VAL"]),
    ("AUD-12", -0.11, ["VICT-GEN", "COUR-BAY"]),
]

# True hospital parameters across 7 BC hospitals:
# Open members (each crossing 11,500 Remediation via ONE independent stump):
#   KAML-RIV -> S1 (heavy PET_CT & MOLECULAR_PATH -> true hub C1 ~2,989 vs flat per-order ~1,050; drops < 11,500 if S1 lost!)
#   PG-NORTH -> S2 (high transfer rate into northern step-down rising from 2026 mean ~0.892 to 2027 budgeted 0.972 -> true C2 ~2,849 vs 2026 empirical/flat/linear ~1,050; drops < 11,500 if S2 lost!)
#   VERN-VAL -> S3 (heavy EHR upcoding +0.245 masked by lenient auditors -> true C3 ~2,336 vs raw ~300; drops < 11,500 if S3 lost!)
# Forced members:
#   VICT-GEN, KELO-MED, NANA-REG -> Peer Watchlist (9,800..11,500); high routine-lab volume + strict auditors push VICT/KELO > 11,500 under shortcuts!
#   COUR-BAY -> Benchmark Efficient (< 9,800)
HOSP_PARAMS = {
    "VICT-GEN": dict(
        episodes_2027=5200, direct_per_raw_cmi=9180.0, raw_cmi=1.32,
        orders_per_ep=[0.32, 0.08, 0.25, 7.85],
        xfer_rate=0.090, recv_occ_2026_base=0.835, recv_occ_2027=0.820, own_occ_base=0.840,
        true_upcode=0.025, hub_id=0, stepdown_id="SD-VAN-ISL-S",
    ),
    "NANA-REG": dict(
        episodes_2027=3800, direct_per_raw_cmi=8560.0, raw_cmi=1.18,
        orders_per_ep=[0.55, 0.28, 0.48, 3.90],
        xfer_rate=0.160, recv_occ_2026_base=0.880, recv_occ_2027=0.875, own_occ_base=0.870,
        true_upcode=0.045, hub_id=0, stepdown_id="SD-VAN-ISL-C",
    ),
    "KELO-MED": dict(
        episodes_2027=4800, direct_per_raw_cmi=9160.0, raw_cmi=1.28,
        orders_per_ep=[0.35, 0.10, 0.28, 7.35],
        xfer_rate=0.095, recv_occ_2026_base=0.845, recv_occ_2027=0.830, own_occ_base=0.850,
        true_upcode=0.030, hub_id=1, stepdown_id="SD-OKAN-CENT",
    ),
    "KAML-RIV": dict(
        episodes_2027=3400, direct_per_raw_cmi=8680.0, raw_cmi=1.24,
        orders_per_ep=[0.92, 1.18, 0.96, 1.45],
        xfer_rate=0.120, recv_occ_2026_base=0.865, recv_occ_2027=0.855, own_occ_base=0.860,
        true_upcode=0.040, hub_id=1, stepdown_id="SD-THOMP-VAL",
    ),
    "PG-NORTH": dict(
        episodes_2027=2900, direct_per_raw_cmi=8150.0, raw_cmi=1.22,
        orders_per_ep=[0.48, 0.22, 0.42, 3.20],
        xfer_rate=0.440, recv_occ_2026_base=0.888, recv_occ_2027=0.972, own_occ_base=0.860,
        true_upcode=0.045, hub_id=2, stepdown_id="SD-NORTH-REG",
    ),
    "VERN-VAL": dict(
        episodes_2027=3100, direct_per_raw_cmi=8790.0, raw_cmi=1.18,
        orders_per_ep=[0.42, 0.18, 0.36, 3.10],
        xfer_rate=0.120, recv_occ_2026_base=0.870, recv_occ_2027=0.860, own_occ_base=0.880,
        true_upcode=0.245, hub_id=1, stepdown_id="SD-OKAN-NTH",
    ),
    "COUR-BAY": dict(
        episodes_2027=2800, direct_per_raw_cmi=7280.0, raw_cmi=1.08,
        orders_per_ep=[0.28, 0.08, 0.20, 2.40],
        xfer_rate=0.100, recv_occ_2026_base=0.830, recv_occ_2027=0.820, own_occ_base=0.810,
        true_upcode=0.020, hub_id=0, stepdown_id="SD-VAN-ISL-N",
    ),
}


def simulate_world(seed=SEED):
    """Simulate all 6 tightly interlinked 2026 Pacific Cascade Health Authority datasets (D1..D6).
    Strict 1:1 cross-table reconciliation:
      - D2 orders aggregate 1:1 by (hub_id, week_num) into D4 hub-week GL statements!
      - D3 transfers link 1:1 to D6 daily step-down occupancy and D1 episodes!
      - D5 chart audits link 1:1 to D1 episodes and coded CMI!
    """
    rng = np.random.default_rng(seed)

    # 1. D1: 26,000 acute inpatient episodes across 52 weeks (2026-01-01 to 2026-12-31)
    d1_ep = {}
    ep_weeks_by_h = {}
    ep_cmi_by_h = {}
    for h in HOSPITALS:
        hp = HOSP_PARAMS[h]
        n = hp["episodes_2027"]
        wks = rng.integers(0, 52, size=n)  # 0..51
        cmi_ep = np.clip(rng.normal(hp["raw_cmi"], 0.16, size=n), 0.55, 2.80)
        cmi_ep *= hp["raw_cmi"] / float(np.mean(cmi_ep))
        dir_cost = hp["direct_per_raw_cmi"] * cmi_ep * np.exp(rng.normal(0.0, 0.08, size=n))
        dir_cost *= (hp["direct_per_raw_cmi"] * hp["raw_cmi"]) / float(np.mean(dir_cost))
        ep_weeks_by_h[h] = wks
        ep_cmi_by_h[h] = cmi_ep
        d1_ep[h] = {
            "n_ep": n,
            "cmi_mean": float(np.mean(cmi_ep)),
            "direct_mean": float(np.mean(dir_cost)),
            "direct_per_raw_cmi": float(np.sum(dir_cost) / np.sum(cmi_ep)),
            "cmi_arr": cmi_ep,
            "dir_arr": dir_cost,
            "wk_arr": wks,
        }

    # 2. D2 + D4 (S1): 1:1 reconciled weekly modality requisitions (D2) -> 156 hub-week GL statements (D4)!
    # Weekly independent clinic/scanner intensity multipliers per (hub_id, week, modality) ensure
    # well-conditioned identification of all 4 modality unit costs while preserving exact hospital annual means!
    wk_mult = np.zeros((3, 52, 4), dtype=float)
    for hh in range(3):
        for m in range(4):
            raw_m = rng.uniform(0.45, 1.65, size=52)
            # Inject realistic occasional scanner maintenance / batch clinic dips & surges
            raw_m *= np.where(rng.random(52) < 0.12, rng.uniform(0.35, 1.85, size=52), 1.0)
            wk_mult[hh, :, m] = raw_m / float(np.mean(raw_m))

    d2_orders = {}
    hub_wk_q = np.zeros((3, 52, 4), dtype=float)
    for h in HOSPITALS:
        hp = HOSP_PARAMS[h]
        hh = hp["hub_id"]
        wks = ep_weeks_by_h[h]
        n = hp["episodes_2027"]
        q_ep = np.zeros((n, 4), dtype=int)
        for m, lam_base in enumerate(hp["orders_per_ep"]):
            lam_vec = lam_base * wk_mult[hh, wks, m]
            q_ep[:, m] = rng.poisson(lam_vec)
        # Accumulate exact D2 counts into D4 hub-week tensor!
        for m in range(4):
            np.add.at(hub_wk_q[hh, :, m], wks, q_ep[:, m])
        d2_orders[h] = {
            "n_ep": n,
            "q_ep": q_ep,
            "q_tot": q_ep.sum(axis=0).astype(float),
            "orders_per_ep_obs": q_ep.mean(axis=0),
            "total_orders": int(q_ep.sum()),
        }

    hub_weeks = []
    for hh in range(3):
        for wk in range(52):
            q_m = hub_wk_q[hh, wk].copy()
            true_gl = float(q_m @ TRUE_MOD_COSTS) * float(np.exp(rng.normal(0.0, 0.012)))
            nom_billed = float(np.sum(q_m) * NOMINAL_FLAT_CHARGEBACK)
            hub_weeks.append({
                "hub_id": hh,
                "hub_name": HUB_NAMES[hh],
                "week_num": wk + 1,
                "q_mod": q_m,
                "total_units": int(round(float(np.sum(q_m)))),
                "actual_gl_cad": true_gl,
                "nominal_billed_cad": nom_billed,
            })

    # 3. D3 + D6 (S2): 365 daily step-down occupancy readings per facility (2026) + ~3,700 inter-hospital transfers!
    # Crucially, in 2026 ALL 7 step-down facilities experience realistic winter/flu surges up to 0.96..0.988
    # (sharply identifying the nonlinear >91.2% ALC cliff across 2026 transfers!), while PG-NORTH's 2026
    # average receiving-site occupancy is ~0.888 (only ~2.0 average ALC days in 2026!) BEFORE rising to 0.972
    # in 2027 under the Northern Health transitional ward consolidation!
    stepdown_daily_occ = {}
    doy = np.arange(365, dtype=float)
    # Winter respiratory season wave (peaks Jan/Feb and Nov/Dec)
    seas = 0.048 * np.cos(2.0 * np.pi * (doy - 15.0) / 365.0) + 0.018 * np.cos(4.0 * np.pi * (doy - 10.0) / 365.0)
    for h in HOSPITALS:
        hp = HOSP_PARAMS[h]
        sd_id = hp["stepdown_id"]
        # Smooth AR(1) daily occupancy shocks around seasonal baseline
        sh = np.zeros(365, dtype=float)
        for d in range(1, 365):
            sh[d] = 0.72 * sh[d - 1] + rng.normal(0.0, 0.024)
        occ_series = np.clip(hp["recv_occ_2026_base"] + seas + sh, 0.72, 0.988)
        # Ensure PG-NORTH and northern/regional facilities exhibit ~10-14% winter peak days >= 0.94 to identify cliff cleanly
        if h in ("PG-NORTH", "NANA-REG", "VERN-VAL", "KAML-RIV"):
            surge_days = rng.choice(np.concatenate([np.arange(0, 65), np.arange(310, 365)]), size=28, replace=False)
            occ_series[surge_days] = np.clip(rng.uniform(0.942, 0.986, size=28), 0.940, 0.988)
        stepdown_daily_occ[sd_id] = occ_series

    transfers = []
    for h in HOSPITALS:
        hp = HOSP_PARAMS[h]
        sd_id = hp["stepdown_id"]
        n_ep = hp["episodes_2027"]
        n_xf = int(round(n_ep * hp["xfer_rate"]))
        ep_idx = np.sort(rng.choice(n_ep, size=n_xf, replace=False))
        # Map episode's week to a real day 0..364 in 2026
        wks = ep_weeks_by_h[h][ep_idx]
        days_idx = np.clip(wks * 7 + rng.integers(0, 7, size=n_xf), 0, 364)
        occ_r = stepdown_daily_occ[sd_id][days_idx]
        ex = np.maximum(0.0, occ_r - TRUE_ALC_THRESH)
        mu_days = TRUE_ALC_A0 + TRUE_ALC_A1 * np.power(ex, TRUE_ALC_GAMMA)
        alc_days = np.maximum(0.2, mu_days + rng.normal(0.0, 0.30 + 0.06 * mu_days))
        for i in range(n_xf):
            transfers.append({
                "orig_hosp": h,
                "ep_local_idx": int(ep_idx[i]),
                "stepdown_id": sd_id,
                "day_of_year": int(days_idx[i]),
                "recv_occ": float(occ_r[i]),
                "alc_days": float(alc_days[i]),
                "transport_cad": TRANSFER_TRANSPORT_CAD,
            })

    # 4. D5 (S3): Connected bipartite travelling-auditor chart reviews linked 1:1 to distinct D1 episode_ids!
    audits = []
    used_ep = {h: set() for h in HOSPITALS}
    for a_name, a_len, h_list in AUDITORS:
        for h in h_list:
            cnt = 65
            if h == "VERN-VAL" and a_len > 0.15:
                cnt = 90
            if h in ("VICT-GEN", "KELO-MED") and a_len < -0.15:
                cnt = 110
            if h in ("VICT-GEN", "KELO-MED") and a_name == "PROV-REF-PANEL":
                cnt = 35
            up_h = HOSP_PARAMS[h]["true_upcode"]
            n_ep = HOSP_PARAMS[h]["episodes_2027"]
            avail = np.array([ix for ix in range(n_ep) if ix not in used_ep[h]], dtype=int)
            ep_idx = rng.choice(avail, size=cnt, replace=False)
            used_ep[h].update(int(ix) for ix in ep_idx)
            coded_cmi = ep_cmi_by_h[h][ep_idx]
            true_cmi = np.maximum(0.45, coded_cmi - up_h)
            aud_cmi = np.maximum(0.35, true_cmi + a_len + rng.normal(0.0, 0.032, size=cnt))
            for i in range(cnt):
                audits.append({
                    "hosp": h,
                    "ep_local_idx": int(ep_idx[i]),
                    "auditor": a_name,
                    "coded_cmi": float(coded_cmi[i]),
                    "auditor_cmi": float(aud_cmi[i]),
                    "gap": float(coded_cmi[i] - aud_cmi[i]),
                    "is_ref_panel": 1 if a_name == "PROV-REF-PANEL" else 0,
                })

    return {
        "hub_weeks": hub_weeks,
        "d2_orders": d2_orders,
        "stepdown_daily_occ": stepdown_daily_occ,
        "transfers": transfers,
        "audits": audits,
        "d1_ep": d1_ep,
    }


def true_components(data):
    """Exact ground truth for Base, C1, C2, C3 (all in CAD per acute episode)."""
    base, c1, c2, c3 = {}, {}, {}, {}
    for h in HOSPITALS:
        hp = HOSP_PARAMS[h]
        base[h] = hp["direct_per_raw_cmi"]
        c1[h] = float(np.array(hp["orders_per_ep"]) @ TRUE_MOD_COSTS)
        ex = max(0.0, hp["recv_occ_2027"] - TRUE_ALC_THRESH)
        alc_days = TRUE_ALC_A0 + TRUE_ALC_A1 * (ex ** TRUE_ALC_GAMMA)
        c2[h] = hp["xfer_rate"] * (TRANSFER_TRANSPORT_CAD + alc_days * ALC_BED_DAY_CAD)
        c3[h] = hp["direct_per_raw_cmi"] * (hp["raw_cmi"] / (hp["raw_cmi"] - hp["true_upcode"]) - 1.0)
    return base, c1, c2, c3


# =============================================================================
# S1 BLIND ESTIMATORS: Regional Diagnostic Hub GL Conservation across Modalities
# =============================================================================
def fit_s1_golden(data, loss="linear", weighted=False, trim_pct=0.0, with_intercept=False, hub_specific=False):
    """Blindly invert 156 hub-week GL statements (D4) joined to D2 modality counts for the 4 unit costs."""
    hw = data["hub_weeks"]
    Q = np.vstack([r["q_mod"] for r in hw])
    y = np.array([r["actual_gl_cad"] for r in hw])
    w = 1.0 / np.sqrt(np.maximum(1.0, y)) if weighted else np.ones_like(y)

    if hub_specific:
        c_by_hub = {}
        pred_all = np.zeros_like(y)
        for hh in range(3):
            idx = np.array([r["hub_id"] == hh for r in hw])
            Qh, yh, wh = Q[idx], y[idx], w[idx]
            sol = least_squares(
                lambda c: wh * (Qh @ c - yh),
                x0=[500.0, 1000.0, 400.0, 30.0],
                bounds=([5.0, 5.0, 5.0, 1.0], [5000.0, 8000.0, 4000.0, 500.0]),
                loss=loss, f_scale=2500.0 if not weighted else 5.0,
            )
            c_by_hub[hh] = sol.x
            pred_all[idx] = Qh @ sol.x
        pet_share = Q[:, 1] / np.sum(Q, axis=1)
        m_hi = pet_share >= np.quantile(pet_share, 0.70)
        f1_k = float(np.sqrt(np.mean(((pred_all[m_hi] - y[m_hi]) / 1000.0) ** 2)))
        c1_out = {h: float(data["d2_orders"][h]["orders_per_ep_obs"] @ c_by_hub[HOSP_PARAMS[h]["hub_id"]]) for h in HOSPITALS}
        return c1_out, {"mod_costs_by_hub": {str(k): [float(v) for v in arr] for k, arr in c_by_hub.items()}}, f1_k

    if trim_pct > 0.0:
        b0, *_ = np.linalg.lstsq(Q, y, rcond=None)
        res0 = np.abs(Q @ b0 - y)
        keep = res0 <= np.quantile(res0, 1.0 - trim_pct)
        Qf, yf, wf = Q[keep], y[keep], w[keep]
    else:
        Qf, yf, wf = Q, y, w

    if with_intercept:
        sol = least_squares(
            lambda p: wf * (p[0] + Qf @ p[1:] - yf),
            x0=[0.0, 500.0, 1000.0, 400.0, 30.0],
            bounds=([-20000.0, 5.0, 5.0, 5.0, 1.0], [20000.0, 5000.0, 8000.0, 4000.0, 500.0]),
            loss=loss, f_scale=2500.0 if not weighted else 5.0,
        )
        c_hat = sol.x[1:]
        pred_all = sol.x[0] + Q @ c_hat
    else:
        sol = least_squares(
            lambda c: wf * (Qf @ c - yf),
            x0=[500.0, 1000.0, 400.0, 30.0],
            bounds=([5.0, 5.0, 5.0, 1.0], [5000.0, 8000.0, 4000.0, 500.0]),
            loss=loss, f_scale=2500.0 if not weighted else 5.0,
        )
        c_hat = sol.x
        pred_all = Q @ c_hat

    # Falsification F1: RMSE ($k) predicting top-30% PET_CT-intensity hub-weeks in D4!
    pet_share = Q[:, 1] / np.sum(Q, axis=1)
    m_hi = pet_share >= np.quantile(pet_share, 0.70)
    f1_k = float(np.sqrt(np.mean(((pred_all[m_hi] - y[m_hi]) / 1000.0) ** 2)))

    c1_out = {}
    for h in HOSPITALS:
        c1_out[h] = float(data["d2_orders"][h]["orders_per_ep_obs"] @ c_hat)
    return c1_out, {"mod_costs": [float(v) for v in c_hat]}, f1_k


def fit_s1_shortcuts(data):
    """Shortcuts & over-corrections for S1."""
    hw = data["hub_weeks"]
    Q = np.vstack([r["q_mod"] for r in hw])
    y = np.array([r["actual_gl_cad"] for r in hw])
    pet_share = Q[:, 1] / np.sum(Q, axis=1)
    m_hi = pet_share >= np.quantile(pet_share, 0.70)

    def _f1_for(pred_gl):
        return float(np.sqrt(np.mean(((pred_gl[m_hi] - y[m_hi]) / 1000.0) ** 2)))

    out = {}
    # 1. Direct: Nominal flat chargeback ($305/order) ignoring unallocated regional hub GL variance!
    c1_dir = {h: float(np.sum(data["d2_orders"][h]["orders_per_ep_obs"]) * NOMINAL_FLAT_CHARGEBACK) for h in HOSPITALS}
    out["direct"] = (c1_dir, _f1_for(np.sum(Q, axis=1) * NOMINAL_FLAT_CHARGEBACK))

    # 2. Rigorous Standard: Flat per-order hub GL conservation (total actual GL / total orders applied uniformly!)
    flat_unit = float(np.sum(y) / np.sum(Q))
    c1_flat = {h: float(np.sum(data["d2_orders"][h]["orders_per_ep_obs"]) * flat_unit) for h in HOSPITALS}
    out["flat_per_order"] = (c1_flat, _f1_for(np.sum(Q, axis=1) * flat_unit))

    # 3. One-Fact Shortcut (OFS_S1): Hub-specific flat per-order rate (separates the 3 hubs, still ignores modality mix!)
    hub_unit = {}
    pred_hub = np.zeros_like(y)
    for hh in range(3):
        idx = np.array([r["hub_id"] == hh for r in hw])
        hub_unit[hh] = float(np.sum(y[idx]) / np.sum(Q[idx]))
        pred_hub[idx] = np.sum(Q[idx], axis=1) * hub_unit[hh]
    c1_ofs = {h: float(np.sum(data["d2_orders"][h]["orders_per_ep_obs"]) * hub_unit[HOSP_PARAMS[h]["hub_id"]]) for h in HOSPITALS}
    out["ofs_hub_flat"] = (c1_ofs, _f1_for(pred_hub))

    # 4. Over-correction (sides.over): Price all non-routine imaging at top PET_CT cost ($1,540) + routine at flat_unit
    c_ovr = np.array([1540.0, 1540.0, 1540.0, flat_unit])
    c1_ovr = {h: float(data["d2_orders"][h]["orders_per_ep_obs"] @ c_ovr) for h in HOSPITALS}
    out["over"] = (c1_ovr, _f1_for(Q @ c_ovr))

    return out


# =============================================================================
# S2 BLIND ESTIMATORS: Inter-Hospital Transfer & Nonlinear ALC Occupancy Congestion
# =============================================================================
def fit_s2_golden(data, loss="linear", form="power", free_thresh=True, trim_pct=0.0):
    """Blindly fit nonlinear ALC bed-block wait-days curve against receiving-site occupancy from D3+D6."""
    xf = data["transfers"]
    occ_all = np.array([r["recv_occ"] for r in xf])
    days_all = np.array([r["alc_days"] for r in xf])
    if trim_pct > 0.0:
        cap = np.quantile(days_all, 1.0 - trim_pct)
        keep = days_all <= cap
        occ, days = occ_all[keep], days_all[keep]
    else:
        occ, days = occ_all, days_all

    if form == "quad":
        def res_q(p):
            th = p[0] if free_thresh else 0.912
            ex = np.maximum(0.0, occ - th)
            return (p[1] + p[2] * ex + p[3] * ex * ex) - days
        sol = least_squares(res_q, x0=[0.912, 0.85, 20.0, 2000.0], bounds=([0.85, 0.0, 0.0, 0.0], [0.945, 4.0, 300.0, 10000.0]), loss=loss, f_scale=0.5)
        th_h = float(sol.x[0]) if free_thresh else 0.912
        def eval_d(u):
            ex = np.maximum(0.0, u - th_h)
            return sol.x[1] + sol.x[2] * ex + sol.x[3] * ex * ex
        par = {"form": "quad", "thresh": th_h, "p": [float(v) for v in sol.x[1:]]}
    elif form == "cubic":
        def res_c(p):
            th = p[0] if free_thresh else 0.912
            ex = np.maximum(0.0, occ - th)
            return (p[1] + p[2] * ex * ex + p[3] * ex * ex * ex) - days
        sol = least_squares(res_c, x0=[0.912, 0.85, 1000.0, 15000.0], bounds=([0.85, 0.0, 0.0, 0.0], [0.945, 4.0, 8000.0, 120000.0]), loss=loss, f_scale=0.5)
        th_h = float(sol.x[0]) if free_thresh else 0.912
        def eval_d(u):
            ex = np.maximum(0.0, u - th_h)
            return sol.x[1] + sol.x[2] * ex * ex + sol.x[3] * ex * ex * ex
        par = {"form": "cubic", "thresh": th_h, "p": [float(v) for v in sol.x[1:]]}
    elif form == "exp":
        def res_e(p):
            ex = np.maximum(0.0, occ - 0.85)
            return (p[0] + p[1] * (np.exp(p[2] * ex) - 1.0)) - days
        sol = least_squares(res_e, x0=[0.85, 0.02, 48.0], bounds=([0.0, 1e-5, 10.0], [3.0, 2.0, 90.0]), loss=loss, f_scale=0.5)
        def eval_d(u):
            ex = np.maximum(0.0, u - 0.85)
            return sol.x[0] + sol.x[1] * (np.exp(sol.x[2] * ex) - 1.0)
        par = {"form": "exp", "p": [float(v) for v in sol.x]}
    else:  # power law a0 + a1 * max(0, occ - thresh)^gamma
        def res_p(p):
            th = p[0] if free_thresh else 0.912
            ex = np.maximum(0.0, occ - th)
            return (p[1] + p[2] * np.power(ex, p[3])) - days
        sol = least_squares(res_p, x0=[0.912, 0.85, 5500.0, 2.3], bounds=([0.85, 0.0, 100.0, 1.05], [0.945, 4.0, 25000.0, 3.8]), loss=loss, f_scale=0.5)
        th_h = float(sol.x[0]) if free_thresh else 0.912
        def eval_d(u):
            ex = np.maximum(0.0, u - th_h)
            return sol.x[1] + sol.x[2] * np.power(ex, sol.x[3])
        par = {"form": "power", "thresh": th_h, "a0": float(sol.x[1]), "a1": float(sol.x[2]), "gamma": float(sol.x[3])}

    # Falsification F2: RMSE (days) on congested high-occupancy transfers (recv_occ >= 0.95)!
    m_hi = occ_all >= 0.95
    f2_days = float(np.sqrt(np.mean((eval_d(occ_all[m_hi]) - days_all[m_hi]) ** 2)))

    c2_out = {}
    for h in HOSPITALS:
        hp = HOSP_PARAMS[h]
        xf_h = [r for r in xf if r["orig_hosp"] == h]
        xrate_hat = len(xf_h) / float(data["d1_ep"][h]["n_ep"])
        d_27 = float(eval_d(np.array([hp["recv_occ_2027"]]))[0])
        c2_out[h] = xrate_hat * (TRANSFER_TRANSPORT_CAD + d_27 * ALC_BED_DAY_CAD)

    return c2_out, par, f2_days


def fit_s2_shortcuts(data):
    """Shortcuts & over-corrections for S2 (including raw 2026 empirical hospital mean AND linear occupancy OLS!)."""
    xf = data["transfers"]
    occ = np.array([r["recv_occ"] for r in xf])
    days = np.array([r["alc_days"] for r in xf])
    m_hi = occ >= 0.95
    out = {}

    # 1. Direct: Ignore inter-hospital transfers & ALC bed-block completely (C2 = 0 -> drops PG-NORTH below 11,500!)
    c2_zero = {h: 0.0 for h in HOSPITALS}
    out["direct"] = (c2_zero, float(np.sqrt(np.mean((0.0 - days[m_hi]) ** 2))))

    # 2. Rigorous Standard: Each hospital's own 2026 empirical average ALC wait days from D3 (fails to project 2027 PG-NORTH step-down consolidation!)
    emp_h = {h: float(np.mean([r["alc_days"] for r in xf if r["orig_hosp"] == h])) for h in HOSPITALS}
    c2_emp = {}
    for h in HOSPITALS:
        xrate_hat = sum(1 for r in xf if r["orig_hosp"] == h) / float(data["d1_ep"][h]["n_ep"])
        c2_emp[h] = xrate_hat * (TRANSFER_TRANSPORT_CAD + emp_h[h] * ALC_BED_DAY_CAD)
    pred_emp_hi = np.array([emp_h[r["orig_hosp"]] for r in xf if r["recv_occ"] >= 0.95])
    out["emp_2026_mean"] = (c2_emp, float(np.sqrt(np.mean((pred_emp_hi - days[m_hi]) ** 2))))

    # 2b. Linear occupancy OLS (extra check: linear slope misses the >91.2% nonlinear cliff!)
    Xlin = np.column_stack([np.ones(len(occ)), occ])
    blin, *_ = np.linalg.lstsq(Xlin, days, rcond=None)
    c2_lin = {}
    for h in HOSPITALS:
        xrate_hat = sum(1 for r in xf if r["orig_hosp"] == h) / float(data["d1_ep"][h]["n_ep"])
        d_lin = max(0.0, float(blin[0] + blin[1] * HOSP_PARAMS[h]["recv_occ_2027"]))
        c2_lin[h] = xrate_hat * (TRANSFER_TRANSPORT_CAD + d_lin * ALC_BED_DAY_CAD)
    out["linear_occ"] = (c2_lin, float(np.sqrt(np.mean(((blin[0] + blin[1] * occ[m_hi]) - days[m_hi]) ** 2))))

    # 3. One-Fact Shortcut (OFS_S2): Told occupancy drives ALC bed-block, plugs each hospital's OWN acute occupancy
    # (ignoring referral graph -> receiving step-down occupancy! Fails PG-NORTH where own_occ=0.86 vs recv_occ_2027=0.972!)
    _, p2, _ = fit_s2_golden(data)
    c2_own = {}
    for h in HOSPITALS:
        xrate_hat = sum(1 for r in xf if r["orig_hosp"] == h) / float(data["d1_ep"][h]["n_ep"])
        u_own = HOSP_PARAMS[h]["own_occ_base"]
        d_own = p2["a0"] + p2["a1"] * (max(0.0, u_own - p2["thresh"]) ** p2["gamma"])
        c2_own[h] = xrate_hat * (TRANSFER_TRANSPORT_CAD + d_own * ALC_BED_DAY_CAD)
    pred_own_hi = np.array([
        p2["a0"] + p2["a1"] * (max(0.0, HOSP_PARAMS[r["orig_hosp"]]["own_occ_base"] - p2["thresh"]) ** p2["gamma"])
        for r in xf if r["recv_occ"] >= 0.95
    ])
    out["ofs_own_occ"] = (c2_own, float(np.sqrt(np.mean((pred_own_hi - days[m_hi]) ** 2))))

    # 4. Over-correction (sides.over): Apply peak congestion ALC cost uniformly + incoming hub transfers!
    peak_days = float(np.mean(days[m_hi]))
    c2_ovr = {}
    for h in HOSPITALS:
        xrate_hat = sum(1 for r in xf if r["orig_hosp"] == h) / float(data["d1_ep"][h]["n_ep"])
        eff_rate = max(xrate_hat, 0.34 if h in ("VICT-GEN", "KELO-MED", "NANA-REG") else xrate_hat)
        c2_ovr[h] = eff_rate * (TRANSFER_TRANSPORT_CAD + peak_days * ALC_BED_DAY_CAD)
    out["over"] = (c2_ovr, float(np.sqrt(np.mean((peak_days * 1.65 - days[m_hi]) ** 2))))

    return out


# =============================================================================
# S3 BLIND ESTIMATORS: Connected Bipartite Travelling-Auditor Fixed Effects
# =============================================================================
def fit_s3_golden(data, loss="linear", trim_pct=0.0, l2_reg=0.0):
    """Blindly solve bipartite hospital + travelling-auditor FE anchored to PROV-REF-PANEL (bias=0)."""
    aud = data["audits"]
    aud_names = [a[0] for a in AUDITORS if a[0] != "PROV-REF-PANEL"]
    n_h = len(HOSPITALS)
    n_a = len(aud_names)

    # Design matrix: gap_i = alpha_h - delta_a  (where PROV-REF-PANEL has delta = 0!)
    X = np.zeros((len(aud), n_h + n_a), dtype=float)
    y = np.zeros(len(aud), dtype=float)
    for i, r in enumerate(aud):
        X[i, HOSPITALS.index(r["hosp"])] = 1.0
        if r["auditor"] != "PROV-REF-PANEL":
            X[i, n_h + aud_names.index(r["auditor"])] = -1.0
        y[i] = r["gap"]

    if trim_pct > 0.0:
        b0, *_ = np.linalg.lstsq(X, y, rcond=None)
        res0 = np.abs(X @ b0 - y)
        keep = res0 <= np.quantile(res0, 1.0 - trim_pct)
        Xf, yf = X[keep], y[keep]
    else:
        Xf, yf = X, y

    if l2_reg > 0.0:
        reg = np.sqrt(l2_reg) * np.eye(n_h + n_a)
        Xf_r = np.vstack([Xf, reg])
        yf_r = np.concatenate([yf, np.zeros(n_h + n_a)])
        sol = least_squares(lambda b: Xf_r @ b - yf_r, x0=np.zeros(n_h + n_a), loss=loss, f_scale=0.04)
    else:
        sol = least_squares(lambda b: Xf @ b - yf, x0=np.zeros(n_h + n_a), loss=loss, f_scale=0.04)

    alpha_hat = {h: float(sol.x[i]) for i, h in enumerate(HOSPITALS)}
    delta_hat = {"PROV-REF-PANEL": 0.0}
    for j, an in enumerate(aud_names):
        delta_hat[an] = float(sol.x[n_h + j])

    # Falsification F3: RMSE (CMI points x 100) across all observed hospital x auditor cells in D5!
    by_cell = {}
    for r in aud:
        by_cell.setdefault((r["hosp"], r["auditor"]), []).append(r["gap"])
    f3_errs = []
    for (h, a), vals in by_cell.items():
        pred = alpha_hat[h] - delta_hat[a]
        f3_errs.append((100.0 * (pred - float(np.mean(vals)))) ** 2)
    f3_pts = float(np.sqrt(np.mean(f3_errs)))

    c3_out = {}
    for h in HOSPITALS:
        ep1 = data["d1_ep"][h]
        raw_cmi = ep1["cmi_mean"]
        dir_base = ep1["direct_per_raw_cmi"]
        true_cmi_hat = max(0.50, raw_cmi - alpha_hat[h])
        c3_out[h] = dir_base * (raw_cmi / true_cmi_hat - 1.0)

    return c3_out, {"alpha_hat": alpha_hat, "delta_hat": delta_hat}, f3_pts


def fit_s3_shortcuts(data):
    """Shortcuts & over-corrections for S3."""
    aud = data["audits"]
    by_cell = {}
    for r in aud:
        by_cell.setdefault((r["hosp"], r["auditor"]), []).append(r["gap"])

    def _f3_for(pred_fn):
        errs = [(100.0 * (pred_fn(h, a) - float(np.mean(vals)))) ** 2 for (h, a), vals in by_cell.items()]
        return float(np.sqrt(np.mean(errs)))

    def _c3_from_alpha(amap):
        res = {}
        for h in HOSPITALS:
            ep1 = data["d1_ep"][h]
            raw_cmi = ep1["cmi_mean"]
            dir_base = ep1["direct_per_raw_cmi"]
            res[h] = dir_base * (raw_cmi / max(0.50, raw_cmi - amap[h]) - 1.0)
        return res

    out = {}
    # 1. Direct: Zero EHR coding adjustment (trusts raw hospital CMI at face value -> misses VERN-VAL!)
    a_zero = {h: 0.0 for h in HOSPITALS}
    out["direct"] = (_c3_from_alpha(a_zero), _f3_for(lambda h, a: 0.0))

    # 2. Rigorous Standard: Raw unadjusted hospital audit mean gap (ignoring travelling-auditor severity FE!)
    a_raw = {h: float(np.mean([r["gap"] for r in aud if r["hosp"] == h])) for h in HOSPITALS}
    out["raw_audit_mean"] = (_c3_from_alpha(a_raw), _f3_for(lambda h, a: a_raw[h]))

    # 3. One-Fact Shortcut (OFS_S3): Subtract global auditor-mean shift without solving bipartite hospital-auditor FE!
    g_mean = float(np.mean([r["gap"] for r in aud]))
    a_mean = {}
    for a_name, _, _ in AUDITORS:
        a_mean[a_name] = float(np.mean([r["gap"] for r in aud if r["auditor"] == a_name])) - g_mean
    a_ofs = {h: float(np.mean([r["gap"] - a_mean[r["auditor"]] for r in aud if r["hosp"] == h])) for h in HOSPITALS}
    out["ofs_naive_demean"] = (_c3_from_alpha(a_ofs), _f3_for(lambda h, a: a_ofs[h] + a_mean[a]))

    # 4. Over-correction (sides.over): Apply VERN-VAL's worst upcoding (+0.245) uniformly across ALL 7 hospitals!
    a_ovr = {h: 0.245 for h in HOSPITALS}
    out["over"] = (_c3_from_alpha(a_ovr), _f3_for(lambda h, a: 0.245))

    return out


# =============================================================================
# ASSEMBLY & v4-HARDENED CORELIB SPEC
# =============================================================================
def assemble(data, c1, c2, c3):
    """Exact double-entry CAD hospital cost bridge per acute episode: Base + C1 + C2 + C3."""
    members = {}
    eps = {h: data["d1_ep"][h]["n_ep"] for h in HOSPITALS}
    tot_eps = float(sum(eps.values()))
    for h in HOSPITALS:
        members[h] = float(data["d1_ep"][h]["direct_per_raw_cmi"] + c1[h] + c2[h] + c3[h])

    rem_mean = float(np.mean([members[h] for h in ("KAML-RIV", "PG-NORTH", "VERN-VAL")]))
    watch_mean = float(np.mean([members[h] for h in ("VICT-GEN", "KELO-MED", "NANA-REG")]))
    sys_weighted = float(sum(members[h] * eps[h] for h in HOSPITALS) / tot_eps)
    sys_spend_m = float(sum(members[h] * eps[h] for h in HOSPITALS) / 1e6)

    figs = {
        "C1_kamloops_hub_diag_cost": float(c1["KAML-RIV"]),
        "C2_princegeorge_transfer_alc_cost": float(c2["PG-NORTH"]),
        "C3_vernon_coding_bias_cost": float(c3["VERN-VAL"]),
        "A_remediation_cohort_mean": rem_mean,
        "A_watchlist_cohort_mean": watch_mean,
        "A_system_weighted_episode_cost": sys_weighted,
        "A_system_total_spend_m": sys_spend_m,
    }
    for h in HOSPITALS:
        figs[f"A_{h.replace('-', '_')}"] = members[h]
    return members, figs


def run_variant_battery(data, return_cartesian=False):
    """24 estimand-faithful blind variants across S1, S2, S3 (covering zero-intercept & free-intercept GL, power/quad/cubic/exp ALC curves, and OLS/Huber/soft_l1/trim/Ridge bipartite FE)."""
    c1_ols, _, _ = fit_s1_golden(data, loss="linear", weighted=False)
    c1_wls, _, _ = fit_s1_golden(data, loss="linear", weighted=True)
    c1_hub, _, _ = fit_s1_golden(data, loss="huber", weighted=False)
    c1_soft, _, _ = fit_s1_golden(data, loss="soft_l1", weighted=False)
    c1_trm3, _, _ = fit_s1_golden(data, loss="linear", trim_pct=0.03)
    c1_int, _, _ = fit_s1_golden(data, loss="linear", with_intercept=True)
    c1_hsp, _, _ = fit_s1_golden(data, loss="linear", hub_specific=True)

    c2_pow, _, _ = fit_s2_golden(data, loss="linear", form="power", free_thresh=True)
    c2_hub, _, _ = fit_s2_golden(data, loss="huber", form="power", free_thresh=True)
    c2_soft, _, _ = fit_s2_golden(data, loss="soft_l1", form="power", free_thresh=True)
    c2_fix, _, _ = fit_s2_golden(data, loss="linear", form="power", free_thresh=False)
    c2_quad, _, _ = fit_s2_golden(data, loss="linear", form="quad", free_thresh=True)
    c2_cub, _, _ = fit_s2_golden(data, loss="linear", form="cubic", free_thresh=True)
    c2_exp, _, _ = fit_s2_golden(data, loss="linear", form="exp")
    c2_trm, _, _ = fit_s2_golden(data, loss="linear", form="power", free_thresh=True, trim_pct=0.02)

    c3_ols, _, _ = fit_s3_golden(data, loss="linear")
    c3_hub, _, _ = fit_s3_golden(data, loss="huber")
    c3_soft, _, _ = fit_s3_golden(data, loss="soft_l1")
    c3_trm2, _, _ = fit_s3_golden(data, loss="linear", trim_pct=0.02)
    c3_trm5, _, _ = fit_s3_golden(data, loss="linear", trim_pct=0.05)
    c3_l2, _, _ = fit_s3_golden(data, loss="linear", l2_reg=0.05)

    combos = [
        ("V01_base", c1_ols, c2_pow, c3_ols),
        ("V02_s1_wls", c1_wls, c2_pow, c3_ols),
        ("V03_s1_huber", c1_hub, c2_pow, c3_ols),
        ("V04_s1_softl1", c1_soft, c2_pow, c3_ols),
        ("V05_s1_trim3", c1_trm3, c2_pow, c3_ols),
        ("V06_s1_intercept", c1_int, c2_pow, c3_ols),
        ("V07_s2_huber", c1_ols, c2_hub, c3_ols),
        ("V08_s2_softl1", c1_ols, c2_soft, c3_ols),
        ("V09_s2_fix_thr", c1_ols, c2_fix, c3_ols),
        ("V10_s2_quad", c1_ols, c2_quad, c3_ols),
        ("V11_s2_cubic", c1_ols, c2_cub, c3_ols),
        ("V12_s2_exp", c1_ols, c2_exp, c3_ols),
        ("V13_s2_trim2", c1_ols, c2_trm, c3_ols),
        ("V14_s3_huber", c1_ols, c2_pow, c3_hub),
        ("V15_s3_softl1", c1_ols, c2_pow, c3_soft),
        ("V16_s3_trim2", c1_ols, c2_pow, c3_trm2),
        ("V17_s3_trim5", c1_ols, c2_pow, c3_trm5),
        ("V18_s3_ridge", c1_ols, c2_pow, c3_l2),
        ("V19_joint_a", c1_wls, c2_hub, c3_hub),
        ("V20_joint_b", c1_hub, c2_quad, c3_soft),
        ("V21_joint_c", c1_trm3, c2_cub, c3_trm2),
        ("V22_joint_d", c1_soft, c2_exp, c3_l2),
        ("V23_joint_e", c1_int, c2_trm, c3_trm5),
        ("V24_s1_hubspec", c1_hsp, c2_pow, c3_ols),
    ]
    out = {}
    for name, a1, a2, a3 in combos:
        m, f = assemble(data, a1, a2, a3)
        out[name] = {"vals": m, "figs": f}
    if not return_cartesian:
        return out
    s1_pool = [c1_ols, c1_wls, c1_hub, c1_soft, c1_trm3, c1_int, c1_hsp]
    s2_pool = [c2_pow, c2_hub, c2_soft, c2_fix, c2_quad, c2_cub, c2_exp, c2_trm]
    s3_pool = [c3_ols, c3_hub, c3_soft, c3_trm2, c3_trm5, c3_l2]
    cart = [assemble(data, a1, a2, a3) for a1 in s1_pool for a2 in s2_pool for a3 in s3_pool]
    return out, cart


def build_spec():
    data = simulate_world(SEED)
    _, tc1, tc2, tc3 = true_components(data)
    truth_vals, _ = assemble(data, tc1, tc2, tc3)

    c1_g, p1_g, f1_g = fit_s1_golden(data)
    c2_g, p2_g, f2_g = fit_s2_golden(data)
    c3_g, p3_g, f3_g = fit_s3_golden(data)
    gold_vals, gold_figs = assemble(data, c1_g, c2_g, c3_g)

    s1_sc = fit_s1_shortcuts(data)
    s2_sc = fit_s2_shortcuts(data)
    s3_sc = fit_s3_shortcuts(data)

    c1_dir, f1_dir = s1_sc["direct"]
    c1_flt, f1_flt = s1_sc["flat_per_order"]
    c1_ofs, f1_ofs = s1_sc["ofs_hub_flat"]
    c1_ovr, f1_ovr = s1_sc["over"]

    c2_dir, f2_dir = s2_sc["direct"]
    c2_emp, f2_emp = s2_sc["emp_2026_mean"]
    c2_lin, f2_lin = s2_sc["linear_occ"]
    c2_ofs, f2_ofs = s2_sc["ofs_own_occ"]
    c2_ovr, f2_ovr = s2_sc["over"]

    c3_dir, f3_dir = s3_sc["direct"]
    c3_raw, f3_raw = s3_sc["raw_audit_mean"]
    c3_ofs, f3_ofs = s3_sc["ofs_naive_demean"]
    c3_ovr, f3_ovr = s3_sc["over"]

    variants = run_variant_battery(data)
    v_list = list(variants.values())

    lattice_keys = [
        ("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]
    lattice_vals, lattice_figs = {}, {}
    for lk, l1, l2, l3 in lattice_keys:
        v, f = assemble(data, c1_flt if l1 else c1_g, c2_emp if l2 else c2_g, c3_raw if l3 else c3_g)
        lattice_vals[lk] = v
        lattice_figs[lk] = f

    direct_vals, direct_figs = assemble(data, c1_dir, c2_dir, c3_dir)
    rig_vals, rig_figs = lattice_vals["S1+S2+S3"], lattice_figs["S1+S2+S3"]
    lin2_vals, _ = assemble(data, c1_g, c2_lin, c3_g)

    ofs1_v, ofs1_f = assemble(data, c1_ofs, c2_g, c3_g)
    ofs2_v, ofs2_f = assemble(data, c1_g, c2_ofs, c3_g)
    ofs3_v, ofs3_f = assemble(data, c1_g, c2_g, c3_ofs)

    over1_v, _ = assemble(data, c1_ovr, c2_g, c3_g)
    over2_v, _ = assemble(data, c1_g, c2_ovr, c3_g)
    over3_v, _ = assemble(data, c1_g, c2_g, c3_ovr)

    rr_cut_v, rr_cut_f = assemble(data, c1_dir, c2_dir, c3_dir)
    rr_gen_v, rr_gen_f = assemble(data, c1_ovr, c2_ovr, c3_ovr)

    def _blend(a):
        return assemble(
            data,
            {h: a * c1_g[h] + (1.0 - a) * c1_flt[h] for h in HOSPITALS},
            {h: a * c2_g[h] + (1.0 - a) * c2_emp[h] for h in HOSPITALS},
            {h: a * c3_g[h] + (1.0 - a) * c3_raw[h] for h in HOSPITALS},
        )

    rr_hdg_v, rr_hdg_f = _blend(0.35)
    rr_hdg50_v, rr_hdg50_f = _blend(0.50)
    rr_hdg20_v, rr_hdg20_f = _blend(0.20)

    def f_idx(f1, f2, f3):
        return float(np.mean([f1 / f1_g, f2 / f2_g, f3 / f3_g]))

    print(f"=== ag_task7 Core Diagnostic (Seed {SEED}) ===")
    print(f"S1 recovered mod costs: {[round(x, 2) for x in p1_g['mod_costs']]} (truth {list(TRUE_MOD_COSTS)})")
    print(f"S2 recovered params: {p2_g}  |  linear_occ PG-NORTH={lin2_vals['PG-NORTH']:.0f} (F2={f2_lin:.2f}d vs {f2_g:.2f}d)")
    print(f"{'Hosp':10s} {'Truth':>7s} {'Gold':>7s} {'Base':>6s} {'C1':>6s} {'C2':>6s} {'C3':>6s} | {'Dir':>7s} {'Rig':>7s} {'OFS1':>7s} {'OFS2':>7s} {'OFS3':>7s}")
    for h in HOSPITALS:
        print(
            f"{h:10s} {truth_vals[h]:7.0f} {gold_vals[h]:7.0f} {data['d1_ep'][h]['direct_per_raw_cmi']:6.0f} "
            f"{c1_g[h]:6.0f} {c2_g[h]:6.0f} {c3_g[h]:6.0f} | "
            f"{direct_vals[h]:7.0f} {rig_vals[h]:7.0f} {ofs1_v[h]:7.0f} {ofs2_v[h]:7.0f} {ofs3_v[h]:7.0f}"
        )
    print(
        f"Components: C1_KAML={gold_figs['C1_kamloops_hub_diag_cost']:.1f}  "
        f"C2_PG={gold_figs['C2_princegeorge_transfer_alc_cost']:.1f}  "
        f"C3_VERN={gold_figs['C3_vernon_coding_bias_cost']:.1f}"
    )
    print(
        f"Falsification: golden=1.00x (F1={f1_g:.2f}k, F2={f2_g:.3f}d, F3={f3_g:.2f}pt)  "
        f"rig={f_idx(f1_flt, f2_emp, f3_raw):.2f}x  dir={f_idx(f1_dir, f2_dir, f3_dir):.2f}x  "
        f"over={f_idx(f1_ovr, f2_ovr, f3_ovr):.2f}x"
    )

    members_spec = {}
    for h in HOSPITALS:
        members_spec[h] = {
            "lines": list(TIER_LINES),
            "truth": truth_vals[h],
            "golden": gold_vals[h],
            "family": [v["vals"][h] for v in v_list],
            "routes": {"direct": direct_vals[h], "rigorous": rig_vals[h]},
        }

    stumps_spec = {
        "S1": {
            "axis": "what",
            "opens": "KAML-RIV",
            "said_out_loud": (
                "Regional diagnostic hubs bill flat internal chargebacks leaving unallocated weekly GL variances "
                "driven by hospital modality mix across MRI_3T, PET_CT, MOLECULAR_PATH, and ROUTINE_LAB in D2+D4."
            ),
            "steps_left": 4,
            "precedents": ["L22", "N03", "N13"],
            "sides": {"over": over1_v},
            "one_fact_shortcut": {"members": ofs1_v, "component": ofs1_f["C1_kamloops_hub_diag_cost"]},
        },
        "S2": {
            "axis": "against",
            "opens": "PG-NORTH",
            "said_out_loud": (
                "Inter-hospital acute-to-step-down transfers incur nonlinear occupancy-congestion ALC bed-block waiting "
                "days above receiving-site congestion threshold evaluated at 2027 budgeted step-down occupancy across D1+D3+D6."
            ),
            "steps_left": 4,
            "precedents": ["L46", "N18", "N03"],
            "sides": {"over": over2_v},
            "one_fact_shortcut": {"members": ofs2_v, "component": ofs2_f["C2_princegeorge_transfer_alc_cost"]},
        },
        "S3": {
            "axis": "who",
            "opens": "VERN-VAL",
            "said_out_loud": (
                "Hospital EHR chart audits carry travelling-auditor severity fixed effects anchored via the provincial "
                "reference consensus panel on two anchor hospitals, requiring bipartite fixed-effects estimation across D5+D1."
            ),
            "steps_left": 4,
            "precedents": ["L09", "N32", "L44"],
            "sides": {"over": over3_v},
            "one_fact_shortcut": {"members": ofs3_v, "component": ofs3_f["C3_vernon_coding_bias_cost"]},
        },
    }

    run_routes_spec = {
        "generous": rr_gen_v,
        "calibrated": {
            "none": (
                "No shipped file observes 2027 hospital total risk-adjusted episode cost; "
                "forcing rests on native-unit 2026 falsification diagnostics F1 to F3."
            )
        },
        "hedge": rr_hdg_v,
        "hedge:50_50": rr_hdg50_v,
        "hedge:20_80": rr_hdg20_v,
        "cutoff": rr_cut_v,
    }

    def _nm(fid, block, sentence=None, ecf=None):
        d_rec = {
            "id": fid, "block": block, "sentence": sentence or fid,
            "golden": gold_figs[fid],
            "family": [v["figs"][fid] for v in v_list],
            "lattice": {lk: lattice_figs[lk][fid] for lk in lattice_figs},
            "routes": {
                "rigorous": rig_figs[fid],
                "generous": rr_gen_f[fid],
                "hedge": rr_hdg_f[fid],
                "hedge:50_50": rr_hdg50_f[fid],
                "hedge:20_80": rr_hdg20_f[fid],
                "cutoff": rr_cut_f[fid],
            },
        }
        if ecf is not None:
            d_rec["ecf"] = ecf
        return d_rec

    figures_spec = [
        _nm("C1_kamloops_hub_diag_cost", "component"),
        _nm("C2_princegeorge_transfer_alc_cost", "component"),
        _nm("C3_vernon_coding_bias_cost", "component"),
    ]
    for h in HOSPITALS:
        figures_spec.append({"id": f"A_{h.replace('-', '_')}", "block": "ask", "member": h, "ecf": False})
    figures_spec.extend([
        _nm("A_remediation_cohort_mean", "ask", "Ask2_rem_mean", ecf=False),
        _nm("A_watchlist_cohort_mean", "ask", "Ask2_watch_mean", ecf=False),
        _nm("A_system_weighted_episode_cost", "ask", "Ask2_sys_weighted", ecf=True),
        _nm("A_system_total_spend_m", "ask", "Ask2_sys_spend_m", ecf=True),
    ])

    spec = {
        "task": "ag_task7",
        "v4_hardened": True,
        "call": "lines",
        "members": members_spec,
        "stumps": stumps_spec,
        "lattice": lattice_vals,
        "falsification": {
            "check": (
                "Three native-unit 2026 falsification checks (zero 2027 hospital cost observed): "
                "F1 top-30% PET_CT-intensity hub-week GL RMSE (CAD k); "
                "F2 congested high-occupancy (>=0.95) transfer ALC wait RMSE (days); "
                "F3 bipartite hospital x auditor cell mean gap RMSE (CMI pts x 100)."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": {
                "rigorous": f_idx(f1_flt, f2_emp, f3_raw),
                "direct": f_idx(f1_dir, f2_dir, f3_dir),
                "cutoff": f_idx(f1_dir, f2_dir, f3_dir),
                "over_all": f_idx(f1_ovr, f2_ovr, f3_ovr),
            },
        },
        "run_routes": run_routes_spec,
        "figures": figures_spec,
    }
    return spec, data


if __name__ == "__main__":
    spec, _ = build_spec()
    sys.exit(corelib.run(spec))
