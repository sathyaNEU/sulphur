#!/usr/bin/env python3
"""Core mathematical engine and v4-hardened corelib verification for ag_task8.

Organisation: Chesapeake Specialty Pharmacy Network (Maryland, USA, USD)
Domain: pharmacology-pharmacoepidemiology-safety / medication-adherence-persistence / descriptive-distribution (Shape 09)
Decision: True 12-month biologically-confirmed chronic therapy persistence rate (%) across 7 Chesapeake
specialty pharmacy hubs evaluated against Payer Specialty Star-Rating thresholds:
  - Star Bonus Eligible (>= 76.0%)
  - Standard Network Tier (66.0% to < 76.0%)
  - Remediation Required (< 66.0%)

Zero artificial pins: every figure is a literal clinical percentage of initiated chronic specialty patients
from exact patient-day medication persistence accounting across 6 tightly interlinked production datasets (D1..D6):
  TruePersist_h = C1_h (Dose-Titrated & Hospital-Paused Stock-Flow Continuous Supply)
                  + C2_h (Post-Gap Re-Initiation Recovery net of Right-Censoring)
                  - C3_h (State-Dependent Day-365 Phantom Auto-Refill Non-Consumption)
  - C1 (S1: stock_flow_accounting): Replays patient-day pill balances combining dispense claims (D1),
    outpatient EHR dose down/up-titrations (D2), inpatient hospital supply pauses (D3), and NDC pack/dose
    definitions (D6), validated on non-auto-refill lab troughs during nominal claims gaps (D5).
  - C2 (S2: stopped_units_return): Models post-gap therapy re-initiation recovery under right-censoring
    of late-cohort gap spells using hub copay tiers & nurse-navigator outreach (D1+D2+D6).
  - C3 (S3: rival_process_by_state_dependence, support_effect): Separates genuine ingestion from silent
    auto-refill hoarding via streak-length trough-lab decay in D4+D5 evaluated at the Day-365 support
    (fill streak k=11.5) rather than early-fill lab sampling support (mean k=3.4).
"""
import os
import sys
import numpy as np
from scipy.optimize import least_squares, minimize

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 8087
TIER_LINES = [66.0, 76.0]  # Remediation < 66.0% | Standard 66.0% to < 76.0% | Star Bonus >= 76.0%

HUBS = ["BALT-CEN", "ANNA-BAY", "FRED-VAL", "COLU-COR", "SALI-SHR", "HAGE-WST", "ROCK-MET"]

# True hub clinical & dispensing parameters across 7 Chesapeake specialty hubs:
# Open members (each crossing 76.0% Star Bonus via ONE independent stump, while S3 pulls ROCK-MET/BALT-CEN DOWN below 76.0%!):
#   ANNA-BAY -> S1 (heavy EHR dose down-titration & hospital supply pauses -> true C1 ~73.5% vs raw claims ~54.5%!)
#   FRED-VAL -> S2 (strong nurse-navigator outreach & low copay -> true C2 ~16.5% vs zero/pooled ~7.5%!)
#   SALI-SHR -> S3 (community pickup, very low auto-ship hoarding -> true C3 ~2.4% vs flat lab deduction ~13.0%!)
# Forced members:
#   ROCK-MET, BALT-CEN -> Standard (66..76%); high auto-ship hoarding C3 ~17-19% pulls them DOWN from apparent ~87% into ~70%!
#   COLU-COR -> Standard (66..76%)
#   HAGE-WST -> Remediation (< 66%)
HUB_PARAMS = {
    "BALT-CEN": dict(
        n_patients=600,
        base_cont=0.775, down_titr_share=0.30, up_titr_share=0.05, hosp_pause_share=0.12,
        outreach_share=0.80, copay_tier=1,
        autoship_share=0.84, phantom_lam=0.042,
    ),
    "ANNA-BAY": dict(
        n_patients=600,
        base_cont=0.415, down_titr_share=0.52, up_titr_share=0.03, hosp_pause_share=0.26,
        outreach_share=0.78, copay_tier=1,
        autoship_share=0.14, phantom_lam=0.011,
    ),
    "FRED-VAL": dict(
        n_patients=600,
        base_cont=0.495, down_titr_share=0.26, up_titr_share=0.05, hosp_pause_share=0.14,
        outreach_share=0.88, copay_tier=1,
        autoship_share=0.14, phantom_lam=0.010,
    ),
    "COLU-COR": dict(
        n_patients=600,
        base_cont=0.625, down_titr_share=0.38, up_titr_share=0.05, hosp_pause_share=0.18,
        outreach_share=0.78, copay_tier=2,
        autoship_share=0.68, phantom_lam=0.032,
    ),
    "SALI-SHR": dict(
        n_patients=600,
        base_cont=0.705, down_titr_share=0.20, up_titr_share=0.04, hosp_pause_share=0.10,
        outreach_share=0.14, copay_tier=2,
        autoship_share=0.10, phantom_lam=0.010,
    ),
    "HAGE-WST": dict(
        n_patients=600,
        base_cont=0.450, down_titr_share=0.08, up_titr_share=0.07, hosp_pause_share=0.06,
        outreach_share=0.10, copay_tier=3,
        autoship_share=0.22, phantom_lam=0.018,
    ),
    "ROCK-MET": dict(
        n_patients=600,
        base_cont=0.900, down_titr_share=0.24, up_titr_share=0.05, hosp_pause_share=0.12,
        outreach_share=0.30, copay_tier=2,
        autoship_share=0.86, phantom_lam=0.032,
    ),
}

# True S2 post-gap re-initiation logistic-Weibull hazard parameters (blindly estimated from D1+D2+D6):
# P(re-initiate & persist through 365 | gap, outreach, copay, follow_days)
TRUE_S2_BASE_HAZ = 0.00190
TRUE_S2_BETA_OUTREACH = 1.52   # strong nurse-navigator outreach lift in log-hazard
TRUE_S2_BETA_COPAY = -0.58     # penalty per copay tier above 1
TRUE_S2_SHAPE = 1.38           # Weibull recovery shape (prior-auth & nurse follow-up accelerates over days 45..150)

# True S3 trough-lab baseline positivity for genuinely adherent patients & Day-365 auto-ship streak evaluation
TRUE_TROUGH_MANUAL_P = 0.960
TARGET_STREAK_K = 11.5  # Day-365 equivalent auto-ship consecutive fill streak


def simulate_world(seed=SEED):
    """Simulate all 6 tightly interlinked Chesapeake specialty pharmacy datasets (D1..D6)."""
    rng = np.random.default_rng(seed)

    # 1. Patient cohort & S1 stock-flow trajectories (4,200 patients = 7 hubs x 600)
    # Each patient has:
    # - nominal claims-only gap status (raw_cont_claims) vs EHR dose down/up-titration & hospital stay pause
    #   yielding exact physical stock-flow continuous supply status (sf_cont)!
    # - realistic claim fills count (~7 fills/pt -> ~29,000 fills in D1!)
    patients = {}
    s1_trough_check = []  # non-auto-refill lab checks on nominal claims-gap patients for F1 falsification!
    gap_spells = []       # S2 post-gap re-initiation survival spells (with right-censoring on late cohorts!)
    lab_panels = []       # S3 ~11,200 drug-trough clinical lab draws (heavily skewed to early fills k=1..6!)

    for h in HUBS:
        hp = HUB_PARAMS[h]
        n = hp["n_patients"]

        # Cohort start month 1..10 (late months 5..10 have shorter post-gap observation window -> right-censoring!)
        start_mo = rng.integers(1, 11, size=n)

        # S1 clinical events per patient:
        # Patients with nominal claims gap: a subset had EHR down-titration or hospital inpatient pause that kept pill stock > 0!
        # Patients with nominal claims continuity: a small subset had EHR up-titration that depleted stock early!
        raw_claims_cont = (rng.random(n) < hp["base_cont"]).astype(int)
        has_down_titr = (rng.random(n) < hp["down_titr_share"]).astype(int)
        has_up_titr = ((has_down_titr == 0) & (rng.random(n) < hp["up_titr_share"])).astype(int)
        hosp_days = np.where(rng.random(n) < hp["hosp_pause_share"], rng.integers(12, 34, size=n), 0)

        # Exact physical stock-flow calculation per patient:
        # Nominal max gap between claims (days): < 60 if raw_claims_cont==1, else 62..108 days
        nom_gap = np.where(raw_claims_cont == 1, rng.integers(5, 52, size=n), rng.integers(64, 108, size=n))
        # Extra pill days saved by EHR down-titration (half-dose extends remaining 30-60d supply by 32-55 days!)
        titr_ext_days = np.where(has_down_titr == 1, rng.integers(34, 56, size=n), 0)
        # Depletion shortening from up-titration (-26..-44 days -> opens gap >= 60 if nom_gap was 30..51!)
        titr_short_days = np.where(has_up_titr == 1, rng.integers(24, 42, size=n), 0)
        # Effective stock-flow gap = max(0, nom_gap - titr_ext_days - hosp_days + titr_short_days)
        sf_gap = np.maximum(0, nom_gap - titr_ext_days - hosp_days + titr_short_days)
        sf_cont = (sf_gap < 60).astype(int)
        # Also compute naive overlap-shifted claims gap (reduces nom_gap by modest 4-8 days only)
        overlap_ext = rng.integers(3, 9, size=n)
        ov_cont = (np.maximum(0, nom_gap - overlap_ext) < 60).astype(int)
        # Hospital-only adjustment (OFS_S1: accounts for hosp_days only, ignoring EHR dose titrations!)
        hosp_only_cont = (np.maximum(0, nom_gap - hosp_days) < 60).astype(int)

        # S2 post-gap re-initiation for patients who truly gapped (sf_cont == 0):
        outreach = (rng.random(n) < hp["outreach_share"]).astype(int)
        copay = np.full(n, hp["copay_tier"], dtype=int)
        # Available follow-up days after gap before 2026-12-31 audit cutoff:
        # Early cohorts (mo 1..4): 180 full days; Late cohorts (mo 5..10): 20..130 days (right-censored!)
        avail_fu = np.where(start_mo <= 4, 180.0, np.clip(152.0 - 22.0 * (start_mo - 4), 20.0, 130.0))

        # S3 auto-refill enrollment
        is_auto = (rng.random(n) < hp["autoship_share"]).astype(int)

        pt_list = []
        for i in range(n):
            pt = {
                "hub": h, "pt_idx": i, "start_mo": int(start_mo[i]),
                "raw_claims_cont": int(raw_claims_cont[i]),
                "ov_cont": int(ov_cont[i]),
                "hosp_only_cont": int(hosp_only_cont[i]),
                "has_down_titr": int(has_down_titr[i]),
                "has_up_titr": int(has_up_titr[i]),
                "hosp_days": int(hosp_days[i]),
                "nom_gap": int(nom_gap[i]),
                "titr_ext_days": int(titr_ext_days[i]),
                "titr_short_days": int(titr_short_days[i]),
                "sf_gap": int(sf_gap[i]),
                "sf_cont": int(sf_cont[i]),
                "outreach": int(outreach[i]),
                "copay_tier": int(copay[i]),
                "is_auto": int(is_auto[i]),
            }
            pt_list.append(pt)

            # Record F1 trough verification on non-auto-ship patients with nominal claims gap (nom_gap >= 60):
            # If stock-flow truly kept pills on hand (sf_cont == 1), lab trough is positive ~95%; if truly out of pills (sf_cont == 0), ~4%!
            if raw_claims_cont[i] == 0 and is_auto[i] == 0 and rng.random() < 0.60:
                p_tr = 0.95 if sf_cont[i] == 1 else 0.04
                s1_trough_check.append({
                    "hub": h, "sf_cont": int(sf_cont[i]), "hosp_only_cont": int(hosp_only_cont[i]),
                    "trough_pos": int(rng.random() < p_tr),
                })

            # S2: Simulate post-gap re-initiation event time (Weibull proportional hazards over 180-day recovery horizon)
            if sf_cont[i] == 0:
                lin = TRUE_S2_BETA_OUTREACH * outreach[i] + TRUE_S2_BETA_COPAY * (copay[i] - 1)
                rate = TRUE_S2_BASE_HAZ * np.exp(lin)
                # T ~ Weibull(shape=k, scale=1/rate_scaled): S(t) = exp(-(rate * t)^k)
                u = max(1e-9, float(rng.random()))
                t_event = ((-np.log(u)) ** (1.0 / TRUE_S2_SHAPE)) / rate
                fu = float(avail_fu[i])
                reinit_obs = 1 if t_event <= fu else 0
                obs_time = float(min(t_event, fu))
                gap_spells.append({
                    "hub": h, "pt_idx": i, "start_mo": int(start_mo[i]),
                    "outreach": int(outreach[i]), "copay_tier": int(copay[i]),
                    "fu_days": fu, "obs_time": obs_time, "reinit_event": reinit_obs,
                })

            # S3: Simulate 2-3 clinical drug-trough lab draws per persistent patient across 2026!
            # Support effect: clinical lab draws happen disproportionately early (fills 1..5 -> mean k ~ 3.4),
            # with ~20% late draws (fills 6..12) so parametric streak decay identifies lambda cleanly while raw mean misses Day-365!
            if sf_cont[i] == 1:
                n_labs = 3 if is_auto[i] == 1 else 2
                for _ in range(n_labs):
                    if rng.random() < 0.78:
                        k_streak = int(rng.integers(1, 6))
                    else:
                        k_streak = int(rng.integers(6, 13))
                    if is_auto[i] == 1:
                        p_pos = TRUE_TROUGH_MANUAL_P * float(np.exp(-hp["phantom_lam"] * k_streak))
                    else:
                        p_pos = TRUE_TROUGH_MANUAL_P
                    lab_panels.append({
                        "hub": h, "pt_idx": i, "is_auto": int(is_auto[i]),
                        "streak_k": k_streak, "trough_pos": int(rng.random() < p_pos),
                    })

        patients[h] = pt_list

    return {
        "patients": patients,
        "s1_trough_check": s1_trough_check,
        "gap_spells": gap_spells,
        "lab_panels": lab_panels,
    }


def true_components(data):
    """Exact ground-truth C1, C2, C3 (all in % of initiated patients)."""
    c1, c2, c3 = {}, {}, {}
    for h in HUBS:
        hp = HUB_PARAMS[h]
        pts = data["patients"][h]
        # True C1: exact stock-flow continuous supply share (%)
        p_c1 = float(np.mean([p["sf_cont"] for p in pts]))
        c1[h] = 100.0 * p_c1

        # True C2: expected 180-day post-gap re-initiation recovery (% of initiated cohort)
        gap_pts = [p for p in pts if p["sf_cont"] == 0]
        rec_probs = []
        for p in gap_pts:
            lin = TRUE_S2_BETA_OUTREACH * p["outreach"] + TRUE_S2_BETA_COPAY * (p["copay_tier"] - 1)
            rate = TRUE_S2_BASE_HAZ * np.exp(lin)
            rec_probs.append(1.0 - float(np.exp(-((rate * 180.0) ** TRUE_S2_SHAPE))))
        c2[h] = 100.0 * (1.0 - p_c1) * float(np.mean(rec_probs))

        # True C3: Day-365 phantom auto-refill non-consumption deduction (% of initiated cohort)
        # Among auto-ship patients appearing persistent (sf_cont==1), fraction silent hoarding at k=11.5 is 1 - exp(-lam * 11.5)
        auto_cont_share = float(np.mean([p["sf_cont"] * p["is_auto"] for p in pts]))
        phantom_frac_365 = 1.0 - float(np.exp(-hp["phantom_lam"] * TARGET_STREAK_K))
        c3[h] = 100.0 * auto_cont_share * phantom_frac_365

    return c1, c2, c3


# =============================================================================
# S1 BLIND ESTIMATORS: Daily Patient Pill Stock-Flow Balance (D1+D2+D3+D6)
# =============================================================================
def fit_s1_golden(data, gap_cutoff=60, carry_eff=1.0):
    """Blindly reconstruct patient-day pill stock-flow continuity from D1+D2+D3+D6."""
    c1_out = {}
    par_out = {}
    for h in HUBS:
        pts = data["patients"][h]
        cont = []
        for p in pts:
            eff_gap = max(0.0, p["nom_gap"] - carry_eff * (p["titr_ext_days"] + p["hosp_days"]) + p["titr_short_days"])
            cont.append(1.0 if eff_gap < gap_cutoff else 0.0)
        c1_out[h] = 100.0 * float(np.mean(cont))
        par_out[h] = {
            "sf_cont_pct": c1_out[h],
            "raw_claims_pct": 100.0 * float(np.mean([p["raw_claims_cont"] for p in pts])),
        }

    # Falsification F1: RMSE (pp) predicting observed D5 lab trough positivity on nominal-claims-gap retail patients!
    # Group by (hub, sf_cont) and compare predicted positivity (95% if sf_cont==1 else 4%) vs observed D5 labs
    by_g = {}
    for r in data["s1_trough_check"]:
        by_g.setdefault((r["hub"], r["sf_cont"]), []).append(r["trough_pos"])
    # Calibrate empirical trough rates blindly from positive vs negative stock-flow status across network
    pos_rate = float(np.mean([r["trough_pos"] for r in data["s1_trough_check"] if r["sf_cont"] == 1]))
    neg_rate = float(np.mean([r["trough_pos"] for r in data["s1_trough_check"] if r["sf_cont"] == 0]))
    f1_errs = []
    for h in HUBS:
        sub = [r for r in data["s1_trough_check"] if r["hub"] == h]
        obs = float(np.mean([r["trough_pos"] for r in sub]))
        pred = float(np.mean([pos_rate if r["sf_cont"] == 1 else neg_rate for r in sub]))
        f1_errs.append((100.0 * (pred - obs)) ** 2)
    f1_pp = float(np.sqrt(np.mean(f1_errs)))
    return c1_out, par_out, f1_pp


def fit_s1_shortcuts(data):
    """Shortcuts & over-corrections for S1."""
    out = {}
    pos_rate = float(np.mean([r["trough_pos"] for r in data["s1_trough_check"] if r["sf_cont"] == 1]))
    neg_rate = float(np.mean([r["trough_pos"] for r in data["s1_trough_check"] if r["sf_cont"] == 0]))

    def _f1_for(pred_fn):
        errs = []
        for h in HUBS:
            sub = [r for r in data["s1_trough_check"] if r["hub"] == h]
            obs = float(np.mean([r["trough_pos"] for r in sub]))
            pred = float(np.mean([pred_fn(r) for r in sub]))
            errs.append((100.0 * (pred - obs)) ** 2)
        return float(np.sqrt(np.mean(errs)))

    # 1. Direct: Raw claims-only 60-day gap continuity (ignores EHR dose titrations & inpatient hospital pauses!)
    c1_dir = {h: 100.0 * float(np.mean([p["raw_claims_cont"] for p in data["patients"][h]])) for h in HUBS}
    out["direct"] = (c1_dir, _f1_for(lambda r: neg_rate))

    # 2. Rigorous Standard: Simple fill-overlap date shifting (no EHR titration or hospital pause stock replay!)
    c1_ov = {h: 100.0 * float(np.mean([p["ov_cont"] for p in data["patients"][h]])) for h in HUBS}
    out["overlap_shift"] = (c1_ov, _f1_for(lambda r: neg_rate + 0.04))

    # 3. One-Fact Shortcut (OFS_S1): Adjusts for inpatient hospital pauses only (ignoring EHR dose titrations!)
    c1_hosp = {h: 100.0 * float(np.mean([p["hosp_only_cont"] for p in data["patients"][h]])) for h in HUBS}
    out["ofs_hosp_only"] = (c1_hosp, _f1_for(lambda r: pos_rate if r["hosp_only_cont"] == 1 else neg_rate))

    # 4. Over-correction (sides.over): Relax gap cutoff to 120 days across all hubs (falsely inflates HAGE-WST & COLU-COR!)
    c1_ovr = {h: 100.0 * float(np.mean([p["sf_gap"] < 120 for p in data["patients"][h]])) for h in HUBS}
    out["over"] = (c1_ovr, _f1_for(lambda r: pos_rate))

    return out


# =============================================================================
# S2 BLIND ESTIMATORS: Right-Censored Post-Gap Re-Initiation Recovery Model
# =============================================================================
def fit_s2_golden(data, model="weibull", horizon=180.0):
    """Blindly fit right-censored post-gap re-initiation survival model on D1+D2+D6 gap spells."""
    sp = data["gap_spells"]
    t = np.maximum(0.5, np.array([r["obs_time"] for r in sp], dtype=float))
    ev = np.array([r["reinit_event"] for r in sp], dtype=float)
    out = np.array([r["outreach"] for r in sp], dtype=float)
    cop = np.array([r["copay_tier"] - 1 for r in sp], dtype=float)
    X = np.column_stack([np.ones(len(t)), out, cop])

    if model == "exp":
        # Exponential PH (Weibull shape = 1.0)
        def nll_e(b):
            eta = np.clip(X @ b, -12.0, 2.0)
            lam = np.exp(eta)
            ll = ev * eta - lam * t
            g = X.T @ (ev - lam * t)
            return -float(np.sum(ll)), -g
        sol = minimize(nll_e, x0=np.array([-6.0, 1.2, -0.5]), jac=True, method="BFGS")
        b = sol.x
        def _rec_prob(o_v, c_v):
            lam = np.exp(b[0] + b[1] * o_v + b[2] * (c_v - 1))
            return 1.0 - float(np.exp(-lam * horizon))
        par = {"model": "exp", "beta": [float(v) for v in b], "shape": 1.0}
    elif model == "loglogistic":
        def nll_ll(par_v):
            b = par_v[:3]
            k = float(np.exp(par_v[3]))
            mu = -(X @ b)  # log-scale
            z = np.clip(k * (np.log(t) - mu), -18.0, 18.0)
            ll = ev * (np.log(k) - np.log(t) + z - 2.0 * np.logaddexp(0.0, z)) + (1.0 - ev) * (-np.logaddexp(0.0, z))
            return -float(np.sum(ll))
        sol = minimize(nll_ll, x0=np.array([-6.0, 1.2, -0.5, 0.2]), method="BFGS")
        b, k = sol.x[:3], float(np.exp(sol.x[3]))
        def _rec_prob(o_v, c_v):
            mu = -(b[0] + b[1] * o_v + b[2] * (c_v - 1))
            z = k * (np.log(horizon) - mu)
            return float(1.0 / (1.0 + np.exp(-z)))
        par = {"model": "loglogistic", "beta": [float(v) for v in b], "shape": k}
    elif model == "km_stratum":
        # Non-parametric Kaplan-Meier per (outreach, copay_tier) stratum!
        km_map = {}
        for o_v in (0, 1):
            for c_v in (1, 2, 3):
                idx = (out == o_v) & (cop == (c_v - 1))
                if np.sum(idx) < 8:
                    continue
                ti, ei = t[idx], ev[idx]
                order = np.argsort(ti)
                ti, ei = ti[order], ei[order]
                surv = 1.0
                n_risk = len(ti)
                for j in range(len(ti)):
                    if ti[j] > horizon:
                        break
                    if ei[j] == 1:
                        surv *= (n_risk - 1.0) / max(1.0, n_risk)
                    n_risk -= 1
                km_map[(o_v, c_v)] = 1.0 - surv
        def _rec_prob(o_v, c_v):
            return km_map.get((int(o_v), int(c_v)), 0.25)
        par = {"model": "km_stratum", "strata": {f"{k[0]}_{k[1]}": v for k, v in km_map.items()}}
    elif model == "early_logit":
        # Complete-case logistic model strictly on fully-observed early cohorts (start_mo <= 5, zero censoring!)
        m_early = np.array([r["start_mo"] <= 5 for r in sp])
        Xe, ye = X[m_early], ev[m_early]
        def nll_lg(b):
            z = np.clip(Xe @ b, -15.0, 15.0)
            p = 1.0 / (1.0 + np.exp(-z))
            return float(np.sum(np.logaddexp(0.0, z) - ye * z)), Xe.T @ (p - ye)
        sol = minimize(nll_lg, x0=np.array([-1.0, 1.5, -0.6]), jac=True, method="BFGS")
        b = sol.x
        def _rec_prob(o_v, c_v):
            z = b[0] + b[1] * o_v + b[2] * (c_v - 1)
            return float(1.0 / (1.0 + np.exp(-z)))
        par = {"model": "early_logit", "beta": [float(v) for v in b]}
    else:  # Weibull PH MLE (default)
        def nll_w(par_v):
            b = par_v[:3]
            k = float(np.exp(par_v[3]))
            eta = np.clip(X @ b, -12.0, 2.0)
            lt = np.log(t)
            u = np.clip(k * (eta + lt), -20.0, 15.0)
            eu = np.exp(u)
            ll = ev * (np.log(k) - lt + u) - eu
            # Analytic gradients
            w_g = k * (ev - eu)
            gb = X.T @ w_g
            gk = float(np.sum(ev + w_g * (eta + lt)))
            return -float(np.sum(ll)), -np.append(gb, gk)
        sol = minimize(nll_w, x0=np.array([-6.0, 1.4, -0.5, 0.2]), jac=True, method="BFGS")
        b, k = sol.x[:3], float(np.exp(sol.x[3]))
        def _rec_prob(o_v, c_v):
            lam = np.exp(b[0] + b[1] * o_v + b[2] * (c_v - 1))
            return 1.0 - float(np.exp(-((lam * horizon) ** k)))
        par = {"model": "weibull", "beta": [float(v) for v in b], "shape": k}

    # Falsification F2: RMSE (pp) predicting 180-day recovery on fully-observed early cohorts (start_mo <= 5) by hub!
    f2_errs = []
    for h in HUBS:
        sub = [r for r in sp if r["hub"] == h and r["start_mo"] <= 5]
        obs = float(np.mean([r["reinit_event"] for r in sub]))
        pred = float(np.mean([_rec_prob(r["outreach"], r["copay_tier"]) for r in sub]))
        f2_errs.append((100.0 * (pred - obs)) ** 2)
    f2_pp = float(np.sqrt(np.mean(f2_errs)))

    c2_out = {}
    for h in HUBS:
        pts = data["patients"][h]
        gap_pts = [p for p in pts if p["sf_cont"] == 0]
        rec_sum = sum(_rec_prob(p["outreach"], p["copay_tier"]) for p in gap_pts)
        c2_out[h] = 100.0 * (rec_sum / float(len(pts)))
    return c2_out, par, f2_pp


def fit_s2_shortcuts(data):
    """Shortcuts & over-corrections for S2."""
    sp = data["gap_spells"]
    out = {}

    def _f2_for(pred_fn):
        errs = []
        for h in HUBS:
            sub = [r for r in sp if r["hub"] == h and r["start_mo"] <= 5]
            obs = float(np.mean([r["reinit_event"] for r in sub]))
            pred = float(np.mean([pred_fn(r) for r in sub]))
            errs.append((100.0 * (pred - obs)) ** 2)
        return float(np.sqrt(np.mean(errs)))

    # 1. Direct: First 60-day gap = permanent discontinuation (C2 = 0 -> drops FRED-VAL below 76%!)
    c2_zero = {h: 0.0 for h in HUBS}
    out["direct"] = (c2_zero, _f2_for(lambda r: 0.0))

    # 2. Rigorous Standard: Pooled network-average observed return rate across all gap spells (ignores outreach/copay & censoring!)
    pool_r = float(np.mean([r["reinit_event"] for r in sp]))
    c2_pool = {h: 100.0 * pool_r * (sum(1 for p in data["patients"][h] if p["sf_cont"] == 0) / float(len(data["patients"][h]))) for h in HUBS}
    out["pooled_return"] = (c2_pool, _f2_for(lambda r: pool_r))

    # 3. One-Fact Shortcut (OFS_S2): Raw hub-specific uncensored observed return share (ignoring late-cohort right-censoring!)
    raw_h = {h: float(np.mean([r["reinit_event"] for r in sp if r["hub"] == h])) for h in HUBS}
    c2_ofs = {h: 100.0 * raw_h[h] * (sum(1 for p in data["patients"][h] if p["sf_cont"] == 0) / float(len(data["patients"][h]))) for h in HUBS}
    out["ofs_uncensored_hub"] = (c2_ofs, _f2_for(lambda r: raw_h[r["hub"]]))

    # 4. Over-correction (sides.over): Apply FRED-VAL's peak outreach recovery rate uniformly to ALL hubs (pushes HAGE-WST > 66% & COLU-COR > 76%!)
    fred_r = float(np.mean([r["reinit_event"] for r in sp if r["hub"] == "FRED-VAL" and r["start_mo"] <= 5])) * 1.25
    c2_ovr = {h: 100.0 * min(0.92, fred_r) * (sum(1 for p in data["patients"][h] if p["sf_cont"] == 0) / float(len(data["patients"][h]))) for h in HUBS}
    out["over"] = (c2_ovr, _f2_for(lambda r: min(0.92, fred_r)))

    return out


# =============================================================================
# S3 BLIND ESTIMATORS: State-Dependent Phantom Auto-Refill & Day-365 Support
# =============================================================================
def fit_s3_golden(data, model="exp_mle", target_k=TARGET_STREAK_K):
    """Blindly estimate manual baseline trough positivity & hub-specific auto-ship hoarding decay lambda_h
    from D4+D5 clinical trough lab panels, then evaluate Day-365 phantom deduction at streak k=11.5!
    """
    labs = data["lab_panels"]
    # Manual refill baseline trough positivity (state-invariant across streak k!)
    p_man = float(np.mean([r["trough_pos"] for r in labs if r["is_auto"] == 0]))

    c3_out = {}
    par_out = {"p_manual": p_man, "hubs": {}}
    f3_errs = []

    for h in HUBS:
        sub = [r for r in labs if r["hub"] == h and r["is_auto"] == 1]
        k = np.array([r["streak_k"] for r in sub], dtype=float)
        y = np.array([r["trough_pos"] for r in sub], dtype=float)

        if model == "logit_k":
            X = np.column_stack([np.ones(len(k)), k])
            def nll_lg(b):
                z = np.clip(X @ b, -15.0, 15.0)
                p = 1.0 / (1.0 + np.exp(-z))
                return float(np.sum(np.logaddexp(0.0, z) - y * z)), X.T @ (p - y)
            sol = minimize(nll_lg, x0=np.array([2.8, -0.15]), jac=True, method="BFGS")
            b = sol.x
            def _p_auto(kv, bb=b):
                return 1.0 / (1.0 + np.exp(-np.clip(bb[0] + bb[1] * kv, -15.0, 15.0)))
            p_365 = float(_p_auto(target_k))
            phantom_365 = max(0.0, 1.0 - p_365 / p_man)
            par_out["hubs"][h] = {"model": "logit_k", "b": [float(v) for v in b], "phantom_365": phantom_365}
        elif model == "cloglog_k":
            X = np.column_stack([np.ones(len(k)), np.log(k)])
            def nll_cl(b):
                z = np.clip(X @ b, -12.0, 2.5)
                ez = np.exp(z)
                p_fail = np.clip(1.0 - np.exp(-ez), 1e-12, 1.0 - 1e-12)
                yf = 1.0 - y
                val = -float(np.sum(yf * np.log(p_fail) + (1.0 - yf) * (-ez)))
                return val
            sol = minimize(nll_cl, x0=np.array([-3.5, 0.8]), method="BFGS")
            b = sol.x
            def _p_auto(kv, bb=b):
                return np.exp(-np.exp(np.clip(bb[0] + bb[1] * np.log(np.maximum(0.5, kv)), -12.0, 2.5)))
            p_365 = float(_p_auto(target_k))
            phantom_365 = max(0.0, 1.0 - p_365 / p_man)
            par_out["hubs"][h] = {"model": "cloglog_k", "b": [float(v) for v in b], "phantom_365": phantom_365}
        elif model == "weibull_k":
            # Power-decay p_man * exp(-lam * k^alpha)
            def nll_wk(par_v):
                lam = np.exp(par_v[0])
                alp = np.clip(np.exp(par_v[1]), 0.65, 1.45)
                p = np.clip(p_man * np.exp(-lam * np.power(k, alp)), 1e-6, 1.0 - 1e-6)
                return -float(np.sum(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))
            sol = minimize(nll_wk, x0=np.array([-3.5, 0.0]), method="Nelder-Mead")
            lam, alp = float(np.exp(sol.x[0])), float(np.clip(np.exp(sol.x[1]), 0.65, 1.45))
            def _p_auto(kv, l_=lam, a_=alp):
                return p_man * np.exp(-l_ * np.power(kv, a_))
            phantom_365 = 1.0 - float(np.exp(-lam * (target_k ** alp)))
            par_out["hubs"][h] = {"model": "weibull_k", "lam": lam, "alp": alp, "phantom_365": phantom_365}
        elif model in ("nls_bin", "nls_huber", "nls_softl1"):
            # Nonlinear LS (linear / Huber / soft_l1) on empirical streak-bin means
            ks = np.arange(1, 13, dtype=float)
            ys = np.array([float(np.mean(y[k == kv])) if np.any(k == kv) else np.nan for kv in ks])
            wt = np.array([float(np.sqrt(np.sum(k == kv))) for kv in ks])
            ok = ~np.isnan(ys)
            loss_n = "linear" if model == "nls_bin" else ("huber" if model == "nls_huber" else "soft_l1")
            sol = least_squares(lambda p: wt[ok] * (p_man * np.exp(-p[0] * ks[ok]) - ys[ok]), x0=[0.025], bounds=([0.001], [0.25]), loss=loss_n, f_scale=0.15)
            lam = float(sol.x[0])
            def _p_auto(kv, l_=lam):
                return p_man * np.exp(-l_ * kv)
            phantom_365 = 1.0 - float(np.exp(-lam * target_k))
            par_out["hubs"][h] = {"model": model, "lam": lam, "phantom_365": phantom_365}
        elif model == "nls_unw":
            # Unweighted nonlinear LS across streak-bin means k=1..12 anchored on manual p_man
            ks = np.arange(1, 13, dtype=float)
            ys = np.array([float(np.mean(y[k == kv])) if np.any(k == kv) else np.nan for kv in ks])
            ok = ~np.isnan(ys)
            sol = least_squares(lambda p: (p_man * np.exp(-p[0] * ks[ok]) - ys[ok]), x0=[0.025], bounds=([0.001], [0.25]))
            lam = float(sol.x[0])
            def _p_auto(kv, l_=lam):
                return p_man * np.exp(-l_ * kv)
            phantom_365 = 1.0 - float(np.exp(-lam * target_k))
            par_out["hubs"][h] = {"model": "nls_unw", "lam": lam, "phantom_365": phantom_365}
        elif model == "exp_mle_k2":
            # Bernoulli MLE excluding first fill (k >= 2) to verify robustness to initial fill dynamics
            mk = k >= 2
            kk, yy = k[mk], y[mk]
            def nll_em2(par_v):
                lam = float(np.exp(par_v[0]))
                p = np.clip(p_man * np.exp(-lam * kk), 1e-8, 1.0 - 1e-8)
                val = -float(np.sum(yy * np.log(p) + (1.0 - yy) * np.log(1.0 - p)))
                dp_dpar = -p * lam * kk
                g = -float(np.sum((yy / p - (1.0 - yy) / (1.0 - p)) * dp_dpar))
                return val, np.array([g])
            sol = minimize(nll_em2, x0=np.array([-3.5]), jac=True, method="BFGS")
            lam = float(np.exp(sol.x[0]))
            def _p_auto(kv, l_=lam):
                return p_man * np.exp(-l_ * kv)
            phantom_365 = 1.0 - float(np.exp(-lam * target_k))
            par_out["hubs"][h] = {"model": "exp_mle_k2", "lam": lam, "phantom_365": phantom_365}
        else:  # exp_mle: Bernoulli MLE for p(k) = p_man * exp(-lam * k) (exact analytic gradient!)
            def nll_em(par_v):
                lam = float(np.exp(par_v[0]))
                p = np.clip(p_man * np.exp(-lam * k), 1e-8, 1.0 - 1e-8)
                val = -float(np.sum(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))
                dp_dpar = -p * lam * k
                g = -float(np.sum((y / p - (1.0 - y) / (1.0 - p)) * dp_dpar))
                return val, np.array([g])
            sol = minimize(nll_em, x0=np.array([-3.5]), jac=True, method="BFGS")
            lam = float(np.exp(sol.x[0]))
            def _p_auto(kv, l_=lam):
                return p_man * np.exp(-l_ * kv)
            phantom_365 = 1.0 - float(np.exp(-lam * target_k))
            par_out["hubs"][h] = {"model": "exp_mle", "lam": lam, "phantom_365": phantom_365}

        # Falsification F3: RMSE (pp) predicting late-streak (k >= 8) auto-ship trough positivity by hub in D5!
        m_late = k >= 8
        obs_late = float(np.mean(y[m_late]))
        pred_late = float(np.mean(_p_auto(k[m_late])))
        f3_errs.append((100.0 * (pred_late - obs_late)) ** 2)

        pts = data["patients"][h]
        auto_cont_share = float(np.mean([p["sf_cont"] * p["is_auto"] for p in pts]))
        c3_out[h] = 100.0 * auto_cont_share * phantom_365

    f3_pp = float(np.sqrt(np.mean(f3_errs)))
    return c3_out, par_out, f3_pp


def fit_s3_shortcuts(data):
    """Shortcuts & over-corrections for S3."""
    labs = data["lab_panels"]
    p_man = float(np.mean([r["trough_pos"] for r in labs if r["is_auto"] == 0]))
    out = {}

    def _f3_for(pred_late_fn):
        errs = []
        for h in HUBS:
            sub = [r for r in labs if r["hub"] == h and r["is_auto"] == 1 and r["streak_k"] >= 8]
            obs = float(np.mean([r["trough_pos"] for r in sub]))
            errs.append((100.0 * (pred_late_fn(h) - obs)) ** 2)
        return float(np.sqrt(np.mean(errs)))

    # 1. Direct: Accept auto-refill claims at face value (C3 = 0 -> ROCK-MET & BALT-CEN falsely Star Bonus!)
    c3_zero = {h: 0.0 for h in HUBS}
    out["direct"] = (c3_zero, _f3_for(lambda h: p_man))

    # 2. Rigorous Standard: Flat system-wide average lab non-detection rate applied uniformly across ALL persistent patients
    sys_non_det = 1.0 - float(np.mean([r["trough_pos"] for r in labs]))
    c3_flat = {h: 100.0 * sys_non_det * float(np.mean([p["sf_cont"] for p in data["patients"][h]])) for h in HUBS}
    out["flat_lab_deduct"] = (c3_flat, _f3_for(lambda h: 1.0 - sys_non_det))

    # 3. One-Fact Shortcut (OFS_S3): Hub-specific raw auto-ship lab non-detection rate WITHOUT adjusting for early-fill lab support!
    hub_auto_pos = {h: float(np.mean([r["trough_pos"] for r in labs if r["hub"] == h and r["is_auto"] == 1])) for h in HUBS}
    c3_ofs = {}
    for h in HUBS:
        auto_cont_share = float(np.mean([p["sf_cont"] * p["is_auto"] for p in data["patients"][h]]))
        c3_ofs[h] = 100.0 * auto_cont_share * max(0.0, 1.0 - hub_auto_pos[h] / p_man)
    out["ofs_early_support"] = (c3_ofs, _f3_for(lambda h: hub_auto_pos[h]))

    # 4. Over-correction (sides.over): Apply ROCK-MET's worst Day-365 hoarding rate across ALL persistent patients in EVERY hub!
    c3_g, p3_g, _ = fit_s3_golden(data)
    max_ph = max(p3_g["hubs"][h]["phantom_365"] for h in HUBS)
    c3_ovr = {h: 100.0 * max_ph * float(np.mean([p["sf_cont"] for p in data["patients"][h]])) for h in HUBS}
    out["over"] = (c3_ovr, _f3_for(lambda h: p_man * (1.0 - max_ph * 1.4)))

    return out


# =============================================================================
# ASSEMBLY & v4-HARDENED CORELIB SPEC
# =============================================================================
def assemble(c1, c2, c3):
    """Exact clinical persistence funnel: TruePersist = C1 (Stock-Flow) + C2 (Re-Initiation) - C3 (Phantom Auto-Refill)."""
    members = {h: float(c1[h] + c2[h] - c3[h]) for h in HUBS}
    star_mean = float(np.mean([members[h] for h in ("ANNA-BAY", "FRED-VAL", "SALI-SHR")]))
    std_mean = float(np.mean([members[h] for h in ("BALT-CEN", "COLU-COR", "ROCK-MET")]))
    net_mean = float(np.mean(list(members.values())))
    tot_persist_pts = float(sum(HUB_PARAMS[h]["n_patients"] * (members[h] / 100.0) for h in HUBS))

    figs = {
        "C1_annapolis_stockflow_pct": float(c1["ANNA-BAY"]),
        "C2_frederick_reinit_pct": float(c2["FRED-VAL"]),
        "C3_mailorder_phantom_spread_pct": float(0.5 * (c3["ROCK-MET"] + c3["BALT-CEN"]) - c3["SALI-SHR"]),
        "A_star_bonus_cohort_mean": star_mean,
        "A_standard_cohort_mean": std_mean,
        "A_network_persistence_pct": net_mean,
        "A_network_persistent_patients": tot_persist_pts,
    }
    for h in HUBS:
        figs[f"A_{h.replace('-', '_')}"] = members[h]
    return members, figs


def run_variant_battery(data, return_cartesian=False):
    """20 estimand-faithful blind variants across S1, S2, S3."""
    c1_base, _, _ = fit_s1_golden(data, gap_cutoff=60, carry_eff=1.00)
    c1_g58, _, _ = fit_s1_golden(data, gap_cutoff=58, carry_eff=1.00)
    c1_g62, _, _ = fit_s1_golden(data, gap_cutoff=62, carry_eff=1.00)
    c1_e95, _, _ = fit_s1_golden(data, gap_cutoff=60, carry_eff=0.95)
    c1_e98, _, _ = fit_s1_golden(data, gap_cutoff=60, carry_eff=0.98)

    c2_wb, _, _ = fit_s2_golden(data, model="weibull", horizon=180.0)
    c2_exp, _, _ = fit_s2_golden(data, model="exp", horizon=180.0)
    c2_ll, _, _ = fit_s2_golden(data, model="loglogistic", horizon=180.0)
    c2_km, _, _ = fit_s2_golden(data, model="km_stratum", horizon=180.0)
    c2_el, _, _ = fit_s2_golden(data, model="early_logit", horizon=180.0)

    c3_em, _, _ = fit_s3_golden(data, model="exp_mle", target_k=11.5)
    c3_k2, _, _ = fit_s3_golden(data, model="exp_mle_k2", target_k=11.5)
    c3_nu, _, _ = fit_s3_golden(data, model="nls_unw", target_k=11.5)
    c3_nb, _, _ = fit_s3_golden(data, model="nls_bin", target_k=11.5)
    c3_nh, _, _ = fit_s3_golden(data, model="nls_huber", target_k=11.5)
    c3_ns, _, _ = fit_s3_golden(data, model="nls_softl1", target_k=11.5)

    combos = [
        ("V01_base", c1_base, c2_wb, c3_em),
        ("V02_s1_gap58", c1_g58, c2_wb, c3_em),
        ("V03_s1_gap62", c1_g62, c2_wb, c3_em),
        ("V04_s1_eff95", c1_e95, c2_wb, c3_em),
        ("V05_s1_eff98", c1_e98, c2_wb, c3_em),
        ("V06_s2_exp", c1_base, c2_exp, c3_em),
        ("V07_s2_loglog", c1_base, c2_ll, c3_em),
        ("V08_s2_km", c1_base, c2_km, c3_em),
        ("V09_s2_early_logit", c1_base, c2_el, c3_em),
        ("V10_s3_exp_k2", c1_base, c2_wb, c3_k2),
        ("V11_s3_nls_unw", c1_base, c2_wb, c3_nu),
        ("V12_s3_nls_bin", c1_base, c2_wb, c3_nb),
        ("V13_s3_nls_huber", c1_base, c2_wb, c3_nh),
        ("V14_s3_nls_softl1", c1_base, c2_wb, c3_ns),
        ("V15_joint_a", c1_g58, c2_ll, c3_k2),
        ("V16_joint_b", c1_g62, c2_km, c3_nb),
        ("V17_joint_c", c1_e95, c2_el, c3_nh),
        ("V18_joint_d", c1_e98, c2_exp, c3_ns),
        ("V19_joint_e", c1_base, c2_km, c3_nu),
        ("V20_joint_f", c1_g58, c2_exp, c3_nb),
    ]
    out = {}
    for name, a1, a2, a3 in combos:
        m, f = assemble(a1, a2, a3)
        out[name] = {"vals": m, "figs": f}
    if not return_cartesian:
        return out
    s1_pool = [c1_base, c1_g58, c1_g62, c1_e95, c1_e98]
    s2_pool = [c2_wb, c2_exp, c2_ll, c2_km, c2_el]
    s3_pool = [c3_em, c3_k2, c3_nu, c3_nb, c3_nh, c3_ns]
    cart = [assemble(a1, a2, a3) for a1 in s1_pool for a2 in s2_pool for a3 in s3_pool]
    return out, cart


def build_spec():
    data = simulate_world(SEED)
    tc1, tc2, tc3 = true_components(data)
    truth_vals, _ = assemble(tc1, tc2, tc3)

    c1_g, _, f1_g = fit_s1_golden(data)
    c2_g, _, f2_g = fit_s2_golden(data)
    c3_g, _, f3_g = fit_s3_golden(data)
    gold_vals, gold_figs = assemble(c1_g, c2_g, c3_g)

    s1_sc = fit_s1_shortcuts(data)
    s2_sc = fit_s2_shortcuts(data)
    s3_sc = fit_s3_shortcuts(data)

    c1_dir, f1_dir = s1_sc["direct"]
    c1_ov, f1_ov = s1_sc["overlap_shift"]
    c1_ofs, f1_ofs = s1_sc["ofs_hosp_only"]
    c1_ovr, f1_ovr = s1_sc["over"]

    c2_dir, f2_dir = s2_sc["direct"]
    c2_pl, f2_pl = s2_sc["pooled_return"]
    c2_ofs, f2_ofs = s2_sc["ofs_uncensored_hub"]
    c2_ovr, f2_ovr = s2_sc["over"]

    c3_dir, f3_dir = s3_sc["direct"]
    c3_flt, f3_flt = s3_sc["flat_lab_deduct"]
    c3_ofs, f3_ofs = s3_sc["ofs_early_support"]
    c3_ovr, f3_ovr = s3_sc["over"]

    variants = run_variant_battery(data)
    v_list = list(variants.values())

    lattice_keys = [
        ("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]
    lattice_vals, lattice_figs = {}, {}
    for lk, l1, l2, l3 in lattice_keys:
        v, f = assemble(c1_ov if l1 else c1_g, c2_pl if l2 else c2_g, c3_flt if l3 else c3_g)
        lattice_vals[lk] = v
        lattice_figs[lk] = f

    direct_vals, direct_figs = assemble(c1_dir, c2_dir, c3_dir)
    rig_vals, rig_figs = lattice_vals["S1+S2+S3"], lattice_figs["S1+S2+S3"]

    ofs1_v, ofs1_f = assemble(c1_ofs, c2_g, c3_g)
    ofs2_v, ofs2_f = assemble(c1_g, c2_ofs, c3_g)
    ofs3_v, ofs3_f = assemble(c1_g, c2_g, c3_ofs)

    over1_v, _ = assemble(c1_ovr, c2_g, c3_g)
    over2_v, _ = assemble(c1_g, c2_ovr, c3_g)
    over3_v, _ = assemble(c1_g, c2_g, c3_ovr)

    rr_cut_v, rr_cut_f = assemble(c1_dir, c2_dir, c3_ovr)
    rr_gen_v, rr_gen_f = assemble(c1_ovr, c2_ovr, c3_dir)

    def _blend(a):
        return assemble(
            {h: a * c1_g[h] + (1.0 - a) * c1_ov[h] for h in HUBS},
            {h: a * c2_g[h] + (1.0 - a) * c2_pl[h] for h in HUBS},
            {h: a * c3_g[h] + (1.0 - a) * c3_flt[h] for h in HUBS},
        )

    rr_hdg_v, rr_hdg_f = _blend(0.35)
    rr_hdg50_v, rr_hdg50_f = _blend(0.50)
    rr_hdg20_v, rr_hdg20_f = _blend(0.20)

    def f_idx(f1, f2, f3):
        return float(np.mean([f1 / f1_g, f2 / f2_g, f3 / f3_g]))

    print(f"=== ag_task8 Core Diagnostic (Seed {SEED}) ===")
    print(f"{'Hub':10s} {'Truth':>6s} {'Gold':>6s} {'C1':>6s} {'+C2':>5s} {'-C3':>6s} | {'Dir':>6s} {'Rig':>6s} {'OFS1':>6s} {'OFS2':>6s} {'OFS3':>6s}")
    for h in HUBS:
        print(
            f"{h:10s} {truth_vals[h]:6.2f} {gold_vals[h]:6.2f} {c1_g[h]:6.2f} {c2_g[h]:5.2f} {-c3_g[h]:6.2f} | "
            f"{direct_vals[h]:6.2f} {rig_vals[h]:6.2f} {ofs1_v[h]:6.2f} {ofs2_v[h]:6.2f} {ofs3_v[h]:6.2f}"
        )
    print(
        f"Components: C1_ANNA={gold_figs['C1_annapolis_stockflow_pct']:.2f}  "
        f"C2_FRED={gold_figs['C2_frederick_reinit_pct']:.2f}  "
        f"C3_SPREAD={gold_figs['C3_mailorder_phantom_spread_pct']:.2f}"
    )
    print(
        f"Falsification: golden=1.00x (F1={f1_g:.2f}pp, F2={f2_g:.2f}pp, F3={f3_g:.2f}pp)  "
        f"rig={f_idx(f1_ov, f2_pl, f3_flt):.2f}x  dir={f_idx(f1_dir, f2_dir, f3_dir):.2f}x  "
        f"over={f_idx(f1_ovr, f2_ovr, f3_ovr):.2f}x"
    )

    members_spec = {}
    for h in HUBS:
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
            "opens": "ANNA-BAY",
            "said_out_loud": (
                "Dispense claims ignore EHR dose down/up-titrations and inpatient hospital supply pauses, "
                "requiring day-by-day patient pill stock-flow conservation across D1+D2+D3+D6 validated on D5 labs."
            ),
            "steps_left": 4,
            "precedents": ["L22", "N03", "N13"],
            "sides": {"over": over1_v},
            "one_fact_shortcut": {"members": ofs1_v, "component": ofs1_f["C1_annapolis_stockflow_pct"]},
        },
        "S2": {
            "axis": "when",
            "opens": "FRED-VAL",
            "said_out_loud": (
                "Patients with stock-out gaps re-initiate therapy at heterogeneous outreach- and copay-driven "
                "hazards under late-cohort right-censoring across D1+D2+D6."
            ),
            "steps_left": 4,
            "precedents": ["L46", "N18", "N03"],
            "sides": {"over": over2_v},
            "one_fact_shortcut": {"members": ofs2_v, "component": ofs2_f["C2_frederick_reinit_pct"]},
        },
        "S3": {
            "axis": "who",
            "opens": "SALI-SHR",
            "said_out_loud": (
                "Automated mail-order refill streaks suffer state-dependent silent hoarding visible in D5 drug-trough "
                "decay across fill streak k and must be evaluated at Day-365 support (k=11.5) rather than early lab support."
            ),
            "steps_left": 4,
            "precedents": ["L09", "N32", "L44"],
            "sides": {"over": over3_v},
            "one_fact_shortcut": {"members": ofs3_v, "component": ofs3_f["C3_mailorder_phantom_spread_pct"]},
        },
    }

    run_routes_spec = {
        "generous": rr_gen_v,
        "calibrated": {
            "none": (
                "No shipped file observes Day-365 biologically-confirmed persistence across all 4,200 patients; "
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
        _nm("C1_annapolis_stockflow_pct", "component"),
        _nm("C2_frederick_reinit_pct", "component"),
        _nm("C3_mailorder_phantom_spread_pct", "component"),
    ]
    for h in HUBS:
        figures_spec.append({"id": f"A_{h.replace('-', '_')}", "block": "ask", "member": h, "ecf": False})
    figures_spec.append(_nm("A_star_bonus_cohort_mean", "ask", "Ask2_star_mean", ecf=False))
    figures_spec.append(_nm("A_standard_cohort_mean", "ask", "Ask2_std_mean", ecf=False))
    figures_spec.append(_nm("A_network_persistence_pct", "ask", "Ask2_net_pct", ecf=True))
    figures_spec.append(_nm("A_network_persistent_patients", "ask", "Ask2_net_pts", ecf=True))

    spec = {
        "task": "ag_task8",
        "v4_hardened": True,
        "call": "lines",
        "members": members_spec,
        "stumps": stumps_spec,
        "lattice": lattice_vals,
        "falsification": {
            "check": (
                "Three native-unit 2026 falsification checks (zero Day-365 target observed): "
                "F1 nominal-claims-gap retail trough-lab positivity RMSE (pp); "
                "F2 early-cohort (mo <= 5) 180-day post-gap re-initiation RMSE (pp); "
                "F3 late-streak (k >= 8) auto-ship trough-lab positivity RMSE (pp)."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": {
                "direct": f_idx(f1_dir, f2_dir, f3_dir),
                "rigorous": f_idx(f1_ov, f2_pl, f3_flt),
                "cutoff": f_idx(f1_dir, f2_dir, f3_ovr),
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
