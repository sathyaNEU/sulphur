#!/usr/bin/env python3
"""Core mathematical engine and v4-hardened corelib verification for ag_task8 (Pass 4).

Organisation: Chesapeake Specialty Pharmacy Network (Maryland, USA, USD)
Domain: pharmacology-pharmacoepidemiology-safety / medication-adherence-persistence / descriptive-distribution (Shape 09)
Decision: True 12-month biologically-confirmed chronic therapy persistence rate (%) across 7 Chesapeake
specialty pharmacy hubs evaluated against Payer Specialty Star-Rating thresholds:
  - Star Bonus Eligible (>= 76.0%)
  - Standard Network Tier (62.0% to < 76.0%)
  - Remediation Required (< 62.0%)

Zero artificial pins: every figure is a literal clinical percentage of initiated chronic specialty patients
from exact patient-day medication persistence accounting across 6 tightly interlinked production datasets (D1..D6):
  TruePersist_h = C1_h (Dose-Titrated & Hospital-Paused Stock-Flow Continuous Supply)
                  + C2_h (Post-Gap 180-Day Re-Initiation Recovery net of Right-Censoring)
                  - C3_h (Excess Fill-12 Automated-Refill Non-Consumption Relative to Manual Benchmark)
"""
import os
import sys
import numpy as np
from scipy.optimize import least_squares, minimize
from scipy.special import erf, erfc

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 8091
TIER_LINES = [62.0, 76.0]  # Remediation < 62.0% | Standard 62.0% to < 76.0% | Star Bonus >= 76.0%

HUBS = ["BALT-CEN", "ANNA-BAY", "FRED-VAL", "COLU-COR", "SALI-SHR", "HAGE-WST", "ROCK-MET"]

# Realistic varying hub cohort sizes summing to 4,200 initiated chronic specialty patients
# (ROCK-MET 720 & BALT-CEN 680 are genuinely the two highest-volume mail-order hubs!)
HUB_PARAMS = {
    "BALT-CEN": dict(
        n_patients=680,
        base_cont=0.805, down_titr_share=0.35, up_titr_share=0.05, hosp_pause_share=0.12,
        outreach_share=0.80, copay_tier=1,
        autoship_share=0.84, phantom_beta=0.228,
    ),
    "ANNA-BAY": dict(
        n_patients=580,
        base_cont=0.415, down_titr_share=0.52, up_titr_share=0.03, hosp_pause_share=0.26,
        outreach_share=0.78, copay_tier=1,
        autoship_share=0.14, phantom_beta=0.080,
    ),
    "FRED-VAL": dict(
        n_patients=560,
        base_cont=0.495, down_titr_share=0.26, up_titr_share=0.05, hosp_pause_share=0.14,
        outreach_share=0.88, copay_tier=1,
        autoship_share=0.14, phantom_beta=0.075,
    ),
    "COLU-COR": dict(
        n_patients=620,
        base_cont=0.565, down_titr_share=0.38, up_titr_share=0.05, hosp_pause_share=0.18,
        outreach_share=0.78, copay_tier=2,
        autoship_share=0.68, phantom_beta=0.215,
    ),
    "SALI-SHR": dict(
        n_patients=520,
        base_cont=0.725, down_titr_share=0.24, up_titr_share=0.04, hosp_pause_share=0.10,
        outreach_share=0.14, copay_tier=2,
        autoship_share=0.10, phantom_beta=0.070,
    ),
    "HAGE-WST": dict(
        n_patients=520,
        base_cont=0.415, down_titr_share=0.14, up_titr_share=0.07, hosp_pause_share=0.06,
        outreach_share=0.10, copay_tier=3,
        autoship_share=0.22, phantom_beta=0.120,
    ),
    "ROCK-MET": dict(
        n_patients=720,
        base_cont=0.905, down_titr_share=0.24, up_titr_share=0.05, hosp_pause_share=0.12,
        outreach_share=0.30, copay_tier=2,
        autoship_share=0.86, phantom_beta=0.212,
    ),
}

# True S2 post-gap re-initiation Weibull proportional-hazards parameters
TRUE_S2_BASE_HAZ = 0.00190
TRUE_S2_BETA_OUTREACH = 1.52
TRUE_S2_BETA_COPAY = -0.58
TRUE_S2_SHAPE = 1.38

# True S3 manual-pickup trough positivity benchmark & integer 12-fill (12-month) evaluation horizon
TRUE_TROUGH_MANUAL_P = 0.960
TRUE_TROUGH_MANUAL_LOGIT = float(np.log(TRUE_TROUGH_MANUAL_P / (1.0 - TRUE_TROUGH_MANUAL_P)))
TARGET_STREAK_K = 12


def _norm_cdf(x):
    return 0.5 * (1.0 + erf(x / np.sqrt(2.0)))


def _norm_sf(x):
    return 0.5 * erfc(x / np.sqrt(2.0))


def _pava_decreasing(y_means, weights):
    """Exact weighted Pool-Adjacent-Violators Algorithm (PAVA) for monotone non-increasing regression."""
    blocks = [[float(y_means[i]), float(weights[i]), i, i] for i in range(len(y_means))]
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][0] < blocks[i + 1][0]:
            w_tot = blocks[i][1] + blocks[i + 1][1]
            y_avg = (blocks[i][0] * blocks[i][1] + blocks[i + 1][0] * blocks[i + 1][1]) / max(1e-12, w_tot)
            blocks[i] = [y_avg, w_tot, blocks[i][2], blocks[i + 1][3]]
            blocks.pop(i + 1)
            if i > 0:
                i -= 1
        else:
            i += 1
    out = np.zeros(len(y_means), dtype=float)
    for val, _, lo, hi in blocks:
        out[lo : hi + 1] = val
    return out


def simulate_world(seed=SEED):
    """Simulate all 6 tightly interlinked Chesapeake specialty pharmacy datasets (D1..D6)."""
    rng = np.random.default_rng(seed)

    patients = {}
    s1_trough_check = []
    gap_spells = []
    lab_panels = []

    for h in HUBS:
        hp = HUB_PARAMS[h]
        n = hp["n_patients"]

        # Independent initiation year (~75% Jan-Dec 2025, ~25% Jan-Jun 2026 across BOTH sf_cont=1 and sf_cont=0!)
        init_2026 = (rng.random(n) < 0.25).astype(int)
        # Smooth year-round gap follow-up calendar days:
        # ~34% uncensored full 180d follow-up (cal_fu in 180..324 -> gap onset 2026-02-10..2026-07-04)
        # ~66% right-censored follow-up (cal_fu uniform 1..179 -> gap onset 2026-07-05..2026-12-30, ZERO dead zone, ZERO Dec 27 clamp!)
        is_early = rng.random(n) < 0.34
        cal_fu = np.where(is_early, rng.integers(180, 325, size=n), rng.integers(1, 180, size=n))
        avail_fu = np.minimum(180.0, cal_fu.astype(float))

        raw_claims_cont = (rng.random(n) < hp["base_cont"]).astype(int)
        has_down_titr = (rng.random(n) < hp["down_titr_share"]).astype(int)
        has_up_titr = ((has_down_titr == 0) & (rng.random(n) < hp["up_titr_share"])).astype(int)
        hosp_days = np.where(rng.random(n) < hp["hosp_pause_share"], rng.integers(12, 34, size=n), 0)

        # Keep clean separation from 60d cutoff so gap_cutoff=58..62 and carry_eff=0.95..1.00 variants stay realistic
        nom_gap = np.where(raw_claims_cont == 1, rng.integers(5, 52, size=n), rng.integers(64, 108, size=n))
        titr_ext_days = np.where(has_down_titr == 1, rng.integers(34, 56, size=n), 0)
        # Up-titration shortening strictly in [33, 40] -> t_esc = 2*(45-S) in [10, 24] strictly before Fill 2!
        titr_short_days = np.where(has_up_titr == 1, rng.integers(33, 41, size=n), 0)
        sf_gap = np.maximum(0, nom_gap - titr_ext_days - hosp_days + titr_short_days)
        sf_cont = (sf_gap < 60).astype(int)
        overlap_ext = rng.integers(3, 9, size=n)
        ov_cont = (np.maximum(0, nom_gap - overlap_ext) < 60).astype(int)
        hosp_only_cont = (np.maximum(0, nom_gap - hosp_days) < 60).astype(int)

        outreach = (rng.random(n) < hp["outreach_share"]).astype(int)
        copay = np.full(n, hp["copay_tier"], dtype=int)
        is_auto = (rng.random(n) < hp["autoship_share"]).astype(int)

        pt_list = []
        for i in range(n):
            # If sf_cont == 0 and gap onset is too early in 2026 (< Apr 15), patient must have initiated in 2025
            pt_init_2026 = int(init_2026[i])
            if sf_cont[i] == 0 and int(cal_fu[i]) > 230:
                pt_init_2026 = 0
            pt = {
                "hub": h, "pt_idx": i,
                "init_2026": pt_init_2026,
                "cal_fu": int(cal_fu[i]),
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
                "avail_fu": float(avail_fu[i]),
            }
            pt_list.append(pt)

            # F1 workup trough check on non-auto patients with nominal claims gap (nom_gap >= 60):
            if raw_claims_cont[i] == 0 and is_auto[i] == 0 and rng.random() < 0.60:
                p_tr = 0.95 if sf_cont[i] == 1 else 0.04
                s1_trough_check.append({
                    "hub": h, "pt_idx": i, "sf_cont": int(sf_cont[i]), "hosp_only_cont": int(hosp_only_cont[i]),
                    "trough_pos": int(rng.random() < p_tr),
                })

            # S2: Post-gap re-initiation event time (whole integer calendar days >= 2 for exact D1/D4a calendar reconciliation!)
            if sf_cont[i] == 0:
                lin = TRUE_S2_BETA_OUTREACH * outreach[i] + TRUE_S2_BETA_COPAY * (copay[i] - 1)
                rate = TRUE_S2_BASE_HAZ * np.exp(lin)
                u = max(1e-9, float(rng.random()))
                t_event = max(2.0, float(round(((-np.log(u)) ** (1.0 / TRUE_S2_SHAPE)) / rate)))
                fu = float(int(round(avail_fu[i])))
                reinit_obs = 1 if t_event <= fu else 0
                obs_time = float(min(t_event, fu))
                gap_spells.append({
                    "hub": h, "pt_idx": i,
                    "outreach": int(outreach[i]), "copay_tier": int(copay[i]),
                    "fu_days": fu, "obs_time": obs_time, "reinit_event": reinit_obs,
                })

            # S3: Routine clinical drug-trough lab panels!
            # Draw routine labs across BOTH sf_cont == 1 (spanning k=1..16 with ZERO k<=12 artificial cap; 2026 initiators
            # draw across k=1..10 keeping Q4/Dec 2026 routine monitoring active!) AND sf_cont == 0 (pre-gap k=1..4).
            if sf_cont[i] == 1:
                if pt_init_2026 == 1:
                    n_labs = 3 if is_auto[i] == 1 else 2
                    k_choices = []
                    for _ in range(n_labs):
                        for _try in range(25):
                            kc = int(rng.integers(1, 6)) if rng.random() < 0.60 else int(rng.integers(6, 10))
                            if kc not in k_choices:
                                k_choices.append(kc)
                                break
                else:
                    n_labs = 4 if is_auto[i] == 1 else 2
                    k_choices = []
                    for _ in range(n_labs):
                        for _try in range(25):
                            u_k = rng.random()
                            if u_k < 0.56:
                                kc = int(rng.integers(1, 6))
                            elif u_k < 0.88:
                                kc = int(rng.integers(6, 13))
                            else:
                                kc = int(rng.integers(13, 17))
                            if kc not in k_choices:
                                k_choices.append(kc)
                                break
                for k_streak in sorted(k_choices):
                    if is_auto[i] == 1:
                        p_pos = float(1.0 / (1.0 + np.exp(-(TRUE_TROUGH_MANUAL_LOGIT - hp["phantom_beta"] * k_streak))))
                    else:
                        p_pos = TRUE_TROUGH_MANUAL_P
                    lab_panels.append({
                        "hub": h, "pt_idx": i, "is_auto": int(is_auto[i]), "sf_cont": 1,
                        "streak_k": k_streak, "trough_pos": int(rng.random() < p_pos),
                    })
            else:
                k_max_pre = 5 if (pt_init_2026 == 0 and int(cal_fu[i]) < 200) else 3
                k_streak = int(rng.integers(1, k_max_pre))
                if is_auto[i] == 1:
                    p_pos = float(1.0 / (1.0 + np.exp(-(TRUE_TROUGH_MANUAL_LOGIT - hp["phantom_beta"] * k_streak))))
                else:
                    p_pos = TRUE_TROUGH_MANUAL_P
                lab_panels.append({
                    "hub": h, "pt_idx": i, "is_auto": int(is_auto[i]), "sf_cont": 0,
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
        p_c1 = float(np.mean([p["sf_cont"] for p in pts]))
        c1[h] = 100.0 * p_c1

        gap_pts = [p for p in pts if p["sf_cont"] == 0]
        rec_probs = []
        for p in gap_pts:
            lin = TRUE_S2_BETA_OUTREACH * p["outreach"] + TRUE_S2_BETA_COPAY * (p["copay_tier"] - 1)
            rate = TRUE_S2_BASE_HAZ * np.exp(lin)
            rec_probs.append(1.0 - float(np.exp(-((rate * 180.0) ** TRUE_S2_SHAPE))))
        c2[h] = 100.0 * (1.0 - p_c1) * float(np.mean(rec_probs))

        auto_cont_share = float(np.mean([p["sf_cont"] * p["is_auto"] for p in pts]))
        p_auto_12 = float(1.0 / (1.0 + np.exp(-(TRUE_TROUGH_MANUAL_LOGIT - hp["phantom_beta"] * TARGET_STREAK_K))))
        phantom_frac_365 = max(0.0, 1.0 - p_auto_12 / TRUE_TROUGH_MANUAL_P)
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

    c1_dir = {h: 100.0 * float(np.mean([p["raw_claims_cont"] for p in data["patients"][h]])) for h in HUBS}
    out["direct"] = (c1_dir, _f1_for(lambda r: neg_rate))

    c1_ov = {h: 100.0 * float(np.mean([p["ov_cont"] for p in data["patients"][h]])) for h in HUBS}
    out["overlap_shift"] = (c1_ov, _f1_for(lambda r: neg_rate + 0.04))

    c1_hosp = {h: 100.0 * float(np.mean([p["hosp_only_cont"] for p in data["patients"][h]])) for h in HUBS}
    out["ofs_hosp_only"] = (c1_hosp, _f1_for(lambda r: pos_rate if r["hosp_only_cont"] == 1 else neg_rate))

    c1_ovr = {h: 100.0 * float(np.mean([p["sf_gap"] < 120 for p in data["patients"][h]])) for h in HUBS}
    out["over"] = (c1_ovr, _f1_for(lambda r: pos_rate))

    return out


# =============================================================================
# S2 BLIND ESTIMATORS: Right-Censored Post-Gap Re-Initiation Recovery Model
# =============================================================================
def fit_s2_golden(data, model="weibull", horizon=180.0):
    """Blindly fit right-censored post-gap re-initiation survival model on verified true-gap spells."""
    sp = data["gap_spells"]
    t = np.maximum(0.5, np.array([r["obs_time"] for r in sp], dtype=float))
    ev = np.array([r["reinit_event"] for r in sp], dtype=float)
    out_v = np.array([r["outreach"] for r in sp], dtype=float)
    cop = np.array([r["copay_tier"] - 1 for r in sp], dtype=float)
    fu_arr = np.array([r["fu_days"] for r in sp], dtype=float)
    X = np.column_stack([np.ones(len(t)), out_v, cop])

    if model == "exp":
        def nll_e(b):
            eta = np.clip(X @ b, -12.0, 2.0)
            lam = np.exp(eta)
            ll = ev * eta - lam * t
            g = X.T @ (ev - lam * t)
            return -float(np.sum(ll)), -g
        sol = minimize(nll_e, x0=np.array([-6.0, 1.2, -0.5]), jac=True, method="BFGS")
        b = sol.x
        def _rec_prob(o_v, c_v, h_v=None):
            lam = np.exp(b[0] + b[1] * o_v + b[2] * (c_v - 1))
            return 1.0 - float(np.exp(-lam * horizon))
        par = {"model": "exp", "beta": [float(v) for v in b], "shape": 1.0}
    elif model == "loglogistic":
        def nll_ll(par_v):
            b = par_v[:3]
            k = float(np.exp(par_v[3]))
            mu = -(X @ b)
            z = np.clip(k * (np.log(t) - mu), -18.0, 18.0)
            ll = ev * (np.log(k) - np.log(t) + z - 2.0 * np.logaddexp(0.0, z)) + (1.0 - ev) * (-np.logaddexp(0.0, z))
            return -float(np.sum(ll))
        sol = minimize(nll_ll, x0=np.array([-6.0, 1.2, -0.5, 0.2]), method="BFGS")
        b, k = sol.x[:3], float(np.exp(sol.x[3]))
        def _rec_prob(o_v, c_v, h_v=None):
            mu = -(b[0] + b[1] * o_v + b[2] * (c_v - 1))
            z = k * (np.log(horizon) - mu)
            return float(1.0 / (1.0 + np.exp(-z)))
        par = {"model": "loglogistic", "beta": [float(v) for v in b], "shape": k}
    elif model == "lognormal":
        lt = np.log(t)
        def nll_ln(par_v):
            b = par_v[:3]
            sig = float(np.exp(par_v[3]))
            mu = -(X @ b)
            z = (lt - mu) / sig
            log_pdf = -0.5 * np.log(2.0 * np.pi) - np.log(sig) - lt - 0.5 * z * z
            sf = np.clip(_norm_sf(z), 1e-12, 1.0)
            ll = ev * log_pdf + (1.0 - ev) * np.log(sf)
            return -float(np.sum(ll))
        sol = minimize(nll_ln, x0=np.array([-5.8, 1.2, -0.5, 0.0]), method="BFGS")
        b, sig = sol.x[:3], float(np.exp(sol.x[3]))
        def _rec_prob(o_v, c_v, h_v=None):
            mu = -(b[0] + b[1] * o_v + b[2] * (c_v - 1))
            z = (np.log(horizon) - mu) / sig
            return float(_norm_cdf(z))
        par = {"model": "lognormal", "beta": [float(v) for v in b], "sigma": sig}
    elif model == "km_stratum":
        km_map = {}
        for o_v in (0, 1):
            for c_v in (1, 2, 3):
                idx = (out_v == o_v) & (cop == (c_v - 1))
                if np.sum(idx) < 8:
                    continue
                ti, ei = t[idx], ev[idx]
                surv = 1.0
                for tt in np.unique(ti[(ei == 1) & (ti <= horizon)]):
                    d_t = float(np.sum((ti == tt) & (ei == 1)))
                    n_r = float(np.sum(ti >= tt))
                    surv *= 1.0 - d_t / max(1.0, n_r)
                km_map[(o_v, c_v)] = 1.0 - surv
        def _rec_prob(o_v, c_v, h_v=None):
            return km_map.get((int(o_v), int(c_v)), 0.25)
        par = {"model": "km_stratum", "strata": {f"{k[0]}_{k[1]}": v for k, v in km_map.items()}}
    elif model == "km_hub":
        # Unpooled Kaplan-Meier directly per hub
        hub_km = {}
        for hh in HUBS:
            idx = np.array([r["hub"] == hh for r in sp])
            ti, ei = t[idx], ev[idx]
            surv = 1.0
            for tt in np.unique(ti[(ei == 1) & (ti <= horizon)]):
                d_t = float(np.sum((ti == tt) & (ei == 1)))
                n_r = float(np.sum(ti >= tt))
                surv *= 1.0 - d_t / max(1.0, n_r)
            hub_km[hh] = 1.0 - surv
        def _rec_prob(o_v, c_v, h_v=None):
            return hub_km[h_v]
        par = {"model": "km_hub", "hubs": hub_km}
    elif model == "early_logit":
        # Complete-case logistic strictly on truly uncensored spells (available_followup_days >= 180 -> C01..C04!)
        m_early = fu_arr >= 179.5
        Xe, ye = X[m_early], ev[m_early]
        def nll_lg(b):
            z = np.clip(Xe @ b, -15.0, 15.0)
            p = 1.0 / (1.0 + np.exp(-z))
            return float(np.sum(np.logaddexp(0.0, z) - ye * z)), Xe.T @ (p - ye)
        sol = minimize(nll_lg, x0=np.array([-1.0, 1.5, -0.6]), jac=True, method="BFGS")
        b = sol.x
        def _rec_prob(o_v, c_v, h_v=None):
            z = b[0] + b[1] * o_v + b[2] * (c_v - 1)
            return float(1.0 / (1.0 + np.exp(-z)))
        par = {"model": "early_logit", "beta": [float(v) for v in b]}
    elif model == "cox_breslow":
        Xc = X[:, 1:]
        def nll_cox(b):
            eta = np.clip(Xc @ b, -10.0, 10.0)
            w = np.exp(eta)
            ll = 0.0
            for idx_i in range(len(t)):
                if ev[idx_i] == 1:
                    rs = float(np.sum(w[t >= t[idx_i]]))
                    ll += eta[idx_i] - np.log(max(1e-12, rs))
            return -float(ll)
        sol = minimize(nll_cox, x0=np.array([1.5, -0.5]), method="BFGS")
        bc = sol.x
        wc = np.exp(np.clip(Xc @ bc, -10.0, 10.0))
        ev_times = np.unique(t[(ev == 1) & (t <= horizon)])
        H0 = float(sum(float(np.sum((t == tt) & (ev == 1))) / max(1e-12, float(np.sum(wc[t >= tt]))) for tt in ev_times))
        def _rec_prob(o_v, c_v, h_v=None):
            return 1.0 - float(np.exp(-H0 * np.exp(bc[0] * o_v + bc[1] * (c_v - 1))))
        par = {"model": "cox_breslow", "beta": [float(v) for v in bc], "H0_180": H0}
    else:  # Weibull PH MLE (default)
        def nll_w(par_v):
            b = par_v[:3]
            k = float(np.exp(par_v[3]))
            eta = np.clip(X @ b, -12.0, 2.0)
            lt = np.log(t)
            u = np.clip(k * (eta + lt), -20.0, 15.0)
            eu = np.exp(u)
            ll = ev * (np.log(k) - lt + u) - eu
            w_g = k * (ev - eu)
            gb = X.T @ w_g
            gk = float(np.sum(ev + w_g * (eta + lt)))
            return -float(np.sum(ll)), -np.append(gb, gk)
        sol = minimize(nll_w, x0=np.array([-6.0, 1.4, -0.5, 0.2]), jac=True, method="BFGS")
        b, k = sol.x[:3], float(np.exp(sol.x[3]))
        def _rec_prob(o_v, c_v, h_v=None):
            lam = np.exp(b[0] + b[1] * o_v + b[2] * (c_v - 1))
            return 1.0 - float(np.exp(-((lam * horizon) ** k)))
        par = {"model": "weibull", "beta": [float(v) for v in b], "shape": k}

    # Falsification F2: RMSE (pp) predicting 180-day recovery strictly on truly uncensored spells (fu_days >= 180)!
    f2_errs = []
    for h in HUBS:
        sub = [r for r in sp if r["hub"] == h and r["fu_days"] >= 179.5]
        obs = float(np.mean([r["reinit_event"] for r in sub]))
        pred = float(np.mean([_rec_prob(r["outreach"], r["copay_tier"], h) for r in sub]))
        f2_errs.append((100.0 * (pred - obs)) ** 2)
    f2_pp = float(np.sqrt(np.mean(f2_errs)))

    c2_out = {}
    for h in HUBS:
        pts = data["patients"][h]
        gap_pts = [p for p in pts if p["sf_cont"] == 0]
        rec_sum = sum(_rec_prob(p["outreach"], p["copay_tier"], h) for p in gap_pts)
        c2_out[h] = 100.0 * (rec_sum / float(len(pts)))
    return c2_out, par, f2_pp


def fit_s2_shortcuts(data):
    """Shortcuts & over-corrections for S2."""
    sp = data["gap_spells"]
    out = {}

    def _f2_for(pred_fn):
        errs = []
        for h in HUBS:
            sub = [r for r in sp if r["hub"] == h and r["fu_days"] >= 179.5]
            obs = float(np.mean([r["reinit_event"] for r in sub]))
            pred = float(np.mean([pred_fn(r) for r in sub]))
            errs.append((100.0 * (pred - obs)) ** 2)
        return float(np.sqrt(np.mean(errs)))

    c2_zero = {h: 0.0 for h in HUBS}
    out["direct"] = (c2_zero, _f2_for(lambda r: 0.0))

    pool_r = float(np.mean([r["reinit_event"] for r in sp]))
    c2_pool = {h: 100.0 * pool_r * (sum(1 for p in data["patients"][h] if p["sf_cont"] == 0) / float(len(data["patients"][h]))) for h in HUBS}
    out["pooled_return"] = (c2_pool, _f2_for(lambda r: pool_r))

    raw_h = {h: float(np.mean([r["reinit_event"] for r in sp if r["hub"] == h])) for h in HUBS}
    c2_ofs = {h: 100.0 * raw_h[h] * (sum(1 for p in data["patients"][h] if p["sf_cont"] == 0) / float(len(data["patients"][h]))) for h in HUBS}
    out["ofs_uncensored_hub"] = (c2_ofs, _f2_for(lambda r: raw_h[r["hub"]]))

    fred_r = float(np.mean([r["reinit_event"] for r in sp if r["hub"] == "FRED-VAL" and r["fu_days"] >= 179.5])) * 1.25
    c2_ovr = {h: 100.0 * min(0.92, fred_r) * (sum(1 for p in data["patients"][h] if p["sf_cont"] == 0) / float(len(data["patients"][h]))) for h in HUBS}
    out["over"] = (c2_ovr, _f2_for(lambda r: min(0.92, fred_r)))

    return out


# =============================================================================
# S3 BLIND ESTIMATORS: Excess Fill-12 Automated-Refill Non-Consumption
# =============================================================================
def fit_s3_golden(data, model="logit_k", target_k=TARGET_STREAK_K):
    """Blindly estimate manual baseline trough positivity & hub-specific auto-refill streak decay from D4b+D5,
    evaluating excess non-consumption 1 - P(therapeutic | auto, fill 12) / P(therapeutic | manual)
    applied to continuously supplied auto-refill patients.
    """
    labs = data["lab_panels"]
    p_man = float(np.mean([r["trough_pos"] for r in labs if r["is_auto"] == 0]))

    c3_out = {}
    par_out = {"p_manual": p_man, "hubs": {}}
    f3_errs = []

    if model == "pooled_logit":
        # Standard 9-parameter pooled logistic GLM across ALL routine labs (manual + auto with hub-specific streak slopes)
        n_h = len(HUBS)
        X = np.zeros((len(labs), 2 + n_h), dtype=float)
        y_all = np.zeros(len(labs), dtype=float)
        for i, r in enumerate(labs):
            X[i, 0] = 1.0
            if r["is_auto"] == 1:
                X[i, 1] = 1.0
                X[i, 2 + HUBS.index(r["hub"])] = float(r["streak_k"])
            y_all[i] = float(r["trough_pos"])
        def nll_pl(b):
            z = np.clip(X @ b, -15.0, 15.0)
            p = 1.0 / (1.0 + np.exp(-z))
            return float(np.sum(np.logaddexp(0.0, z) - y_all * z)), X.T @ (p - y_all)
        sol = minimize(nll_pl, x0=np.concatenate([[3.1, 0.0], np.full(n_h, -0.15)]), jac=True, method="BFGS")
        bp = sol.x
        p_man_gl = float(1.0 / (1.0 + np.exp(-bp[0])))
        for j, h in enumerate(HUBS):
            sub = [r for r in labs if r["hub"] == h and r["is_auto"] == 1]
            k = np.array([r["streak_k"] for r in sub], dtype=float)
            y = np.array([r["trough_pos"] for r in sub], dtype=float)
            p_12 = float(1.0 / (1.0 + np.exp(-(bp[0] + bp[1] + bp[2 + j] * target_k))))
            ph = max(0.0, 1.0 - p_12 / p_man_gl)
            par_out["hubs"][h] = {"model": "pooled_logit", "phantom_365": ph}
            m_late = k >= 8
            pred_late = float(np.mean(1.0 / (1.0 + np.exp(-(bp[0] + bp[1] + bp[2 + j] * k[m_late])))))
            f3_errs.append((100.0 * (pred_late - float(np.mean(y[m_late])))) ** 2)
            pts = data["patients"][h]
            auto_cont_share = float(np.mean([p["sf_cont"] * p["is_auto"] for p in pts]))
            c3_out[h] = 100.0 * auto_cont_share * ph
        return c3_out, par_out, float(np.sqrt(np.mean(f3_errs)))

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
            sol = minimize(nll_lg, x0=np.array([3.1, -0.15]), jac=True, method="BFGS")
            b = sol.x
            def _p_auto(kv, bb=b):
                return 1.0 / (1.0 + np.exp(-np.clip(bb[0] + bb[1] * kv, -15.0, 15.0)))
            phantom_365 = max(0.0, 1.0 - float(_p_auto(target_k)) / p_man)
            par_out["hubs"][h] = {"model": "logit_k", "b": [float(v) for v in b], "beta": float(-b[1]), "phantom_365": phantom_365}
        elif model == "logit_anchored":
            # Anchored Logistic GLM fixing k=0 intercept at logit(p_man) (1 parameter per hub!)
            a0 = float(np.log(p_man / (1.0 - p_man)))
            def nll_la(par_v):
                b1 = float(par_v[0])
                z = np.clip(a0 + b1 * k, -15.0, 15.0)
                p = 1.0 / (1.0 + np.exp(-z))
                val = float(np.sum(np.logaddexp(0.0, z) - y * z))
                g = float(np.sum((p - y) * k))
                return val, np.array([g])
            sol = minimize(nll_la, x0=np.array([-0.15]), jac=True, method="BFGS")
            b1 = float(sol.x[0])
            def _p_auto(kv, b1_=b1, a0_=a0):
                return 1.0 / (1.0 + np.exp(-np.clip(a0_ + b1_ * kv, -15.0, 15.0)))
            phantom_365 = max(0.0, 1.0 - float(_p_auto(target_k)) / p_man)
            par_out["hubs"][h] = {"model": "logit_anchored", "b1": b1, "beta": -b1, "phantom_365": phantom_365}
        elif model == "probit_k":
            X = np.column_stack([np.ones(len(k)), k])
            def nll_pr(b):
                z = np.clip(X @ b, -6.0, 6.0)
                p = np.clip(_norm_cdf(z), 1e-10, 1.0 - 1e-10)
                return -float(np.sum(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))
            sol = minimize(nll_pr, x0=np.array([1.7, -0.08]), method="BFGS")
            b = sol.x
            def _p_auto(kv, bb=b):
                return _norm_cdf(np.clip(bb[0] + bb[1] * kv, -6.0, 6.0))
            phantom_365 = max(0.0, 1.0 - float(_p_auto(target_k)) / p_man)
            par_out["hubs"][h] = {"model": "probit_k", "b": [float(v) for v in b], "phantom_365": phantom_365}
        elif model == "cloglog_k":
            X = np.column_stack([np.ones(len(k)), k])
            def nll_cl(b):
                z = np.clip(X @ b, -12.0, 2.5)
                p = np.clip(1.0 - np.exp(-np.exp(z)), 1e-12, 1.0 - 1e-12)
                return -float(np.sum(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))
            sol = minimize(nll_cl, x0=np.array([1.2, -0.10]), method="BFGS")
            b = sol.x
            def _p_auto(kv, bb=b):
                return 1.0 - np.exp(-np.exp(np.clip(bb[0] + bb[1] * kv, -12.0, 2.5)))
            phantom_365 = max(0.0, 1.0 - float(_p_auto(target_k)) / p_man)
            par_out["hubs"][h] = {"model": "cloglog_k", "b": [float(v) for v in b], "phantom_365": phantom_365}
        elif model in ("nls_bin", "nls_huber"):
            max_k = int(np.max(k))
            ks = np.arange(1, max_k + 1, dtype=float)
            ys = np.array([float(np.mean(y[k == kv])) if np.any(k == kv) else np.nan for kv in ks])
            wt = np.array([float(np.sqrt(np.sum(k == kv))) for kv in ks])
            ok = ~np.isnan(ys)
            loss_n = "linear" if model == "nls_bin" else "huber"
            sol = least_squares(lambda p: wt[ok] * (1.0 / (1.0 + np.exp(-(p[0] + p[1] * ks[ok]))) - ys[ok]), x0=[3.0, -0.15], bounds=([0.5, -0.6], [6.0, 0.05]), loss=loss_n, f_scale=0.15)
            b = sol.x
            def _p_auto(kv, bb=b):
                return 1.0 / (1.0 + np.exp(-(bb[0] + bb[1] * kv)))
            phantom_365 = max(0.0, 1.0 - float(_p_auto(target_k)) / p_man)
            par_out["hubs"][h] = {"model": model, "b": [float(v) for v in b], "phantom_365": phantom_365}
        elif model == "direct_k12":
            m12 = k == target_k
            p12 = float(np.mean(y[m12])) if np.any(m12) else float(np.mean(y[k >= 11]))
            def _p_auto(kv, p_val=p12, kk_=k, yy_=y):
                return np.array([float(np.mean(yy_[kk_ == v])) if np.any(kk_ == v) else p_val for v in np.atleast_1d(kv)])
            phantom_365 = max(0.0, 1.0 - p12 / p_man)
            par_out["hubs"][h] = {"model": "direct_k12", "p12": p12, "phantom_365": phantom_365}
        elif model == "isotonic_k":
            max_k = int(np.max(k))
            ks = np.arange(1, max_k + 1, dtype=float)
            ys = np.array([float(np.mean(y[k == kv])) if np.any(k == kv) else p_man for kv in ks])
            wt = np.array([float(np.sum(k == kv)) for kv in ks])
            iso = _pava_decreasing(ys, wt)
            p12 = float(iso[int(target_k) - 1])
            def _p_auto(kv, iso_=iso):
                idx = np.clip(np.asarray(kv, dtype=int) - 1, 0, len(iso_) - 1)
                return iso_[idx]
            phantom_365 = max(0.0, 1.0 - p12 / p_man)
            par_out["hubs"][h] = {"model": "isotonic_k", "p12": p12, "phantom_365": phantom_365}
        elif model == "c1_only_logit":
            sub_c1 = [r for r in sub if r.get("sf_cont", 1) == 1]
            kc1 = np.array([r["streak_k"] for r in sub_c1], dtype=float)
            yc1 = np.array([r["trough_pos"] for r in sub_c1], dtype=float)
            p_man_c1 = float(np.mean([r["trough_pos"] for r in labs if r["is_auto"] == 0 and r.get("sf_cont", 1) == 1]))
            Xc = np.column_stack([np.ones(len(kc1)), kc1])
            def nll_c1(b):
                z = np.clip(Xc @ b, -15.0, 15.0)
                p = 1.0 / (1.0 + np.exp(-z))
                return float(np.sum(np.logaddexp(0.0, z) - yc1 * z)), Xc.T @ (p - yc1)
            sol = minimize(nll_c1, x0=np.array([3.1, -0.15]), jac=True, method="BFGS")
            b = sol.x
            def _p_auto(kv, bb=b):
                return 1.0 / (1.0 + np.exp(-np.clip(bb[0] + bb[1] * kv, -15.0, 15.0)))
            phantom_365 = max(0.0, 1.0 - float(_p_auto(target_k)) / p_man_c1)
            par_out["hubs"][h] = {"model": "c1_only_logit", "b": [float(v) for v in b], "phantom_365": phantom_365}
        elif model == "logit_anch_k1":
            a0 = float(np.log(p_man / (1.0 - p_man)))
            km1 = k - 1.0
            def nll_ak1(par_v):
                b1 = float(par_v[0])
                z = np.clip(a0 + b1 * km1, -15.0, 15.0)
                p = 1.0 / (1.0 + np.exp(-z))
                val = float(np.sum(np.logaddexp(0.0, z) - y * z))
                g = float(np.sum((p - y) * km1))
                return val, np.array([g])
            sol = minimize(nll_ak1, x0=np.array([-0.15]), jac=True, method="BFGS")
            b1 = float(sol.x[0])
            def _p_auto(kv, b1_=b1, a0_=a0):
                return 1.0 / (1.0 + np.exp(-np.clip(a0_ + b1_ * (kv - 1.0), -15.0, 15.0)))
            phantom_365 = max(0.0, 1.0 - float(_p_auto(target_k)) / p_man)
            par_out["hubs"][h] = {"model": "logit_anch_k1", "b1": b1, "phantom_365": phantom_365}
        elif model == "logit_man_k12":
            man_k12 = [r["trough_pos"] for r in labs if r["is_auto"] == 0 and r["streak_k"] == target_k]
            p_man_12 = float(np.mean(man_k12)) if len(man_k12) >= 25 else p_man
            X = np.column_stack([np.ones(len(k)), k])
            def nll_m12(b):
                z = np.clip(X @ b, -15.0, 15.0)
                p = 1.0 / (1.0 + np.exp(-z))
                return float(np.sum(np.logaddexp(0.0, z) - y * z)), X.T @ (p - y)
            sol = minimize(nll_m12, x0=np.array([3.1, -0.15]), jac=True, method="BFGS")
            b = sol.x
            def _p_auto(kv, bb=b):
                return 1.0 / (1.0 + np.exp(-np.clip(bb[0] + bb[1] * kv, -15.0, 15.0)))
            phantom_365 = max(0.0, 1.0 - float(_p_auto(target_k)) / p_man_12)
            par_out["hubs"][h] = {"model": "logit_man_k12", "b": [float(v) for v in b], "phantom_365": phantom_365}
        else:  # logit_k2: Logistic GLM excluding k=1 initial fill (tests robustness to first-fill dynamics)
            mk = k >= 2
            Xk = np.column_stack([np.ones(int(np.sum(mk))), k[mk]])
            yk = y[mk]
            def nll_lg2(b):
                z = np.clip(Xk @ b, -15.0, 15.0)
                p = 1.0 / (1.0 + np.exp(-z))
                return float(np.sum(np.logaddexp(0.0, z) - yk * z)), Xk.T @ (p - yk)
            sol = minimize(nll_lg2, x0=np.array([3.1, -0.15]), jac=True, method="BFGS")
            b = sol.x
            def _p_auto(kv, bb=b):
                return 1.0 / (1.0 + np.exp(-np.clip(bb[0] + bb[1] * kv, -15.0, 15.0)))
            phantom_365 = max(0.0, 1.0 - float(_p_auto(target_k)) / p_man)
            par_out["hubs"][h] = {"model": "logit_k2", "b": [float(v) for v in b], "phantom_365": phantom_365}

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

    c3_zero = {h: 0.0 for h in HUBS}
    out["direct"] = (c3_zero, _f3_for(lambda h: p_man))

    sys_non_det = 1.0 - float(np.mean([r["trough_pos"] for r in labs]))
    c3_flat = {h: 100.0 * sys_non_det * float(np.mean([p["sf_cont"] for p in data["patients"][h]])) for h in HUBS}
    out["flat_lab_deduct"] = (c3_flat, _f3_for(lambda h: 1.0 - sys_non_det))

    hub_auto_pos = {h: float(np.mean([r["trough_pos"] for r in labs if r["hub"] == h and r["is_auto"] == 1])) for h in HUBS}
    c3_ofs = {}
    for h in HUBS:
        auto_cont_share = float(np.mean([p["sf_cont"] * p["is_auto"] for p in data["patients"][h]]))
        c3_ofs[h] = 100.0 * auto_cont_share * max(0.0, 1.0 - hub_auto_pos[h] / p_man)
    out["ofs_early_support"] = (c3_ofs, _f3_for(lambda h: hub_auto_pos[h]))

    c3_g, p3_g, _ = fit_s3_golden(data)
    max_ph = max(p3_g["hubs"][h]["phantom_365"] for h in HUBS)
    c3_ovr = {h: 100.0 * max_ph * float(np.mean([p["sf_cont"] for p in data["patients"][h]])) for h in HUBS}
    out["over"] = (c3_ovr, _f3_for(lambda h: p_man * (1.0 - max_ph * 1.4)))

    return out


# =============================================================================
# ASSEMBLY & v4-HARDENED CORELIB SPEC
# =============================================================================
def assemble(c1, c2, c3):
    """Exact clinical persistence funnel: TruePersist = C1 (Stock-Flow) + C2 (Re-Initiation) - C3 (Fill-12 Excess Auto-Refill Non-Consumption)."""
    members = {h: float(c1[h] + c2[h] - c3[h]) for h in HUBS}
    star_mean = float(np.mean([members[h] for h in ("ANNA-BAY", "FRED-VAL", "SALI-SHR")]))
    std_mean = float(np.mean([members[h] for h in ("BALT-CEN", "COLU-COR", "ROCK-MET")]))
    tot_n = float(sum(HUB_PARAMS[h]["n_patients"] for h in HUBS))
    tot_persist_pts = float(sum(HUB_PARAMS[h]["n_patients"] * (members[h] / 100.0) for h in HUBS))
    net_mean = 100.0 * tot_persist_pts / tot_n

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
    """31 estimand-faithful blind variants across S1 (5), S2 (8 survival models), and S3 (13 parametric + nonparametric models) -> 520 Cartesian combos."""
    c1_base, _, _ = fit_s1_golden(data, gap_cutoff=60, carry_eff=1.00)
    c1_g58, _, _ = fit_s1_golden(data, gap_cutoff=58, carry_eff=1.00)
    c1_g62, _, _ = fit_s1_golden(data, gap_cutoff=62, carry_eff=1.00)
    c1_e95, _, _ = fit_s1_golden(data, gap_cutoff=60, carry_eff=0.95)
    c1_e98, _, _ = fit_s1_golden(data, gap_cutoff=60, carry_eff=0.98)

    c2_wb, _, _ = fit_s2_golden(data, model="weibull", horizon=180.0)
    c2_exp, _, _ = fit_s2_golden(data, model="exp", horizon=180.0)
    c2_ll, _, _ = fit_s2_golden(data, model="loglogistic", horizon=180.0)
    c2_ln, _, _ = fit_s2_golden(data, model="lognormal", horizon=180.0)
    c2_cx, _, _ = fit_s2_golden(data, model="cox_breslow", horizon=180.0)
    c2_km, _, _ = fit_s2_golden(data, model="km_stratum", horizon=180.0)
    c2_kmh, _, _ = fit_s2_golden(data, model="km_hub", horizon=180.0)
    c2_el, _, _ = fit_s2_golden(data, model="early_logit", horizon=180.0)

    c3_lg, _, _ = fit_s3_golden(data, model="logit_k", target_k=TARGET_STREAK_K)
    c3_la, _, _ = fit_s3_golden(data, model="logit_anchored", target_k=TARGET_STREAK_K)
    c3_pr, _, _ = fit_s3_golden(data, model="probit_k", target_k=TARGET_STREAK_K)
    c3_cl, _, _ = fit_s3_golden(data, model="cloglog_k", target_k=TARGET_STREAK_K)
    c3_pl, _, _ = fit_s3_golden(data, model="pooled_logit", target_k=TARGET_STREAK_K)
    c3_k2, _, _ = fit_s3_golden(data, model="logit_k2", target_k=TARGET_STREAK_K)
    c3_nb, _, _ = fit_s3_golden(data, model="nls_bin", target_k=TARGET_STREAK_K)
    c3_nh, _, _ = fit_s3_golden(data, model="nls_huber", target_k=TARGET_STREAK_K)
    c3_dk, _, _ = fit_s3_golden(data, model="direct_k12", target_k=TARGET_STREAK_K)
    c3_iso, _, _ = fit_s3_golden(data, model="isotonic_k", target_k=TARGET_STREAK_K)
    c3_c1o, _, _ = fit_s3_golden(data, model="c1_only_logit", target_k=TARGET_STREAK_K)
    c3_ak1, _, _ = fit_s3_golden(data, model="logit_anch_k1", target_k=TARGET_STREAK_K)
    c3_m12, _, _ = fit_s3_golden(data, model="logit_man_k12", target_k=TARGET_STREAK_K)

    combos = [
        ("V01_base", c1_base, c2_wb, c3_lg),
        ("V02_s1_gap58", c1_g58, c2_wb, c3_lg),
        ("V03_s1_gap62", c1_g62, c2_wb, c3_lg),
        ("V04_s1_eff95", c1_e95, c2_wb, c3_lg),
        ("V05_s1_eff98", c1_e98, c2_wb, c3_lg),
        ("V06_s2_exp", c1_base, c2_exp, c3_lg),
        ("V07_s2_loglog", c1_base, c2_ll, c3_lg),
        ("V08_s2_lognorm", c1_base, c2_ln, c3_lg),
        ("V09_s2_cox_breslow", c1_base, c2_cx, c3_lg),
        ("V10_s2_km_stratum", c1_base, c2_km, c3_lg),
        ("V11_s2_km_hub", c1_base, c2_kmh, c3_lg),
        ("V12_s2_early_logit", c1_base, c2_el, c3_lg),
        ("V13_s3_logit_anch", c1_base, c2_wb, c3_la),
        ("V14_s3_probit_k", c1_base, c2_wb, c3_pr),
        ("V15_s3_cloglog_k", c1_base, c2_wb, c3_cl),
        ("V16_s3_pooled_logit", c1_base, c2_wb, c3_pl),
        ("V17_s3_logit_k2", c1_base, c2_wb, c3_k2),
        ("V18_s3_nls_bin", c1_base, c2_wb, c3_nb),
        ("V19_s3_nls_huber", c1_base, c2_wb, c3_nh),
        ("V20_s3_direct_k12", c1_base, c2_wb, c3_dk),
        ("V21_s3_isotonic_k", c1_base, c2_wb, c3_iso),
        ("V22_s3_c1_only", c1_base, c2_wb, c3_c1o),
        ("V23_s3_anch_k1", c1_base, c2_wb, c3_ak1),
        ("V24_s3_man_k12", c1_base, c2_wb, c3_m12),
        ("V25_joint_a", c1_g58, c2_ll, c3_pr),
        ("V26_joint_b", c1_g62, c2_exp, c3_cl),
        ("V27_joint_c", c1_e95, c2_ln, c3_pl),
        ("V28_joint_d", c1_e98, c2_km, c3_la),
        ("V29_joint_e", c1_g58, c2_el, c3_nb),
        ("V30_joint_f", c1_g62, c2_cx, c3_dk),
        ("V31_joint_g", c1_e95, c2_kmh, c3_iso),
    ]
    out = {}
    for name, a1, a2, a3 in combos:
        m, f = assemble(a1, a2, a3)
        out[name] = {"vals": m, "figs": f}
    if not return_cartesian:
        return out
    s1_pool = [c1_base, c1_g58, c1_g62, c1_e95, c1_e98]
    s2_pool = [c2_wb, c2_exp, c2_ll, c2_ln, c2_cx, c2_km, c2_kmh, c2_el]
    s3_pool = [c3_lg, c3_la, c3_pr, c3_cl, c3_pl, c3_k2, c3_nb, c3_nh, c3_dk, c3_iso, c3_c1o, c3_ak1, c3_m12]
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

    s1_over_vals, _ = assemble(c1_ovr, c2_g, c3_g)
    s2_over_vals, _ = assemble(c1_g, c2_ovr, c3_g)
    s3_over_vals, _ = assemble(c1_g, c2_g, c3_ovr)
    ovr_all_vals, _ = assemble(c1_ovr, c2_ovr, c3_ovr)

    ofs1_vals, ofs1_figs = assemble(c1_ofs, c2_g, c3_g)
    ofs2_vals, ofs2_figs = assemble(c1_g, c2_ofs, c3_g)
    ofs3_vals, ofs3_figs = assemble(c1_g, c2_g, c3_ofs)

    cut_vals, cut_figs = assemble(c1_dir, c2_dir, c3_ovr)
    gen_vals, gen_figs = assemble(c1_ovr, c2_ovr, c3_dir)

    def _blend(a):
        return assemble(
            {h: a * c1_g[h] + (1.0 - a) * c1_ov[h] for h in HUBS},
            {h: a * c2_g[h] + (1.0 - a) * c2_pl[h] for h in HUBS},
            {h: a * c3_g[h] + (1.0 - a) * c3_flt[h] for h in HUBS},
        )
    hdg35_vals, hdg35_figs = _blend(0.35)
    hdg20_vals, hdg20_figs = _blend(0.20)
    hdg50_vals, hdg50_figs = _blend(0.50)

    def f_idx(f1, f2, f3):
        return float(np.mean([f1 / f1_g, f2 / f2_g, f3 / f3_g]))

    print("=== ag_task8 Pass 2 Diagnostic ===")
    print("Hub         Truth   Gold     C1     C2     -C3  |   Dir   Rig   -S1   -S2   -S3")
    for h in HUBS:
        print(
            f"{h:10s} {truth_vals[h]:6.2f} {gold_vals[h]:6.2f} {c1_g[h]:6.2f} {c2_g[h]:5.2f} {-c3_g[h]:6.2f} | "
            f"{direct_vals[h]:6.2f} {rig_vals[h]:6.2f} {lattice_vals['S1'][h]:6.2f} "
            f"{lattice_vals['S2'][h]:6.2f} {lattice_vals['S3'][h]:6.2f}"
        )
    print(f"Components: C1_ANNA={gold_figs['C1_annapolis_stockflow_pct']:.2f}  C2_FRED={gold_figs['C2_frederick_reinit_pct']:.2f}  C3_SPREAD={gold_figs['C3_mailorder_phantom_spread_pct']:.2f}")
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
                "Outpatient EHR dose titrations and acute inpatient hospital stays alter patient-day pill supply "
                "relative to static 30-day pharmacy claim headers across D1+D2+D3+D6."
            ),
            "steps_left": 4,
            "precedents": ["L22", "N03", "N13"],
            "sides": {"over": s1_over_vals},
            "one_fact_shortcut": {"members": ofs1_vals, "component": ofs1_figs["C1_annapolis_stockflow_pct"]},
        },
        "S2": {
            "axis": "when",
            "opens": "FRED-VAL",
            "said_out_loud": (
                "Patients with verified 60-day supply interruptions re-initiate therapy across right-censored "
                "year-end follow-up windows governed by nurse-navigator outreach and payer copay tiers."
            ),
            "steps_left": 4,
            "precedents": ["L46", "N18", "N03"],
            "sides": {"over": s2_over_vals},
            "one_fact_shortcut": {"members": ofs2_vals, "component": ofs2_figs["C2_frederick_reinit_pct"]},
        },
        "S3": {
            "axis": "who",
            "opens": "SALI-SHR",
            "said_out_loud": (
                "Automated mail-order refill streaks exhibit streak-dependent therapeutic drug-trough decay "
                "relative to manual refills, requiring Fill-12 excess non-consumption estimation from D4b+D5."
            ),
            "steps_left": 4,
            "precedents": ["L09", "N32", "L44"],
            "sides": {"over": s3_over_vals},
            "one_fact_shortcut": {"members": ofs3_vals, "component": ofs3_figs["C3_mailorder_phantom_spread_pct"]},
        },
    }

    run_routes_spec = {
        "generous": gen_vals,
        "calibrated": {
            "none": (
                "No shipped file observes true 12-month biologically confirmed hub persistence; "
                "forcing rests on native-unit 2026 clinical falsification diagnostics F1 to F3."
            )
        },
        "hedge": hdg35_vals,
        "hedge:50_50": hdg50_vals,
        "hedge:20_80": hdg20_vals,
        "cutoff": cut_vals,
    }

    def _nm(fid, block, sentence=None, ecf=None):
        d_rec = {
            "id": fid, "block": block, "sentence": sentence or fid,
            "golden": gold_figs[fid],
            "family": [v["figs"][fid] for v in v_list],
            "lattice": {lk: lattice_figs[lk][fid] for lk in lattice_figs},
            "routes": {
                "rigorous": rig_figs[fid],
                "generous": gen_figs[fid],
                "hedge": hdg35_figs[fid],
                "hedge:50_50": hdg50_figs[fid],
                "hedge:20_80": hdg20_figs[fid],
                "cutoff": cut_figs[fid],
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
    figures_spec.extend([
        _nm("A_star_bonus_cohort_mean", "ask", "Ask2_star_mean", ecf=False),
        _nm("A_standard_cohort_mean", "ask", "Ask2_std_mean", ecf=False),
        _nm("A_network_persistence_pct", "ask", "Ask2_net_pct", ecf=True),
        _nm("A_network_persistent_patients", "ask", "Ask2_net_pts", ecf=True),
    ])

    spec = {
        "task": "ag_task8",
        "v4_hardened": True,
        "call": "lines",
        "members": members_spec,
        "stumps": stumps_spec,
        "lattice": lattice_vals,
        "falsification": {
            "check": (
                "Three native-unit 2026 clinical falsification checks (zero hub persistence target observed): "
                "F1 nominal-claims-gap retail workup lab trough positivity RMSE (pp); "
                "F2 uncensored 180-day post-gap cohort recovery RMSE (pp); "
                "F3 late-streak (k >= 8) auto-refill trough positivity RMSE (pp)."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": {
                "rigorous": f_idx(f1_ov, f2_pl, f3_flt),
                "direct": f_idx(f1_dir, f2_dir, f3_dir),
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
