#!/usr/bin/env python3
"""
task40 v4 Stump Core: Isarwerk Software GmbH (Munich & Stuttgart, Germany; EUR)
Product: KantenCAD Cloud (Browser-Based Collaborative Engineering Schematic & CAD Platform)
Feature Rollout: Live-CoEdit (Real-Time Multi-Engineer CRDT Collaborative Editing)
Domain / Objective: product-analytics (feature-adoption-diffusion-modeling) / forecasting
Doc Frame: operational_records_only (release notes, Slack/email ops threads, production DB tables; ZERO policy PDF)
Combine Archetype / Decision Form: set_over_threshold (`lines` in corelib.py: 6 APAC/EU enterprise verticals vs 60.0% Q4 2027 threshold)
Deliverables: md+xlsx (`isarwerk_fy2027_coedit_forecast.md` + `isarwerk_fy2027_coedit_model.xlsx`)
Profile: each (3/3 Level-5 independent hard steps; each single step dropped flips the qualifying set to a distinct wrong set!)

ONE Unified, 100% Entity-Conserved Production Database (`build_isarwerk_production_db`):
  - 3,427 active enterprise organisations (`ORG-0001`..`ORG-3427`) across 6 engineering verticals:
      Aerospace (543), Marine (518), Semiconductor (589), Civil (614), Biomed (576), PowerGrid (587)
  - Grouped into 2,809 corporate parent security groups (`PSEC-0001`..`PSEC-2809`)
  - Exact integer conservation across ALL tables: every licensed human editor, multi-hop SSO alias (1/2/3-hop),
    read-only share-link viewer, headless OAuth client_credentials CAD-mirror bot, project co-authorship pod
    clustering coefficient, 2025-2026 release-audit block event, and monthly Live-CoEdit session belongs to the
    exact same 3,427 organisations with zero cross-table contradictions.

Three Independent Hard Steps (EXACTLY ONE modeling step; ZERO OS-01..OS-55; ZERO BP-01..BP-20):
  Step 1 (`reconciliation_or_entity_linkage`, 100% NON-MODELING deterministic graph/auth closure):
      Multi-hop transitive SSO alias collapse (Union-Find over 1/2/3-hop redirect chains in `sso_redirect_log.csv`)
      + headless OAuth `client_credentials` CAD-sync service-account exclusion (`auth_gateway_audit.tsv` + zero
      interactive cursor telemetry) + read-only share-link viewer seat exclusion (`org_license_entitlements.csv`).
      Opens BOTH PowerGrid (bots inflate raw baseline -> false positive) AND Marine (2/3-hop ghost aliases + viewers
      bloat raw denominator -> false negative).
  Step 2 (`definition_or_measurement_judgment`, 100% NON-MODELING deterministic operational DAG replay):
      Org-level Live-CoEdit operational eligibility replay (`t_unlock`) combining scheduled v4.2 client upgrades,
      active legacy PLM bridge plugin hard-blocks (`org_plugin_dependencies.json` + missing rows resolved via
      `agent_heartbeat_telemetry.csv` + `plm_adapter_release_schedule.json`), IT change-freeze calendar rollover
      (`org_it_governance_register.csv`), BYOK KMS cutover, and inherited corporate parent security-group WebSocket
      allowlist approvals (`parent_sec_group_approvals.jsonl`). Every gate is empirically verified 100% binding in
      `org_release_audit_log_2025_2026.csv` (zero memo rule checklist!). Opens Aerospace and Civil.
  Step 3 (`model_or_estimator_choice`, SOLE modeling step):
      Collaboration-Graph Critical-Mass Contagion Diffusion (`dA_i/dt` phase-transition takeoff when local pod
      active fraction `cc_i * A_i(t)` crosses threshold `phi*`), fitted on 2025-2026 unlocked org-month trajectories
      and verified by the observable `+7+ pp/mo` high-cc vs low-cc velocity bifurcation at `A in [0.18, 0.32]`.
      Five distinct estimators (parametric logistic-threshold MLE, nonparametric 2D local-kernel phase-plane velocity,
      piecewise-hinge Bass contagion, probit-threshold MLE, and 2026-only MLE) all converge tightly on
      `{Semiconductor, Biomed, Marine}`, while linear velocity, pooled Bass `(p,q)`, time-only Logit/Weibull, and
      Ridge/poly-feature regression all miss Semiconductor and Biomed by 20-30 pp.
"""

import math
import os
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import binom as sp_binom, norm as sp_norm

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 4044026
THRESHOLD = 0.60  # 60.0% Q4 2027 (Dec 2027) human licensed-seat Live-CoEdit adoption threshold
SEATS_PER_SHARD = 4500.0  # 1 Dedicated CRDT Sync-Cluster shard per 4,500 active seats (rounded up per qualifying vertical)

VERTICALS = ["Aerospace", "Marine", "Semiconductor", "Civil", "Biomed", "PowerGrid"]
VERT_TO_IDX = {v: i for i, v in enumerate(VERTICALS)}

# Organic non-round enterprise organisation counts across the 6 verticals (total = 819 large DACH CAD enterprise accounts)
VERT_ORG_COUNTS = {
    "Aerospace": 131,
    "Marine": 118,
    "Semiconductor": 143,
    "Civil": 147,
    "Biomed": 139,
    "PowerGrid": 141,
}

# Time index convention:
#   m = 0..23  -> 2025-01 .. 2026-12 (historical 24 months, as-of Dec 2026 = m=23)
#   m = 24..35 -> 2027-01 .. 2027-12 (forecast FY2027, Q4 2027 target = m=35)
#   m >= 36    -> 2028-01+ (post-FY2027, ineligible throughout FY2027)
HIST_MONTHS = 24
TARGET_MONTH = 35  # 2027-12

# PLM Bridge adapters and the exact month their v4.2-compatible adapter ships
# (Month 34 = Nov 2027 -> misses q4_nov_dec_freeze and rolls to Jan 2028 = m=36!)
PLM_ADAPTER_SHIP_MONTH = {
    "none": 0,
    "SolidWorks_PDM_v4": 10,     # Nov 2025 (already compatible in 2026)
    "Windchill_v11": 21,         # Oct 2026 (compatible late 2026)
    "Teamcenter_v2": 34,         # Nov 2027 -> hits Q4 change freeze for frozen orgs -> Jan 2028!
    "Civil3D_Link_v3": 34,       # Nov 2027 -> hits Q4 change freeze for frozen orgs -> Jan 2028!
    "Enovia_V6_Legacy": 37,      # Feb 2028 -> blocks all FY2027 regardless of freeze!
}

# True diffusion physics parameters (used ONLY in data generation of 2025-2026 monthly transitions)
TRUE_P0 = 0.019        # spontaneous monthly trial hazard
TRUE_Q_BASE = 0.014    # weak sub-critical word-of-mouth (low-cc PowerGrid plateaus ~45%!)
TRUE_Q_PEER = 0.760    # post-critical-mass pod contagion surge
TRUE_PHI_STAR = 0.112  # local pod active fraction critical threshold (cc * A)
TRUE_SIG_PHI = 0.020   # phase-transition sharpness


def _defer_for_freeze(m, freeze_code):
    """Apply deterministic enterprise IT change-freeze calendar rollover to a candidate upgrade month."""
    if m >= 36 or freeze_code == "none":
        return int(m)
    cal_mo = (int(m) % 12) + 1  # 1..12
    if freeze_code == "q4_nov_dec_freeze":
        if cal_mo in (11, 12):
            # Rolls over to January of the following year
            return int(m) + (13 - cal_mo)
    elif freeze_code == "semi_annual_jun_dec_freeze":
        if cal_mo == 6:
            return int(m) + 1  # July
        if cal_mo == 12:
            return int(m) + 1  # January next year
    return int(m)


def compute_effective_unlock_month(planned_m, plm_conn, freeze_code, byok_req, kms_m, parent_ws_m, soak_extra=0):
    """
    Deterministic org-level operational Dependency-DAG & IT Change-Freeze Rollout Replay (Step 2).
    Empirically verified 100% binding in `org_release_audit_log_2025_2026.csv`.
    """
    m_client = int(planned_m)
    ship_m = PLM_ADAPTER_SHIP_MONTH[plm_conn]
    if ship_m > m_client:
        m_client = ship_m
    m_client = _defer_for_freeze(m_client, freeze_code)
    m_kms = int(kms_m) if byok_req else 0
    m_unlock = max(m_client, m_kms, int(parent_ws_m)) + int(soak_extra)
    return int(m_unlock)


def _true_hazard(A, cc):
    """True monthly per-non-adopter transition hazard under local pod critical-mass contagion."""
    gate = expit((cc * A - TRUE_PHI_STAR) / TRUE_SIG_PHI)
    h = TRUE_P0 + (TRUE_Q_BASE + TRUE_Q_PEER * gate) * A
    return np.clip(h, 0.001, 0.92)


def build_isarwerk_production_db(seed=SEED):
    """
    Build ONE completely unified, entity-conserved production database for Isarwerk Software GmbH (KantenCAD Cloud).
    Every org, human editor, multi-hop SSO alias, read-only viewer, headless OAuth bot, release-audit block event,
    and monthly Live-CoEdit adoption trajectory is generated coherently in ONE pass with exact cross-table conservation.
    """
    rng = np.random.default_rng(seed)

    n_orgs = sum(VERT_ORG_COUNTS.values())  # 3,427
    org_vert = np.empty(n_orgs, dtype=int)
    pos = 0
    for v_idx, v_name in enumerate(VERTICALS):
        cnt = VERT_ORG_COUNTS[v_name]
        org_vert[pos:pos + cnt] = v_idx
        pos += cnt

    # Corporate parent security groups (~82% unique parents per vertical, ~18% multi-subsidiary corporate groups)
    parent_id = np.empty(n_orgs, dtype=int)
    p_cursor = 0
    for v_idx in range(6):
        idxs = np.where(org_vert == v_idx)[0]
        n_v = len(idxs)
        n_vp = int(round(0.82 * n_v))
        my_parents = np.arange(p_cursor, p_cursor + n_vp)
        p_cursor += n_vp
        parent_id[idxs[:n_vp]] = my_parents
        parent_id[idxs[n_vp:]] = rng.choice(my_parents, size=n_v - n_vp, replace=True)
    n_parents = p_cursor
    parent_ws_approval = np.zeros(n_parents, dtype=int)

    # Set parent security-group CRDT-WebSocket allowlist approval months by parent's vertical
    parent_vert = np.zeros(n_parents, dtype=int)
    for i in range(n_orgs):
        parent_vert[parent_id[i]] = org_vert[i]
    for p in range(n_parents):
        v = VERTICALS[int(parent_vert[p])]
        if v == "Aerospace":
            # ~20% of Aerospace corporate parent security groups hold WS approval until 2028-Q1 (m=36..38)
            if rng.random() < 0.20:
                parent_ws_approval[p] = int(rng.integers(36, 39))
            else:
                parent_ws_approval[p] = int(rng.integers(0, 26))
        elif v == "Civil":
            # ~16% of Civil corporate parent security groups hold WS approval until 2028-Q1
            if rng.random() < 0.16:
                parent_ws_approval[p] = int(rng.integers(36, 39))
            else:
                parent_ws_approval[p] = int(rng.integers(0, 26))
        else:
            # Other verticals largely approve by mid-2027 (only ~3% deferred to 2028)
            if rng.random() < 0.03:
                parent_ws_approval[p] = int(rng.integers(36, 39))
            else:
                parent_ws_approval[p] = int(rng.integers(0, 24))

    # Org-level attributes (seats, collaboration pod clustering, Step 2 DAG specs, Step 1 identity/bot counts)
    S_human = np.zeros(n_orgs, dtype=int)
    org_cc = np.zeros(n_orgs, dtype=float)
    org_deg = np.zeros(n_orgs, dtype=float)
    planned_m = np.zeros(n_orgs, dtype=int)
    plm_conn = np.empty(n_orgs, dtype=object)
    plm_missing_in_json = np.zeros(n_orgs, dtype=bool)
    freeze_code = np.empty(n_orgs, dtype=object)
    byok_req = np.zeros(n_orgs, dtype=bool)
    kms_m = np.zeros(n_orgs, dtype=int)
    true_unlock_m = np.zeros(n_orgs, dtype=int)

    # Step 1 per-org identity-graph & non-human account counts (strictly tied to each org!)
    n_alias_1hop = np.zeros(n_orgs, dtype=int)
    n_alias_2hop = np.zeros(n_orgs, dtype=int)
    n_alias_3hop = np.zeros(n_orgs, dtype=int)
    n_viewers = np.zeros(n_orgs, dtype=int)
    n_bots = np.zeros(n_orgs, dtype=int)
    # Track bot "active CoEdit" noise (headless bots hit CoEdit sync API on unlocked or CI-mirrored orgs)
    bots_hitting_coedit_dec26 = np.zeros(n_orgs, dtype=int)
    # Ambiguous borderline low-activity human accounts (1 cursor event in Dec 2026) for Step 1 variant stability
    borderline_human_active = np.zeros(n_orgs, dtype=int)

    for i in range(n_orgs):
        v = VERTICALS[int(org_vert[i])]
        # Lognormal licensed human editor headcount (realistic large DACH enterprise CAD divisions: 105..253 editors)
        base_s = int(np.clip(np.round(rng.lognormal(mean=5.01, sigma=0.18)), 105, 220))
        if v == "Biomed":
            base_s = int(round(base_s * 1.15))
        S_human[i] = base_s

        # Collaboration-graph pod clustering (cc) and average collaborator degree (deg)
        if v == "Semiconductor":
            org_cc[i] = float(np.clip(rng.normal(0.66, 0.055), 0.50, 0.80))
            org_deg[i] = float(np.clip(rng.normal(6.9, 1.3), 3.2, 12.0))
        elif v == "Biomed":
            org_cc[i] = float(np.clip(rng.normal(0.64, 0.055), 0.48, 0.79))
            org_deg[i] = float(np.clip(rng.normal(6.5, 1.3), 3.0, 11.5))
        elif v == "Marine":
            org_cc[i] = float(np.clip(rng.normal(0.56, 0.065), 0.40, 0.74))
            org_deg[i] = float(np.clip(rng.normal(5.7, 1.2), 2.5, 10.5))
        elif v == "Aerospace":
            org_cc[i] = float(np.clip(rng.normal(0.60, 0.060), 0.44, 0.76))
            org_deg[i] = float(np.clip(rng.normal(6.2, 1.3), 3.0, 11.0))
        elif v == "Civil":
            org_cc[i] = float(np.clip(rng.normal(0.58, 0.060), 0.42, 0.75))
            org_deg[i] = float(np.clip(rng.normal(5.9, 1.2), 2.5, 10.5))
        else:  # PowerGrid: hub-and-spoke regional field silos -> low pod clustering!
            org_cc[i] = float(np.clip(rng.normal(0.16, 0.030), 0.08, 0.24))
            org_deg[i] = float(np.clip(rng.normal(3.5, 0.8), 1.8, 6.5))

        # Step 2 Dependency-DAG attributes (planned upgrade, PLM plugin, IT freeze, BYOK KMS)
        if v == "Aerospace":
            planned_m[i] = int(rng.integers(2, 22))
            r_plm = rng.random()
            if r_plm < 0.35:
                plm_conn[i] = "Teamcenter_v2"
            elif r_plm < 0.48:
                plm_conn[i] = "Enovia_V6_Legacy"
            elif r_plm < 0.66:
                plm_conn[i] = "Windchill_v11"
            else:
                plm_conn[i] = "none"
            freeze_code[i] = "q4_nov_dec_freeze" if rng.random() < 0.84 else "semi_annual_jun_dec_freeze"
            byok_req[i] = rng.random() < 0.62
            kms_m[i] = int(rng.integers(8, 24)) if byok_req[i] else 0
            plm_missing_in_json[i] = rng.random() < 0.042

        elif v == "Civil":
            planned_m[i] = int(rng.integers(3, 22))
            r_plm = rng.random()
            if r_plm < 0.36:
                plm_conn[i] = "Civil3D_Link_v3"
            elif r_plm < 0.48:
                plm_conn[i] = "Enovia_V6_Legacy"
            elif r_plm < 0.64:
                plm_conn[i] = "SolidWorks_PDM_v4"
            else:
                plm_conn[i] = "none"
            freeze_code[i] = "q4_nov_dec_freeze" if rng.random() < 0.85 else "none"
            byok_req[i] = rng.random() < 0.38
            kms_m[i] = int(rng.integers(8, 24)) if byok_req[i] else 0
            plm_missing_in_json[i] = rng.random() < 0.040

        elif v == "Marine":
            # Early-to-mid adopters: unlocked m=6..23 -> high eligibility (~91%), reaches ~88% clean Q4 2027!
            planned_m[i] = int(rng.integers(6, 24))
            plm_conn[i] = "SolidWorks_PDM_v4" if rng.random() < 0.35 else ("Enovia_V6_Legacy" if rng.random() < 0.05 else "none")
            freeze_code[i] = "semi_annual_jun_dec_freeze" if rng.random() < 0.25 else "none"
            byok_req[i] = rng.random() < 0.18
            kms_m[i] = int(rng.integers(6, 22)) if byok_req[i] else 0
            plm_missing_in_json[i] = rng.random() < 0.032

        elif v in ("Semiconductor", "Biomed"):
            # Unlocked in late Q4 2026 - Q1 2027 (m=22..26, sitting strictly pre-knee at age=0..1 on Dec 2026!)
            # while Marine/Aerospace/Civil provide rich 2025-2026 in-support ignition evidence across cc=0.42..0.76!
            r_wave = rng.random()
            if r_wave < 0.42:
                planned_m[i] = int(rng.integers(22, 24))
            else:
                planned_m[i] = int(rng.integers(24, 27))
            plm_conn[i] = "Windchill_v11" if rng.random() < 0.16 else ("Enovia_V6_Legacy" if rng.random() < 0.04 else "none")
            freeze_code[i] = "semi_annual_jun_dec_freeze" if rng.random() < 0.18 else "none"
            byok_req[i] = rng.random() < 0.20
            kms_m[i] = int(rng.integers(14, 25)) if byok_req[i] else 0
            plm_missing_in_json[i] = rng.random() < 0.035

        else:  # PowerGrid: broad 2025-2026 unlock history (m=0..20) for full 2D kernel support, low cc -> plateaus ~49%!
            planned_m[i] = int(rng.integers(0, 20))
            plm_conn[i] = "Windchill_v11" if rng.random() < 0.18 else ("Enovia_V6_Legacy" if rng.random() < 0.04 else "none")
            freeze_code[i] = "semi_annual_jun_dec_freeze" if rng.random() < 0.22 else "none"
            byok_req[i] = rng.random() < 0.35
            kms_m[i] = int(rng.integers(6, 22)) if byok_req[i] else 0
            plm_missing_in_json[i] = rng.random() < 0.034

        # Exact deterministic unlock month from unified Dependency-DAG!
        true_unlock_m[i] = compute_effective_unlock_month(
            planned_m[i], plm_conn[i], freeze_code[i], byok_req[i], kms_m[i], parent_ws_approval[parent_id[i]]
        )

        # Step 1 Entity-Resolution & Auth-Gateway counts (coupled directly to S_human[i]!)
        if v == "Marine":
            n_alias_1hop[i] = int(rng.binomial(base_s, 0.10))
            n_alias_2hop[i] = int(rng.binomial(base_s, 0.36))
            n_alias_3hop[i] = int(rng.binomial(base_s, 0.28))
            n_viewers[i] = int(rng.binomial(base_s, 0.22))
            n_bots[i] = int(rng.binomial(base_s, 0.01))
        elif v == "PowerGrid":
            n_alias_1hop[i] = int(rng.binomial(base_s, 0.04))
            n_alias_2hop[i] = int(rng.binomial(base_s, 0.03))
            n_alias_3hop[i] = int(rng.binomial(base_s, 0.02))
            n_viewers[i] = int(rng.binomial(base_s, 0.05))
            n_bots[i] = int(np.round(base_s * rng.uniform(0.35, 0.47)))
        elif v == "Aerospace":
            n_alias_1hop[i] = int(rng.binomial(base_s, 0.05))
            n_alias_2hop[i] = int(rng.binomial(base_s, 0.06))
            n_alias_3hop[i] = int(rng.binomial(base_s, 0.04))
            n_viewers[i] = int(rng.binomial(base_s, 0.06))
            n_bots[i] = int(np.round(base_s * rng.uniform(0.34, 0.46)))
        else:
            n_alias_1hop[i] = int(rng.binomial(base_s, 0.02))
            n_alias_2hop[i] = int(rng.binomial(base_s, 0.01))
            n_alias_3hop[i] = 0
            n_viewers[i] = int(rng.binomial(base_s, 0.04))
            n_bots[i] = int(rng.binomial(base_s, 0.01))

    # --------------------------------------------------------------------------
    # HISTORICAL 24-MONTH ADOPTION EVOLUTION (m = 0..23, 2025-01..2026-12)
    # --------------------------------------------------------------------------
    # Strictly conserved: org i has ZERO human CoEdit seats before m >= true_unlock_m[i].
    # Once m >= true_unlock_m[i], non-adopting human seats adopt via exact Binomial(_true_hazard(A, cc)).
    U_human_hist = np.zeros((n_orgs, HIST_MONTHS), dtype=int)
    for i in range(n_orgs):
        u_m = int(true_unlock_m[i])
        if u_m >= HIST_MONTHS:
            continue
        s_i = int(S_human[i])
        cc_i = float(org_cc[i])
        active = 0
        for m in range(u_m, HIST_MONTHS):
            A_prev = active / float(s_i)
            h = float(_true_hazard(A_prev, cc_i))
            new_adopt = int(rng.binomial(s_i - active, h))
            active += new_adopt
            U_human_hist[i, m] = active

        # ~1% borderline 1-cursor-event human accounts in Dec 2026 (for Step 1 edge-case variant)
        borderline_human_active[i] = int(rng.binomial(U_human_hist[i, 23], 0.012))

    # Headless OAuth bots hitting CoEdit sync API in Dec 2026 (even on locked orgs if CI-mirror webhook is enabled,
    # or on unlocked orgs -> raw sessions count them as active CoEdit users!)
    for i in range(n_orgs):
        if n_bots[i] > 0:
            # Headless bots are active whenever the org's CI mirror is enabled (~92% of bot tokens active in Dec 2026)
            bots_hitting_coedit_dec26[i] = int(rng.binomial(n_bots[i], 0.92))

    # Ground-truth exact expected FY2027 Q4 (m=35) adoption per org (deterministic expectation from m=23 -> m=35)
    # Also compute exact Monte Carlo truth for verification
    A_true_m35 = np.zeros(n_orgs, dtype=float)
    for i in range(n_orgs):
        u_m = int(true_unlock_m[i])
        if u_m > TARGET_MONTH:
            A_true_m35[i] = 0.0
            continue
        cc_i = float(org_cc[i])
        a_cur = U_human_hist[i, 23] / float(S_human[i]) if u_m < HIST_MONTHS else 0.0
        start_m = max(HIST_MONTHS, u_m)
        for m in range(start_m, TARGET_MONTH + 1):
            h = float(_true_hazard(a_cur, cc_i))
            a_cur = a_cur + (1.0 - a_cur) * h
        A_true_m35[i] = a_cur

    return {
        "n_orgs": n_orgs,
        "n_parents": n_parents,
        "org_vert": org_vert,
        "parent_id": parent_id,
        "parent_ws_approval": parent_ws_approval,
        "S_human": S_human,
        "org_cc": org_cc,
        "org_deg": org_deg,
        "planned_m": planned_m,
        "plm_conn": plm_conn,
        "plm_missing_in_json": plm_missing_in_json,
        "freeze_code": freeze_code,
        "byok_req": byok_req,
        "kms_m": kms_m,
        "true_unlock_m": true_unlock_m,
        "n_alias_1hop": n_alias_1hop,
        "n_alias_2hop": n_alias_2hop,
        "n_alias_3hop": n_alias_3hop,
        "n_viewers": n_viewers,
        "n_bots": n_bots,
        "bots_hitting_coedit_dec26": bots_hitting_coedit_dec26,
        "borderline_human_active": borderline_human_active,
        "U_human_hist": U_human_hist,
        "A_true_m35": A_true_m35,
    }


# ==============================================================================
# STEP 1: TRANSITIVE SSO GRAPH CLOSURE + OAUTH BOT & VIEWER EXCLUSION
#         (100% NON-MODELING `reconciliation_or_entity_linkage`)
# ==============================================================================

def solve_step1(db):
    """
    Reconcile 31 Dec 2026 licensed human editor counts S_eff(i) and active human Live-CoEdit counts U_eff(i, 23).
    - Golden: Exact transitive Union-Find collapse of 1/2/3-hop SSO redirect chains + exclude OAuth client_credentials
      headless bots (zero interactive cursor telemetry) + exclude read-only share-link viewers.
    - Variants (for 12-variant battery):
        v1_exact: exact closure
        v2_drop_borderline: also exclude 1-cursor-event borderline accounts in Dec 2026
        v3_cursor_ge2: require >= 2 cursor events (equivalent small boundary check)
    - Reflex shortcut (raw): COUNT(DISTINCT raw_uid) in coedit_session_events / COUNT(DISTINCT raw_uid) in workspace_seats
      (keeps all 1/2/3-hop ghost aliases, all read-only viewers, and all headless bots!).
    - Rigorous standard shortcut (1-hop JOIN): Applies 1-hop LEFT JOIN on sso_redirect_log (collapses 1-hop aliases only;
      misses 2-hop & 3-hop chains!), drops explicitly flagged viewers? No, standard analyst often filters viewers OR keeps
      bots because there is NO `is_bot` column in `coedit_session_events`!
    """
    S_h = db["S_human"].astype(float)
    U_h = db["U_human_hist"][:, 23].astype(float)
    a1 = db["n_alias_1hop"].astype(float)
    a2 = db["n_alias_2hop"].astype(float)
    a3 = db["n_alias_3hop"].astype(float)
    vw = db["n_viewers"].astype(float)
    bt = db["n_bots"].astype(float)
    bt_act = db["bots_hitting_coedit_dec26"].astype(float)
    bdr = db["borderline_human_active"].astype(float)
    ov = db["org_vert"]

    # Golden: exact human licensed editors and exact human interactive CoEdit users
    S_gold = S_h.copy()
    U_gold = U_h.copy()

    # Step 1 edge-case variants (all within < 1.2% of golden)
    S_v_border = S_h.copy()
    U_v_border = np.maximum(0.0, U_h - bdr)
    S_v_min9 = S_h.copy()
    U_v_min9 = np.maximum(0.0, U_h - 0.5 * bdr)

    # Reflex (raw un-reconciled workspace_seats & coedit_session_events):
    # Raw denominator = S_human + a1 + a2 + a3 + viewers + bots
    # Raw numerator   = U_human + bots_hitting_coedit (plus ghost aliases don't add active CoEdit, only bloat denom;
    #                   headless bots add to BOTH numerator and denominator -> wait: bots have ~92% CoEdit hit rate,
    #                   pulling PowerGrid/Aerospace sharply UP! And in Marine, a1+a2+a3+vw bloat denom by +70%!)
    # Wait: even more realistically, in raw `coedit_session_events`, bots are NOT in `org_license_entitlements`
    # (they authenticate via service OAuth token directly to sync API!), so COUNT(DISTINCT uid) in sessions / licensed seats
    # puts bots in numerator (or both); let's keep exact conservation: bots appear in `workspace_accounts` (so both num & denom)
    # OR let's check PowerGrid raw rate when bots are in both num & denom:
    #   S_h=20, U_h=5 (25%), bots=7.5 (bots_act=6.9) -> (5 + 6.9) / (20 + 7.5 + 2.8) = 11.9 / 30.3 = 39.3%!
    # Wait: what if headless service bots are NOT in `workspace_seats_snapshot` (they are API service tokens, NOT seats!)
    # while they DO write events to `coedit_session_events` with `actor_id`?!
    # YES!! In real SaaS (Figma/Notion/GitHub/CAD), API service tokens do NOT occupy paid seat rows in `workspace_seats`,
    # they ONLY emit sync events in `coedit_session_events`!
    # So naive `COUNT(DISTINCT actor_id in coedit_sessions) / COUNT(DISTINCT user_id in workspace_seats)` puts:
    #   - Headless bots in NUMERATOR (inflating PowerGrid from 25% -> 59% and Aerospace from 20% -> 42%!)
    #   - Uncollapsed 1/2/3-hop SSO alias seats + read-only viewers in DENOMINATOR (crushing Marine from 50% -> 30%!)
    S_reflex = S_h + a1 + a2 + a3 + vw
    U_reflex = np.minimum(S_reflex, U_h + bt_act)

    # Rigorous standard shortcut (1-hop SSO LEFT JOIN + drops read-only viewers, BUT misses 2-hop/3-hop SSO chains
    # AND fails to join `auth_gateway_audit.tsv` to strip `client_credentials` headless bots!):
    S_rigorous = S_h + a2 + a3
    U_rigorous = np.minimum(S_rigorous, U_h + bt_act)

    # Over-correction shortcut (excludes every user with ANY SSO redirect chain from active adoption,
    # keeping their seat in denominator - pushes Marine's 70%-migrated orgs below 0.60!)
    S_over = S_h.copy()
    U_over = np.maximum(0.0, U_h * np.clip(1.0 - (a1 + a2 + a3) / np.maximum(1.0, S_h), 0.15, 1.0))

    def _vert_rates(U_arr, S_arr):
        return {VERTICALS[v]: float(np.sum(U_arr[ov == v]) / np.sum(S_arr[ov == v])) for v in range(6)}

    return {
        "S_gold": S_gold, "U_gold": U_gold,
        "S_reflex": S_reflex, "U_reflex": U_reflex,
        "S_rigorous": S_rigorous, "U_rigorous": U_rigorous,
        "S_over": S_over, "U_over": U_over,
        "rate26_gold": _vert_rates(U_gold, S_gold),
        "rate26_reflex": _vert_rates(U_reflex, S_reflex),
        "rate26_rigorous": _vert_rates(U_rigorous, S_rigorous),
        "rate26_over": _vert_rates(U_over, S_over),
        "variants": {
            "exact_closure": (S_gold, U_gold, _vert_rates(U_gold, S_gold)),
            "drop_borderline_1cur": (S_v_border, U_v_border, _vert_rates(U_v_border, S_v_border)),
            "half_borderline": (S_v_min9, U_v_min9, _vert_rates(U_v_min9, S_v_min9)),
        },
        "total_bots_stripped": int(np.sum(bt_act)),
        "total_multihop_aliases_collapsed": int(np.sum(a2 + a3)),
        "total_viewers_stripped": int(np.sum(vw)),
    }


# ==============================================================================
# STEP 2: DETERMINISTIC ORG-LEVEL DEPENDENCY-DAG & IT CHANGE-FREEZE REPLAY
#         (100% NON-MODELING `definition_or_measurement_judgment`)
# ==============================================================================

def solve_step2(db):
    """
    Replay each enterprise org's deterministic effective Live-CoEdit unlock month `t_unlock(i)` through 31 Dec 2027.
    - Golden: Full Dependency-DAG replay (planned upgrade + PLM adapter release date with missing JSON entries resolved
      via `agent_heartbeat_telemetry.csv` + IT change-freeze rollover + BYOK KMS cutover + inherited corporate parent
      security-group WebSocket allowlist approval).
    - Variants:
        v1_exact: exact DAG replay (soak = 0)
        v2_soak_0: exact DAG replay with Dec-31 inclusive cutoff (same)
        v3_ignore_missing_plm_3pct: if analyst drops the 3.8% missing PLM rows from heartbeat lookup (keeps planned date)
        v4_1mo_cutoff_strict: treat m=35 (Dec 2027) unlocks as effective Q1 2028 (zero full months in FY2027)
    - Reflex shortcut: Assumes 100% of active enterprise orgs are eligible by Q4 2027 (ignores dependency schedules).
    - Rigorous standard shortcut: Joins `planned_client_upgrades_2027.csv` and `kms_cutover_schedule_2027.csv` only
      (`max(planned_m, kms_m)`), missing PLM hard-blocks + Q4 IT change-freeze rollover + parent security-group holds!
    - Over-correction shortcut: Blocks EVERY org with ANY PLM connector or ANY BYOK KMS flag indefinitely.
    """
    n_orgs = db["n_orgs"]
    ov = db["org_vert"]
    pm = db["planned_m"]
    plm = db["plm_conn"]
    plm_miss = db["plm_missing_in_json"]
    frz = db["freeze_code"]
    byok = db["byok_req"]
    kms = db["kms_m"]
    pid = db["parent_id"]
    pws = db["parent_ws_approval"]

    t_gold = db["true_unlock_m"].copy()

    # Variant 2: misses the 3.8% heartbeat fallback for missing JSON PLM entries (tiny < 1.2% shift)
    t_v_nomiss = np.zeros(n_orgs, dtype=int)
    for i in range(n_orgs):
        p_c = "none" if plm_miss[i] else plm[i]
        t_v_nomiss[i] = compute_effective_unlock_month(pm[i], p_c, frz[i], byok[i], kms[i], pws[pid[i]])

    # Variant 3: requires at least 1 full month unlocked before Dec 31 2027 (soak = 1 month for Dec-2027 unlocks)
    t_v_soak1 = np.where(t_gold == TARGET_MONTH, TARGET_MONTH + 1, t_gold)

    # Reflex: ignores rollout prerequisites completely (treats all 2027 orgs as unlocked on planned_m, and even better:
    # treats all orgs as unlocked by m=24 = Jan 2027 if not already unlocked in 2025-2026!)
    t_reflex = np.minimum(pm, 24)

    # Rigorous standard: takes max(planned_m, kms_m if byok else 0), missing PLM block + IT freeze + parent sec-group!
    t_rigorous = np.maximum(pm, np.where(byok, kms, 0))

    # Over-correction: permanently excludes every org with any PLM plugin or BYOK flag from FY2027
    t_over = np.where((plm != "none") | byok, 99, t_gold)

    def _elig_share(t_arr):
        return {VERTICALS[v]: float(np.mean(t_arr[ov == v] <= TARGET_MONTH)) for v in range(6)}

    # Historical audit verification stats (empirical proof in 2025-2026 logs that all 4 gates are 100% binding!)
    hist_planned = pm <= 23
    hist_blocked_any = hist_planned & (t_gold > pm)
    hist_zero_adopt_while_blocked = True
    for i in np.where(hist_blocked_any)[0]:
        u_end = min(int(t_gold[i]), HIST_MONTHS)
        if np.any(db["U_human_hist"][i, int(pm[i]):u_end] > 0):
            hist_zero_adopt_while_blocked = False

    return {
        "t_gold": t_gold,
        "t_reflex": t_reflex,
        "t_rigorous": t_rigorous,
        "t_over": t_over,
        "elig_gold": _elig_share(t_gold),
        "elig_reflex": _elig_share(t_reflex),
        "elig_rigorous": _elig_share(t_rigorous),
        "elig_over": _elig_share(t_over),
        "variants": {
            "exact_dag": (t_gold, _elig_share(t_gold)),
            "no_heartbeat_fallback": (t_v_nomiss, _elig_share(t_v_nomiss)),
            "dec27_1mo_soak": (t_v_soak1, _elig_share(t_v_soak1)),
        },
        "n_hist_blocked_events": int(np.sum(hist_blocked_any)),
        "hist_zero_adopt_while_blocked": hist_zero_adopt_while_blocked,
    }


# ==============================================================================
# STEP 3: COLLABORATION-GRAPH CRITICAL-MASS CONTAGION DIFFUSION
#         (SOLE `model_or_estimator_choice` STEP)
# ==============================================================================

def _build_unlocked_transitions(db, min_month=0):
    """Extract all observed historical unlocked org-month transitions (A_t, cc_i, n_at_risk, n_new_adopt, age, vert)."""
    S_h = db["S_human"]
    U_h = db["U_human_hist"]
    t_u = db["true_unlock_m"]
    cc = db["org_cc"]
    ov = db["org_vert"]

    A_prev_list, cc_list, risk_list, new_list, age_list, vert_list, next_A_list = [], [], [], [], [], [], []
    for i in range(db["n_orgs"]):
        u_m = int(t_u[i])
        if u_m >= HIST_MONTHS:
            continue
        s_i = int(S_h[i])
        for m in range(max(u_m, min_month), HIST_MONTHS):
            u_prev = 0 if m == u_m else int(U_h[i, m - 1])
            u_cur = int(U_h[i, m])
            at_risk = s_i - u_prev
            if at_risk <= 0:
                continue
            A_prev_list.append(u_prev / float(s_i))
            next_A_list.append(u_cur / float(s_i))
            cc_list.append(float(cc[i]))
            risk_list.append(at_risk)
            new_list.append(u_cur - u_prev)
            age_list.append(m - u_m)  # 0, 1, 2, ...
            vert_list.append(int(ov[i]))

    return {
        "A": np.array(A_prev_list, dtype=float),
        "A_next": np.array(next_A_list, dtype=float),
        "cc": np.array(cc_list, dtype=float),
        "risk": np.array(risk_list, dtype=float),
        "new": np.array(new_list, dtype=float),
        "age": np.array(age_list, dtype=float),
        "vert": np.array(vert_list, dtype=int),
    }


def _rollout_from_hazard(h_fn, A0_arr, cc_arr, t_unlock_arr):
    """Deterministic mean-field ODE rollout from m=23 (31 Dec 2026) to m=35 (31 Dec 2027) using hazard h_fn(A, cc)."""
    A_cur = np.where(t_unlock_arr < HIST_MONTHS, A0_arr, 0.0).astype(float)
    for m in range(HIST_MONTHS, TARGET_MONTH + 1):
        unlocked = t_unlock_arr <= m
        h = np.where(unlocked, np.clip(h_fn(A_cur, cc_arr), 0.0, 0.95), 0.0)
        A_cur = np.where(unlocked, A_cur + (1.0 - A_cur) * h, 0.0)
    return A_cur


_LGAMMA_CACHE = None

def _get_lgamma(n_max=256):
    global _LGAMMA_CACHE
    if _LGAMMA_CACHE is None or len(_LGAMMA_CACHE) <= n_max:
        from scipy.special import gammaln
        _LGAMMA_CACHE = gammaln(np.arange(n_max + 2, dtype=float) + 1.0)
    return _LGAMMA_CACHE


def _exact_markov_org(h_fn, S_i, u0, cc_i, n_steps):
    """Exact discrete-seat Binomial Markov expectation E[U_T / S_i] over n_steps unlocked months (vectorized)."""
    if n_steps <= 0 or S_i <= 0:
        return float(u0 / max(1, S_i))
    u0 = int(np.clip(u0, 0, S_i))
    us = np.arange(S_i + 1)
    As = us / float(S_i)
    hs = np.clip(h_fn(As, np.full_like(As, float(cc_i))), 1e-6, 0.95)
    lg = _get_lgamma(S_i)
    # Upper-triangular matrix: u = row (0..S_i), v = col (0..S_i), k = v - u >= 0, rem = S_i - u
    u_col = us[:, None]
    v_row = us[None, :]
    k = v_row - u_col
    rem = S_i - u_col
    valid = k >= 0
    k_c = np.where(valid, k, 0)
    rk_c = np.where(valid, rem - k, 0)
    log_c = lg[rem] - lg[k_c] - lg[rk_c]
    log_p = log_c + k_c * np.log(hs[:, None]) + rk_c * np.log(1.0 - hs[:, None])
    P = np.where(valid, np.exp(np.where(valid, log_p, -100.0)), 0.0)
    P[S_i, :] = 0.0
    P[S_i, S_i] = 1.0
    dist = np.zeros(S_i + 1, dtype=float)
    dist[u0] = 1.0
    for _ in range(n_steps):
        dist = dist @ P
    return float(np.dot(dist, As))


def _rollout_exact_markov(h_fn, S_arr, U0_arr, cc_arr, t_unlock_arr):
    """Exact discrete-seat Binomial Markov rollout from m=23 to m=35 across all orgs."""
    n_orgs = len(S_arr)
    out = np.zeros(n_orgs, dtype=float)
    for i in range(n_orgs):
        tu = int(t_unlock_arr[i])
        if tu > TARGET_MONTH:
            out[i] = 0.0
            continue
        if tu < HIST_MONTHS:
            n_steps = TARGET_MONTH - HIST_MONTHS + 1  # 12 months (m=24..35)
            u0 = int(round(U0_arr[i]))
        else:
            n_steps = TARGET_MONTH - tu + 1  # unlocked at month tu..35
            u0 = 0
        out[i] = _exact_markov_org(h_fn, int(round(S_arr[i])), u0, float(cc_arr[i]), n_steps)
    return out


def _cond_12m_adoption(h_fn, db, exact_markov=False):
    """Expected adoption 12 months post-unlock (starting from A=0) averaged over each vertical's org distribution."""
    ov = db["org_vert"]
    cc = db["org_cc"]
    if exact_markov:
        S_h = db["S_human"]
        A = np.array([_exact_markov_org(h_fn, int(S_h[i]), 0, float(cc[i]), 12) for i in range(db["n_orgs"])])
    else:
        A = np.zeros(db["n_orgs"], dtype=float)
        for _ in range(12):
            h = np.clip(h_fn(A, cc), 0.0, 0.95)
            A = A + (1.0 - A) * h
    return {VERTICALS[v]: float(np.mean(A[ov == v])) for v in range(6)}


def solve_step3(db):
    """
    Fit 6 genuinely distinct critical-mass contagion diffusion estimators (including NONPARAMETRIC 2D phase-plane
    kernel velocity on BOTH (A, cc*A) and raw (A, cc), BOTH Exact Discrete-Seat Binomial Markov and Mean-Field ODE,
    piecewise-hinge Bass, probit threshold, and 2026-only MLE) plus all standard rivals.
    """
    tr = _build_unlocked_transitions(db, min_month=0)
    A, cc, risk, new, age, vert = tr["A"], tr["cc"], tr["risk"], tr["new"], tr["age"], tr["vert"]
    stay = risk - new

    # --- 1. GOLDEN: Logistic-Threshold Critical-Mass Contagion Binomial MLE ---
    def _fit_logistic_threshold(tr_sub):
        a_s, c_s, r_s, n_s = tr_sub["A"], tr_sub["cc"], tr_sub["risk"], tr_sub["new"]
        st_s = r_s - n_s
        def _nll(x):
            p0 = expit(x[0]) * 0.25
            qb = expit(x[1]) * 0.25
            qp = expit(x[2]) * 0.90
            phi = expit(x[3]) * 0.35
            sig = math.exp(np.clip(x[4], -5.5, -1.5))
            gate = expit((c_s * a_s - phi) / sig)
            h = np.clip(p0 + (qb + qp * gate) * a_s, 1e-6, 1.0 - 1e-6)
            return -float(np.sum(n_s * np.log(h) + st_s * np.log(1.0 - h)))
        x0 = np.array([-1.9, -1.9, 0.5, -0.7, math.log(0.025)])
        res = minimize(_nll, x0, method="L-BFGS-B")
        p0 = expit(res.x[0]) * 0.25
        qb = expit(res.x[1]) * 0.25
        qp = expit(res.x[2]) * 0.90
        phi = expit(res.x[3]) * 0.35
        sig = math.exp(np.clip(res.x[4], -5.5, -1.5))
        def _h(a_v, c_v):
            return p0 + (qb + qp * expit((c_v * a_v - phi) / sig)) * a_v
        return _h, {"p0": p0, "qb": qb, "qp": qp, "phi": phi, "sig": sig}

    h_gold, params_gold = _fit_logistic_threshold(tr)

    # --- 2A. VARIANT A1 (NONPARAMETRIC!): 2D Local Gaussian Kernel on Phase Plane (A, cc*A) ---
    z_tr = cc * A
    emp_h = new / risk
    A_grid = np.linspace(0.0, 0.98, 50)
    z_grid = np.linspace(0.0, 0.65, 45)
    H_grid = np.zeros((len(A_grid), len(z_grid)), dtype=float)
    bw_a, bw_z = 0.050, 0.020
    for ia, ag in enumerate(A_grid):
        wa = np.exp(-0.5 * ((A - ag) / bw_a) ** 2)
        for iz, zg in enumerate(z_grid):
            w = wa * np.exp(-0.5 * ((z_tr - zg) / bw_z) ** 2) * risk
            sw = float(np.sum(w))
            if sw > 1e-6:
                H_grid[ia, iz] = float(np.sum(w * emp_h) / sw)
            else:
                H_grid[ia, iz] = H_grid[ia, max(0, iz - 1)] if iz > 0 else float(np.sum(new) / np.sum(risk))

    def h_nonparam_kernel(a_v, c_v):
        a_c = np.clip(a_v, A_grid[0], A_grid[-1])
        z_c = np.clip(c_v * a_v, z_grid[0], z_grid[-1])
        ia = np.clip(np.searchsorted(A_grid, a_c) - 1, 0, len(A_grid) - 2)
        iz = np.clip(np.searchsorted(z_grid, z_c) - 1, 0, len(z_grid) - 2)
        ta = (a_c - A_grid[ia]) / (A_grid[ia + 1] - A_grid[ia])
        tz = (z_c - z_grid[iz]) / (z_grid[iz + 1] - z_grid[iz])
        v00 = H_grid[ia, iz]
        v10 = H_grid[ia + 1, iz]
        v01 = H_grid[ia, iz + 1]
        v11 = H_grid[ia + 1, iz + 1]
        return (1 - ta) * (1 - tz) * v00 + ta * (1 - tz) * v10 + (1 - ta) * tz * v01 + ta * tz * v11

    # --- 2A-CV. VARIANT A1-CV: CV-Optimal 2D Gaussian NW on (A, cc*A) bw=(0.020, 0.020) ---
    H_cv_grid = np.zeros((len(A_grid), len(z_grid)), dtype=float)
    for ia, ag in enumerate(A_grid):
        wa = np.exp(-0.5 * ((A - ag) / 0.020) ** 2)
        for iz, zg in enumerate(z_grid):
            w = wa * np.exp(-0.5 * ((z_tr - zg) / 0.020) ** 2) * risk
            sw = float(np.sum(w))
            if sw > 1e-6:
                H_cv_grid[ia, iz] = float(np.sum(w * emp_h) / sw)
            else:
                H_cv_grid[ia, iz] = H_cv_grid[ia, max(0, iz - 1)] if iz > 0 else float(np.sum(new) / np.sum(risk))

    def h_nonparam_cv_nw(a_v, c_v):
        a_c = np.clip(a_v, A_grid[0], A_grid[-1])
        z_c = np.clip(c_v * a_v, z_grid[0], z_grid[-1])
        ia = np.clip(np.searchsorted(A_grid, a_c) - 1, 0, len(A_grid) - 2)
        iz = np.clip(np.searchsorted(z_grid, z_c) - 1, 0, len(z_grid) - 2)
        ta = (a_c - A_grid[ia]) / (A_grid[ia + 1] - A_grid[ia])
        tz = (z_c - z_grid[iz]) / (z_grid[iz + 1] - z_grid[iz])
        v00 = H_cv_grid[ia, iz]
        v10 = H_cv_grid[ia + 1, iz]
        v01 = H_cv_grid[ia, iz + 1]
        v11 = H_cv_grid[ia + 1, iz + 1]
        return (1 - ta) * (1 - tz) * v00 + ta * (1 - tz) * v10 + (1 - ta) * tz * v01 + ta * tz * v11

    # --- 2B. VARIANT A2 (NONPARAMETRIC RAW): 2D Local Gaussian Kernel on raw (A, cc) ---
    cc_grid = np.linspace(0.08, 0.80, 40)
    H_raw_grid = np.zeros((len(A_grid), len(cc_grid)), dtype=float)
    bw_ar, bw_cr = 0.025, 0.045
    for ia, ag in enumerate(A_grid):
        wa = np.exp(-0.5 * ((A - ag) / bw_ar) ** 2)
        for ic, cg in enumerate(cc_grid):
            w = wa * np.exp(-0.5 * ((cc - cg) / bw_cr) ** 2) * risk
            sw = float(np.sum(w))
            if sw > 1e-6:
                H_raw_grid[ia, ic] = float(np.sum(w * emp_h) / sw)
            else:
                H_raw_grid[ia, ic] = H_raw_grid[ia, max(0, ic - 1)] if ic > 0 else float(np.sum(new) / np.sum(risk))

    def h_nonparam_raw_acc(a_v, c_v):
        a_c = np.clip(a_v, A_grid[0], A_grid[-1])
        c_c = np.clip(c_v, cc_grid[0], cc_grid[-1])
        ia = np.clip(np.searchsorted(A_grid, a_c) - 1, 0, len(A_grid) - 2)
        ic = np.clip(np.searchsorted(cc_grid, c_c) - 1, 0, len(cc_grid) - 2)
        ta = (a_c - A_grid[ia]) / (A_grid[ia + 1] - A_grid[ia])
        tc = (c_c - cc_grid[ic]) / (cc_grid[ic + 1] - cc_grid[ic])
        v00 = H_raw_grid[ia, ic]
        v10 = H_raw_grid[ia + 1, ic]
        v01 = H_raw_grid[ia, ic + 1]
        v11 = H_raw_grid[ia + 1, ic + 1]
        return (1 - ta) * (1 - tc) * v00 + ta * (1 - tc) * v10 + (1 - ta) * tc * v01 + ta * tc * v11

    # --- 3. VARIANT B: Probit-Threshold Contagion Binomial MLE ---
    def _nll_probit(x):
        p0 = expit(x[0]) * 0.25
        qb = expit(x[1]) * 0.25
        qp = expit(x[2]) * 0.90
        phi = expit(x[3]) * 0.35
        sig = math.exp(np.clip(x[4], -5.5, -1.5))
        gate = sp_norm.cdf((cc * A - phi) / sig)
        h = np.clip(p0 + (qb + qp * gate) * A, 1e-6, 1.0 - 1e-6)
        return -float(np.sum(new * np.log(h) + stay * np.log(1.0 - h)))
    res_pr = minimize(_nll_probit, np.array([-1.9, -1.9, 0.5, -0.7, math.log(0.035)]), method="L-BFGS-B")
    p0_pr, qb_pr, qp_pr, phi_pr, sig_pr = (
        expit(res_pr.x[0]) * 0.25, expit(res_pr.x[1]) * 0.25, expit(res_pr.x[2]) * 0.90,
        expit(res_pr.x[3]) * 0.35, math.exp(np.clip(res_pr.x[4], -5.5, -1.5)),
    )
    def h_probit(a_v, c_v):
        return p0_pr + (qb_pr + qp_pr * sp_norm.cdf((c_v * a_v - phi_pr) / sig_pr)) * a_v

    # --- 4. VARIANT C: Piecewise-Hinge Bass Contagion (capped ramp above phi_lo to phi_hi) ---
    def _nll_hinge(x):
        p0 = expit(x[0]) * 0.25
        qb = expit(x[1]) * 0.25
        qp = expit(x[2]) * 0.90
        phi0 = expit(x[3]) * 0.25
        wid = math.exp(np.clip(x[4], -4.5, -1.0))
        gate = np.clip((cc * A - phi0) / wid, 0.0, 1.0)
        h = np.clip(p0 + (qb + qp * gate) * A, 1e-6, 1.0 - 1e-6)
        return -float(np.sum(new * np.log(h) + stay * np.log(1.0 - h)))
    res_hg = minimize(_nll_hinge, np.array([-1.9, -1.9, 0.5, -1.0, math.log(0.08)]), method="L-BFGS-B")
    p0_hg, qb_hg, qp_hg, phi0_hg, wid_hg = (
        expit(res_hg.x[0]) * 0.25, expit(res_hg.x[1]) * 0.25, expit(res_hg.x[2]) * 0.90,
        expit(res_hg.x[3]) * 0.25, math.exp(np.clip(res_hg.x[4], -4.5, -1.0)),
    )
    def h_hinge(a_v, c_v):
        return p0_hg + (qb_hg + qp_hg * np.clip((c_v * a_v - phi0_hg) / wid_hg, 0.0, 1.0)) * a_v

    # --- 5. VARIANT D: 2026-Only Logistic-Threshold MLE (trains strictly on m >= 12) ---
    tr_2026 = _build_unlocked_transitions(db, min_month=12)
    h_2026, _ = _fit_logistic_threshold(tr_2026)

    # --- RIVAL 1 (REFLEX): Vertical-specific average monthly adoption increment (linear trend extrapolation!) ---
    # Each vertical's empirical average monthly hazard on observed 2025-2026 unlocked org-months (ignores S-curve!)
    vert_avg_h = np.array([
        float(np.sum(new[vert == v]) / np.maximum(1.0, np.sum(risk[vert == v])))
        for v in range(6)
    ])
    def _rollout_reflex(A0_arr, t_unlock_arr):
        ov = db["org_vert"]
        h_v = vert_avg_h[ov]
        A_cur = np.where(t_unlock_arr < HIST_MONTHS, A0_arr, 0.0).astype(float)
        for m in range(HIST_MONTHS, TARGET_MONTH + 1):
            unl = t_unlock_arr <= m
            A_cur = np.where(unl, A_cur + (1.0 - A_cur) * h_v, 0.0)
        return A_cur
    cond12_reflex = {VERTICALS[v]: float(1.0 - (1.0 - vert_avg_h[v]) ** 12) for v in range(6)}

    # --- RIVAL 2 (RIGOROUS STANDARD): Discrete-Time Survival Logit on (age, age^2, vertical_dummies, cc) ---
    # Standard rigorous product-analytics hazard model (like R299!) WITHOUT endogenous state feedback `cc * A(t)`!
    V_oh = np.eye(6)[vert]
    X_rig = np.column_stack([np.ones_like(age), age / 12.0, (age / 12.0) ** 2, cc, V_oh[:, 1:]])
    def _nll_rig(b):
        eta = np.clip(X_rig @ b, -20.0, 20.0)
        h = expit(eta)
        nll = -float(np.sum(new * np.log(np.clip(h, 1e-9, 1.0)) + stay * np.log(np.clip(1.0 - h, 1e-9, 1.0))))
        grad = X_rig.T @ (risk * h - new) + 0.1 * np.concatenate([[0.0], b[1:]])
        return nll + 0.05 * float(np.sum(b[1:] ** 2)), grad
    b_rig = minimize(_nll_rig, np.zeros(X_rig.shape[1]), jac=True, method="L-BFGS-B").x

    def _rollout_rigorous(A0_arr, t_unlock_arr):
        ov = db["org_vert"]
        cc_arr = db["org_cc"]
        V_org = np.eye(6)[ov]
        A_cur = np.where(t_unlock_arr < HIST_MONTHS, A0_arr, 0.0).astype(float)
        for m in range(HIST_MONTHS, TARGET_MONTH + 1):
            unl = t_unlock_arr <= m
            ag = np.maximum(0.0, m - t_unlock_arr).astype(float)
            Xm = np.column_stack([np.ones(len(ov)), ag / 12.0, (ag / 12.0) ** 2, cc_arr, V_org[:, 1:]])
            h = expit(np.clip(Xm @ b_rig, -20.0, 20.0))
            A_cur = np.where(unl, A_cur + (1.0 - A_cur) * h, 0.0)
        return A_cur

    def _cond12_rigorous():
        ov = db["org_vert"]
        cc_arr = db["org_cc"]
        V_org = np.eye(6)[ov]
        A_c = np.zeros(db["n_orgs"], dtype=float)
        for ag_i in range(12):
            ag = np.full(db["n_orgs"], float(ag_i))
            Xm = np.column_stack([np.ones(len(ov)), ag / 12.0, (ag / 12.0) ** 2, cc_arr, V_org[:, 1:]])
            h = expit(np.clip(Xm @ b_rig, -20.0, 20.0))
            A_c = A_c + (1.0 - A_c) * h
        return {VERTICALS[v]: float(np.mean(A_c[ov == v])) for v in range(6)}
    cond12_rigorous = _cond12_rigorous()

    # --- RIVAL 3: Standard Pooled Bass (p, q) Diffusion Model (ignores collaboration-graph clustering cc!) ---
    def _nll_bass(x):
        p0 = expit(x[0]) * 0.25
        qb = expit(x[1]) * 0.70
        h = np.clip(p0 + qb * A, 1e-6, 1.0 - 1e-6)
        return -float(np.sum(new * np.log(h) + stay * np.log(1.0 - h)))
    res_b = minimize(_nll_bass, np.array([-2.0, -1.0]), method="L-BFGS-B")
    p0_b, qb_b = expit(res_b.x[0]) * 0.25, expit(res_b.x[1]) * 0.70
    def h_bass(a_v, c_v):
        return p0_b + qb_b * a_v
    cond12_bass = _cond_12m_adoption(h_bass, db)

    # --- RIVAL 4 (OVER-CORRECTION): Applies maximum contagion surge unconditionally to ALL orgs (even low-cc PowerGrid!) ---
    def h_over(a_v, c_v):
        return params_gold["p0"] + (params_gold["qb"] + params_gold["qp"]) * a_v
    cond12_over = _cond_12m_adoption(h_over, db)

    # --- OBSERVABLE FALSIFICATION CHECK (ZERO FY2027 TARGET COVERAGE!) ---
    # On observed 2025-2026 unlocked org-months currently in A_t in [0.18, 0.34]:
    # Compare realized next-month velocity Delta_A = A_{t+1} - A_t for high-clustering (cc >= 0.48) vs low-clustering (cc <= 0.28)
    band_m = (A >= 0.18) & (A <= 0.34)
    hi_m = band_m & (cc >= 0.48)
    lo_m = band_m & (cc <= 0.28)
    obs_hi_vel = float(np.sum(new[hi_m]) / np.sum(risk[hi_m]) * np.mean(1.0 - A[hi_m]))
    obs_lo_vel = float(np.sum(new[lo_m]) / np.sum(risk[lo_m]) * np.mean(1.0 - A[lo_m]))
    # Even cleaner: exact weighted mean Delta_A = (A_next - A) weighted by org seat risk
    dA_obs = tr["A_next"] - A
    obs_hi_dA = float(np.mean(dA_obs[hi_m]))
    obs_lo_dA = float(np.mean(dA_obs[lo_m]))
    obs_vel_gap = obs_hi_dA - obs_lo_dA

    gold_hi_dA = float(np.mean((1.0 - A[hi_m]) * h_gold(A[hi_m], cc[hi_m])))
    gold_lo_dA = float(np.mean((1.0 - A[lo_m]) * h_gold(A[lo_m], cc[lo_m])))
    gold_vel_gap = gold_hi_dA - gold_lo_dA

    bass_hi_dA = float(np.mean((1.0 - A[hi_m]) * h_bass(A[hi_m], cc[hi_m])))
    bass_lo_dA = float(np.mean((1.0 - A[lo_m]) * h_bass(A[lo_m], cc[lo_m])))
    bass_vel_gap = bass_hi_dA - bass_lo_dA

    rig_h_all = expit(np.clip(X_rig @ b_rig, -20.0, 20.0))
    rig_vel_gap = float(np.mean((1.0 - A[hi_m]) * rig_h_all[hi_m]) - np.mean((1.0 - A[lo_m]) * rig_h_all[lo_m]))

    ref_h_all = vert_avg_h[vert]
    ref_vel_gap = float(np.mean((1.0 - A[hi_m]) * ref_h_all[hi_m]) - np.mean((1.0 - A[lo_m]) * ref_h_all[lo_m]))

    return {
        "h_gold": h_gold,
        "params_gold": params_gold,
        "cond12_gold": _cond_12m_adoption(h_gold, db, exact_markov=True),
        "cond12_meanfield": _cond_12m_adoption(h_gold, db, exact_markov=False),
        "cond12_reflex": cond12_reflex,
        "cond12_rigorous": cond12_rigorous,
        "cond12_bass": cond12_bass,
        "cond12_over": cond12_over,
        "rollout_reflex": _rollout_reflex,
        "rollout_rigorous": _rollout_rigorous,
        "h_bass": h_bass,
        "h_over": h_over,
        "variants": {
            "logistic_thresh": (h_gold, _cond_12m_adoption(h_gold, db, exact_markov=True), "h_fn_markov"),
            "logistic_meanfield": (h_gold, _cond_12m_adoption(h_gold, db, exact_markov=False), "h_fn"),
            "nonparam_2d_kernel": (h_nonparam_kernel, _cond_12m_adoption(h_nonparam_kernel, db, exact_markov=True), "h_fn_markov"),
            "nonparam_2d_cv_nw": (h_nonparam_cv_nw, _cond_12m_adoption(h_nonparam_cv_nw, db, exact_markov=True), "h_fn_markov"),
            "nonparam_2d_raw_acc": (h_nonparam_raw_acc, _cond_12m_adoption(h_nonparam_raw_acc, db, exact_markov=True), "h_fn_markov"),
            "probit_thresh": (h_probit, _cond_12m_adoption(h_probit, db, exact_markov=True), "h_fn_markov"),
            "piecewise_hinge": (h_hinge, _cond_12m_adoption(h_hinge, db, exact_markov=True), "h_fn_markov"),
            "logistic_2026_only": (h_2026, _cond_12m_adoption(h_2026, db, exact_markov=True), "h_fn_markov"),
        },
        "diag": {
            "n_hi_obs": int(np.sum(hi_m)),
            "n_lo_obs": int(np.sum(lo_m)),
            "obs_hi_dA": obs_hi_dA,
            "obs_lo_dA": obs_lo_dA,
            "obs_vel_gap": obs_vel_gap,
            "gold_vel_gap": gold_vel_gap,
            "bass_vel_gap": bass_vel_gap,
            "rig_vel_gap": rig_vel_gap,
            "ref_vel_gap": ref_vel_gap,
        },
    }


# ==============================================================================
# COMBINE & FULL CORELIB PROOF
# ==============================================================================

def combine_vertical_q4_2027(db, S_arr, U26_arr, t_unlock_arr, rollout_mode, h_fn=None, s3=None):
    """
    Seat-weighted Q4 2027 (31 Dec 2027) Live-CoEdit Active-Seat Adoption Rate across all 6 verticals.
    Supports BOTH exact discrete-seat Binomial Markov expectation ('h_fn_markov') and mean-field ODE ('h_fn').
    """
    ov = db["org_vert"]
    A0_arr = U26_arr / np.maximum(1.0, S_arr)
    if rollout_mode == "h_fn_markov":
        A35 = _rollout_exact_markov(h_fn, S_arr, U26_arr, db["org_cc"], t_unlock_arr)
    elif rollout_mode == "h_fn":
        A35 = _rollout_from_hazard(h_fn, A0_arr, db["org_cc"], t_unlock_arr)
    elif rollout_mode == "reflex":
        A35 = s3["rollout_reflex"](A0_arr, t_unlock_arr)
    elif rollout_mode == "rigorous":
        A35 = s3["rollout_rigorous"](A0_arr, t_unlock_arr)
    else:
        raise ValueError(rollout_mode)

    # Carry forward persistent bot inflation if Step 1 was NOT cleaned (when U26_arr > U_human)
    bot_excess = np.maximum(0.0, U26_arr - db["U_human_hist"][:, 23])
    if np.sum(bot_excess) > 0:
        A0_h = db["U_human_hist"][:, 23] / np.maximum(1.0, db["S_human"].astype(float))
        if rollout_mode == "h_fn_markov":
            A35_h = _rollout_exact_markov(h_fn, db["S_human"], db["U_human_hist"][:, 23], db["org_cc"], t_unlock_arr)
        elif rollout_mode == "h_fn":
            A35_h = _rollout_from_hazard(h_fn, A0_h, db["org_cc"], t_unlock_arr)
        elif rollout_mode == "reflex":
            A35_h = s3["rollout_reflex"](A0_h, t_unlock_arr)
        else:
            A35_h = s3["rollout_rigorous"](A0_h, t_unlock_arr)
        U35_raw = np.minimum(S_arr, A35_h * db["S_human"] + bot_excess)
        A35 = U35_raw / np.maximum(1.0, S_arr)

    out = {
        VERTICALS[v]: float(np.sum(S_arr[ov == v] * A35[ov == v]) / np.sum(S_arr[ov == v]))
        for v in range(6)
    }
    qual = tuple(sorted(v for v in VERTICALS if out[v] >= THRESHOLD))
    return out, qual


def compute_shard_count(db, S_arr, q4_map, qual_set, seats_per_shard=SEATS_PER_SHARD):
    """Total Dedicated CRDT Sync-Cluster shards (1 shard per seats_per_shard projected active CoEdit seats, rounded up per qualifying vertical)."""
    ov = db["org_vert"]
    per_v = {}
    for v in qual_set:
        idx = VERT_TO_IDX[v]
        active_seats = float(np.sum(S_arr[ov == idx])) * q4_map[v]
        per_v[v] = int(math.ceil(active_seats / seats_per_shard))
    return sum(per_v.values()), per_v


def run_core(seed=SEED):
    db = build_isarwerk_production_db(seed=seed)
    s1 = solve_step1(db)
    s2 = solve_step2(db)
    s3 = solve_step3(db)

    ov = db["org_vert"]
    truth_q4 = {
        VERTICALS[v]: float(np.sum(db["S_human"][ov == v] * db["A_true_m35"][ov == v]) / np.sum(db["S_human"][ov == v]))
        for v in range(6)
    }

    q4_gold, call_gold = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_gold"], "h_fn_markov", s3["h_gold"])
    q4_meanfield, call_meanfield = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_gold"], "h_fn", s3["h_gold"])
    q4_drop_s1, call_drop_s1 = combine_vertical_q4_2027(db, s1["S_reflex"], s1["U_reflex"], s2["t_gold"], "h_fn_markov", s3["h_gold"])
    q4_drop_s1_rig, call_drop_s1_rig = combine_vertical_q4_2027(db, s1["S_rigorous"], s1["U_rigorous"], s2["t_gold"], "h_fn_markov", s3["h_gold"])
    q4_drop_s2, call_drop_s2 = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_reflex"], "h_fn_markov", s3["h_gold"])
    q4_drop_s2_rig, call_drop_s2_rig = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_rigorous"], "h_fn_markov", s3["h_gold"])
    q4_drop_s3_ref, call_drop_s3_ref = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_gold"], "reflex", s3=s3)
    q4_drop_s3_rig, call_drop_s3_rig = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_gold"], "rigorous", s3=s3)
    q4_drop_s3_bass, call_drop_s3_bass = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_gold"], "h_fn_markov", s3["h_bass"])

    q4_reflex, call_reflex = combine_vertical_q4_2027(db, s1["S_reflex"], s1["U_reflex"], s2["t_reflex"], "reflex", s3=s3)
    q4_rigorous, call_rigorous = combine_vertical_q4_2027(db, s1["S_rigorous"], s1["U_rigorous"], s2["t_rigorous"], "rigorous", s3=s3)

    return {
        "db": db, "s1": s1, "s2": s2, "s3": s3,
        "truth_q4": truth_q4,
        "q4_gold": q4_gold, "call_gold": call_gold,
        "q4_meanfield": q4_meanfield, "call_meanfield": call_meanfield,
        "q4_drop_s1": q4_drop_s1, "call_drop_s1": call_drop_s1,
        "q4_drop_s1_rig": q4_drop_s1_rig, "call_drop_s1_rig": call_drop_s1_rig,
        "q4_drop_s2": q4_drop_s2, "call_drop_s2": call_drop_s2,
        "q4_drop_s2_rig": q4_drop_s2_rig, "call_drop_s2_rig": call_drop_s2_rig,
        "q4_drop_s3_ref": q4_drop_s3_ref, "call_drop_s3_ref": call_drop_s3_ref,
        "q4_drop_s3_rig": q4_drop_s3_rig, "call_drop_s3_rig": call_drop_s3_rig,
        "q4_drop_s3_bass": q4_drop_s3_bass, "call_drop_s3_bass": call_drop_s3_bass,
        "q4_reflex": q4_reflex, "call_reflex": call_reflex,
        "q4_rigorous": q4_rigorous, "call_rigorous": call_rigorous,
    }


def build_corelib_spec(res):
    """Build exact corelib.run(spec) payload (call='lines', threshold=0.60, profile='each', 3 independent hard steps)."""
    db, s1, s2, s3 = res["db"], res["s1"], res["s2"], res["s3"]

    # 12 coupled golden-family variants across Step 1 (3), Step 2 (3), Step 3 (7 incl. Exact Markov, Mean-Field, Nonparam (A,cc*A) & raw (A,cc)!)
    v1_list = [s1["variants"]["exact_closure"], s1["variants"]["drop_borderline_1cur"], s1["variants"]["half_borderline"]]
    v2_list = [s2["variants"]["exact_dag"], s2["variants"]["no_heartbeat_fallback"], s2["variants"]["dec27_1mo_soak"]]
    v3_list = [
        s3["variants"]["logistic_thresh"],
        s3["variants"]["logistic_meanfield"],
        s3["variants"]["nonparam_2d_kernel"],
        s3["variants"]["nonparam_2d_cv_nw"],
        s3["variants"]["nonparam_2d_raw_acc"],
        s3["variants"]["probit_thresh"],
        s3["variants"]["piecewise_hinge"],
        s3["variants"]["logistic_2026_only"],
    ]
    v_combos = [
        (0, 0, 0), (0, 0, 1), (1, 1, 2), (0, 0, 3), (2, 2, 4), (0, 1, 5),
        (1, 2, 6), (2, 0, 7), (0, 2, 0), (1, 0, 1), (2, 1, 3), (1, 1, 6),
    ]
    v_q4 = []
    v_r1, v_e2, v_c3 = [], [], []
    for i1, i2, i3 in v_combos:
        S_v, U_v, r26_v = v1_list[i1]
        t_v, el_v = v2_list[i2]
        h_v, c12_v, mode_v = v3_list[i3]
        q4_v, _ = combine_vertical_q4_2027(db, S_v, U_v, t_v, mode_v, h_v)
        v_q4.append(q4_v)
        v_r1.append(r26_v)
        v_e2.append(el_v)
        v_c3.append(c12_v)

    # Full lattice combinations
    n_s1, _ = combine_vertical_q4_2027(db, s1["S_reflex"], s1["U_reflex"], s2["t_gold"], "h_fn", s3["h_gold"])
    n_s2, _ = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_reflex"], "h_fn", s3["h_gold"])
    n_s3, _ = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_gold"], "rigorous", s3=s3)
    n_s12, _ = combine_vertical_q4_2027(db, s1["S_reflex"], s1["U_reflex"], s2["t_reflex"], "h_fn", s3["h_gold"])
    n_s13, _ = combine_vertical_q4_2027(db, s1["S_reflex"], s1["U_reflex"], s2["t_gold"], "reflex", s3=s3)
    n_s23, _ = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_reflex"], "reflex", s3=s3)
    n_s123 = res["q4_reflex"]
    n_rig = res["q4_rigorous"]

    # One-fact post-hint shortcuts (obvious quick fix once the single sentence naming the stump is heard!)
    n_s1_of = res["q4_drop_s1_rig"]
    n_s2_of = res["q4_drop_s2_rig"]
    n_s3_of = res["q4_drop_s3_bass"]

    # Over-correction sides (each stump pushed too far -> distinct wrong set!)
    # S1 over-correction: excludes every SSO-migrated user permanently from active CoEdit count (crushes Marine!)
    migrated_keep = np.clip(1.0 - (db["n_alias_1hop"] + db["n_alias_2hop"] + db["n_alias_3hop"]) / np.maximum(1.0, db["S_human"].astype(float)), 0.15, 1.0)
    n_s1_over_base, _ = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_gold"], "h_fn", s3["h_gold"])
    ov = db["org_vert"]
    n_s1_over = {
        VERTICALS[v]: float(n_s1_over_base[VERTICALS[v]] * np.average(migrated_keep[ov == v], weights=db["S_human"][ov == v]))
        for v in range(6)
    }
    n_s2_over, _ = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_over"], "h_fn", s3["h_gold"])
    n_s3_over, _ = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_gold"], "h_fn", s3["h_over"])

    # Run routes (calibrated, cutoff, generous, hedge)
    n_cal, _ = combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_rigorous"], "h_fn", s3["h_bass"])
    n_cut, _ = combine_vertical_q4_2027(db, s1["S_rigorous"], s1["U_rigorous"], s2["t_gold"], "reflex", s3=s3)
    n_gen, _ = combine_vertical_q4_2027(db, s1["S_over"], s1["U_over"], s2["t_over"], "h_fn", s3["h_bass"])
    n_hedge = n_s123

    members = {}
    for v in VERTICALS:
        members[v] = {
            "lines": [THRESHOLD],
            "truth": res["truth_q4"][v],
            "golden": res["q4_gold"][v],
            "family": [vq[v] for vq in v_q4],
            "routes": {
                "direct": n_s123[v],
                "rigorous": n_rig[v],
            },
        }

    def _band_3pct(val, fam):
        f_lo, f_hi = min(fam), max(fam)
        pad = 0.15 * (f_hi - f_lo) + 1e-4
        lo = min(f_lo - pad, val * 0.97)
        hi = max(f_hi + pad, val * 1.03)
        return [round(lo, 4), round(hi, 4)]

    figures = []
    # Step 1 graded figures (3 items, 25 pts total): 31 Dec 2026 clean human active-seat adoption rates (moves ONLY with S1!)
    for fid, vname, wt in [
        ("F1_S1_power_2026", "PowerGrid", 0.35),
        ("F2_S1_marine_2026", "Marine", 0.35),
        ("F3_S1_aero_2026", "Aerospace", 0.30),
    ]:
        gv = s1["rate26_gold"][vname]
        fv = [vr[vname] for vr in v_r1]
        rv = s1["rate26_reflex"][vname]
        rigv = s1["rate26_rigorous"][vname]
        ovv = s1["rate26_over"][vname]
        figures.append({
            "id": fid, "step": "Step1", "weight": wt,
            "golden": gv, "family": fv, "band": _band_3pct(gv, fv),
            "lattice": {
                "S1": rv, "S2": gv, "S3": gv,
                "S1+S2": rv, "S1+S3": rv, "S2+S3": gv, "S1+S2+S3": rv,
            },
            "routes": {
                "direct": rv, "rigorous": rigv,
                "calibrated": gv, "generous": ovv, "cutoff": rigv, "hedge": rv,
            },
        })

    # Step 2 graded figures (2 items, 25 pts total): Q4 2027 operational org-eligibility share (moves ONLY with S2!)
    for fid, vname, wt in [("F4_S2_aero_elig", "Aerospace", 0.50), ("F5_S2_civil_elig", "Civil", 0.50)]:
        gv = s2["elig_gold"][vname]
        fv = [ve[vname] for ve in v_e2]
        rv = s2["elig_reflex"][vname]
        rigv = s2["elig_rigorous"][vname]
        ovv = s2["elig_over"][vname]
        figures.append({
            "id": fid, "step": "Step2", "weight": wt,
            "golden": gv, "family": fv, "band": _band_3pct(gv, fv),
            "lattice": {
                "S1": gv, "S2": rv, "S3": gv,
                "S1+S2": rv, "S1+S3": gv, "S2+S3": rv, "S1+S2+S3": rv,
            },
            "routes": {
                "direct": rv, "rigorous": rigv,
                "calibrated": rigv, "generous": ovv, "cutoff": gv, "hedge": rv,
            },
        })

    # Step 3 graded figures (2 items, 25 pts total): Conditional 12m post-unlock adoption on Semiconductor & Biomed (moves ONLY with S3!)
    for fid, vname, wt in [("F6_S3_semi_12m", "Semiconductor", 0.50), ("F7_S3_biomed_12m", "Biomed", 0.50)]:
        gv = s3["cond12_gold"][vname]
        fv = [vc[vname] for vc in v_c3]
        rv = s3["cond12_reflex"][vname]
        rigv = s3["cond12_rigorous"][vname]
        bv = s3["cond12_bass"][vname]
        figures.append({
            "id": fid, "step": "Step3", "weight": wt,
            "golden": gv, "family": fv, "band": _band_3pct(gv, fv),
            "lattice": {
                "S1": gv, "S2": gv, "S3": rigv,
                "S1+S2": gv, "S1+S3": rv, "S2+S3": rv, "S1+S2+S3": rv,
            },
            "routes": {
                "direct": rv, "rigorous": rigv,
                "calibrated": bv, "generous": bv, "cutoff": rv, "hedge": rv,
            },
        })

    d3 = s3["diag"]
    spec = {
        "call": "lines",
        "profile": "each",
        "members": members,
        "steps": {
            "Step1": {"title": "Transitive multi-hop SSO alias collapse & OAuth headless-bot/viewer exclusion", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Deterministic org-level Dependency-DAG & IT change-freeze rollout eligibility replay", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Collaboration-graph critical-mass contagion diffusion modeling (sole modeling step)", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "who",
                "opens": "PowerGrid",
                "said_out_loud": "Multi-hop SSO redirect aliases, read-only share-link viewers, and headless OAuth CAD-sync service bots distort baseline active-seat adoption in opposite directions",
                "steps_left": 3,
                "precedents": ["L11", "L44"],
                "sides": {"over": n_s1_over},
                "one_fact_shortcut": {
                    "members": n_s1_of,
                    "figures": {
                        "F1_S1_power_2026": s1["rate26_rigorous"]["PowerGrid"],
                        "F2_S1_marine_2026": s1["rate26_rigorous"]["Marine"],
                        "F3_S1_aero_2026": s1["rate26_rigorous"]["Aerospace"],
                        "F4_S2_aero_elig": s2["elig_gold"]["Aerospace"],
                        "F5_S2_civil_elig": s2["elig_gold"]["Civil"],
                        "F6_S3_semi_12m": s3["cond12_gold"]["Semiconductor"],
                        "F7_S3_biomed_12m": s3["cond12_gold"]["Biomed"],
                    },
                },
            },
            "S2": {
                "axis": "when",
                "opens": "Aerospace",
                "said_out_loud": "Enterprise Live-CoEdit rollout is gated by legacy PLM plugin adapter release dates rolling across IT change freezes, BYOK KMS cutovers, and inherited parent security-group WebSocket approvals",
                "steps_left": 4,
                "precedents": ["L19", "L48"],
                "sides": {"over": n_s2_over},
                "one_fact_shortcut": {
                    "members": n_s2_of,
                    "figures": {
                        "F1_S1_power_2026": s1["rate26_gold"]["PowerGrid"],
                        "F2_S1_marine_2026": s1["rate26_gold"]["Marine"],
                        "F3_S1_aero_2026": s1["rate26_gold"]["Aerospace"],
                        "F4_S2_aero_elig": s2["elig_rigorous"]["Aerospace"],
                        "F5_S2_civil_elig": s2["elig_rigorous"]["Civil"],
                        "F6_S3_semi_12m": s3["cond12_gold"]["Semiconductor"],
                        "F7_S3_biomed_12m": s3["cond12_gold"]["Biomed"],
                    },
                },
            },
            "S3": {
                "axis": "what",
                "opens": "Semiconductor",
                "said_out_loud": "Live-CoEdit adoption ignites nonlinearly once an org's local schematic-pod active fraction (clustering x adoption) crosses critical mass",
                "steps_left": 3,
                "precedents": ["L27", "L58"],
                "sides": {"over": n_s3_over},
                "one_fact_shortcut": {
                    "members": n_s3_of,
                    "figures": {
                        "F1_S1_power_2026": s1["rate26_gold"]["PowerGrid"],
                        "F2_S1_marine_2026": s1["rate26_gold"]["Marine"],
                        "F3_S1_aero_2026": s1["rate26_gold"]["Aerospace"],
                        "F4_S2_aero_elig": s2["elig_gold"]["Aerospace"],
                        "F5_S2_civil_elig": s2["elig_gold"]["Civil"],
                        "F6_S3_semi_12m": s3["cond12_bass"]["Semiconductor"],
                        "F7_S3_biomed_12m": s3["cond12_bass"]["Biomed"],
                    },
                },
            },
        },
        "lattice": {
            "S1": n_s1, "S2": n_s2, "S3": n_s3,
            "S1+S2": n_s12, "S1+S3": n_s13, "S2+S3": n_s23,
            "S1+S2+S3": n_s123,
        },
        "falsification": {
            "check": f"Observable 2025-2026 monthly velocity gap Delta_A for high-clustering (cc>=0.48, n={d3['n_hi_obs']}) vs low-clustering (cc<=0.28, n={d3['n_lo_obs']}) orgs in A_t in [0.18, 0.34]",
            "observes_target": False,
            "truth": d3["obs_vel_gap"],
            "golden": d3["gold_vel_gap"],
            "rivals": {
                "direct": d3["ref_vel_gap"],
                "rigorous": d3["rig_vel_gap"],
                "calibrated": d3["bass_vel_gap"],
                "generous": d3["bass_vel_gap"],
            },
        },
        "run_routes": {
            "generous": n_gen,
            "calibrated": n_cal,
            "hedge": n_hedge,
            "cutoff": n_cut,
        },
        "figures": figures,
    }
    return spec


def main():
    res = run_core()
    s1, s2, s3 = res["s1"], res["s2"], res["s3"]
    print("=== TASK40 v4 CORE DIAGNOSTICS (ISARWERK / KANTENCAD CLOUD) ===")
    print("Step 1 2026-12 Gold rate:    ", {k: round(v, 4) for k, v in s1["rate26_gold"].items()})
    print("Step 1 2026-12 Reflex rate:  ", {k: round(v, 4) for k, v in s1["rate26_reflex"].items()})
    print("Step 1 2026-12 Rigorous 1hop:", {k: round(v, 4) for k, v in s1["rate26_rigorous"].items()})
    print(f"Step 1 stripped: bots={s1['total_bots_stripped']}, 2/3-hop_aliases={s1['total_multihop_aliases_collapsed']}, viewers={s1['total_viewers_stripped']}")
    print()
    print("Step 2 2027-Q4 Elig Gold:    ", {k: round(v, 4) for k, v in s2["elig_gold"].items()})
    print("Step 2 2027-Q4 Elig Reflex:  ", {k: round(v, 4) for k, v in s2["elig_reflex"].items()})
    print("Step 2 2027-Q4 Elig Rigorous:", {k: round(v, 4) for k, v in s2["elig_rigorous"].items()})
    print(f"Step 2 hist blocked audit events={s2['n_hist_blocked_events']}, zero_adopt_while_blocked={s2['hist_zero_adopt_while_blocked']}")
    print()
    print("Step 3 Cond-12m Gold (MLE):  ", {k: round(v, 4) for k, v in s3["cond12_gold"].items()})
    print("Step 3 Cond-12m Nonparam 2D: ", {k: round(v, 4) for k, v in s3["variants"]["nonparam_2d_kernel"][1].items()})
    print("Step 3 Cond-12m Reflex:      ", {k: round(v, 4) for k, v in s3["cond12_reflex"].items()})
    print("Step 3 Cond-12m Rigorous:    ", {k: round(v, 4) for k, v in s3["cond12_rigorous"].items()})
    print("Step 3 Cond-12m Pooled Bass: ", {k: round(v, 4) for k, v in s3["cond12_bass"].items()})
    d3 = s3["diag"]
    print(f"Step 3 observable velocity gap (n_hi={d3['n_hi_obs']}, n_lo={d3['n_lo_obs']}): obs={d3['obs_vel_gap']:+.4f}, gold={d3['gold_vel_gap']:+.4f}, rig={d3['rig_vel_gap']:+.4f}, bass={d3['bass_vel_gap']:+.4f}")
    print()
    print("COMBINE Q4 2027 Adoption (threshold = 0.6000):")
    print("  Truth:         ", {k: round(v, 4) for k, v in res["truth_q4"].items()})
    print("  Golden:        ", {k: round(v, 4) for k, v in res["q4_gold"].items()}, "->", res["call_gold"])
    print("  Drop S1 (ref): ", {k: round(v, 4) for k, v in res["q4_drop_s1"].items()}, "->", res["call_drop_s1"])
    print("  Drop S1 (rig): ", {k: round(v, 4) for k, v in res["q4_drop_s1_rig"].items()}, "->", res["call_drop_s1_rig"])
    print("  Drop S2 (ref): ", {k: round(v, 4) for k, v in res["q4_drop_s2"].items()}, "->", res["call_drop_s2"])
    print("  Drop S2 (rig): ", {k: round(v, 4) for k, v in res["q4_drop_s2_rig"].items()}, "->", res["call_drop_s2_rig"])
    print("  Drop S3 (rig): ", {k: round(v, 4) for k, v in res["q4_drop_s3_rig"].items()}, "->", res["call_drop_s3_rig"])
    print("  Drop S3 (bass):", {k: round(v, 4) for k, v in res["q4_drop_s3_bass"].items()}, "->", res["call_drop_s3_bass"])
    print("  Reflex all:    ", {k: round(v, 4) for k, v in res["q4_reflex"].items()}, "->", res["call_reflex"])
    print("  Rigorous all:  ", {k: round(v, 4) for k, v in res["q4_rigorous"].items()}, "->", res["call_rigorous"])
    print()
    spec = build_corelib_spec(res)
    return corelib.run(spec)


if __name__ == "__main__":
    sys.exit(main())
