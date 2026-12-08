#!/usr/bin/env python3
"""Core mathematical engine and Holistic Audit v6 corelib verification for ag_task10 v3.

Organisation: Mutuelle d'Assurance Industrielle du Rhone (MAIR, Lyon, France, EUR)
Domain: actuarial-science-insurance / reinsurance-capital / opportunity-sizing-decision
Decision: Determine which of seven commercial-industrial underwriting branches should
Switch to Proposed Program in 2027 (Net_Program_Surplus_2027 >= 0.00 EUR M) versus
Retain Existing Treaty (< 0.00 EUR M), where:
  Gross_Program_Benefit_2027(b) = S1_Occurrence_XoL_Recovery(b)
                                + S2_Group_Captive_Credit(b)
                                + S3_IoT_Endorsement_Savings(b)
  Net_Program_Surplus_2027(b)   = Gross_Program_Benefit_2027(b) - Firm_Net_Program_Cost_2027(b)

Three strictly independent raw-operations reinsurance subsystems (zero cross-step coupling):
  - Step 1 (S1, support_effect): Projected 2027 annual expected per-occurrence catastrophe XoL
    layer recovery (EUR 3.50M xs EUR 1.20M per 72-hour industrial-corridor occurrence) from
    timestamped site property claims (no event_id column) and 2019-2027 insured site schedules
    (cluster-level compound event support nonlinearity as 2027 schedules concentrate or disperse
    sites across industrial corridors while holding branch TIV and total site counts nearly flat);
    validated on held-out 2025-2026 shifted-cluster 72h corridor recoveries (F1).
  - Step 2 (S2, inherited_attribute_from_other_unit): Projected 2027 annual expected inuring
    parent-holding-group captive stop-loss credit (EUR M, pro-rata by branch expected working-loss
    share) on disjoint working-layer operational/liability losses (<= 250 kEUR/claim) pooled across
    sister subsidiaries in all seven branches under correlated parent-group annual volatility and
    effective 2027 M&A consolidations/divestitures (with every group's stop-loss attaching above
    its expected annual loss so deterministic mean plug-ins yield zero); validated on held-out
    2025-2026 exposure-stratum settled parent-group captive recoveries (F2).
  - Step 3 (S3, instrument_noncompliance): Projected 2027 annual expected incremental ceded
    machinery-breakdown loss savings (EUR M) from transitioning voluntary IoT telemetry to a
    mandatory renewal endorsement, estimated via 2SLS / Wald IV LATE using randomized regional
    installation-subsidy vouchers under positive risk selection and partial compliance, applied
    strictly to each branch's incremental compliance jump (P_2027 - P_2026); validated on the
    held-out 2025 high-compliance mandatory-prerequisite regional trial wave (F3).
"""
import os
import sys
import numpy as np
from scipy.special import erf
from scipy.stats import gamma as gamma_dist, t as t_dist

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 1097
THRESHOLD_SURPLUS = 0.00  # Switch to Proposed Program iff Net_Program_Surplus_2027 >= 0.00 EUR M

# Per-occurrence catastrophe XoL treaty layer (EUR M per 72-hour industrial-corridor occurrence)
XOL_ATTACH = 1.20
XOL_LIMIT = 3.50

BRANCHES = [
    "LYON-CHIM",
    "MARS-PORT",
    "NANT-NAVA",
    "TOUL-AERO",
    "LILL-TEXT",
    "STRAS-MACH",
    "GREN-ELEC",
]

# Legacy Q1-2024 underwriting branch codes (MR-B1..MR-B7; never -R1!)
BRANCH_META = {
    "LYON-CHIM": dict(
        name="Lyon Chemical & Refining Corridor",
        city="Lyon",
        region="Auvergne-Rhone-Alpes",
        legacy="MR-B1",
        firm_cost_2027=9.80,
        s1_mean_tiv_site=1.42,
        s3_tiv_2027=132.0,
        s3_p2026=0.58,
        s3_p2027=0.94,
    ),
    "MARS-PORT": dict(
        name="Marseille-Fos Petrochemical & Port",
        city="Marseille",
        region="Provence-Alpes-Cote d'Azur",
        legacy="MR-B2",
        firm_cost_2027=9.25,
        s1_mean_tiv_site=1.39,
        s3_tiv_2027=126.0,
        s3_p2026=0.58,
        s3_p2027=0.94,
    ),
    "NANT-NAVA": dict(
        name="Nantes-Saint-Nazaire Naval & Marine",
        city="Nantes",
        region="Pays de la Loire",
        legacy="MR-B3",
        firm_cost_2027=4.65,
        s1_mean_tiv_site=1.34,
        s3_tiv_2027=138.0,
        s3_p2026=0.57,
        s3_p2027=0.94,
    ),
    "TOUL-AERO": dict(
        name="Toulouse Aerospace & Propulsion",
        city="Toulouse",
        region="Occitanie",
        legacy="MR-B4",
        firm_cost_2027=9.15,
        s1_mean_tiv_site=1.36,
        s3_tiv_2027=335.0,
        s3_p2026=0.22,
        s3_p2027=0.94,
    ),
    "LILL-TEXT": dict(
        name="Lille Nord Industrial & Logistics",
        city="Lille",
        region="Hauts-de-France",
        legacy="MR-B5",
        firm_cost_2027=7.15,
        s1_mean_tiv_site=1.38,
        s3_tiv_2027=128.0,
        s3_p2026=0.58,
        s3_p2027=0.94,
    ),
    "STRAS-MACH": dict(
        name="Strasbourg Rhine Heavy Machinery",
        city="Strasbourg",
        region="Grand Est",
        legacy="MR-B6",
        firm_cost_2027=6.95,
        s1_mean_tiv_site=1.35,
        s3_tiv_2027=130.0,
        s3_p2026=0.58,
        s3_p2027=0.94,
    ),
    "GREN-ELEC": dict(
        name="Grenoble Microelectronics & Precision",
        city="Grenoble",
        region="Auvergne-Rhone-Alpes",
        legacy="MR-B7",
        firm_cost_2027=9.75,
        s1_mean_tiv_site=1.35,
        s3_tiv_2027=320.0,
        s3_p2026=0.78,
        s3_p2027=0.94,
    ),
}

# Realistic non-round actuarial physics parameters
S1_TRUE = dict(
    corridor_lambda=3.45,       # expected severe weather / grid corridor events per active cluster-year
    site_hit_prob=0.66,         # probability a site in cluster k sustains damage during a corridor event
    sev_ratio_mean=0.172,       # mean site claim as fraction of site TIV when struck
    sev_log_sigma=0.58,         # realistic site claim Lognormal dispersion (CV ~ 0.63)
    routine_site_lambda=0.42,   # independent minor single-site claims per site-year
    routine_sev_mean=0.048,     # minor single-site claim mean (EUR M, ~48 kEUR)
    routine_log_sigma=0.52,
    year_frailty_sd=0.10,       # realistic macro-weather year dispersion across 2019-2026
)

S2_TRUE = dict(
    base_work_rate=0.0325,      # expected annual working-layer loss (EUR M) per EUR M revenue-exposure
    group_log_sigma=0.56,       # shared parent-group annual log-shock volatility (CV ~ 0.61)
    sub_log_sigma=0.24,         # idiosyncratic subsidiary annual noise
    claim_mean_keur=34.5,       # average working-layer claim size (kEUR, capped at 250 kEUR)
    claim_log_sigma=0.68,       # realistic working-layer claim severity dispersion
)

S3_TRUE = dict(
    base_mb_rate=0.0640,        # untreated baseline ceded machinery-breakdown loss per EUR M machinery TIV
    true_late_rate=-0.0252,     # true causal reduction (-39.4% of baseline rate -> -0.0252 EUR M per 1M TIV)
    selection_slope=0.0235,     # strong unobserved hazard U_p -> voluntary adoption masks ~93% of true LATE!
    u_sd=1.0,
    plant_log_sigma=0.54,       # realistic plant-quarter breakdown volatility (zero r >= 0.99!)
)


def _norm_cdf(x):
    return 0.5 * (1.0 + erf(np.asarray(x, dtype=float) / np.sqrt(2.0)))


def lognormal_stoploss(mean_val, log_sigma, attach, limit):
    """Exact analytical E[min(max(Y - attach, 0), limit)] for Y ~ LogNormal(mu_ln, log_sigma)."""
    if mean_val <= 1e-12 or limit <= 1e-12:
        return 0.0
    if log_sigma <= 1e-9:
        return float(min(max(mean_val - attach, 0.0), limit))
    mu_ln = np.log(mean_val) - 0.5 * log_sigma ** 2

    def e_excess(d):
        if d <= 1e-12:
            return float(mean_val)
        d1 = (mu_ln + log_sigma ** 2 - np.log(d)) / log_sigma
        d2 = d1 - log_sigma
        return float(mean_val * _norm_cdf(d1) - d * _norm_cdf(d2))

    return max(0.0, e_excess(attach) - e_excess(attach + limit))


def gamma_stoploss(mean_val, cv, attach, limit):
    """Exact analytical E[min(max(Y - attach, 0), limit)] for Y ~ Gamma(k, theta)."""
    if mean_val <= 1e-12 or limit <= 1e-12:
        return 0.0
    if cv <= 1e-9:
        return float(min(max(mean_val - attach, 0.0), limit))
    k = 1.0 / (cv ** 2)
    theta = mean_val / k

    def e_excess(d):
        if d <= 1e-12:
            return float(mean_val)
        return float(mean_val * gamma_dist.sf(d, a=k + 1.0, scale=theta) - d * gamma_dist.sf(d, a=k, scale=theta))

    return max(0.0, e_excess(attach) - e_excess(attach + limit))


# =============================================================================
# STEP 1: 72-HOUR INDUSTRIAL-CORRIDOR OCCURRENCE XoL SUPPORT (support_effect)
# =============================================================================

def _build_s1_world(rng):
    """Simulate 2019-2026 insured site schedules, 72h corridor events, and 2027 schedules."""
    years_hist = list(range(2019, 2027))
    # Key design property:
    # - LYON-CHIM and MARS-PORT keep NEARLY IDENTICAL total branch site count (42 / 40 sites) and TIV
    #   from 2019-2026 into 2027, shifting out of dispersed 2-site clusters into two dense 16-17 site parks!
    # - LILL-TEXT keeps NEARLY IDENTICAL total branch site count (40 sites) and TIV from 2019-2026 into 2027,
    #   divesting two dense 16/15-site textile parks into 20 dispersed 2-site locations!
    # - NANT/TOUL/STRAS/GREN include clean 2025-2026 shifted clusters (2 <-> 13) for held-out F1 validation,
    #   then sit at steady moderate dispersed layouts in 2027!
    hist_specs = {
        "LYON-CHIM": [
            # 2019-2026: 42 dispersed sites (max 3 per cluster -> LOW historical 72h XoL ~ 0.3M!)
            # 2027: 42 sites concentrated into two dense Rhone parks (17 + 16) + dispersed -> XoL surges to ~9.8M!
            (3, 3, 17), (3, 3, 16), (3, 3, 3), (3, 3, 2), (2, 2, 2), (2, 2, 1), (2, 2, 1),
            (2, 2, 0), (2, 2, 0), (2, 2, 0), (2, 2, 0), (2, 2, 0), (2, 2, 0),
            (2, 2, 0), (2, 2, 0), (2, 2, 0), (2, 2, 0), (2, 2, 0), (2, 2, 0),
        ],
        "MARS-PORT": [
            # 2019-2026: 40 dispersed sites (max 3 per cluster -> LOW historical 72h XoL!)
            # 2027: 40 sites concentrated into two dense Fos port parks (16 + 15) + dispersed -> XoL surges to ~9.1M!
            (3, 3, 16), (3, 3, 15), (3, 3, 3), (3, 3, 2), (2, 2, 2), (2, 2, 1), (2, 2, 1),
            (2, 2, 0), (2, 2, 0), (2, 2, 0), (2, 2, 0), (2, 2, 0), (2, 2, 0),
            (2, 2, 0), (2, 2, 0), (2, 2, 0), (2, 2, 0), (2, 2, 0),
        ],
        "NANT-NAVA": [
            # 2025-2026 shifted F1 validation clusters (2->13 and 13->2), steady moderate 2027 (7, 5, 4, ...)
            (2, 13, 7), (13, 2, 5), (4, 4, 4), (3, 3, 3), (2, 2, 2), (2, 2, 2), (2, 2, 2), (1, 1, 1),
        ],
        "TOUL-AERO": [
            (2, 13, 7), (13, 2, 5), (4, 4, 4), (3, 3, 3), (2, 2, 2), (2, 2, 2), (2, 2, 2), (1, 1, 1),
        ],
        "LILL-TEXT": [
            # 2019-2026: 40 sites with two dense parks (16 + 15 -> HIGH historical 72h XoL ~ 6.1M!)
            # 2027: 40 sites dispersed across twenty 2-site facilities -> XoL plunges to ~0.07M!
            (16, 16, 2), (15, 15, 2), (3, 3, 2), (2, 2, 2), (2, 2, 2), (1, 1, 2), (1, 1, 2),
            (0, 0, 2), (0, 0, 2), (0, 0, 2), (0, 0, 2), (0, 0, 2), (0, 0, 2),
            (0, 0, 2), (0, 0, 2), (0, 0, 2), (0, 0, 2), (0, 0, 2), (0, 0, 2), (0, 0, 2),
        ],
        "STRAS-MACH": [
            (2, 13, 7), (13, 2, 5), (4, 4, 4), (3, 3, 3), (2, 2, 2), (2, 2, 2), (2, 2, 2), (1, 1, 1),
        ],
        "GREN-ELEC": [
            (2, 13, 7), (13, 2, 5), (4, 4, 4), (3, 3, 3), (2, 2, 2), (2, 2, 2), (2, 2, 2), (1, 1, 1),
        ],
    }

    clusters = []
    cluster_meta = {}
    sites_by_year = {yr: [] for yr in years_hist + [2027]}
    site_counter = 1

    for b in BRANCHES:
        b_tiv_mean = BRANCH_META[b]["s1_mean_tiv_site"]
        for c_idx, (n_early, n_late, n_2027) in enumerate(hist_specs[b], start=1):
            cid = f"{b[:4]}-Z{c_idx:02d}"
            lam_k = S1_TRUE["corridor_lambda"] * float(rng.lognormal(0.0, 0.08))
            cluster_meta[cid] = dict(branch=b, cluster_id=cid, lam=lam_k, n_early=n_early, n_late=n_late, n_2027=n_2027)
            clusters.append(cid)

            max_n = max(n_early, n_late, n_2027)
            pool_sites = []
            for _ in range(max_n):
                sid = f"SITE-{site_counter:04d}"
                site_counter += 1
                tiv = round(float(b_tiv_mean * rng.lognormal(-0.02, 0.21)), 3)
                tiv = float(np.clip(tiv, 0.65, 2.85))
                pool_sites.append((sid, tiv))

            for yr in years_hist + [2027]:
                n_act = n_early if yr <= 2023 else (n_late if yr <= 2026 else n_2027)
                for sid, tiv in pool_sites[:n_act]:
                    sites_by_year[yr].append(dict(
                        year=yr, branch=b, cluster_id=cid, site_id=sid, tiv_eur_m=tiv,
                    ))

    corridor_events = []
    site_claims = []
    sig_sev = S1_TRUE["sev_log_sigma"]
    mu_sev_shift = np.log(S1_TRUE["sev_ratio_mean"]) - 0.5 * sig_sev ** 2
    sig_rout = S1_TRUE["routine_log_sigma"]
    mu_rout_shift = np.log(S1_TRUE["routine_sev_mean"]) - 0.5 * sig_rout ** 2

    active_map = {}
    for yr in years_hist + [2027]:
        for row in sites_by_year[yr]:
            active_map.setdefault((yr, row["cluster_id"]), []).append(row)

    for yr in years_hist:
        for cid in clusters:
            act_sites = active_map.get((yr, cid), [])
            if not act_sites:
                continue
            b = cluster_meta[cid]["branch"]
            # Authentic regional cluster-year Gamma-Poisson overdispersion (CV ~ 16%)
            cl_frailty = float(rng.lognormal(-0.5 * 0.16 ** 2, 0.16))
            lam_eff = cluster_meta[cid]["lam"] * cl_frailty
            n_ev = min(int(rng.poisson(lam_eff)), 14)

            ev_hours = []
            if n_ev > 0:
                slack = max(100.0, 8400.0 - n_ev * 380.0)
                cuts = np.sort(rng.uniform(0.0, slack, size=n_ev))
                ev_hours = [120.0 + cuts[i] + i * 380.0 for i in range(n_ev)]

            for h0 in ev_hours:
                hits = rng.random(len(act_sites)) < S1_TRUE["site_hit_prob"]
                if not np.any(hits):
                    continue
                ev_loss = 0.0
                n_hit = 0
                for s_row, is_hit in zip(act_sites, hits):
                    if not is_hit:
                        continue
                    offset_h = float(rng.uniform(0.0, 34.0))
                    ratio = float(rng.lognormal(mu_sev_shift, sig_sev))
                    amt = round(float(s_row["tiv_eur_m"] * ratio), 5)
                    ev_loss += amt
                    n_hit += 1
                    site_claims.append(dict(
                        year=yr, branch=b, cluster_id=cid, site_id=s_row["site_id"],
                        tiv_eur_m=s_row["tiv_eur_m"], hour_of_year=h0 + offset_h,
                        gross_claim_eur_m=amt, is_corridor=1,
                    ))
                xol_rec = min(max(ev_loss - XOL_ATTACH, 0.0), XOL_LIMIT)
                corridor_events.append(dict(
                    year=yr, branch=b, cluster_id=cid, n_sites=len(act_sites),
                    cluster_tiv=sum(r["tiv_eur_m"] for r in act_sites),
                    n_hit=n_hit, ev_loss=ev_loss, xol_rec=xol_rec,
                ))

            for s_row in act_sites:
                n_r = int(rng.poisson(S1_TRUE["routine_site_lambda"]))
                for _ in range(n_r):
                    hr = float(rng.uniform(24.0, 8720.0))
                    if any(abs(hr - h0) < 100.0 for h0 in ev_hours):
                        continue
                    amt = min(round(float(rng.lognormal(mu_rout_shift, sig_rout)), 5), 0.35)
                    site_claims.append(dict(
                        year=yr, branch=b, cluster_id=cid, site_id=s_row["site_id"],
                        tiv_eur_m=s_row["tiv_eur_m"], hour_of_year=hr,
                        gross_claim_eur_m=amt, is_corridor=0,
                    ))

    rng_tr = np.random.default_rng(SEED + 9101)
    n_sim_tr = 45000
    s1_truth_2027 = {b: 0.0 for b in BRANCHES}
    for cid in clusters:
        act_2027 = active_map.get((2027, cid), [])
        if not act_2027:
            continue
        b = cluster_meta[cid]["branch"]
        tivs = np.array([r["tiv_eur_m"] for r in act_2027], dtype=float)
        hits_m = rng_tr.random((n_sim_tr, len(tivs))) < S1_TRUE["site_hit_prob"]
        sevs_m = rng_tr.lognormal(mu_sev_shift, sig_sev, size=(n_sim_tr, len(tivs)))
        ev_losses = np.sum(hits_m * sevs_m * tivs[None, :], axis=1)
        mean_rec_per_ev = float(np.mean(np.clip(ev_losses - XOL_ATTACH, 0.0, XOL_LIMIT)))
        s1_truth_2027[b] += cluster_meta[cid]["lam"] * mean_rec_per_ev

    return dict(
        clusters=clusters,
        cluster_meta=cluster_meta,
        sites_by_year=sites_by_year,
        active_map=active_map,
        site_claims=site_claims,
        corridor_events=corridor_events,
        s1_truth_2027=s1_truth_2027,
    )


def _group_claims_72h(claims, window_hours=72.0):
    """Blindly cluster raw timestamped site claims by (year, cluster_id) using a 72-hour hours clause."""
    by_cy = {}
    for row in claims:
        by_cy.setdefault((row["year"], row["branch"], row["cluster_id"]), []).append(row)

    occurrences = []
    for (yr, b, cid), rows in by_cy.items():
        rows_sorted = sorted(rows, key=lambda r: r["hour_of_year"])
        i, n = 0, len(rows_sorted)
        while i < n:
            start_h = rows_sorted[i]["hour_of_year"]
            j = i + 1
            while j < n and (rows_sorted[j]["hour_of_year"] - start_h) <= window_hours:
                j += 1
            grp = rows_sorted[i:j]
            tot_loss = sum(r["gross_claim_eur_m"] for r in grp)
            occurrences.append(dict(
                year=yr, branch=b, cluster_id=cid,
                n_claims=len(grp), n_sites_hit=len({r["site_id"] for r in grp}),
                occ_loss=tot_loss,
                xol_rec=min(max(tot_loss - XOL_ATTACH, 0.0), XOL_LIMIT),
                claims=grp,
            ))
            i = j
    return occurrences


def fit_s1_blind(s1_world, mode="golden", train_years=None):
    """Strictly blind Step 1 estimation using ONLY site_claims + sites_by_year."""
    if train_years is None:
        train_years = list(range(2019, 2027))
    if mode == "recent_5y":
        train_years = [y for y in train_years if y >= 2022]

    win_h = 48.0 if mode == "window_48h" else (96.0 if mode == "window_96h" else 72.0)
    sub_claims = [r for r in s1_world["site_claims"] if r["year"] in train_years]
    occs = _group_claims_72h(sub_claims, window_hours=win_h)

    active_map = s1_world["active_map"]
    n_active_lookup = {(yr, cid): len(rows) for (yr, cid), rows in active_map.items()}
    multi_occs = []
    sev_ratios = []
    for o in occs:
        n_act = n_active_lookup.get((o["year"], o["cluster_id"]), 0)
        if o["n_sites_hit"] >= 2 and n_act >= 2:
            multi_occs.append(dict(o, n_act=n_act))
            for cl in o["claims"]:
                sev_ratios.append(cl["gross_claim_eur_m"] / max(cl["tiv_eur_m"], 1e-6))

    sev_ratios = np.asarray(sev_ratios, dtype=float)
    n_arr = np.array([o["n_act"] for o in multi_occs if o["n_act"] >= 4], dtype=float)
    k_arr = np.array([o["n_sites_hit"] for o in multi_occs if o["n_act"] >= 4], dtype=float)

    def _neg_ll_p(p):
        p_ge2 = np.maximum(1.0 - (1.0 - p) ** n_arr - n_arr * p * (1.0 - p) ** (n_arr - 1.0), 1e-12)
        return -float(np.sum(k_arr * np.log(p) + (n_arr - k_arr) * np.log(1.0 - p) - np.log(p_ge2)))

    p_grid = np.linspace(0.30, 0.90, 241)
    p_hat = float(p_grid[int(np.argmin([_neg_ll_p(p) for p in p_grid]))])

    denom_cy, obs_multi_cy = 0.0, 0.0
    cluster_denom, cluster_obs = {}, {}
    for yr in train_years:
        for cid in s1_world["clusters"]:
            n_act = n_active_lookup.get((yr, cid), 0)
            if n_act >= 3:
                p_ge2 = 1.0 - (1.0 - p_hat) ** n_act - n_act * p_hat * (1.0 - p_hat) ** (n_act - 1.0)
                denom_cy += p_ge2
                cluster_denom[cid] = cluster_denom.get(cid, 0.0) + p_ge2
    for o in multi_occs:
        if o["n_act"] >= 3:
            obs_multi_cy += 1.0
            cluster_obs[o["cluster_id"]] = cluster_obs.get(o["cluster_id"], 0.0) + 1.0
    lam_pool = obs_multi_cy / max(denom_cy, 1e-9)

    log_sr = np.log(np.maximum(sev_ratios, 1e-6))
    mu_ln_hat = float(np.mean(log_sr))
    sig_ln_hat = float(np.std(log_sr, ddof=1))
    sr_mean_hat = float(np.mean(sev_ratios))
    sr_var_hat = float(np.var(sev_ratios, ddof=1))

    if mode in ("direct_cluster_tiv_curve", "analytic_gamma_compound"):
        out = {b: 0.0 for b in BRANCHES}
        for cid in s1_world["clusters"]:
            act_2027 = active_map.get((2027, cid), [])
            if not act_2027:
                continue
            b = s1_world["cluster_meta"][cid]["branch"]
            tivs = np.array([r["tiv_eur_m"] for r in act_2027], dtype=float)
            mean_ev = p_hat * sr_mean_hat * float(np.sum(tivs))
            var_single = p_hat * (sr_var_hat + (1.0 - p_hat) * sr_mean_hat ** 2)
            var_ev = var_single * float(np.sum(tivs ** 2))
            cv_ev = np.sqrt(max(var_ev, 1e-12)) / max(mean_ev, 1e-12)
            if mode == "analytic_gamma_compound":
                rec_ev = gamma_stoploss(mean_ev, cv_ev, XOL_ATTACH, XOL_LIMIT)
            else:
                sig_ev = np.sqrt(np.log(1.0 + cv_ev ** 2))
                rec_ev = lognormal_stoploss(mean_ev, sig_ev, XOL_ATTACH, XOL_LIMIT)
            out[b] += lam_pool * rec_ev
        return out

    rng_mc = np.random.default_rng(SEED + 2027)
    n_mc = 25000
    out = {b: 0.0 for b in BRANCHES}
    for cid in s1_world["clusters"]:
        act_2027 = active_map.get((2027, cid), [])
        if not act_2027:
            continue
        b = s1_world["cluster_meta"][cid]["branch"]
        tivs = np.array([r["tiv_eur_m"] for r in act_2027], dtype=float)
        n_s = len(tivs)
        if mode == "eb_cluster_lambda":
            lam_c = (cluster_obs.get(cid, 0.0) + 8.0 * lam_pool) / (cluster_denom.get(cid, 0.0) + 8.0)
        else:
            lam_c = lam_pool

        hits = rng_mc.random((n_mc, n_s)) < p_hat
        if mode == "emp_bootstrap":
            ratios = sev_ratios[rng_mc.integers(0, len(sev_ratios), size=(n_mc, n_s))]
        elif mode == "gamma_mc":
            k_g = (sr_mean_hat ** 2) / max(sr_var_hat, 1e-12)
            th_g = sr_var_hat / max(sr_mean_hat, 1e-12)
            ratios = rng_mc.gamma(k_g, th_g, size=(n_mc, n_s))
        else:
            ratios = rng_mc.lognormal(mu_ln_hat, sig_ln_hat, size=(n_mc, n_s))

        ev_losses = np.sum(hits * ratios * tivs[None, :], axis=1)
        out[b] += lam_c * float(np.mean(np.clip(ev_losses - XOL_ATTACH, 0.0, XOL_LIMIT)))
    return out


def compute_s1_shortcuts(s1_world):
    """Compute realistic failed routes for Step 1: direct, rigorous, ofs, cutoff, over."""
    occs = _group_claims_72h(s1_world["site_claims"], window_hours=72.0)
    years_all = list(range(2019, 2027))
    tiv_hist = {b: 0.0 for b in BRANCHES}
    tiv_2526 = {b: 0.0 for b in BRANCHES}
    tiv_2027 = {b: sum(r["tiv_eur_m"] for r in s1_world["sites_by_year"][2027] if r["branch"] == b) for b in BRANCHES}
    sites_2027 = {b: sum(1 for r in s1_world["sites_by_year"][2027] if r["branch"] == b) for b in BRANCHES}

    for yr in years_all:
        for r in s1_world["sites_by_year"][yr]:
            tiv_hist[r["branch"]] += r["tiv_eur_m"]
            if yr >= 2025:
                tiv_2526[r["branch"]] += r["tiv_eur_m"]

    single_rec_hist = {b: 0.0 for b in BRANCHES}
    for cl in s1_world["site_claims"]:
        single_rec_hist[cl["branch"]] += min(max(cl["gross_claim_eur_m"] - XOL_ATTACH, 0.0), XOL_LIMIT)
    single_claim = {b: (single_rec_hist[b] / max(tiv_hist[b], 1e-6)) * tiv_2027[b] for b in BRANCHES}

    xol_hist = {b: 0.0 for b in BRANCHES}
    xol_2426 = {b: 0.0 for b in BRANCHES}
    xol_2526 = {b: 0.0 for b in BRANCHES}
    for o in occs:
        xol_hist[o["branch"]] += o["xol_rec"]
        if o["year"] >= 2024:
            xol_2426[o["branch"]] += o["xol_rec"]
        if o["year"] >= 2025:
            xol_2526[o["branch"]] += o["xol_rec"]
    # direct: trailing 3-year (2024-2026) realized annual 72h XoL recovery carried flat into 2027
    direct = {b: xol_2426[b] / 3.0 for b in BRANCHES}
    # rigorous: full 2019-2026 72h XoL rate per EUR M TIV scaled linearly by 2027 branch TIV
    rigorous = {b: (xol_hist[b] / max(tiv_hist[b], 1e-6)) * tiv_2027[b] for b in BRANCHES}
    cutoff = {b: (xol_2526[b] / max(tiv_2526[b], 1e-6)) * tiv_2027[b] for b in BRANCHES}

    # ofs (one-fact shortcut): branch-level linear regression of annual 72h XoL on total branch site count
    # (blind to cluster concentration vs dispersion when total branch site count stays flat!)
    X_by, y_by = [], []
    for yr in years_all:
        for b in BRANCHES:
            n_b = sum(1 for r in s1_world["sites_by_year"][yr] if r["branch"] == b)
            rec_b = sum(o["xol_rec"] for o in occs if o["year"] == yr and o["branch"] == b)
            X_by.append([1.0, float(n_b)])
            y_by.append(float(rec_b))
    coef_ofs, *_ = np.linalg.lstsq(np.asarray(X_by), np.asarray(y_by), rcond=None)
    ofs = {b: max(0.0, float(coef_ofs[0] + coef_ofs[1] * sites_2027[b])) for b in BRANCHES}

    # over: applies the highest dense-park recovery rate (LILL-TEXT 2019-2026) uniformly to every branch's 2027 TIV
    dense_rate = xol_hist["LILL-TEXT"] / max(tiv_hist["LILL-TEXT"], 1e-6)
    over = {b: dense_rate * tiv_2027[b] for b in BRANCHES}

    return dict(direct=direct, rigorous=rigorous, ofs=ofs, cutoff=cutoff, over=over, single_claim=single_claim)


# =============================================================================
# STEP 2: INURING PARENT-GROUP CAPTIVE STOP-LOSS (inherited_attribute_from_other_unit)
# =============================================================================

def _build_s2_world(rng):
    """Simulate 24 parent holding groups across 7 branches, 2019-2026 working losses, and 2027 M&A.
    Crucially, EVERY parent group's captive stop-loss attaches at 108%-120% of expected annual loss
    (realistic actuarial stop-loss design!), so deterministic mean plug-ins (ofs_S2) yield 0.00 EUR M
    while correlated parent-group annual volatility drives substantial stochastic captive credits."""
    years_hist = list(range(2019, 2027))

    # 24 corporate holding groups (192 group-years across 2019-2026 for rock-solid blind vol estimation!):
    #   GRP-01..GRP-04: Large pan-French groups acquiring NANT-NAVA subsidiaries effective 2027!
    #                   In 2027: E[Y_g] ~ 15.8M vs attach 17.2M -> deterministic = 0.00, stochastic ~ 2.95M each!
    #                   NANT-NAVA (~54% share across 4 groups) earns ~6.35M in 2027!
    #   GRP-05..GRP-07: Large pan-French groups divesting STRAS-MACH subsidiaries effective 2027!
    #                   In 2019-2026: E[Y_g] ~ 15.6M vs attach 17.0M -> STRAS-MACH earned ~4.5M/yr historically!
    #                   In 2027: STRAS-MACH divests into GRP-19..24 (tiny standalone ~3.2M vs 12.0M -> ~0.01M each)!
    #   GRP-08..GRP-10: Multi-branch groups consolidating in 2025 (held-out F2 validation!) & steady into 2027
    #   GRP-11..GRP-14: Steady moderate multi-branch groups (give steady ~1.1-1.9M credits across all branches,
    #                   including STRAS-MACH's ~1.35M 2027 credit from its retained sister groups!)
    #   GRP-15..GRP-18: Pre-2027 standalone groups holding NANT-NAVA subsidiaries prior to 2027 acquisition
    #   GRP-19..GRP-24: Post-2027 standalone mid-cap groups receiving divested STRAS-MACH subsidiaries
    group_terms = {
        "GRP-01": dict(name="Groupe Atlantique Chimie & Marine SA", attach=17.2, limit=22.0),
        "GRP-02": dict(name="Holding Rhone-Loire Industrie SA", attach=17.2, limit=22.0),
        "GRP-03": dict(name="Compagnie Francaise des Chantiers SA", attach=17.0, limit=22.0),
        "GRP-04": dict(name="Consortium Maritime & Procedes SA", attach=17.0, limit=22.0),
        "GRP-05": dict(name="Groupe Rhin-Alsace Mecanique SA", attach=17.0, limit=22.0),
        "GRP-06": dict(name="Consortium Est-Industrie Holding SA", attach=16.8, limit=22.0),
        "GRP-07": dict(name="Societe Moselle-Rhin Equipements SA", attach=16.8, limit=22.0),
        "GRP-08": dict(name="Societe Industrielle Occitanie-Nord SA", attach=16.2, limit=20.0),
        "GRP-09": dict(name="Groupe Mediterranee Procedes SA", attach=16.0, limit=20.0),
        "GRP-10": dict(name="Union Industrielle Flandres-Rhone SA", attach=15.8, limit=20.0),
        "GRP-11": dict(name="Holding Lyonnais Ingenierie SA", attach=15.2, limit=18.0),
        "GRP-12": dict(name="Groupe Dauphine Composants SA", attach=15.0, limit=18.0),
        "GRP-13": dict(name="Compagnie Alpine Systemes SA", attach=15.0, limit=18.0),
        "GRP-14": dict(name="Societe Grand-Est Automatismes SA", attach=14.8, limit=18.0),
        "GRP-15": dict(name="Nantes Coques & Chaudronnerie SAS", attach=22.0, limit=12.0),
        "GRP-16": dict(name="Saint-Nazaire Propulsion Marine SAS", attach=22.0, limit=12.0),
        "GRP-17": dict(name="Loire Construction Navale SAS", attach=22.0, limit=12.0),
        "GRP-18": dict(name="Armorique Usinage Naval SAS", attach=22.0, limit=12.0),
        "GRP-19": dict(name="Alsace Machines-Outils Independant SAS", attach=13.5, limit=12.0),
        "GRP-20": dict(name="Strasbourg Fonderie Precision SAS", attach=13.5, limit=12.0),
        "GRP-21": dict(name="Bas-Rhin Turbines & Engrenages SAS", attach=13.5, limit=12.0),
        "GRP-22": dict(name="Vosges Mecanique Lourde SAS", attach=13.5, limit=12.0),
        "GRP-23": dict(name="Mulhouse Usinage Industriel SAS", attach=13.5, limit=12.0),
        "GRP-24": dict(name="Colmar Transmission Mecanique SAS", attach=13.5, limit=12.0),
        "GRP-25": dict(name="Groupe Rhone-Garonne Energie SA", attach=16.2, limit=20.0),
        "GRP-26": dict(name="Compagnie Nord-Provence Materiaux SA", attach=16.0, limit=20.0),
        "GRP-27": dict(name="Holding Isere-Loire Industrie SA", attach=15.8, limit=20.0),
        "GRP-28": dict(name="Societe Aquitaine-Rhone Equipements SA", attach=15.6, limit=18.0),
        "GRP-29": dict(name="Groupe Forez-Savoie Metallurgie SA", attach=14.6, limit=16.0),
        "GRP-30": dict(name="Union Picardie-Alsace Procedes SA", attach=14.6, limit=16.0),
        "GRP-31": dict(name="Consortium Provence-Languedoc SA", attach=14.4, limit=16.0),
        "GRP-32": dict(name="Societe Loire-Bretagne Plasturgie SA", attach=14.4, limit=16.0),
        "GRP-33": dict(name="Holding Bourgogne-Rhone Chimie SA", attach=14.2, limit=16.0),
        "GRP-34": dict(name="Groupe Auvergne-Cevennes Composants SA", attach=14.2, limit=16.0),
    }

    # Note: 2027 exposure = exp_2019 * 1.015^8 = exp_2019 * 1.1265; expected loss = exp * 0.0325
    # So 100 EUR M of 2019 exposure -> 112.65 EUR M in 2027 -> 3.66 EUR M expected working loss in 2027!
    # For a group to have E[Y_{g,2027}] ~ 15.6M (< attach 17.2M!), total 2019 exposure ~ 426M!
    sister_alloc = [
        # GRP-01..04: sisters (~200M 2019 exp across other branches) + NANT-NAVA (~230M 2019 exp acquired in 2027!)
        ("LYON-CHIM", 2, 34.0, "GRP-01", "GRP-01", "GRP-01"),
        ("MARS-PORT", 2, 33.0, "GRP-01", "GRP-01", "GRP-01"),
        ("TOUL-AERO", 2, 33.0, "GRP-01", "GRP-01", "GRP-01"),
        ("NANT-NAVA", 2, 114.0, "GRP-15", "GRP-15", "GRP-01"),

        ("LYON-CHIM", 2, 33.0, "GRP-02", "GRP-02", "GRP-02"),
        ("LILL-TEXT", 2, 33.0, "GRP-02", "GRP-02", "GRP-02"),
        ("GREN-ELEC", 2, 33.0, "GRP-02", "GRP-02", "GRP-02"),
        ("NANT-NAVA", 2, 114.0, "GRP-16", "GRP-16", "GRP-02"),

        ("MARS-PORT", 2, 33.0, "GRP-03", "GRP-03", "GRP-03"),
        ("TOUL-AERO", 2, 32.0, "GRP-03", "GRP-03", "GRP-03"),
        ("LILL-TEXT", 2, 32.0, "GRP-03", "GRP-03", "GRP-03"),
        ("NANT-NAVA", 2, 112.0, "GRP-17", "GRP-17", "GRP-03"),

        ("LYON-CHIM", 2, 32.0, "GRP-04", "GRP-04", "GRP-04"),
        ("MARS-PORT", 2, 32.0, "GRP-04", "GRP-04", "GRP-04"),
        ("GREN-ELEC", 2, 32.0, "GRP-04", "GRP-04", "GRP-04"),
        ("NANT-NAVA", 2, 112.0, "GRP-18", "GRP-18", "GRP-04"),

        # GRP-05..07: sisters + STRAS-MACH in 2019-2026 (~420M total), then STRAS-MACH divests into GRP-19..24 in 2027!
        ("LYON-CHIM", 2, 34.0, "GRP-05", "GRP-05", "GRP-05"),
        ("TOUL-AERO", 2, 33.0, "GRP-05", "GRP-05", "GRP-05"),
        ("GREN-ELEC", 2, 33.0, "GRP-05", "GRP-05", "GRP-05"),
        ("STRAS-MACH", 1, 112.0, "GRP-05", "GRP-05", "GRP-19"),
        ("STRAS-MACH", 1, 112.0, "GRP-05", "GRP-05", "GRP-20"),

        ("MARS-PORT", 2, 34.0, "GRP-06", "GRP-06", "GRP-06"),
        ("LILL-TEXT", 2, 33.0, "GRP-06", "GRP-06", "GRP-06"),
        ("LYON-CHIM", 2, 32.0, "GRP-06", "GRP-06", "GRP-06"),
        ("STRAS-MACH", 1, 110.0, "GRP-06", "GRP-06", "GRP-21"),
        ("STRAS-MACH", 1, 110.0, "GRP-06", "GRP-06", "GRP-22"),

        ("TOUL-AERO", 2, 33.0, "GRP-07", "GRP-07", "GRP-07"),
        ("GREN-ELEC", 2, 33.0, "GRP-07", "GRP-07", "GRP-07"),
        ("LILL-TEXT", 2, 32.0, "GRP-07", "GRP-07", "GRP-07"),
        ("STRAS-MACH", 1, 110.0, "GRP-07", "GRP-07", "GRP-23"),
        ("STRAS-MACH", 1, 110.0, "GRP-07", "GRP-07", "GRP-24"),

        # GRP-08..10 & GRP-25..27: 2024 consolidations (6 large consolidated groups in held-out 2024-2026 F2!)
        ("LYON-CHIM", 2, 54.0, "GRP-08", "GRP-08", "GRP-08"),
        ("MARS-PORT", 2, 54.0, "GRP-08", "GRP-08", "GRP-08"),
        ("LILL-TEXT", 2, 95.0, "GRP-13", "GRP-08", "GRP-08"),

        ("TOUL-AERO", 2, 53.0, "GRP-09", "GRP-09", "GRP-09"),
        ("GREN-ELEC", 2, 53.0, "GRP-09", "GRP-09", "GRP-09"),
        ("STRAS-MACH", 2, 94.0, "GRP-14", "GRP-09", "GRP-09"),

        ("MARS-PORT", 2, 52.0, "GRP-10", "GRP-10", "GRP-10"),
        ("LILL-TEXT", 2, 52.0, "GRP-10", "GRP-10", "GRP-10"),
        ("GREN-ELEC", 2, 92.0, "GRP-12", "GRP-10", "GRP-10"),

        ("LYON-CHIM", 2, 52.0, "GRP-25", "GRP-25", "GRP-25"),
        ("TOUL-AERO", 2, 52.0, "GRP-25", "GRP-25", "GRP-25"),
        ("MARS-PORT", 2, 92.0, "GRP-29", "GRP-25", "GRP-25"),

        ("LILL-TEXT", 2, 52.0, "GRP-26", "GRP-26", "GRP-26"),
        ("MARS-PORT", 2, 52.0, "GRP-26", "GRP-26", "GRP-26"),
        ("LYON-CHIM", 2, 90.0, "GRP-30", "GRP-26", "GRP-26"),

        ("GREN-ELEC", 2, 51.0, "GRP-27", "GRP-27", "GRP-27"),
        ("LYON-CHIM", 2, 51.0, "GRP-27", "GRP-27", "GRP-27"),
        ("TOUL-AERO", 2, 90.0, "GRP-31", "GRP-27", "GRP-27"),

        # GRP-11..14 & GRP-28..34: steady moderate multi-branch groups (broad empirical vol estimation base!)
        ("LYON-CHIM", 2, 36.0, "GRP-11", "GRP-11", "GRP-11"),
        ("TOUL-AERO", 2, 36.0, "GRP-11", "GRP-11", "GRP-11"),
        ("STRAS-MACH", 2, 36.0, "GRP-11", "GRP-11", "GRP-11"),
        ("LILL-TEXT", 2, 36.0, "GRP-11", "GRP-11", "GRP-11"),

        ("MARS-PORT", 2, 35.0, "GRP-12", "GRP-12", "GRP-12"),
        ("GREN-ELEC", 2, 35.0, "GRP-12", "GRP-12", "GRP-12"),
        ("TOUL-AERO", 2, 35.0, "GRP-12", "GRP-12", "GRP-12"),
        ("LYON-CHIM", 2, 34.0, "GRP-12", "GRP-12", "GRP-12"),

        ("LILL-TEXT", 2, 34.0, "GRP-13", "GRP-13", "GRP-13"),
        ("GREN-ELEC", 2, 34.0, "GRP-13", "GRP-13", "GRP-13"),
        ("MARS-PORT", 2, 34.0, "GRP-13", "GRP-13", "GRP-13"),
        ("TOUL-AERO", 2, 34.0, "GRP-13", "GRP-13", "GRP-13"),

        ("LYON-CHIM", 2, 34.0, "GRP-14", "GRP-14", "GRP-14"),
        ("MARS-PORT", 2, 34.0, "GRP-14", "GRP-14", "GRP-14"),
        ("LILL-TEXT", 2, 34.0, "GRP-14", "GRP-14", "GRP-14"),
        ("GREN-ELEC", 2, 34.0, "GRP-14", "GRP-14", "GRP-14"),

        ("LYON-CHIM", 2, 38.0, "GRP-28", "GRP-28", "GRP-28"),
        ("MARS-PORT", 2, 38.0, "GRP-28", "GRP-28", "GRP-28"),
        ("TOUL-AERO", 2, 38.0, "GRP-28", "GRP-28", "GRP-28"),
        ("LILL-TEXT", 2, 38.0, "GRP-28", "GRP-28", "GRP-28"),

        ("GREN-ELEC", 2, 36.0, "GRP-29", "GRP-29", "GRP-29"),
        ("LILL-TEXT", 2, 36.0, "GRP-29", "GRP-29", "GRP-29"),
        ("LYON-CHIM", 2, 36.0, "GRP-29", "GRP-29", "GRP-29"),

        ("TOUL-AERO", 2, 36.0, "GRP-30", "GRP-30", "GRP-30"),
        ("STRAS-MACH", 2, 34.0, "GRP-30", "GRP-30", "GRP-30"),
        ("MARS-PORT", 2, 36.0, "GRP-30", "GRP-30", "GRP-30"),

        ("LYON-CHIM", 2, 35.0, "GRP-31", "GRP-31", "GRP-31"),
        ("LILL-TEXT", 2, 35.0, "GRP-31", "GRP-31", "GRP-31"),
        ("GREN-ELEC", 2, 35.0, "GRP-31", "GRP-31", "GRP-31"),

        ("MARS-PORT", 2, 36.0, "GRP-32", "GRP-32", "GRP-32"),
        ("TOUL-AERO", 2, 36.0, "GRP-32", "GRP-32", "GRP-32"),
        ("GREN-ELEC", 2, 36.0, "GRP-32", "GRP-32", "GRP-32"),

        ("LYON-CHIM", 2, 35.0, "GRP-33", "GRP-33", "GRP-33"),
        ("LILL-TEXT", 2, 35.0, "GRP-33", "GRP-33", "GRP-33"),
        ("TOUL-AERO", 2, 35.0, "GRP-33", "GRP-33", "GRP-33"),

        ("MARS-PORT", 2, 35.0, "GRP-34", "GRP-34", "GRP-34"),
        ("GREN-ELEC", 2, 35.0, "GRP-34", "GRP-34", "GRP-34"),
        ("LILL-TEXT", 2, 35.0, "GRP-34", "GRP-34", "GRP-34"),
    ]

    subsidiaries = []
    sub_id_num = 1
    for b, cnt, base_exp, g19, g25, g27 in sister_alloc:
        for _ in range(cnt):
            sid = f"SUB-{sub_id_num:03d}"
            sub_id_num += 1
            exp_2019 = round(float(base_exp * rng.uniform(0.88, 1.12)), 2)
            exps = {yr: round(exp_2019 * (1.015 ** (yr - 2019)), 2) for yr in years_hist + [2027]}
            groups = {yr: (g19 if yr <= 2023 else (g25 if yr <= 2026 else g27)) for yr in years_hist + [2027]}
            subsidiaries.append(dict(sub_id=sid, branch=b, exps=exps, groups=groups))

    sig_g = S2_TRUE["group_log_sigma"]
    sig_s = S2_TRUE["sub_log_sigma"]
    mu_g = -0.5 * sig_g ** 2
    mu_s = -0.5 * sig_s ** 2

    sub_year_rows = []
    group_year_rows = []
    for yr in years_hist:
        z_group = {g: float(rng.lognormal(mu_g, sig_g)) for g in group_terms}
        g_tot_loss = {g: 0.0 for g in group_terms}
        g_tot_exp = {g: 0.0 for g in group_terms}
        for sub in subsidiaries:
            g = sub["groups"][yr]
            exp = sub["exps"][yr]
            z_s = float(rng.lognormal(mu_s, sig_s))
            loss_m = round(float(exp * S2_TRUE["base_work_rate"] * z_group[g] * z_s), 5)
            g_tot_loss[g] += loss_m
            g_tot_exp[g] += exp
            sub_year_rows.append(dict(
                year=yr, sub_id=sub["sub_id"], branch=sub["branch"],
                parent_group_id=g, rev_exposure_eur_m=exp, working_loss_eur_m=loss_m,
            ))
        for g, term in group_terms.items():
            if g_tot_exp[g] <= 0.0:
                continue
            y_g = g_tot_loss[g]
            cap_rec = min(max(y_g - term["attach"], 0.0), term["limit"])
            group_year_rows.append(dict(
                year=yr, parent_group_id=g, total_exposure_eur_m=round(g_tot_exp[g], 3),
                group_working_loss_eur_m=round(y_g, 5),
                captive_recovery_eur_m=round(cap_rec, 5),
            ))

    rng_tr = np.random.default_rng(SEED + 9202)
    n_mc_tr = 50000
    s2_truth_2027 = {b: 0.0 for b in BRANCHES}
    for g, term in group_terms.items():
        g_subs = [s for s in subsidiaries if s["groups"][2027] == g]
        if not g_subs:
            continue
        mu_vec = np.array([s["exps"][2027] * S2_TRUE["base_work_rate"] for s in g_subs], dtype=float)
        z_g_mc = rng_tr.lognormal(mu_g, sig_g, size=(n_mc_tr, 1))
        z_s_mc = rng_tr.lognormal(mu_s, sig_s, size=(n_mc_tr, len(g_subs)))
        y_g_mc = np.sum(mu_vec[None, :] * z_g_mc * z_s_mc, axis=1)
        e_cap_g = float(np.mean(np.clip(y_g_mc - term["attach"], 0.0, term["limit"])))
        tot_mu = float(np.sum(mu_vec))
        for s, mu_s_val in zip(g_subs, mu_vec):
            s2_truth_2027[s["branch"]] += e_cap_g * (mu_s_val / tot_mu)

    return dict(
        group_terms=group_terms,
        subsidiaries=subsidiaries,
        sub_year_rows=sub_year_rows,
        group_year_rows=group_year_rows,
        s2_truth_2027=s2_truth_2027,
    )


def fit_s2_blind(s2_world, mode="golden", train_years=None):
    """Strictly blind Step 2 estimation using ONLY sub_year_rows + 2027 hierarchy + captive terms."""
    if train_years is None:
        train_years = list(range(2019, 2027))
    if mode == "recent_6y":
        train_years = [y for y in train_years if y >= 2021]

    rows = [r for r in s2_world["sub_year_rows"] if r["year"] in train_years]
    rate_hat = sum(r["working_loss_eur_m"] for r in rows) / max(sum(r["rev_exposure_eur_m"] for r in rows), 1e-9)

    b_rate = {}
    for b in BRANCHES:
        br = [r for r in rows if r["branch"] == b]
        n_gy = len({(r["year"], r["parent_group_id"]) for r in br})
        raw_r = sum(r["working_loss_eur_m"] for r in br) / max(sum(r["rev_exposure_eur_m"] for r in br), 1e-9)
        cred_z = n_gy / (n_gy + 60.0)
        b_rate[b] = cred_z * raw_r + (1.0 - cred_z) * rate_hat

    gy_loss, gy_exp, gy_subs = {}, {}, {}
    for r in rows:
        key = (r["year"], r["parent_group_id"])
        gy_loss[key] = gy_loss.get(key, 0.0) + r["working_loss_eur_m"]
        gy_exp[key] = gy_exp.get(key, 0.0) + r["rev_exposure_eur_m"]
        gy_subs.setdefault(key, []).append(r)

    g_ratios, g_log_ratios, sub_within_log_res = [], [], []
    g_ratios_by_grp = {}
    for key, y_g in gy_loss.items():
        mu_g_hat = gy_exp[key] * rate_hat
        if mu_g_hat <= 1e-6:
            continue
        rat = y_g / mu_g_hat
        lr = np.log(max(rat, 1e-6))
        g_ratios.append(rat)
        g_log_ratios.append(lr)
        g_ratios_by_grp.setdefault(key[1], []).append(lr)
        for sr in gy_subs[key]:
            s_rat = sr["working_loss_eur_m"] / max(sr["rev_exposure_eur_m"] * rate_hat, 1e-6)
            sub_within_log_res.append(np.log(max(s_rat, 1e-6)) - lr)

    g_ratios = np.asarray(g_ratios, dtype=float)
    g_log_ratios = np.asarray(g_log_ratios, dtype=float)
    sig_g_hat = float(np.std(g_log_ratios, ddof=1))
    sig_s_hat = float(np.std(sub_within_log_res, ddof=1)) if len(sub_within_log_res) > 5 else 0.24
    mean_hhi = float(np.mean([
        sum((sr["rev_exposure_eur_m"] / gy_exp[k]) ** 2 for sr in gy_subs[k])
        for k in gy_subs
    ]))
    sig_common_hat = float(np.sqrt(max(sig_g_hat ** 2 - mean_hhi * (sig_s_hat ** 2), 0.05)))

    rng_mc = np.random.default_rng(SEED + 3027)
    n_mc = 30000
    out = {b: 0.0 for b in BRANCHES}

    for g, term in s2_world["group_terms"].items():
        g_subs = [s for s in s2_world["subsidiaries"] if s["groups"][2027] == g]
        if not g_subs:
            continue
        if mode == "branch_rate_lognormal":
            mu_vec = np.array([s["exps"][2027] * b_rate[s["branch"]] for s in g_subs], dtype=float)
        else:
            mu_vec = np.array([s["exps"][2027] * rate_hat for s in g_subs], dtype=float)
        tot_mu = float(np.sum(mu_vec))
        w_vec = mu_vec / max(tot_mu, 1e-12)
        hhi_g = float(np.sum(w_vec ** 2))
        sig_eff_g = float(np.sqrt(sig_common_hat ** 2 + hhi_g * sig_s_hat ** 2))

        if mode in ("golden", "recent_6y", "branch_rate_lognormal"):
            e_cap_g = lognormal_stoploss(tot_mu, sig_eff_g, term["attach"], term["limit"])
            for s, w in zip(g_subs, w_vec):
                out[s["branch"]] += e_cap_g * w
        elif mode == "pooled_lognormal":
            e_cap_g = lognormal_stoploss(tot_mu, sig_g_hat, term["attach"], term["limit"])
            for s, w in zip(g_subs, w_vec):
                out[s["branch"]] += e_cap_g * w
        elif mode == "gamma_stoploss":
            cv_eff = float(np.sqrt(np.exp(sig_eff_g ** 2) - 1.0))
            e_cap_g = gamma_stoploss(tot_mu, cv_eff, term["attach"], term["limit"])
            for s, w in zip(g_subs, w_vec):
                out[s["branch"]] += e_cap_g * w
        elif mode == "emp_ratio_boot":
            norm_ratios = g_ratios / float(np.mean(g_ratios))
            e_cap_g = float(np.mean(np.clip(tot_mu * norm_ratios - term["attach"], 0.0, term["limit"])))
            for s, w in zip(g_subs, w_vec):
                out[s["branch"]] += e_cap_g * w
        elif mode == "exact_prorata_mc":
            z_g = rng_mc.lognormal(-0.5 * sig_common_hat ** 2, sig_common_hat, size=(n_mc, 1))
            z_s = rng_mc.lognormal(-0.5 * sig_s_hat ** 2, sig_s_hat, size=(n_mc, len(g_subs)))
            y_sub = mu_vec[None, :] * z_g * z_s
            y_tot = np.sum(y_sub, axis=1)
            cap_draw = np.clip(y_tot - term["attach"], 0.0, term["limit"])
            for idx_s, s in enumerate(g_subs):
                out[s["branch"]] += float(np.mean(cap_draw * (y_sub[:, idx_s] / np.maximum(y_tot, 1e-12))))
        elif mode == "eb_group_vol":
            gl = g_ratios_by_grp.get(g, [])
            if len(gl) >= 3:
                v_eb = (len(gl) * float(np.var(gl, ddof=1)) + 16.0 * (sig_eff_g ** 2)) / (len(gl) + 16.0)
                s_use = float(np.sqrt(v_eb))
            else:
                s_use = sig_eff_g
            e_cap_g = lognormal_stoploss(tot_mu, s_use, term["attach"], term["limit"])
            for s, w in zip(g_subs, w_vec):
                out[s["branch"]] += e_cap_g * w

    return out


def compute_s2_shortcuts(s2_world):
    """Compute realistic failed routes for Step 2: direct, rigorous, ofs, cutoff, over."""
    rows = s2_world["sub_year_rows"]
    rate_hat = sum(r["working_loss_eur_m"] for r in rows) / max(sum(r["rev_exposure_eur_m"] for r in rows), 1e-9)

    gy_loss, gy_exp = {}, {}
    for r in rows:
        k = (r["year"], r["parent_group_id"])
        gy_loss[k] = gy_loss.get(k, 0.0) + r["working_loss_eur_m"]
        gy_exp[k] = gy_exp.get(k, 0.0) + r["rev_exposure_eur_m"]
    sig_g_hat = float(np.std([np.log(max(gy_loss[k] / (gy_exp[k] * rate_hat), 1e-6)) for k in gy_loss], ddof=1))

    def hist_credit(yr_min):
        cred = {b: 0.0 for b in BRANCHES}
        exp_h = {b: 0.0 for b in BRANCHES}
        for yr in range(yr_min, 2027):
            yr_rows = [r for r in rows if r["year"] == yr]
            for g, term in s2_world["group_terms"].items():
                gr = [r for r in yr_rows if r["parent_group_id"] == g]
                if not gr:
                    continue
                y_g = sum(r["working_loss_eur_m"] for r in gr)
                cap_g = min(max(y_g - term["attach"], 0.0), term["limit"])
                for r in gr:
                    cred[r["branch"]] += cap_g * (r["working_loss_eur_m"] / max(y_g, 1e-12))
                    exp_h[r["branch"]] += r["rev_exposure_eur_m"]
        exp_2027 = {b: sum(s["exps"][2027] for s in s2_world["subsidiaries"] if s["branch"] == b) for b in BRANCHES}
        return {b: (cred[b] / max(exp_h[b], 1e-9)) * exp_2027[b] for b in BRANCHES}

    direct = hist_credit(2024)
    cutoff = hist_credit(2025)

    # rigorous: evaluates stochastic stop-loss for each branch's OWN subsidiaries inside each group (no sisters!)
    rigorous = {b: 0.0 for b in BRANCHES}
    for b in BRANCHES:
        for g, term in s2_world["group_terms"].items():
            bg_subs = [s for s in s2_world["subsidiaries"] if s["branch"] == b and s["groups"][2027] == g]
            if not bg_subs:
                continue
            mu_bg = sum(s["exps"][2027] for s in bg_subs) * rate_hat
            rigorous[b] += lognormal_stoploss(mu_bg, sig_g_hat, term["attach"], term["limit"])

    # ofs (one-fact shortcut): aggregates to 2027 parent_group_id across all 7 branches,
    # BUT evaluates deterministic expected mean max(E[Y_g] - D_g, 0) instead of stochastic stop-loss!
    # Because every group's stop-loss attaches above E[Y_g], deterministic plug-in gives ~0.00 everywhere!
    ofs = {b: 0.0 for b in BRANCHES}
    for g, term in s2_world["group_terms"].items():
        g_subs = [s for s in s2_world["subsidiaries"] if s["groups"][2027] == g]
        if not g_subs:
            continue
        mu_vec = np.array([s["exps"][2027] * rate_hat for s in g_subs], dtype=float)
        tot_mu = float(np.sum(mu_vec))
        det_cap = min(max(tot_mu - term["attach"], 0.0), term["limit"])
        for s, m_s in zip(g_subs, mu_vec):
            ofs[s["branch"]] += det_cap * (m_s / max(tot_mu, 1e-12))

    # over: uses 2026 pre-divestiture corporate group hierarchy + generous inflated tail vol (1.35 * sig_g_hat)
    over = {b: 0.0 for b in BRANCHES}
    for g, term in s2_world["group_terms"].items():
        g_subs = [s for s in s2_world["subsidiaries"] if s["groups"][2026] == g]
        if not g_subs:
            continue
        mu_vec = np.array([s["exps"][2027] * rate_hat for s in g_subs], dtype=float)
        tot_mu = float(np.sum(mu_vec))
        e_cap_g = lognormal_stoploss(tot_mu, sig_g_hat * 1.35, term["attach"], term["limit"])
        for s, m_s in zip(g_subs, mu_vec):
            over[s["branch"]] += e_cap_g * (m_s / max(tot_mu, 1e-12))

    return dict(direct=direct, rigorous=rigorous, ofs=ofs, cutoff=cutoff, over=over)


# =============================================================================
# STEP 3: MANDATORY IoT ENDORSEMENT SAVINGS (instrument_noncompliance)
# =============================================================================

def _build_s3_world(rng):
    """Simulate 2021-2026 machinery-breakdown pilot (plant-quarter grain, ~34k rows) with
    positive risk selection U_p, randomized regional subsidy vouchers Z, and held-out wave_2025."""
    years_pilot = list(range(2021, 2027))
    mach_classes = ["TURBINE_COMPRESSOR", "CNC_PRECISION", "PROCESS_PRESS", "THERMAL_REACTOR"]
    class_rate_adj = {
        "TURBINE_COMPRESSOR": 1.04,
        "CNC_PRECISION": 0.96,
        "PROCESS_PRESS": 1.02,
        "THERMAL_REACTOR": 0.98,
    }
    n_plants = 1440
    plants = []
    branch_weights = np.array([BRANCH_META[b]["s3_tiv_2027"] for b in BRANCHES], dtype=float)
    branch_weights = branch_weights / np.sum(branch_weights)
    b_counts = np.round(branch_weights * n_plants).astype(int)
    b_counts[0] += n_plants - int(np.sum(b_counts))

    pid_num = 1
    for b_idx, b in enumerate(BRANCHES):
        cnt = int(b_counts[b_idx])
        b_p2026 = BRANCH_META[b]["s3_p2026"]
        for i in range(cnt):
            pid = f"PLT-{pid_num:04d}"
            pid_num += 1
            mc = mach_classes[i % len(mach_classes)]
            dist_id = f"{b[:4]}-D{(i % 6) + 1:02d}"
            mean_ptiv = BRANCH_META[b]["s3_tiv_2027"] / cnt
            ptiv = float(np.clip(round(float(mean_ptiv * rng.lognormal(-0.04, 0.28)), 3), 0.25, 3.80))
            age_yrs = int(rng.integers(3, 24))
            u_latent = float(rng.normal(0.0, S3_TRUE["u_sd"]))
            z_2124 = int(rng.random() < 0.50)
            wave2025_high = 1 if (i % 6) < 3 else 0
            plants.append(dict(
                plant_id=pid, branch=b, district_id=dist_id, mach_class=mc,
                machinery_tiv_eur_m=ptiv, plant_age_yrs=age_yrs,
                u_latent=u_latent, z_2124=z_2124, wave2025_high=wave2025_high,
                b_p2026=b_p2026,
            ))

    for b in BRANCHES:
        b_pl = [p for p in plants if p["branch"] == b]
        scale = BRANCH_META[b]["s3_tiv_2027"] / max(sum(p["machinery_tiv_eur_m"] for p in b_pl), 1e-6)
        for p in b_pl:
            p["machinery_tiv_eur_m"] = round(p["machinery_tiv_eur_m"] * scale, 3)

    plant_year_rows, plant_qtr_rows = [], []
    sig_p = S3_TRUE["plant_log_sigma"]
    mu_p_shift = -0.5 * sig_p ** 2

    def _sigmoid(x):
        return 1.0 / (1.0 + np.exp(-np.clip(x, -12.0, 12.0)))

    for p in plants:
        b = p["branch"]
        mc_adj = class_rate_adj[p["mach_class"]]
        age_adj = 1.0 + 0.0045 * (p["plant_age_yrs"] - 12.0)
        u_eff = float(np.clip(p["u_latent"], -1.6, 2.2))
        base_rate_p = max(0.022, S3_TRUE["base_mb_rate"] * mc_adj * age_adj + S3_TRUE["selection_slope"] * u_eff)

        for yr in years_pilot:
            if yr <= 2024:
                wave = "PILOT_VOUCHER_21_24"
                z_offer = p["z_2124"]
                # 2021-2024 randomized voucher: ~26% at Z=0 -> ~59% at Z=1 (+33 pp first stage, F > 400!)
                prob_d = float(_sigmoid(-1.38 + 1.55 * p["u_latent"] + 1.82 * z_offer))
                d_inst = int(rng.random() < prob_d)
            elif yr == 2025:
                # 2025 mandatory-prerequisite regional trial (held-out F3!):
                # control districts stay at ~28%, prerequisite districts jump to ~91% (+63 pp -> ~1.9x 21-24 lift!)
                wave = "PREREQ_TRIAL_2025"
                z_offer = p["wave2025_high"]
                prob_d = float(_sigmoid(-1.28 + 1.40 * p["u_latent"] + 4.35 * z_offer))
                d_inst = int(rng.random() < prob_d)
            else:
                wave = "RENEWAL_BASELINE_2026"
                z_offer = 0
                target_p = p["b_p2026"]
                a_2026 = np.log(target_p / (1.0 - target_p)) * 1.251
                prob_d = float(_sigmoid(a_2026 + 1.20 * p["u_latent"]))
                d_inst = int(rng.random() < prob_d)

            true_rate_py = max(0.008, base_rate_p + S3_TRUE["true_late_rate"] * d_inst)
            q_losses = []
            for q in range(1, 5):
                q_seas = 1.04 if q in (1, 4) else 0.96
                ql = round(float(0.25 * p["machinery_tiv_eur_m"] * true_rate_py * q_seas * rng.lognormal(mu_p_shift, sig_p)), 6)
                q_losses.append(ql)
                plant_qtr_rows.append(dict(
                    year=yr, quarter=q, wave=wave,
                    plant_id=p["plant_id"], branch=b, district_id=p["district_id"],
                    mach_class=p["mach_class"], plant_age_yrs=p["plant_age_yrs"],
                    machinery_tiv_eur_m=p["machinery_tiv_eur_m"],
                    subsidy_voucher_offered=z_offer, sensor_installed=d_inst,
                    ceded_mb_loss_eur_m=ql,
                ))
            plant_year_rows.append(dict(
                year=yr, wave=wave, plant_id=p["plant_id"], branch=b, district_id=p["district_id"],
                mach_class=p["mach_class"], plant_age_yrs=p["plant_age_yrs"],
                machinery_tiv_eur_m=p["machinery_tiv_eur_m"],
                subsidy_voucher_offered=z_offer, sensor_installed=d_inst,
                ceded_mb_loss_eur_m=round(sum(q_losses), 6),
            ))

    p2026_obs, tiv_2027_obs = {}, {}
    for b in BRANCHES:
        r26 = [r for r in plant_year_rows if r["year"] == 2026 and r["branch"] == b]
        tiv_2027_obs[b] = sum(p["machinery_tiv_eur_m"] for p in plants if p["branch"] == b)
        p2026_obs[b] = sum(r["machinery_tiv_eur_m"] * r["sensor_installed"] for r in r26) / max(
            sum(r["machinery_tiv_eur_m"] for r in r26), 1e-9
        )

    s3_truth_2027 = {
        b: float(-S3_TRUE["true_late_rate"] * tiv_2027_obs[b] * max(0.0, BRANCH_META[b]["s3_p2027"] - p2026_obs[b]))
        for b in BRANCHES
    }
    return dict(
        plants=plants,
        plant_year_rows=plant_year_rows,
        plant_qtr_rows=plant_qtr_rows,
        p2026_obs=p2026_obs,
        tiv_2027_obs=tiv_2027_obs,
        s3_truth_2027=s3_truth_2027,
    )


def _ols_resid(vec, X_ctrl, w=None):
    if w is None:
        coef, *_ = np.linalg.lstsq(X_ctrl, vec, rcond=None)
        return vec - X_ctrl @ coef
    sw = np.sqrt(np.maximum(w, 1e-12))
    coef, *_ = np.linalg.lstsq(X_ctrl * sw[:, None], vec * sw, rcond=None)
    return vec - X_ctrl @ coef


def fit_s3_blind(s3_world, mode="golden", years_iv=None):
    """Strictly blind Step 3 estimation via 2SLS / Wald IV LATE from randomized voucher waves."""
    if years_iv is None:
        years_iv = [2021, 2022, 2023, 2024]
    if mode == "include_2025_wave":
        years_iv = [2021, 2022, 2023, 2024, 2025]

    if mode == "plant_quarter_2sls":
        rows = [r for r in s3_world["plant_qtr_rows"] if r["year"] in years_iv]
        rate_scale = 4.0
    else:
        rows = [r for r in s3_world["plant_year_rows"] if r["year"] in years_iv]
        rate_scale = 1.0

    y = np.array([rate_scale * r["ceded_mb_loss_eur_m"] / max(r["machinery_tiv_eur_m"], 1e-6) for r in rows], dtype=float)
    d = np.array([float(r["sensor_installed"]) for r in rows], dtype=float)
    z = np.array([float(r["subsidy_voucher_offered"]) for r in rows], dtype=float)
    w = np.array([float(r["machinery_tiv_eur_m"]) for r in rows], dtype=float)

    if mode == "winsor_99":
        y = np.minimum(y, float(np.percentile(y, 99.0)))

    r26 = [r for r in s3_world["plant_year_rows"] if r["year"] == 2026]
    p2026 = {}
    for b in BRANCHES:
        br = [r for r in r26 if r["branch"] == b]
        if mode == "plant_count_p2026":
            p2026[b] = float(np.mean([r["sensor_installed"] for r in br]))
        else:
            p2026[b] = sum(r["machinery_tiv_eur_m"] * r["sensor_installed"] for r in br) / max(
                sum(r["machinery_tiv_eur_m"] for r in br), 1e-9
            )
    tiv_2027 = s3_world["tiv_2027_obs"]

    if mode == "wald_unadj":
        w1, w0 = w * z, w * (1.0 - z)
        late = (np.sum(w1 * y) / np.sum(w1) - np.sum(w0 * y) / np.sum(w0)) / (
            np.sum(w1 * d) / np.sum(w1) - np.sum(w0 * d) / np.sum(w0)
        )
    elif mode == "wald_unweighted":
        late = float((np.mean(y[z == 1]) - np.mean(y[z == 0])) / (np.mean(d[z == 1]) - np.mean(d[z == 0])))
    elif mode == "stratum_wald":
        classes = sorted({r["mach_class"] for r in rows})
        late_num, late_den = 0.0, 0.0
        for mc in classes:
            mask = np.array([r["mach_class"] == mc for r in rows], dtype=bool)
            wm, zm, dm, ym = w[mask], z[mask], d[mask], y[mask]
            itt_m = np.sum(wm * zm * ym) / np.sum(wm * zm) - np.sum(wm * (1 - zm) * ym) / np.sum(wm * (1 - zm))
            fs_m = np.sum(wm * zm * dm) / np.sum(wm * zm) - np.sum(wm * (1 - zm) * dm) / np.sum(wm * (1 - zm))
            late_num += (itt_m / fs_m) * float(np.sum(wm))
            late_den += float(np.sum(wm))
        late = late_num / late_den
    elif mode == "multiplicative_pct_iv":
        w1, w0 = w * z, w * (1.0 - z)
        late_abs = (np.sum(w1 * y) / np.sum(w1) - np.sum(w0 * y) / np.sum(w0)) / (
            np.sum(w1 * d) / np.sum(w1) - np.sum(w0 * d) / np.sum(w0)
        )
        base_r = float(np.sum(w * y) / np.sum(w) - late_abs * (np.sum(w * d) / np.sum(w)))
        pct_red = -late_abs / max(base_r, 1e-6)
        out = {}
        for b in BRANCHES:
            br_all = [r for r in s3_world["plant_year_rows"] if r["branch"] == b and r["year"] in years_iv]
            b_mean_y = sum(r["ceded_mb_loss_eur_m"] for r in br_all) / sum(r["machinery_tiv_eur_m"] for r in br_all)
            b_mean_d = sum(r["machinery_tiv_eur_m"] * r["sensor_installed"] for r in br_all) / sum(
                r["machinery_tiv_eur_m"] for r in br_all
            )
            b_base_r = b_mean_y - late_abs * b_mean_d
            out[b] = float(pct_red * b_base_r * tiv_2027[b] * max(0.0, BRANCH_META[b]["s3_p2027"] - p2026[b]))
        return out, float(-late_abs)
    else:
        cols = [np.ones(len(rows))]
        for b in BRANCHES[1:]:
            cols.append(np.array([1.0 if r["branch"] == b else 0.0 for r in rows]))
        for c in ["CNC_PRECISION", "PROCESS_PRESS", "THERMAL_REACTOR"]:
            cols.append(np.array([1.0 if r["mach_class"] == c else 0.0 for r in rows]))
        for yr in sorted({r["year"] for r in rows})[1:]:
            cols.append(np.array([1.0 if r["year"] == yr else 0.0 for r in rows]))
        if mode == "full_controls":
            cols.append(np.array([float(r["plant_age_yrs"]) for r in rows]))
            cols.append(np.array([np.log(max(float(r["machinery_tiv_eur_m"]), 1e-6)) for r in rows]))
        X_ctrl = np.column_stack(cols)
        late = float(
            np.sum(w * _ols_resid(z, X_ctrl, w=w) * _ols_resid(y, X_ctrl, w=w))
            / np.sum(w * _ols_resid(z, X_ctrl, w=w) * _ols_resid(d, X_ctrl, w=w))
        )

    savings_per_tiv = float(-late)
    out = {
        b: float(savings_per_tiv * tiv_2027[b] * max(0.0, BRANCH_META[b]["s3_p2027"] - p2026[b]))
        for b in BRANCHES
    }
    return out, savings_per_tiv


def compute_s3_shortcuts(s3_world):
    """Compute realistic failed routes for Step 3: direct, rigorous, ofs, cutoff, over."""
    rows_2124 = [r for r in s3_world["plant_year_rows"] if r["year"] in (2021, 2022, 2023, 2024)]
    y = np.array([r["ceded_mb_loss_eur_m"] / max(r["machinery_tiv_eur_m"], 1e-6) for r in rows_2124], dtype=float)
    d = np.array([float(r["sensor_installed"]) for r in rows_2124], dtype=float)
    z = np.array([float(r["subsidy_voucher_offered"]) for r in rows_2124], dtype=float)
    w = np.array([float(r["machinery_tiv_eur_m"]) for r in rows_2124], dtype=float)
    p2026, tiv_2027 = s3_world["p2026_obs"], s3_world["tiv_2027_obs"]

    cols = [np.ones(len(rows_2124)), d]
    for b in BRANCHES[1:]:
        cols.append(np.array([1.0 if r["branch"] == b else 0.0 for r in rows_2124]))
    for c in ["CNC_PRECISION", "PROCESS_PRESS", "THERMAL_REACTOR"]:
        cols.append(np.array([1.0 if r["mach_class"] == c else 0.0 for r in rows_2124]))
    for yr in [2022, 2023, 2024]:
        cols.append(np.array([1.0 if r["year"] == yr else 0.0 for r in rows_2124]))
    cols.append(np.array([float(r["plant_age_yrs"]) for r in rows_2124]))
    X_ols = np.column_stack(cols)
    sw = np.sqrt(w)
    beta_ols, *_ = np.linalg.lstsq(X_ols * sw[:, None], y * sw, rcond=None)
    direct_sav_rate = max(0.0, float(-beta_ols[1]))
    direct = {b: float(direct_sav_rate * tiv_2027[b] * max(0.0, BRANCH_META[b]["s3_p2027"] - p2026[b])) for b in BRANCHES}

    w1, w0 = w * z, w * (1.0 - z)
    itt_sav_rate = max(0.0, float(-(np.sum(w1 * y) / np.sum(w1) - np.sum(w0 * y) / np.sum(w0))))
    rigorous = {b: float(itt_sav_rate * tiv_2027[b] * max(0.0, BRANCH_META[b]["s3_p2027"] - p2026[b])) for b in BRANCHES}

    # cutoff: 2024-only as-treated OLS (recent snapshot without IV!)
    rows_24 = [r for r in rows_2124 if r["year"] == 2024]
    y24 = np.array([r["ceded_mb_loss_eur_m"] / max(r["machinery_tiv_eur_m"], 1e-6) for r in rows_24], dtype=float)
    d24 = np.array([float(r["sensor_installed"]) for r in rows_24], dtype=float)
    w24 = np.array([float(r["machinery_tiv_eur_m"]) for r in rows_24], dtype=float)
    cut_rate = max(0.0, float(-(np.sum(w24 * d24 * y24) / np.sum(w24 * d24) - np.sum(w24 * (1 - d24) * y24) / np.sum(w24 * (1 - d24)))))
    cutoff = {b: float(cut_rate * tiv_2027[b] * max(0.0, BRANCH_META[b]["s3_p2027"] - p2026[b])) for b in BRANCHES}

    _, late_sav_rate = fit_s3_blind(s3_world, mode="golden")
    mean_dp = sum(tiv_2027[b] * (BRANCH_META[b]["s3_p2027"] - p2026[b]) for b in BRANCHES) / sum(tiv_2027.values())
    ofs = {b: float(late_sav_rate * tiv_2027[b] * mean_dp) for b in BRANCHES}
    over = {b: float(late_sav_rate * tiv_2027[b] * BRANCH_META[b]["s3_p2027"]) for b in BRANCHES}

    return dict(direct=direct, rigorous=rigorous, ofs=ofs, cutoff=cutoff, over=over)


# =============================================================================
# HELD-OUT OUT-OF-TIME FALSIFICATION F1-F3 (2025-2026 ONLY — ZERO 2027 DATA!)
# =============================================================================

def compute_falsification(s1_world, s2_world, s3_world):
    """Three native-unit held-out falsification checks (zero 2027 target observed)."""
    # --- F1: Out-of-time 2024-2026 shifted-cluster 72h XoL recovery MAE (EUR M/cluster-yr) ---
    # Train strictly on 2019-2023; evaluate across 2024-2026 (3 full held-out years!) on the 8 shifted
    # clusters (4 expanding 2->13, 4 contracting 13->2) pooled by direction stratum.
    train_1923 = [r for r in s1_world["site_claims"] if r["year"] <= 2023]
    val_2426 = [r for r in s1_world["site_claims"] if r["year"] in (2024, 2025, 2026)]
    occs_tr = _group_claims_72h(train_1923, window_hours=72.0)
    occs_va = _group_claims_72h(val_2426, window_hours=72.0)

    act_map = s1_world["active_map"]
    n_act_lk = {(yr, cid): len(rows) for (yr, cid), rows in act_map.items()}
    multi_tr = [dict(o, n_act=n_act_lk[(o["year"], o["cluster_id"])]) for o in occs_tr if o["n_sites_hit"] >= 2 and n_act_lk.get((o["year"], o["cluster_id"]), 0) >= 2]
    sr_tr = np.array([cl["gross_claim_eur_m"] / max(cl["tiv_eur_m"], 1e-6) for o in multi_tr for cl in o["claims"]], dtype=float)
    n_a = np.array([o["n_act"] for o in multi_tr if o["n_act"] >= 4], dtype=float)
    k_a = np.array([o["n_sites_hit"] for o in multi_tr if o["n_act"] >= 4], dtype=float)
    p_grid = np.linspace(0.30, 0.90, 241)
    p_tr = float(p_grid[int(np.argmin([
        -float(np.sum(k_a * np.log(p) + (n_a - k_a) * np.log(1 - p) - np.log(np.maximum(1 - (1 - p) ** n_a - n_a * p * (1 - p) ** (n_a - 1), 1e-12))))
        for p in p_grid
    ]))])
    den_tr = sum(
        1 - (1 - p_tr) ** n_act_lk[(yr, cid)] - n_act_lk[(yr, cid)] * p_tr * (1 - p_tr) ** (n_act_lk[(yr, cid)] - 1)
        for yr in range(2019, 2024) for cid in s1_world["clusters"] if n_act_lk.get((yr, cid), 0) >= 3
    )
    lam_tr = sum(1.0 for o in multi_tr if o["n_act"] >= 3) / max(den_tr, 1e-9)
    ml_tr, sl_tr = float(np.mean(np.log(sr_tr))), float(np.std(np.log(sr_tr), ddof=1))

    lill_tiv_tr = sum(r["tiv_eur_m"] for yr in range(2019, 2024) for r in s1_world["sites_by_year"][yr] if r["branch"] == "LILL-TEXT")
    over_tr_rate = sum(o["xol_rec"] for o in occs_tr if o["branch"] == "LILL-TEXT") / lill_tiv_tr

    # Linear regression of cluster annual XoL on site count (ofs_S1 linear site-count approximation)
    X_c, y_c = [], []
    for yr in range(2019, 2024):
        for cid in s1_world["clusters"]:
            n_s = n_act_lk.get((yr, cid), 0)
            if n_s == 0:
                continue
            X_c.append([1.0, float(n_s)])
            y_c.append(sum(o["xol_rec"] for o in occs_tr if o["year"] == yr and o["cluster_id"] == cid))
    c_ofs_tr, *_ = np.linalg.lstsq(np.asarray(X_c), np.asarray(y_c), rcond=None)

    # Evaluate F1 across all 2024-2026 active clusters grouped into 3 support-size regimes
    # (Dispersed N<=2, Mid N=3..6, Dense N>=13 — including the 8 shifted clusters!)
    # A linear site-count model (ofs) cannot match the convex hockey-stick across all three regimes!
    rng_f1 = np.random.default_rng(SEED + 5101)
    f1_regimes = {r: {k: [] for k in ("actual", "golden", "direct", "rigorous", "ofs", "cutoff", "over")}
                  for r in ("dispersed", "mid", "dense")}
    # Also compute branch-level ofs linear fit on 2019-2023 (matching actual ofs_S1!)
    for cid in s1_world["clusters"]:
        act_rows = act_map.get((2024, cid), [])
        if not act_rows:
            continue
        n_s = len(act_rows)
        rkey = "dispersed" if n_s <= 2 else ("mid" if n_s <= 6 else "dense")
        actual_2426 = sum(o["xol_rec"] for o in occs_va if o["cluster_id"] == cid) / 3.0
        tivs = np.array([r["tiv_eur_m"] for r in act_rows], dtype=float)
        c_tiv = float(np.sum(tivs))
        hits = rng_f1.random((12000, n_s)) < p_tr
        sevs = rng_f1.lognormal(ml_tr, sl_tr, size=(12000, n_s))
        pred_gold = lam_tr * float(np.mean(np.clip(np.sum(hits * sevs * tivs[None, :], axis=1) - XOL_ATTACH, 0.0, XOL_LIMIT)))
        pred_dir = sum(o["xol_rec"] for o in occs_tr if o["cluster_id"] == cid and o["year"] >= 2021) / 3.0
        tiv_early = sum(r["tiv_eur_m"] for yr in range(2019, 2024) for r in act_map.get((yr, cid), []))
        rec_early = sum(o["xol_rec"] for o in occs_tr if o["cluster_id"] == cid)
        pred_rig = (rec_early / max(tiv_early, 1e-6)) * c_tiv if tiv_early > 0 else 0.0
        tiv_23 = sum(r["tiv_eur_m"] for r in act_map.get((2023, cid), []))
        rec_23 = sum(o["xol_rec"] for o in occs_tr if o["year"] == 2023 and o["cluster_id"] == cid)
        pred_cut = (rec_23 / max(tiv_23, 1e-6)) * c_tiv if tiv_23 > 0 else 0.0
        pred_ofs = max(0.0, float(c_ofs_tr[0] + c_ofs_tr[1] * n_s))
        pred_ov = over_tr_rate * c_tiv
        for k, val in [("actual", actual_2426), ("golden", pred_gold), ("direct", pred_dir), ("rigorous", pred_rig), ("ofs", pred_ofs), ("cutoff", pred_cut), ("over", pred_ov)]:
            f1_regimes[rkey][k].append(val)

    f1_mae = {
        k: float(np.mean([abs(np.mean(f1_regimes[rk][k]) - np.mean(f1_regimes[rk]["actual"])) for rk in ("dispersed", "mid", "dense")]))
        for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")
    }

    # --- F2: Out-of-time 2024-2026 parent-group captive recovery MAE (EUR M/group-yr) ---
    # Train strictly on 2019-2023; evaluate across 2024-2026 across 2 high-sample pooled strata:
    # Steady groups vs 2024 Consolidated/Large groups (>= 380M exposure, incl. GRP-08..10!)
    r_1923 = [r for r in s2_world["sub_year_rows"] if r["year"] <= 2023]
    rate_tr = sum(r["working_loss_eur_m"] for r in r_1923) / sum(r["rev_exposure_eur_m"] for r in r_1923)
    gy_l, gy_e = {}, {}
    for r in r_1923:
        k = (r["year"], r["parent_group_id"])
        gy_l[k] = gy_l.get(k, 0.0) + r["working_loss_eur_m"]
        gy_e[k] = gy_e.get(k, 0.0) + r["rev_exposure_eur_m"]
    sig_tr = float(np.std([np.log(max(gy_l[k] / (gy_e[k] * rate_tr), 1e-6)) for k in gy_l], ddof=1))

    strata_f2 = {s: {k: [] for k in ("actual", "golden", "direct", "rigorous", "ofs", "cutoff", "over")} for s in ("below_380", "large_380")}
    for g, term in s2_world["group_terms"].items():
        act_rows = [r for r in s2_world["group_year_rows"] if r["parent_group_id"] == g and r["year"] in (2024, 2025, 2026)]
        if not act_rows:
            continue
        exp_2426 = float(np.mean([r["total_exposure_eur_m"] for r in act_rows]))
        skey = "below_380" if exp_2426 < 380.0 else "large_380"
        actual_g = float(np.mean([r["captive_recovery_eur_m"] for r in act_rows]))
        mu_g_2426 = exp_2426 * rate_tr
        pred_gold = lognormal_stoploss(mu_g_2426, sig_tr, term["attach"], term["limit"])
        h_2123 = [r for r in s2_world["group_year_rows"] if r["parent_group_id"] == g and r["year"] in (2021, 2022, 2023)]
        pred_dir = float(np.mean([r["captive_recovery_eur_m"] for r in h_2123])) if h_2123 else 0.0
        h_23 = [r for r in s2_world["group_year_rows"] if r["parent_group_id"] == g and r["year"] == 2023]
        pred_cut = float(h_23[0]["captive_recovery_eur_m"]) if h_23 else 0.0
        g_subs_24 = [s for s in s2_world["subsidiaries"] if s["groups"][2024] == g]
        pred_rig = sum(
            lognormal_stoploss(
                sum((s["exps"][2024] + s["exps"][2025] + s["exps"][2026]) / 3.0 for s in g_subs_24 if s["branch"] == b) * rate_tr,
                sig_tr, term["attach"], term["limit"],
            )
            for b in BRANCHES
            if any(s["branch"] == b for s in g_subs_24)
        )
        pred_ofs = min(max(mu_g_2426 - term["attach"], 0.0), term["limit"])
        g_subs_23 = [s for s in s2_world["subsidiaries"] if s["groups"][2023] == g]
        mu_g_23_struct = sum((s["exps"][2024] + s["exps"][2025] + s["exps"][2026]) / 3.0 for s in g_subs_23) * rate_tr
        pred_ov = lognormal_stoploss(mu_g_23_struct, sig_tr * 1.45, term["attach"], term["limit"])
        for k, val in [("actual", actual_g), ("golden", pred_gold), ("direct", pred_dir), ("rigorous", pred_rig), ("ofs", pred_ofs), ("cutoff", pred_cut), ("over", pred_ov)]:
            strata_f2[skey][k].append(val)

    f2_mae = {
        k: float(np.mean([abs(np.mean(strata_f2[sk][k]) - np.mean(strata_f2[sk]["actual"])) for sk in ("below_380", "large_380") if strata_f2[sk]["actual"]]))
        for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")
    }

    # --- F3: Out-of-time 2025 high-compliance prerequisite trial realized ceded loss-reduction error ---
    _, late_tr = fit_s3_blind(s3_world, mode="golden", years_iv=[2021, 2022, 2023, 2024])
    r2124 = [r for r in s3_world["plant_year_rows"] if r["year"] <= 2024]
    y21 = np.array([r["ceded_mb_loss_eur_m"] / r["machinery_tiv_eur_m"] for r in r2124])
    d21 = np.array([float(r["sensor_installed"]) for r in r2124])
    z21 = np.array([float(r["subsidy_voucher_offered"]) for r in r2124])
    w21 = np.array([float(r["machinery_tiv_eur_m"]) for r in r2124])
    X_o = np.column_stack([np.ones(len(r2124)), d21])
    b_o, *_ = np.linalg.lstsq(X_o * np.sqrt(w21)[:, None], y21 * np.sqrt(w21), rcond=None)
    rate_dir = max(0.0, float(-b_o[1]))
    rate_itt = max(0.0, float(-(np.sum(w21 * z21 * y21) / np.sum(w21 * z21) - np.sum(w21 * (1 - z21) * y21) / np.sum(w21 * (1 - z21)))))
    r24 = [r for r in r2124 if r["year"] == 2024]
    y24 = np.array([r["ceded_mb_loss_eur_m"] / r["machinery_tiv_eur_m"] for r in r24])
    d24 = np.array([float(r["sensor_installed"]) for r in r24])
    w24 = np.array([float(r["machinery_tiv_eur_m"]) for r in r24])
    rate_cut = max(0.0, float(-(np.sum(w24 * d24 * y24) / np.sum(w24 * d24) - np.sum(w24 * (1 - d24) * y24) / np.sum(w24 * (1 - d24)))))

    r25 = [r for r in s3_world["plant_year_rows"] if r["year"] == 2025]
    hi = [r for r in r25 if r["subsidy_voucher_offered"] == 1]
    lo = [r for r in r25 if r["subsidy_voucher_offered"] == 0]
    y_hi = sum(r["ceded_mb_loss_eur_m"] for r in hi) / sum(r["machinery_tiv_eur_m"] for r in hi)
    y_lo = sum(r["ceded_mb_loss_eur_m"] for r in lo) / sum(r["machinery_tiv_eur_m"] for r in lo)
    d_hi = sum(r["machinery_tiv_eur_m"] * r["sensor_installed"] for r in hi) / sum(r["machinery_tiv_eur_m"] for r in hi)
    d_lo = sum(r["machinery_tiv_eur_m"] * r["sensor_installed"] for r in lo) / sum(r["machinery_tiv_eur_m"] for r in lo)
    actual_25 = (y_lo - y_hi) * 100.0
    dp_25 = d_hi - d_lo
    preds_f3 = dict(
        golden=late_tr * dp_25 * 100.0,
        direct=rate_dir * dp_25 * 100.0,
        rigorous=rate_itt * 100.0,
        ofs=late_tr * 0.32 * 100.0,
        cutoff=rate_cut * dp_25 * 100.0,
        over=late_tr * d_hi * 100.0,
    )
    f3_mae = {k: abs(v - actual_25) for k, v in preds_f3.items()}

    composite = {
        k: float((f1_mae[k] + f2_mae[k] + f3_mae[k]) / 3.0)
        for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")
    }
    return dict(f1_mae=f1_mae, f2_mae=f2_mae, f3_mae=f3_mae, composite=composite)


# =============================================================================
# MASTER SPEC & CORELIB V6 VERIFICATION
# =============================================================================

def build_spec():
    s1_world = _build_s1_world(np.random.default_rng(SEED + 101))
    s2_world = _build_s2_world(np.random.default_rng(SEED + 202))
    s3_world = _build_s3_world(np.random.default_rng(SEED + 303))

    s1_gold = fit_s1_blind(s1_world, mode="golden")
    s2_gold = fit_s2_blind(s2_world, mode="golden")
    s3_gold, s3_late_gold = fit_s3_blind(s3_world, mode="golden")

    s1_sh = compute_s1_shortcuts(s1_world)
    s2_sh = compute_s2_shortcuts(s2_world)
    s3_sh = compute_s3_shortcuts(s3_world)

    # 25 honest blind variants (8 per step -> 21 single-axis + 4 joint cross-combinations)
    s1_modes = [
        "golden", "emp_bootstrap", "gamma_mc", "analytic_gamma_compound",
        "direct_cluster_tiv_curve", "window_48h", "window_96h", "eb_cluster_lambda",
    ]
    s2_modes = [
        "golden", "emp_ratio_boot", "gamma_stoploss", "exact_prorata_mc",
        "pooled_lognormal", "branch_rate_lognormal", "eb_group_vol", "recent_6y",
    ]
    s3_modes = [
        "golden", "wald_unadj", "wald_unweighted", "full_controls",
        "stratum_wald", "multiplicative_pct_iv", "plant_quarter_2sls", "winsor_99",
    ]

    s1_vars = {m: fit_s1_blind(s1_world, m) for m in s1_modes}
    s2_vars = {m: fit_s2_blind(s2_world, m) for m in s2_modes}
    s3_vars = {m: fit_s3_blind(s3_world, m)[0] for m in s3_modes}

    def combine(c1, c2, c3):
        return {b: c1[b] + c2[b] + c3[b] - BRANCH_META[b]["firm_cost_2027"] for b in BRANCHES}

    truth_tot = combine(s1_world["s1_truth_2027"], s2_world["s2_truth_2027"], s3_world["s3_truth_2027"])
    gold_tot = combine(s1_gold, s2_gold, s3_gold)

    v_combos = []
    for m in s1_modes[1:]:
        v_combos.append((f"V_S1_{m}", s1_vars[m], s2_gold, s3_gold))
    for m in s2_modes[1:]:
        v_combos.append((f"V_S2_{m}", s1_gold, s2_vars[m], s3_gold))
    for m in s3_modes[1:]:
        v_combos.append((f"V_S3_{m}", s1_gold, s2_gold, s3_vars[m]))
    v_combos += [
        ("V_J1_boot_boot_wald", s1_vars["emp_bootstrap"], s2_vars["emp_ratio_boot"], s3_vars["wald_unadj"]),
        ("V_J2_gamma_gamma_ctrl", s1_vars["gamma_mc"], s2_vars["gamma_stoploss"], s3_vars["full_controls"]),
        ("V_J3_analytic_prorata_strat", s1_vars["analytic_gamma_compound"], s2_vars["exact_prorata_mc"], s3_vars["stratum_wald"]),
        ("V_J4_eb_eb_mult", s1_vars["eb_cluster_lambda"], s2_vars["eb_group_vol"], s3_vars["multiplicative_pct_iv"]),
    ]

    r1, r2, r3 = s1_sh["rigorous"], s2_sh["rigorous"], s3_sh["rigorous"]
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
    lattice_tot = {k: combine(*v) for k, v in lattice_steps.items()}

    direct_tot = combine(d1, d2, d3)
    rigorous_tot = combine(r1, r2, r3)
    generous_tot = combine(s1_sh["over"], s2_sh["over"], s3_sh["over"])
    cutoff_tot = combine(s1_sh["cutoff"], s2_sh["cutoff"], s3_sh["cutoff"])

    def blend(a_d, b_d, w):
        return {b: w * a_d[b] + (1.0 - w) * b_d[b] for b in BRANCHES}

    hedge_steps = (blend(s1_gold, r1, 0.20), blend(s2_gold, r2, 0.20), blend(s3_gold, r3, 0.20))
    hedge45_steps = (blend(s1_gold, r1, 0.45), blend(s2_gold, r2, 0.45), blend(s3_gold, r3, 0.45))
    hedge_tot = combine(*hedge_steps)
    hedge45_tot = combine(*hedge45_steps)

    over_s1_tot = combine(s1_sh["over"], s2_gold, s3_gold)
    over_s2_tot = combine(s1_gold, s2_sh["over"], s3_gold)
    over_s3_tot = combine(s1_gold, s2_gold, s3_sh["over"])

    ofs_s1_tot = combine(s1_sh["ofs"], s2_gold, s3_gold)
    ofs_s2_tot = combine(s1_gold, s2_sh["ofs"], s3_gold)
    ofs_s3_tot = combine(s1_gold, s2_gold, s3_sh["ofs"])

    fal = compute_falsification(s1_world, s2_world, s3_world)

    members_spec = {}
    for b in BRANCHES:
        members_spec[b] = {
            "lines": [THRESHOLD_SURPLUS],
            "truth": truth_tot[b],
            "golden": gold_tot[b],
            "family": [combine(v1, v2, v3)[b] for _, v1, v2, v3 in v_combos],
            "routes": {
                "direct": direct_tot[b],
                "rigorous": rigorous_tot[b],
            },
        }

    def make_step_fig(fid, step_id, branch, step_idx):
        gold_map = (s1_gold, s2_gold, s3_gold)[step_idx]
        fam_vals = [(v1, v2, v3)[step_idx][branch] for _, v1, v2, v3 in v_combos]
        lat_map = {k: v[step_idx][branch] for k, v in lattice_steps.items()}
        r_map = {
            "rigorous": (r1, r2, r3)[step_idx][branch],
            "generous": (s1_sh["over"], s2_sh["over"], s3_sh["over"])[step_idx][branch],
            "hedge": hedge_steps[step_idx][branch],
            "hedge:45_55": hedge45_steps[step_idx][branch],
            "cutoff": (s1_sh["cutoff"], s2_sh["cutoff"], s3_sh["cutoff"])[step_idx][branch],
        }
        return {
            "id": fid, "step": step_id, "sentence": fid,
            "golden": gold_map[branch], "family": fam_vals,
            "lattice": lat_map, "routes": r_map,
        }

    figures_spec = [
        make_step_fig("S1_LYON_xol", "Step1", "LYON-CHIM", 0),
        make_step_fig("S1_MARS_xol", "Step1", "MARS-PORT", 0),
        make_step_fig("S1_LILL_xol", "Step1", "LILL-TEXT", 0),
        make_step_fig("S2_NANT_captive", "Step2", "NANT-NAVA", 1),
        make_step_fig("S2_STRAS_captive", "Step2", "STRAS-MACH", 1),
        make_step_fig("S3_TOUL_iot", "Step3", "TOUL-AERO", 2),
        make_step_fig("S3_GREN_iot", "Step3", "GREN-ELEC", 2),
    ]

    stumps_spec = {
        "S1": {
            "axis": "unit",
            "opens": "LYON-CHIM",
            "said_out_loud": (
                "72-hour industrial-corridor catastrophe events strike co-located insured sites simultaneously, "
                "so per-occurrence XoL recoveries (EUR 3.50M xs EUR 1.20M) scale nonlinearly with 2027 cluster "
                "site concentration rather than proportionally with branch TIV or total site count."
            ),
            "steps_left": 4,
            "precedents": ["L35", "N01", "L39"],
            "sides": {"over": over_s1_tot},
            "one_fact_shortcut": {
                "members": ofs_s1_tot,
                "figures": {
                    "S1_LYON_xol": s1_sh["ofs"]["LYON-CHIM"],
                    "S1_MARS_xol": s1_sh["ofs"]["MARS-PORT"],
                    "S1_LILL_xol": s1_sh["ofs"]["LILL-TEXT"],
                },
            },
        },
        "S2": {
            "axis": "who",
            "opens": "NANT-NAVA",
            "said_out_loud": (
                "Inuring captive stop-loss treaties attach at the parent holding group across all sister "
                "subsidiaries in all seven branches after effective 2027 M&A consolidations, under correlated "
                "parent-group annual operational loss volatility."
            ),
            "steps_left": 4,
            "precedents": ["L08", "L16", "N09"],
            "sides": {"over": over_s2_tot},
            "one_fact_shortcut": {
                "members": ofs_s2_tot,
                "figures": {
                    "S2_NANT_captive": s2_sh["ofs"]["NANT-NAVA"],
                    "S2_STRAS_captive": s2_sh["ofs"]["STRAS-MACH"],
                },
            },
        },
        "S3": {
            "axis": "against",
            "opens": "TOUL-AERO",
            "said_out_loud": (
                "Mandatory 2027 IoT endorsement machinery-breakdown savings require instrumental-variable LATE "
                "from randomized regional subsidy vouchers applied strictly to each branch's incremental "
                "compliance jump above its actual 2026 baseline penetration."
            ),
            "steps_left": 4,
            "precedents": ["L23", "N19", "L40"],
            "sides": {"over": over_s3_tot},
            "one_fact_shortcut": {
                "members": ofs_s3_tot,
                "figures": {
                    "S3_TOUL_iot": s3_sh["ofs"]["TOUL-AERO"],
                    "S3_GREN_iot": s3_sh["ofs"]["GREN-ELEC"],
                },
            },
        },
    }

    steps_spec = {
        "Step1": {
            "title": "Projected 2027 72-hour industrial-corridor occurrence XoL recovery via cluster support modeling",
            "stumps": ["S1"],
            "share": 25.0,
        },
        "Step2": {
            "title": "Projected 2027 inuring parent-group captive stop-loss credit via sister pooling and group volatility",
            "stumps": ["S2"],
            "share": 25.0,
        },
        "Step3": {
            "title": "Projected 2027 mandatory IoT endorsement machinery-breakdown savings via IV LATE and incremental compliance",
            "stumps": ["S3"],
            "share": 25.0,
        },
    }

    spec = {
        "task": "ag_task10",
        "rubric": "v6",
        "v4_hardened": True,
        "call": "lines",
        "members": members_spec,
        "stumps": stumps_spec,
        "steps": steps_spec,
        "lattice": lattice_tot,
        "falsification": {
            "check": (
                "Three native-unit 2025-2026 held-out falsification checks (zero 2027 target observed): "
                "F1 out-of-time 2025-2026 shifted-cluster (expand vs contract) 72h XoL recovery MAE (EUR M/cluster-yr); "
                "F2 out-of-time 2025-2026 exposure-stratum parent-group captive stop-loss recovery MAE (EUR M/group-yr); "
                "F3 out-of-time 2025 high-compliance prerequisite trial ceded loss-reduction error (EUR M/100M TIV)."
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
            "generous": generous_tot,
            "calibrated": {
                "none": (
                    "No shipped file observes 2027 property claims, 2027 working-layer captive recoveries, "
                    "or 2027 mandatory machinery-breakdown losses; forcing rests solely on native-unit "
                    "2025-2026 held-out checks F1 to F3."
                )
            },
            "hedge": hedge_tot,
            "hedge:45_55": hedge45_tot,
            "cutoff": cutoff_tot,
        },
        "figures": figures_spec,
    }
    return spec, dict(
        s1_world=s1_world, s2_world=s2_world, s3_world=s3_world,
        s1_gold=s1_gold, s2_gold=s2_gold, s3_gold=s3_gold, s3_late_gold=s3_late_gold,
        s1_sh=s1_sh, s2_sh=s2_sh, s3_sh=s3_sh,
        gold_tot=gold_tot, truth_tot=truth_tot, fal=fal, v_combos=v_combos,
        s1_vars=s1_vars, s2_vars=s2_vars, s3_vars=s3_vars,
    )


if __name__ == "__main__":
    spec, aux = build_spec()
    print("=== Step 1 (XoL), Step 2 (Captive), Step 3 (IoT), Firm Cost, Net Surplus vs 0.00 EUR M ===")
    for b in BRANCHES:
        cost = BRANCH_META[b]["firm_cost_2027"]
        print(
            f"  {b:10s}: S1={aux['s1_gold'][b]:5.2f} (dir={aux['s1_sh']['direct'][b]:4.2f}, rig={aux['s1_sh']['rigorous'][b]:4.2f}, ofs={aux['s1_sh']['ofs'][b]:4.2f}, ov={aux['s1_sh']['over'][b]:4.2f}) "
            f"| S2={aux['s2_gold'][b]:5.2f} (dir={aux['s2_sh']['direct'][b]:4.2f}, rig={aux['s2_sh']['rigorous'][b]:4.2f}, ofs={aux['s2_sh']['ofs'][b]:4.2f}, ov={aux['s2_sh']['over'][b]:4.2f}) "
            f"| S3={aux['s3_gold'][b]:5.2f} (dir={aux['s3_sh']['direct'][b]:4.2f}, rig={aux['s3_sh']['rigorous'][b]:4.2f}, ofs={aux['s3_sh']['ofs'][b]:4.2f}, ov={aux['s3_sh']['over'][b]:4.2f}) "
            f"| Cost={cost:4.2f} | Surp={aux['gold_tot'][b]:+6.2f} ({'SWITCH' if aux['gold_tot'][b] >= 0 else 'RETAIN'})"
        )
    print("S3 LATE savings/1M TIV:", round(aux["s3_late_gold"], 5), "| P_2026:", {b: round(v, 3) for b, v in aux["s3_world"]["p2026_obs"].items()})
    print("Falsification:", {k: {rk: round(rv, 3) for rk, rv in v.items()} for k, v in aux["fal"].items()})
    sys.exit(corelib.run(spec))
