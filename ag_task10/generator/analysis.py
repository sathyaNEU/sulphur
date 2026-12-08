#!/usr/bin/env python3
"""Strictly blind operational data loader and 31-variant + 1,000-Cartesian analysis engine for ag_task10 v3.

ZERO imports from core.py! Every single number is computed purely from the shipped pack files in target/.
"""
import csv
import datetime as dt
import os
import numpy as np
import openpyxl
from scipy.optimize import minimize_scalar
from scipy.special import erf
from scipy.stats import gamma as gamma_dist, t as t_dist

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")

THRESHOLD_SURPLUS = 0.00  # MAIR-RE-2027 Sec 2.1 inclusive Switch threshold (EUR M)
S1_MC_SEED = 3124         # Seed for Step 1 compound cluster-event MC (1097 + 2027)
S2_MC_SEED = 4124         # Seed for Step 2 subsidiary pro-rata / heavy-tail MC (1097 + 3027)
F1_MC_SEED = 6198         # Seed for F1 held-out cluster MC (1097 + 5101)
CAT_PERILS = frozenset({"CONVECTIVE_HAIL_WIND", "FLOOD_STORM_SURGE", "REGIONAL_GRID_SURGE"})


def _norm_cdf(x):
    return 0.5 * (1.0 + erf(np.asarray(x, dtype=float) / np.sqrt(2.0)))


def lognormal_stoploss(mean_val, log_sigma, attach, limit):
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


def _read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _read_xlsx_sheet(path, sheet_name=None):
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    ws = wb[sheet_name] if sheet_name else wb.active
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    headers = [str(h).strip() for h in rows[0]]
    return [dict(zip(headers, r)) for r in rows[1:] if any(v is not None for v in r)]


def _ols_resid(vec, X_ctrl, w=None):
    if w is None:
        coef, *_ = np.linalg.lstsq(X_ctrl, vec, rcond=None)
        return vec - X_ctrl @ coef
    sw = np.sqrt(np.maximum(w, 1e-12))
    coef, *_ = np.linalg.lstsq(X_ctrl * sw[:, None], vec * sw, rcond=None)
    return vec - X_ctrl @ coef


def load_pack(target_dir=None):
    tdir = target_dir or TARGET_DIR

    # 1. Crosswalk & canonical branches
    xwalk_rows = _read_csv(os.path.join(tdir, "branch_code_crosswalk.csv"))
    leg_to_canon = {r["legacy_branch_code"]: r["branch_code"] for r in xwalk_rows}
    branches = [r["branch_code"] for r in xwalk_rows]
    branch_names = {r["branch_code"]: r["branch_name"] for r in xwalk_rows}

    def canon(b):
        return leg_to_canon.get(b, b)

    # 2. Binding 2027 firm quotes (quote_status == FIRM_2027)
    q_rows = _read_xlsx_sheet(os.path.join(tdir, "reinsurance_program_quotes_2027.xlsx"), "Renewal_Quotes_2027")
    firm_costs = {}
    indicative_dropped = 0
    for r in q_rows:
        if r["quote_status"] == "FIRM_2027":
            firm_costs[canon(str(r["branch_code"]))] = float(r["net_program_cost_eur_m"])
        else:
            indicative_dropped += 1

    # 3. Step 1 files: XoL treaty terms, site schedules 2019-2027, property claims 2019-2026
    xol_row = _read_csv(os.path.join(tdir, "xol_treaty_terms_2027.csv"))[0]
    xol_attach = float(xol_row["attachment_eur_m"])
    xol_limit = float(xol_row["limit_eur_m"])
    xol_hours = float(xol_row["hours_clause_hours"])

    sched_raw = _read_csv(os.path.join(tdir, "insured_site_schedule_2019_2027.csv"))
    sites_by_year = {yr: [] for yr in range(2019, 2028)}
    active_map = {}
    cluster_branch = {}
    site_tiv_lookup = {}
    for r in sched_raw:
        yr = int(r["policy_year"])
        b = canon(r["branch_code"])
        cid = r["zone_cluster_id"]
        sid = r["site_id"]
        tiv = float(r["tiv_eur_m"])
        rec = dict(year=yr, branch=b, cluster_id=cid, site_id=sid, tiv_eur_m=tiv)
        sites_by_year[yr].append(rec)
        active_map.setdefault((yr, cid), []).append(rec)
        cluster_branch[cid] = b
        site_tiv_lookup[(yr, sid)] = tiv
    clusters = sorted(cluster_branch.keys())

    prop_raw = _read_csv(os.path.join(tdir, "site_property_claims_2019_2026.csv"))
    seen_pcl = set()
    prop_clean = []
    prop_dups = 0
    for r in prop_raw:
        cid_key = r["claim_id"]
        if cid_key in seen_pcl:
            prop_dups += 1
            continue
        seen_pcl.add(cid_key)
        yr = int(r["policy_year"])
        ts_dt = dt.datetime.strptime(r["loss_timestamp"], "%Y-%m-%d %H:%M:%S")
        hr_yr = (ts_dt - dt.datetime(yr, 1, 1, 0, 0, 0)).total_seconds() / 3600.0
        sid = r["site_id"]
        prop_clean.append(dict(
            claim_id=cid_key,
            year=yr,
            branch=canon(r["branch_code"]),
            cluster_id=r["zone_cluster_id"],
            site_id=sid,
            peril_group=r["peril_group"],
            tiv_eur_m=site_tiv_lookup[(yr, sid)],
            hour_of_year=hr_yr,
            gross_claim_eur_m=float(r["gross_claim_eur_m"]),
        ))

    # 4. Step 2 files: captive terms, corporate hierarchy 2019-2027, individual working claims 2019-2026, settlement ledger
    gterms_raw = _read_csv(os.path.join(tdir, "group_captive_terms_2026.csv"))
    group_terms = {
        r["parent_group_id"]: dict(
            name=r["parent_group_name"],
            attach=float(r["attachment_eur_m"]),
            limit=float(r["limit_eur_m"]),
        )
        for r in gterms_raw
    }

    hier_raw = _read_csv(os.path.join(tdir, "corporate_group_hierarchy_2019_2027.csv"))
    subs_map = {}
    for r in hier_raw:
        yr = int(r["effective_year"])
        sid = r["subsidiary_id"]
        b = canon(r["branch_code"])
        srec = subs_map.setdefault(sid, dict(sub_id=sid, branch=b, exps={}, groups={}))
        srec["exps"][yr] = float(r["rev_exposure_eur_m"])
        srec["groups"][yr] = r["parent_group_id"]
    subsidiaries = [subs_map[k] for k in sorted(subs_map)]

    wcl_raw = _read_csv(os.path.join(tdir, "subsidiary_working_losses_2019_2026.csv"))
    seen_wcl = set()
    wcl_dups = 0
    sub_yr_loss = {}
    wcl_clean_count = 0
    for r in wcl_raw:
        wid = r["working_claim_id"]
        if wid in seen_wcl:
            wcl_dups += 1
            continue
        seen_wcl.add(wid)
        wcl_clean_count += 1
        key = (int(r["policy_year"]), r["subsidiary_id"])
        sub_yr_loss[key] = sub_yr_loss.get(key, 0.0) + float(r["settled_loss_keur"]) / 1000.0

    sub_year_rows = []
    for yr in range(2019, 2027):
        for s in subsidiaries:
            sub_year_rows.append(dict(
                year=yr,
                sub_id=s["sub_id"],
                branch=s["branch"],
                parent_group_id=s["groups"][yr],
                rev_exposure_eur_m=s["exps"][yr],
                working_loss_eur_m=sub_yr_loss.get((yr, s["sub_id"]), 0.0),
            ))

    ledger_raw = _read_csv(os.path.join(tdir, "captive_settlement_ledger_2019_2026.csv"))
    group_year_rows = [
        dict(
            year=int(r["settlement_year"]),
            parent_group_id=r["parent_group_id"],
            total_exposure_eur_m=float(r["total_exposure_eur_m"]),
            group_working_loss_eur_m=float(r["group_working_loss_eur_m"]),
            captive_recovery_eur_m=float(r["captive_recovery_eur_m"]),
        )
        for r in ledger_raw
    ]

    # 5. Step 3 files: machinery plant register, pilot quarters 2021-2026, rollout 2027
    plants_raw = _read_csv(os.path.join(tdir, "machinery_plant_register_2026.csv"))
    plant_age_map = {r["plant_id"]: int(r["plant_age_yrs"]) for r in plants_raw}

    roll_rows = _read_xlsx_sheet(os.path.join(tdir, "branch_endorsement_rollout_2027.xlsx"), "IoT_Rollout_2027")
    p2027_target = {canon(str(r["branch_code"])): float(r["mandatory_compliance_target_2027"]) for r in roll_rows}
    tiv_2027_s3 = {canon(str(r["branch_code"])): float(r["machinery_tiv_2027_eur_m"]) for r in roll_rows}

    mbp_raw = _read_csv(os.path.join(tdir, "machinery_breakdown_pilot_2021_2026.csv"))
    seen_mbp = set()
    mbp_dups = 0
    plant_qtr_rows = []
    py_agg = {}
    for r in mbp_raw:
        pid_key = r["pilot_record_id"]
        if pid_key in seen_mbp:
            mbp_dups += 1
            continue
        seen_mbp.add(pid_key)
        yr = int(r["policy_year"])
        q = int(r["quarter"][1:])
        b = canon(r["branch_code"])
        pl = r["plant_id"]
        ptiv = float(r["machinery_tiv_eur_m"])
        z = int(r["subsidy_voucher_offered"])
        d = int(r["sensor_installed"])
        loss = float(r["ceded_mb_loss_eur_m"])
        rec = dict(
            year=yr, quarter=q, wave=r["wave_code"], plant_id=pl, branch=b,
            district_id=r["district_id"], mach_class=r["machinery_class"],
            plant_age_yrs=plant_age_map[pl], machinery_tiv_eur_m=ptiv,
            subsidy_voucher_offered=z, sensor_installed=d, ceded_mb_loss_eur_m=loss,
        )
        plant_qtr_rows.append(rec)
        py_k = (yr, pl)
        if py_k not in py_agg:
            py_agg[py_k] = dict(rec)
            py_agg[py_k].pop("quarter", None)
        else:
            py_agg[py_k]["ceded_mb_loss_eur_m"] += loss

    plant_year_rows = [py_agg[k] for k in sorted(py_agg)]

    hist_claim_clusters = sorted({r["cluster_id"] for r in prop_clean})
    cat_by_cy = {}
    for r in prop_clean:
        if r["peril_group"] in CAT_PERILS:
            cat_by_cy.setdefault((r["year"], r["cluster_id"]), []).append(r["hour_of_year"])
    min_cat_gap_h = float("inf")
    for hrs in cat_by_cy.values():
        hrs_s = sorted(hrs)
        # Group claims within 72h into distinct corridor events first, then measure gap between consecutive events
        ev_starts = []
        i, n = 0, len(hrs_s)
        while i < n:
            j = i + 1
            while j < n and (hrs_s[j] - hrs_s[i]) <= xol_hours:
                j += 1
            ev_starts.append((hrs_s[i], hrs_s[j - 1]))
            i = j
        for k in range(1, len(ev_starts)):
            gap_h = ev_starts[k][0] - ev_starts[k - 1][1]
            if gap_h < min_cat_gap_h:
                min_cat_gap_h = gap_h

    controls = dict(
        prop_raw_rows=len(prop_raw),
        prop_dups_dropped=prop_dups,
        prop_clean_rows=len(prop_clean),
        wcl_raw_rows=len(wcl_raw),
        wcl_dups_dropped=wcl_dups,
        wcl_clean_rows=wcl_clean_count,
        mbp_raw_rows=len(mbp_raw),
        mbp_dups_dropped=mbp_dups,
        mbp_clean_rows=len(plant_qtr_rows),
        indicative_quotes_dropped=indicative_dropped,
        firm_quotes_retained=len(firm_costs),
        group_count=len(group_terms),
        subsidiary_count=len(subsidiaries),
        plant_count=len(plants_raw),
        cluster_count=len(clusters),
        hist_cluster_count=len(hist_claim_clusters),
        min_cat_peril_gap_days=round(min_cat_gap_h / 24.0, 2),
        sites_2027_count=len(sites_by_year[2027]),
        total_firm_cost_2027=round(sum(firm_costs.values()), 2),
    )

    return dict(
        branches=branches,
        branch_names=branch_names,
        firm_costs=firm_costs,
        xol_attach=xol_attach,
        xol_limit=xol_limit,
        xol_hours=xol_hours,
        clusters=clusters,
        cluster_branch=cluster_branch,
        sites_by_year=sites_by_year,
        active_map=active_map,
        prop_claims=prop_clean,
        group_terms=group_terms,
        subsidiaries=subsidiaries,
        sub_year_rows=sub_year_rows,
        group_year_rows=group_year_rows,
        plant_qtr_rows=plant_qtr_rows,
        plant_year_rows=plant_year_rows,
        p2027_target=p2027_target,
        tiv_2027_s3=tiv_2027_s3,
        controls=controls,
    )


# =============================================================================
# STEP 1 BLIND ESTIMATION (10 VARIANTS) & SHORTCUTS
# =============================================================================

def _group_claims_window(claims, attach, limit, window_hours=72.0, single_linkage=False):
    by_cy = {}
    for row in claims:
        by_cy.setdefault((row["year"], row["branch"], row["cluster_id"]), []).append(row)
    occs = []
    for (yr, b, cid), rows in by_cy.items():
        rows_sorted = sorted(rows, key=lambda r: r["hour_of_year"])
        i, n = 0, len(rows_sorted)
        while i < n:
            j = i + 1
            while j < n:
                ref_h = rows_sorted[j - 1]["hour_of_year"] if single_linkage else rows_sorted[i]["hour_of_year"]
                if (rows_sorted[j]["hour_of_year"] - ref_h) <= window_hours:
                    j += 1
                else:
                    break
            grp = rows_sorted[i:j]
            tot_loss = sum(r["gross_claim_eur_m"] for r in grp)
            occs.append(dict(
                year=yr, branch=b, cluster_id=cid,
                n_claims=len(grp), n_sites_hit=len({r["site_id"] for r in grp}),
                occ_loss=tot_loss,
                xol_rec=min(max(tot_loss - attach, 0.0), limit),
                claims=grp,
            ))
            i = j
    return occs


def fit_s1(data, mode="golden", train_years=None):
    branches = data["branches"]
    attach, limit = data["xol_attach"], data["xol_limit"]
    if train_years is None:
        train_years = list(range(2019, 2027))
    if mode == "recent_6y":
        train_years = [y for y in train_years if y >= 2021]

    win_h = 48.0 if mode == "window_48h" else (96.0 if mode == "window_96h" else data["xol_hours"])
    sl_flag = mode == "single_linkage_72h"
    sub_claims = [r for r in data["prop_claims"] if r["year"] in train_years]
    if mode in ("cat_peril_direct_mle", "cat_peril_multi_mle"):
        sub_claims = [r for r in sub_claims if r["peril_group"] in CAT_PERILS]
    occs = _group_claims_window(sub_claims, attach, limit, window_hours=win_h, single_linkage=sl_flag)

    active_map = data["active_map"]
    n_act_lk = {(yr, cid): len(rows) for (yr, cid), rows in active_map.items()}
    multi_occs, sev_ratios = [], []
    if mode == "cat_peril_direct_mle":
        for o in occs:
            n_act = n_act_lk.get((o["year"], o["cluster_id"]), 0)
            if o["n_sites_hit"] >= 1 and n_act >= 1:
                multi_occs.append(dict(o, n_act=n_act))
                for cl in o["claims"]:
                    sev_ratios.append(cl["gross_claim_eur_m"] / max(cl["tiv_eur_m"], 1e-6))
        sev_ratios = np.asarray(sev_ratios, dtype=float)
        n_arr = np.array([o["n_act"] for o in multi_occs if o["n_act"] >= 2], dtype=float)
        k_arr = np.array([o["n_sites_hit"] for o in multi_occs if o["n_act"] >= 2], dtype=float)
        res_opt = minimize_scalar(
            lambda p: -float(np.sum(k_arr * np.log(p) + (n_arr - k_arr) * np.log(1 - p) - np.log(np.maximum(1 - (1 - p) ** n_arr, 1e-12)))),
            bounds=(0.15, 0.95), method="bounded",
        )
        p_hat = float(res_opt.x)
        p_hat_cont = p_hat
        denom_cy, obs_multi_cy = 0.0, 0.0
        cluster_denom, cluster_obs = {}, {}
        for yr in train_years:
            for cid in data["clusters"]:
                n_act = n_act_lk.get((yr, cid), 0)
                if n_act >= 1:
                    p_ge1 = 1.0 - (1.0 - p_hat) ** n_act
                    denom_cy += p_ge1
                    cluster_denom[cid] = cluster_denom.get(cid, 0.0) + p_ge1
        for o in multi_occs:
            if o["n_act"] >= 1:
                obs_multi_cy += 1.0
                cluster_obs[o["cluster_id"]] = cluster_obs.get(o["cluster_id"], 0.0) + 1.0
        lam_pool = obs_multi_cy / max(denom_cy, 1e-9)
        lam_cont = lam_pool
    else:
        for o in occs:
            n_act = n_act_lk.get((o["year"], o["cluster_id"]), 0)
            if o["n_sites_hit"] >= 2 and n_act >= 2:
                multi_occs.append(dict(o, n_act=n_act))
                for cl in o["claims"]:
                    sev_ratios.append(cl["gross_claim_eur_m"] / max(cl["tiv_eur_m"], 1e-6))

        sev_ratios = np.asarray(sev_ratios, dtype=float)
        n_min_p = 3 if mode == "cutoff_n3_n2" else 4
        n_min_l = 2 if mode == "cutoff_n3_n2" else 3
        n_arr = np.array([o["n_act"] for o in multi_occs if o["n_act"] >= n_min_p], dtype=float)
        k_arr = np.array([o["n_sites_hit"] for o in multi_occs if o["n_act"] >= n_min_p], dtype=float)
        def _nll_ge2(p):
            return -float(np.sum(k_arr * np.log(p) + (n_arr - k_arr) * np.log(1 - p) - np.log(np.maximum(1 - (1 - p) ** n_arr - n_arr * p * (1 - p) ** (n_arr - 1), 1e-12))))
        p_grid = np.linspace(0.30, 0.90, 241)
        p_hat = float(p_grid[int(np.argmin([_nll_ge2(p) for p in p_grid]))])
        p_hat_cont = float(minimize_scalar(_nll_ge2, bounds=(0.30, 0.90), method="bounded").x)

        denom_cy, obs_multi_cy, denom_cont = 0.0, 0.0, 0.0
        cluster_denom, cluster_obs = {}, {}
        for yr in train_years:
            for cid in data["clusters"]:
                n_act = n_act_lk.get((yr, cid), 0)
                if n_act >= n_min_l:
                    p_ge2 = 1.0 - (1.0 - p_hat) ** n_act - n_act * p_hat * (1.0 - p_hat) ** (n_act - 1.0)
                    denom_cy += p_ge2
                    cluster_denom[cid] = cluster_denom.get(cid, 0.0) + p_ge2
                    denom_cont += 1.0 - (1.0 - p_hat_cont) ** n_act - n_act * p_hat_cont * (1.0 - p_hat_cont) ** (n_act - 1.0)
        for o in multi_occs:
            if o["n_act"] >= n_min_l:
                obs_multi_cy += 1.0
                cluster_obs[o["cluster_id"]] = cluster_obs.get(o["cluster_id"], 0.0) + 1.0
        lam_pool = obs_multi_cy / max(denom_cy, 1e-9)
        lam_cont = obs_multi_cy / max(denom_cont, 1e-9)

    log_sr = np.log(np.maximum(sev_ratios, 1e-6))
    mu_ln_hat = float(np.mean(log_sr))
    sig_ln_hat = float(np.std(log_sr, ddof=1))
    sr_mean_hat = float(np.mean(sev_ratios))
    sr_var_hat = float(np.var(sev_ratios, ddof=1))

    meta = dict(
        p_hit=p_hat,
        p_hit_cont=p_hat_cont,
        lam_pool=lam_pool,
        lam_cont=lam_cont,
        mu_ln=mu_ln_hat,
        sig_ln=sig_ln_hat,
        sr_mean=sr_mean_hat,
        sr_sd=float(np.sqrt(sr_var_hat)),
        n_multi_occs=len(multi_occs),
        n_all_occs=len(occs),
        mc_seed=S1_MC_SEED,
        n_mc=25000,
    )

    if mode in ("analytic_lognormal_compound", "analytic_gamma_compound"):
        out = {b: 0.0 for b in branches}
        for cid in data["clusters"]:
            act_2027 = active_map.get((2027, cid), [])
            if not act_2027:
                continue
            b = data["cluster_branch"][cid]
            tivs = np.array([r["tiv_eur_m"] for r in act_2027], dtype=float)
            mean_ev = p_hat * sr_mean_hat * float(np.sum(tivs))
            var_single = p_hat * (sr_var_hat + (1.0 - p_hat) * sr_mean_hat ** 2)
            var_ev = var_single * float(np.sum(tivs ** 2))
            cv_ev = np.sqrt(max(var_ev, 1e-12)) / max(mean_ev, 1e-12)
            if mode == "analytic_gamma_compound":
                rec_ev = gamma_stoploss(mean_ev, cv_ev, attach, limit)
            else:
                rec_ev = lognormal_stoploss(mean_ev, float(np.sqrt(np.log(1.0 + cv_ev ** 2))), attach, limit)
            out[b] += lam_pool * rec_ev
        return out, meta

    rng_mc = np.random.default_rng(S1_MC_SEED)
    n_mc = 25000
    out = {b: 0.0 for b in branches}
    for cid in data["clusters"]:
        act_2027 = active_map.get((2027, cid), [])
        if not act_2027:
            continue
        b = data["cluster_branch"][cid]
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
        out[b] += lam_c * float(np.mean(np.clip(ev_losses - attach, 0.0, limit)))
    return out, meta


def s1_shortcuts(data):
    branches = data["branches"]
    attach, limit = data["xol_attach"], data["xol_limit"]
    occs = _group_claims_window(data["prop_claims"], attach, limit, window_hours=data["xol_hours"])
    years_all = list(range(2019, 2027))
    tiv_hist = {b: 0.0 for b in branches}
    tiv_2526 = {b: 0.0 for b in branches}
    tiv_2027 = {b: sum(r["tiv_eur_m"] for r in data["sites_by_year"][2027] if r["branch"] == b) for b in branches}
    sites_2027 = {b: sum(1 for r in data["sites_by_year"][2027] if r["branch"] == b) for b in branches}
    for yr in years_all:
        for r in data["sites_by_year"][yr]:
            tiv_hist[r["branch"]] += r["tiv_eur_m"]
            if yr >= 2025:
                tiv_2526[r["branch"]] += r["tiv_eur_m"]

    single_hist = {b: 0.0 for b in branches}
    for cl in data["prop_claims"]:
        single_hist[cl["branch"]] += min(max(cl["gross_claim_eur_m"] - attach, 0.0), limit)
    single_claim = {b: (single_hist[b] / max(tiv_hist[b], 1e-6)) * tiv_2027[b] for b in branches}

    xol_hist = {b: 0.0 for b in branches}
    xol_2426 = {b: 0.0 for b in branches}
    xol_2526 = {b: 0.0 for b in branches}
    for o in occs:
        xol_hist[o["branch"]] += o["xol_rec"]
        if o["year"] >= 2024:
            xol_2426[o["branch"]] += o["xol_rec"]
        if o["year"] >= 2025:
            xol_2526[o["branch"]] += o["xol_rec"]

    direct = {b: xol_2426[b] / 3.0 for b in branches}
    rigorous = {b: (xol_hist[b] / max(tiv_hist[b], 1e-6)) * tiv_2027[b] for b in branches}
    cutoff = {b: (xol_2526[b] / max(tiv_2526[b], 1e-6)) * tiv_2027[b] for b in branches}

    X_by, y_by = [], []
    for yr in years_all:
        for b in branches:
            n_b = sum(1 for r in data["sites_by_year"][yr] if r["branch"] == b)
            rec_b = sum(o["xol_rec"] for o in occs if o["year"] == yr and o["branch"] == b)
            X_by.append([1.0, float(n_b)])
            y_by.append(float(rec_b))
    coef_ofs, *_ = np.linalg.lstsq(np.asarray(X_by), np.asarray(y_by), rcond=None)
    ofs = {b: max(0.0, float(coef_ofs[0] + coef_ofs[1] * sites_2027[b])) for b in branches}

    dense_rate = xol_hist["LILL-TEXT"] / max(tiv_hist["LILL-TEXT"], 1e-6)
    over = {b: dense_rate * tiv_2027[b] for b in branches}
    return dict(direct=direct, rigorous=rigorous, ofs=ofs, cutoff=cutoff, over=over, single_claim=single_claim)


# =============================================================================
# STEP 2 BLIND ESTIMATION (10 VARIANTS) & SHORTCUTS
# =============================================================================

def fit_s2(data, mode="golden", train_years=None):
    branches = data["branches"]
    if train_years is None:
        train_years = list(range(2019, 2027))
    if mode == "recent_6y":
        train_years = [y for y in train_years if y >= 2021]
    elif mode == "recent_3y":
        train_years = [y for y in train_years if y >= 2024]

    rows = [r for r in data["sub_year_rows"] if r["year"] in train_years]
    rate_hat = sum(r["working_loss_eur_m"] for r in rows) / max(sum(r["rev_exposure_eur_m"] for r in rows), 1e-9)

    b_rate = {}
    for b in branches:
        br = [r for r in rows if r["branch"] == b]
        n_gy = len({(r["year"], r["parent_group_id"]) for r in br})
        raw_r = sum(r["working_loss_eur_m"] for r in br) / max(sum(r["rev_exposure_eur_m"] for r in br), 1e-9)
        cred_z = n_gy / (n_gy + 60.0)
        b_rate[b] = cred_z * raw_r + (1.0 - cred_z) * rate_hat

    gy_loss, gy_exp, gy_subs = {}, {}, {}
    for r in rows:
        k = (r["year"], r["parent_group_id"])
        gy_loss[k] = gy_loss.get(k, 0.0) + r["working_loss_eur_m"]
        gy_exp[k] = gy_exp.get(k, 0.0) + r["rev_exposure_eur_m"]
        gy_subs.setdefault(k, []).append(r)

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
    emp_cv = float(np.std(g_ratios, ddof=1) / max(float(np.mean(g_ratios)), 1e-9))
    sig_s_hat = float(np.std(sub_within_log_res, ddof=1)) if len(sub_within_log_res) > 5 else 0.24
    mean_hhi = float(np.mean([
        sum((sr["rev_exposure_eur_m"] / gy_exp[k]) ** 2 for sr in gy_subs[k])
        for k in gy_subs
    ]))
    sig_common_hat = float(np.sqrt(max(sig_g_hat ** 2 - mean_hhi * (sig_s_hat ** 2), 0.05)))

    # Direct settlement-ledger volatility check
    led_rows = [r for r in data["group_year_rows"] if r["year"] in train_years]
    led_rate = sum(r["group_working_loss_eur_m"] for r in led_rows) / max(sum(r["total_exposure_eur_m"] for r in led_rows), 1e-9)
    sig_led_hat = float(np.std([np.log(max(r["group_working_loss_eur_m"] / (r["total_exposure_eur_m"] * led_rate), 1e-6)) for r in led_rows], ddof=1))

    meta = dict(
        rate_hat=rate_hat,
        sig_g_hat=sig_g_hat,
        emp_cv=emp_cv,
        sig_common_hat=sig_common_hat,
        sig_s_hat=sig_s_hat,
        mean_hhi=mean_hhi,
        n_group_years=len(g_ratios),
        mc_seed=S2_MC_SEED,
        n_mc=30000,
    )

    rng_mc = np.random.default_rng(S2_MC_SEED)
    n_mc = 30000
    out = {b: 0.0 for b in branches}

    for g, term in data["group_terms"].items():
        g_subs = [s for s in data["subsidiaries"] if s["groups"][2027] == g]
        if not g_subs:
            continue
        if mode == "eb_branch_rate":
            mu_vec = np.array([s["exps"][2027] * b_rate[s["branch"]] for s in g_subs], dtype=float)
        elif mode == "ledger_direct_vol":
            mu_vec = np.array([s["exps"][2027] * led_rate for s in g_subs], dtype=float)
        else:
            mu_vec = np.array([s["exps"][2027] * rate_hat for s in g_subs], dtype=float)
        tot_mu = float(np.sum(mu_vec))
        w_vec = mu_vec / max(tot_mu, 1e-12)
        hhi_g = float(np.sum(w_vec ** 2))
        sig_eff_g = float(np.sqrt(sig_common_hat ** 2 + hhi_g * sig_s_hat ** 2))

        if mode in ("golden", "recent_6y", "eb_branch_rate"):
            e_cap_g = lognormal_stoploss(tot_mu, sig_eff_g, term["attach"], term["limit"])
            for s, w in zip(g_subs, w_vec):
                out[s["branch"]] += e_cap_g * w
        elif mode in ("pooled_lognormal", "recent_3y"):
            e_cap_g = lognormal_stoploss(tot_mu, sig_g_hat, term["attach"], term["limit"])
            for s, w in zip(g_subs, w_vec):
                out[s["branch"]] += e_cap_g * w
        elif mode == "ledger_direct_vol":
            e_cap_g = lognormal_stoploss(tot_mu, sig_led_hat, term["attach"], term["limit"])
            for s, w in zip(g_subs, w_vec):
                out[s["branch"]] += e_cap_g * w
        elif mode == "gamma_stoploss":
            cv_eff = float(np.sqrt(np.exp(sig_eff_g ** 2) - 1.0))
            e_cap_g = gamma_stoploss(tot_mu, cv_eff, term["attach"], term["limit"])
            for s, w in zip(g_subs, w_vec):
                out[s["branch"]] += e_cap_g * w
        elif mode == "gamma_mom_emp_cv":
            e_cap_g = gamma_stoploss(tot_mu, emp_cv, term["attach"], term["limit"])
            for s, w in zip(g_subs, w_vec):
                out[s["branch"]] += e_cap_g * w
        elif mode == "emp_ratio_boot":
            norm_ratios = g_ratios / float(np.mean(g_ratios))
            e_cap_g = float(np.mean(np.clip(tot_mu * norm_ratios - term["attach"], 0.0, term["limit"])))
            for s, w in zip(g_subs, w_vec):
                out[s["branch"]] += e_cap_g * w
        elif mode == "emp_boot_unrescaled":
            e_cap_g = float(np.mean(np.clip(tot_mu * g_ratios - term["attach"], 0.0, term["limit"])))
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
        elif mode == "t_heavy_tail_df12":
            df = 12.0
            scale_t = sig_eff_g * np.sqrt((df - 2.0) / df)
            draws_ln = np.clip(t_dist.rvs(df, loc=0.0, scale=scale_t, size=n_mc, random_state=rng_mc), -3.5, 3.5)
            mult = np.exp(draws_ln)
            mult = mult / float(np.mean(mult))
            e_cap_g = float(np.mean(np.clip(tot_mu * mult - term["attach"], 0.0, term["limit"])))
            for s, w in zip(g_subs, w_vec):
                out[s["branch"]] += e_cap_g * w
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

    return out, meta


def s2_shortcuts(data):
    branches = data["branches"]
    rows = data["sub_year_rows"]
    rate_hat = sum(r["working_loss_eur_m"] for r in rows) / max(sum(r["rev_exposure_eur_m"] for r in rows), 1e-9)
    gy_loss, gy_exp = {}, {}
    for r in rows:
        k = (r["year"], r["parent_group_id"])
        gy_loss[k] = gy_loss.get(k, 0.0) + r["working_loss_eur_m"]
        gy_exp[k] = gy_exp.get(k, 0.0) + r["rev_exposure_eur_m"]
    sig_g_hat = float(np.std([np.log(max(gy_loss[k] / (gy_exp[k] * rate_hat), 1e-6)) for k in gy_loss], ddof=1))

    def hist_credit(yr_min):
        cred = {b: 0.0 for b in branches}
        exp_h = {b: 0.0 for b in branches}
        for yr in range(yr_min, 2027):
            yr_rows = [r for r in rows if r["year"] == yr]
            for g, term in data["group_terms"].items():
                gr = [r for r in yr_rows if r["parent_group_id"] == g]
                if not gr:
                    continue
                y_g = sum(r["working_loss_eur_m"] for r in gr)
                cap_g = min(max(y_g - term["attach"], 0.0), term["limit"])
                for r in gr:
                    cred[r["branch"]] += cap_g * (r["working_loss_eur_m"] / max(y_g, 1e-12))
                    exp_h[r["branch"]] += r["rev_exposure_eur_m"]
        exp_2027 = {b: sum(s["exps"][2027] for s in data["subsidiaries"] if s["branch"] == b) for b in branches}
        return {b: (cred[b] / max(exp_h[b], 1e-9)) * exp_2027[b] for b in branches}

    direct = hist_credit(2024)
    cutoff = hist_credit(2025)

    rigorous = {b: 0.0 for b in branches}
    for b in branches:
        for g, term in data["group_terms"].items():
            bg_subs = [s for s in data["subsidiaries"] if s["branch"] == b and s["groups"][2027] == g]
            if not bg_subs:
                continue
            mu_bg = sum(s["exps"][2027] for s in bg_subs) * rate_hat
            rigorous[b] += lognormal_stoploss(mu_bg, sig_g_hat, term["attach"], term["limit"])

    ofs = {b: 0.0 for b in branches}
    for g, term in data["group_terms"].items():
        g_subs = [s for s in data["subsidiaries"] if s["groups"][2027] == g]
        if not g_subs:
            continue
        mu_vec = np.array([s["exps"][2027] * rate_hat for s in g_subs], dtype=float)
        tot_mu = float(np.sum(mu_vec))
        det_cap = min(max(tot_mu - term["attach"], 0.0), term["limit"])
        for s, m_s in zip(g_subs, mu_vec):
            ofs[s["branch"]] += det_cap * (m_s / max(tot_mu, 1e-12))

    over = {b: 0.0 for b in branches}
    for g, term in data["group_terms"].items():
        g_subs = [s for s in data["subsidiaries"] if s["groups"][2026] == g]
        if not g_subs:
            continue
        mu_vec = np.array([s["exps"][2027] * rate_hat for s in g_subs], dtype=float)
        tot_mu = float(np.sum(mu_vec))
        e_cap_g = lognormal_stoploss(tot_mu, sig_g_hat * 1.35, term["attach"], term["limit"])
        for s, m_s in zip(g_subs, mu_vec):
            over[s["branch"]] += e_cap_g * (m_s / max(tot_mu, 1e-12))

    return dict(direct=direct, rigorous=rigorous, ofs=ofs, cutoff=cutoff, over=over)


# =============================================================================
# STEP 3 BLIND ESTIMATION (10 VARIANTS) & SHORTCUTS
# =============================================================================

def fit_s3(data, mode="golden", years_iv=None):
    branches = data["branches"]
    if years_iv is None:
        years_iv = [2021, 2022, 2023, 2024]
    if mode == "include_2025_wave":
        years_iv = [2021, 2022, 2023, 2024, 2025]
    elif mode == "trial_2025_2sls":
        years_iv = [2025]

    if mode == "plant_quarter_2sls":
        rows = [r for r in data["plant_qtr_rows"] if r["year"] in years_iv]
        rate_scale = 4.0
    else:
        rows = [r for r in data["plant_year_rows"] if r["year"] in years_iv]
        rate_scale = 1.0

    y = np.array([rate_scale * r["ceded_mb_loss_eur_m"] / max(r["machinery_tiv_eur_m"], 1e-6) for r in rows], dtype=float)
    d = np.array([float(r["sensor_installed"]) for r in rows], dtype=float)
    z = np.array([float(r["subsidy_voucher_offered"]) for r in rows], dtype=float)
    w = np.array([float(r["machinery_tiv_eur_m"]) for r in rows], dtype=float)

    if mode == "winsor_99":
        y = np.minimum(y, float(np.percentile(y, 99.0)))

    r26 = [r for r in data["plant_year_rows"] if r["year"] == 2026]
    p2026 = {}
    for b in branches:
        br = [r for r in r26 if r["branch"] == b]
        if mode in ("plant_count_p2026", "unweighted_2sls_pcnt"):
            p2026[b] = float(np.mean([r["sensor_installed"] for r in br]))
        else:
            p2026[b] = sum(r["machinery_tiv_eur_m"] * r["sensor_installed"] for r in br) / max(
                sum(r["machinery_tiv_eur_m"] for r in br), 1e-9
            )
    p2027 = data["p2027_target"]
    tiv_2027 = data["tiv_2027_s3"]

    # First-stage diagnostics on active sample
    w1, w0 = w * z, w * (1.0 - z)
    fs_d = float(np.sum(w1 * d) / np.sum(w1) - np.sum(w0 * d) / np.sum(w0))
    itt_y = float(np.sum(w1 * y) / np.sum(w1) - np.sum(w0 * y) / np.sum(w0))
    # First-stage F-stat (plant-year OLS)
    n_obs = len(d)
    d_mean = float(np.mean(d))
    d_z1, d_z0 = float(np.mean(d[z == 1])), float(np.mean(d[z == 0]))
    d_hat = np.where(z == 1, d_z1, d_z0)
    ssr_fs = float(np.sum((d - d_hat) ** 2))
    ssm_fs = float(np.sum((d_hat - d_mean) ** 2))
    fs_fstat = (ssm_fs / 1.0) / (ssr_fs / max(n_obs - 2, 1))

    if mode == "wald_unadj":
        late = itt_y / fs_d
    elif mode == "wald_unweighted":
        late = float((np.mean(y[z == 1]) - np.mean(y[z == 0])) / (np.mean(d[z == 1]) - np.mean(d[z == 0])))
    elif mode == "twfe_iv_2025":
        # Within-plant DiD-IV: 2025 prerequisite district trial vs 2021-2024 plant baseline
        by_pl = {}
        for r in data["plant_year_rows"]:
            if r["year"] <= 2025:
                by_pl.setdefault(r["plant_id"], {})[r["year"]] = r
        dy_l, dd_l, z25_l, w_l = [], [], [], []
        for pl, ymap in by_pl.items():
            if 2025 not in ymap:
                continue
            pre = [ymap[yr] for yr in (2021, 2022, 2023, 2024) if yr in ymap]
            if not pre:
                continue
            r25 = ymap[2025]
            y25 = r25["ceded_mb_loss_eur_m"] / max(r25["machinery_tiv_eur_m"], 1e-6)
            ypre = float(np.mean([r["ceded_mb_loss_eur_m"] / max(r["machinery_tiv_eur_m"], 1e-6) for r in pre]))
            d25 = float(r25["sensor_installed"])
            dpre = float(np.mean([float(r["sensor_installed"]) for r in pre]))
            dy_l.append(y25 - ypre)
            dd_l.append(d25 - dpre)
            z25_l.append(float(r25["subsidy_voucher_offered"]))
            w_l.append(float(r25["machinery_tiv_eur_m"]))
        dy_a, dd_a, z25_a, w_a = np.asarray(dy_l), np.asarray(dd_l), np.asarray(z25_l), np.asarray(w_l)
        w1a, w0a = w_a * z25_a, w_a * (1.0 - z25_a)
        did_y = float(np.sum(w1a * dy_a) / np.sum(w1a) - np.sum(w0a * dy_a) / np.sum(w0a))
        did_d = float(np.sum(w1a * dd_a) / np.sum(w1a) - np.sum(w0a * dd_a) / np.sum(w0a))
        late = did_y / did_d
    elif mode == "twfe_plant_year":
        # Balanced 2021-2026 Plant + Year Two-Way Fixed Effects (TIV-weighted)
        all_py = [r for r in data["plant_year_rows"] if 2021 <= r["year"] <= 2026]
        pl_ids = sorted({r["plant_id"] for r in all_py})
        yrs_all = [2021, 2022, 2023, 2024, 2025, 2026]
        p_idx = {pl: i for i, pl in enumerate(pl_ids)}
        y_idx = {yr: j for j, yr in enumerate(yrs_all)}
        Y_mat = np.zeros((len(pl_ids), len(yrs_all)))
        D_mat = np.zeros((len(pl_ids), len(yrs_all)))
        W_vec = np.zeros(len(pl_ids))
        for r in all_py:
            i, j = p_idx[r["plant_id"]], y_idx[r["year"]]
            Y_mat[i, j] = r["ceded_mb_loss_eur_m"] / max(r["machinery_tiv_eur_m"], 1e-6)
            D_mat[i, j] = float(r["sensor_installed"])
            W_vec[i] = float(r["machinery_tiv_eur_m"])
        # Exact balanced TWFE double-demeaning (plant mean unweighted over T, year mean W-weighted over N)
        Y_p = Y_mat - Y_mat.mean(axis=1, keepdims=True)
        D_p = D_mat - D_mat.mean(axis=1, keepdims=True)
        w_norm = W_vec / np.sum(W_vec)
        Y_dd = Y_p - (w_norm[:, None] * Y_p).sum(axis=0, keepdims=True)
        D_dd = D_p - (w_norm[:, None] * D_p).sum(axis=0, keepdims=True)
        late = float(np.sum(W_vec[:, None] * D_dd * Y_dd) / np.sum(W_vec[:, None] * (D_dd ** 2)))
    elif mode == "prop_log_2sls":
        cols = [np.ones(len(rows))]
        for b in branches[1:]:
            cols.append(np.array([1.0 if r["branch"] == b else 0.0 for r in rows]))
        for c in ["CNC_PRECISION", "PROCESS_PRESS", "THERMAL_REACTOR"]:
            cols.append(np.array([1.0 if r["mach_class"] == c else 0.0 for r in rows]))
        for yr in sorted({r["year"] for r in rows})[1:]:
            cols.append(np.array([1.0 if r["year"] == yr else 0.0 for r in rows]))
        X_ctrl = np.column_stack(cols)
        log_y = np.log(np.maximum(y, 1e-6))
        z_res = _ols_resid(z, X_ctrl, w=w)
        beta_log = float(np.sum(w * z_res * _ols_resid(log_y, X_ctrl, w=w)) / np.sum(w * z_res * _ols_resid(d, X_ctrl, w=w)))
        pct_red = float(1.0 - np.exp(beta_log))
        out = {}
        for b in branches:
            br26 = [r for r in data["plant_year_rows"] if r["branch"] == b and r["year"] == 2026]
            b_mean_y = sum(r["ceded_mb_loss_eur_m"] for r in br26) / sum(r["machinery_tiv_eur_m"] for r in br26)
            # Untreated 2026 baseline rate: b_mean_y = b_base_r * (1 - pct_red * p2026[b])
            b_base_r = b_mean_y / max(1.0 - pct_red * p2026[b], 1e-6)
            out[b] = float(pct_red * b_base_r * tiv_2027[b] * max(0.0, p2027[b] - p2026[b]))
        meta = dict(late_sav_rate=float(pct_red), fs_lift=fs_d, itt_sav_rate=float(-itt_y), fs_fstat=fs_fstat, p2026=p2026)
        return out, meta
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
        late_abs = itt_y / fs_d
        base_r = float(np.sum(w * y) / np.sum(w) - late_abs * (np.sum(w * d) / np.sum(w)))
        pct_red = -late_abs / max(base_r, 1e-6)
        out = {}
        for b in branches:
            br_all = [r for r in data["plant_year_rows"] if r["branch"] == b and r["year"] in years_iv]
            b_mean_y = sum(r["ceded_mb_loss_eur_m"] for r in br_all) / sum(r["machinery_tiv_eur_m"] for r in br_all)
            b_mean_d = sum(r["machinery_tiv_eur_m"] * r["sensor_installed"] for r in br_all) / sum(
                r["machinery_tiv_eur_m"] for r in br_all
            )
            b_base_r = b_mean_y - late_abs * b_mean_d
            out[b] = float(pct_red * b_base_r * tiv_2027[b] * max(0.0, p2027[b] - p2026[b]))
        meta = dict(late_sav_rate=float(-late_abs), fs_lift=fs_d, itt_sav_rate=float(-itt_y), fs_fstat=fs_fstat, p2026=p2026)
        return out, meta
    else:
        cols = [np.ones(len(rows))]
        for b in branches[1:]:
            cols.append(np.array([1.0 if r["branch"] == b else 0.0 for r in rows]))
        for c in ["CNC_PRECISION", "PROCESS_PRESS", "THERMAL_REACTOR"]:
            cols.append(np.array([1.0 if r["mach_class"] == c else 0.0 for r in rows]))
        for yr in sorted({r["year"] for r in rows})[1:]:
            cols.append(np.array([1.0 if r["year"] == yr else 0.0 for r in rows]))
        if mode == "full_controls":
            cols.append(np.array([float(r["plant_age_yrs"]) for r in rows]))
            cols.append(np.array([np.log(max(float(r["machinery_tiv_eur_m"]), 1e-6)) for r in rows]))
        X_ctrl = np.column_stack(cols)
        w_use = np.ones(len(rows)) if mode == "unweighted_2sls_pcnt" else w
        z_res = _ols_resid(z, X_ctrl, w=w_use)
        late = float(np.sum(w_use * z_res * _ols_resid(y, X_ctrl, w=w_use)) / np.sum(w_use * z_res * _ols_resid(d, X_ctrl, w=w_use)))

    sav_rate = float(-late)
    out = {b: float(sav_rate * tiv_2027[b] * max(0.0, p2027[b] - p2026[b])) for b in branches}
    meta = dict(late_sav_rate=sav_rate, fs_lift=fs_d, itt_sav_rate=float(-itt_y), fs_fstat=fs_fstat, p2026=p2026)
    return out, meta


def s3_shortcuts(data, s3_meta):
    branches = data["branches"]
    rows_2124 = [r for r in data["plant_year_rows"] if r["year"] in (2021, 2022, 2023, 2024)]
    y = np.array([r["ceded_mb_loss_eur_m"] / max(r["machinery_tiv_eur_m"], 1e-6) for r in rows_2124], dtype=float)
    d = np.array([float(r["sensor_installed"]) for r in rows_2124], dtype=float)
    z = np.array([float(r["subsidy_voucher_offered"]) for r in rows_2124], dtype=float)
    w = np.array([float(r["machinery_tiv_eur_m"]) for r in rows_2124], dtype=float)
    p2026, p2027, tiv_2027 = s3_meta["p2026"], data["p2027_target"], data["tiv_2027_s3"]

    cols = [np.ones(len(rows_2124)), d]
    for b in branches[1:]:
        cols.append(np.array([1.0 if r["branch"] == b else 0.0 for r in rows_2124]))
    for c in ["CNC_PRECISION", "PROCESS_PRESS", "THERMAL_REACTOR"]:
        cols.append(np.array([1.0 if r["mach_class"] == c else 0.0 for r in rows_2124]))
    for yr in [2022, 2023, 2024]:
        cols.append(np.array([1.0 if r["year"] == yr else 0.0 for r in rows_2124]))
    cols.append(np.array([float(r["plant_age_yrs"]) for r in rows_2124]))
    X_ols = np.column_stack(cols)
    sw = np.sqrt(w)
    beta_ols, *_ = np.linalg.lstsq(X_ols * sw[:, None], y * sw, rcond=None)
    direct_rate = max(0.0, float(-beta_ols[1]))
    direct = {b: float(direct_rate * tiv_2027[b] * max(0.0, p2027[b] - p2026[b])) for b in branches}

    w1, w0 = w * z, w * (1.0 - z)
    itt_rate = max(0.0, float(-(np.sum(w1 * y) / np.sum(w1) - np.sum(w0 * y) / np.sum(w0))))
    rigorous = {b: float(itt_rate * tiv_2027[b] * max(0.0, p2027[b] - p2026[b])) for b in branches}

    rows_24 = [r for r in rows_2124 if r["year"] == 2024]
    y24 = np.array([r["ceded_mb_loss_eur_m"] / max(r["machinery_tiv_eur_m"], 1e-6) for r in rows_24], dtype=float)
    d24 = np.array([float(r["sensor_installed"]) for r in rows_24], dtype=float)
    w24 = np.array([float(r["machinery_tiv_eur_m"]) for r in rows_24], dtype=float)
    cut_rate = max(0.0, float(-(np.sum(w24 * d24 * y24) / np.sum(w24 * d24) - np.sum(w24 * (1 - d24) * y24) / np.sum(w24 * (1 - d24)))))
    cutoff = {b: float(cut_rate * tiv_2027[b] * max(0.0, p2027[b] - p2026[b])) for b in branches}

    late_rate = s3_meta["late_sav_rate"]
    mean_dp = sum(tiv_2027[b] * (p2027[b] - p2026[b]) for b in branches) / sum(tiv_2027.values())
    ofs = {b: float(late_rate * tiv_2027[b] * mean_dp) for b in branches}
    over = {b: float(late_rate * tiv_2027[b] * p2027[b]) for b in branches}
    return dict(
        direct=direct, rigorous=rigorous, ofs=ofs, cutoff=cutoff, over=over,
        direct_rate=direct_rate, itt_rate=itt_rate, cut_rate=cut_rate, mean_dp=mean_dp,
    )


# =============================================================================
# NATIVE-UNIT HELD-OUT FALSIFICATION F1-F3 (2024-2026 ONLY — ZERO 2027 DATA!)
# =============================================================================

def compute_falsification(data):
    branches = data["branches"]
    attach, limit = data["xol_attach"], data["xol_limit"]

    # F1: 2019-2023 train -> 2024-2026 density-regime cluster XoL MAE (EUR M/cluster-yr)
    tr_claims = [r for r in data["prop_claims"] if r["year"] <= 2023]
    va_claims = [r for r in data["prop_claims"] if r["year"] in (2024, 2025, 2026)]
    occs_tr = _group_claims_window(tr_claims, attach, limit, window_hours=data["xol_hours"])
    occs_va = _group_claims_window(va_claims, attach, limit, window_hours=data["xol_hours"])
    act_map = data["active_map"]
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
        for yr in range(2019, 2024) for cid in data["clusters"] if n_act_lk.get((yr, cid), 0) >= 3
    )
    lam_tr = sum(1.0 for o in multi_tr if o["n_act"] >= 3) / max(den_tr, 1e-9)
    ml_tr, sl_tr = float(np.mean(np.log(sr_tr))), float(np.std(np.log(sr_tr), ddof=1))

    lill_tiv_tr = sum(r["tiv_eur_m"] for yr in range(2019, 2024) for r in data["sites_by_year"][yr] if r["branch"] == "LILL-TEXT")
    over_tr_rate = sum(o["xol_rec"] for o in occs_tr if o["branch"] == "LILL-TEXT") / lill_tiv_tr

    X_c, y_c = [], []
    for yr in range(2019, 2024):
        for cid in data["clusters"]:
            n_s = n_act_lk.get((yr, cid), 0)
            if n_s == 0:
                continue
            X_c.append([1.0, float(n_s)])
            y_c.append(sum(o["xol_rec"] for o in occs_tr if o["year"] == yr and o["cluster_id"] == cid))
    c_ofs_tr, *_ = np.linalg.lstsq(np.asarray(X_c), np.asarray(y_c), rcond=None)

    rng_f1 = np.random.default_rng(F1_MC_SEED)
    f1_reg = {r: {k: [] for k in ("actual", "golden", "direct", "rigorous", "ofs", "cutoff", "over")} for r in ("dispersed", "mid", "dense")}
    for cid in data["clusters"]:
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
        pred_gold = lam_tr * float(np.mean(np.clip(np.sum(hits * sevs * tivs[None, :], axis=1) - attach, 0.0, limit)))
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
            f1_reg[rkey][k].append(val)

    f1_mae = {
        k: float(np.mean([abs(np.mean(f1_reg[rk][k]) - np.mean(f1_reg[rk]["actual"])) for rk in ("dispersed", "mid", "dense")]))
        for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")
    }

    # F2: 2019-2023 train -> 2024-2026 exposure-stratum parent-group captive MAE (EUR M/group-yr)
    r_1923 = [r for r in data["sub_year_rows"] if r["year"] <= 2023]
    rate_tr = sum(r["working_loss_eur_m"] for r in r_1923) / sum(r["rev_exposure_eur_m"] for r in r_1923)
    gy_l, gy_e = {}, {}
    for r in r_1923:
        k = (r["year"], r["parent_group_id"])
        gy_l[k] = gy_l.get(k, 0.0) + r["working_loss_eur_m"]
        gy_e[k] = gy_e.get(k, 0.0) + r["rev_exposure_eur_m"]
    sig_tr = float(np.std([np.log(max(gy_l[k] / (gy_e[k] * rate_tr), 1e-6)) for k in gy_l], ddof=1))

    strata_f2 = {s: {k: [] for k in ("actual", "golden", "direct", "rigorous", "ofs", "cutoff", "over")} for s in ("below_380", "large_380")}
    for g, term in data["group_terms"].items():
        act_rows = [r for r in data["group_year_rows"] if r["parent_group_id"] == g and r["year"] in (2024, 2025, 2026)]
        if not act_rows:
            continue
        exp_2426 = float(np.mean([r["total_exposure_eur_m"] for r in act_rows]))
        skey = "below_380" if exp_2426 < 380.0 else "large_380"
        actual_g = float(np.mean([r["captive_recovery_eur_m"] for r in act_rows]))
        mu_g_2426 = exp_2426 * rate_tr
        pred_gold = lognormal_stoploss(mu_g_2426, sig_tr, term["attach"], term["limit"])
        h_2123 = [r for r in data["group_year_rows"] if r["parent_group_id"] == g and r["year"] in (2021, 2022, 2023)]
        pred_dir = float(np.mean([r["captive_recovery_eur_m"] for r in h_2123])) if h_2123 else 0.0
        h_23 = [r for r in data["group_year_rows"] if r["parent_group_id"] == g and r["year"] == 2023]
        pred_cut = float(h_23[0]["captive_recovery_eur_m"]) if h_23 else 0.0
        g_subs_24 = [s for s in data["subsidiaries"] if s["groups"][2024] == g]
        pred_rig = sum(
            lognormal_stoploss(
                sum((s["exps"][2024] + s["exps"][2025] + s["exps"][2026]) / 3.0 for s in g_subs_24 if s["branch"] == b) * rate_tr,
                sig_tr, term["attach"], term["limit"],
            )
            for b in branches if any(s["branch"] == b for s in g_subs_24)
        )
        pred_ofs = min(max(mu_g_2426 - term["attach"], 0.0), term["limit"])
        g_subs_23 = [s for s in data["subsidiaries"] if s["groups"][2023] == g]
        mu_g_23 = sum((s["exps"][2024] + s["exps"][2025] + s["exps"][2026]) / 3.0 for s in g_subs_23) * rate_tr
        pred_ov = lognormal_stoploss(mu_g_23, sig_tr * 1.45, term["attach"], term["limit"])
        for k, val in [("actual", actual_g), ("golden", pred_gold), ("direct", pred_dir), ("rigorous", pred_rig), ("ofs", pred_ofs), ("cutoff", pred_cut), ("over", pred_ov)]:
            strata_f2[skey][k].append(val)

    f2_mae = {
        k: float(np.mean([abs(np.mean(strata_f2[sk][k]) - np.mean(strata_f2[sk]["actual"])) for sk in ("below_380", "large_380") if strata_f2[sk]["actual"]]))
        for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")
    }

    # F3: 2021-2024 train -> 2025 high-compliance prerequisite trial ceded loss reduction error (EUR M / 100M TIV)
    _, s3_tr_meta = fit_s3(data, mode="golden", years_iv=[2021, 2022, 2023, 2024])
    late_tr = s3_tr_meta["late_sav_rate"]
    r2124 = [r for r in data["plant_year_rows"] if r["year"] <= 2024]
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

    r25 = [r for r in data["plant_year_rows"] if r["year"] == 2025]
    hi = [r for r in r25 if r["subsidy_voucher_offered"] == 1]
    lo = [r for r in r25 if r["subsidy_voucher_offered"] == 0]
    y_hi = sum(r["ceded_mb_loss_eur_m"] for r in hi) / sum(r["machinery_tiv_eur_m"] for r in hi)
    y_lo = sum(r["ceded_mb_loss_eur_m"] for r in lo) / sum(r["machinery_tiv_eur_m"] for r in lo)
    d_hi = sum(r["machinery_tiv_eur_m"] * r["sensor_installed"] for r in hi) / sum(r["machinery_tiv_eur_m"] for r in hi)
    d_lo = sum(r["machinery_tiv_eur_m"] * r["sensor_installed"] for r in lo) / sum(r["machinery_tiv_eur_m"] for r in lo)
    actual_25 = (y_lo - y_hi) * 100.0
    dp_25 = d_hi - d_lo
    f3_preds = dict(
        golden=late_tr * dp_25 * 100.0,
        direct=rate_dir * dp_25 * 100.0,
        rigorous=rate_itt * 100.0,
        ofs=late_tr * 0.32 * 100.0,
        cutoff=rate_cut * dp_25 * 100.0,
        over=late_tr * d_hi * 100.0,
    )
    f3_mae = {k: abs(v - actual_25) for k, v in f3_preds.items()}

    composite = {k: float((f1_mae[k] + f2_mae[k] + f3_mae[k]) / 3.0) for k in f1_mae}
    comp_ratio = {k: float(composite[k] / max(composite["golden"], 1e-9)) for k in composite}
    return dict(
        f1_mae=f1_mae, f2_mae=f2_mae, f3_mae=f3_mae,
        composite=composite, composite_ratio=comp_ratio,
        f3_trial_actual=actual_25, f3_trial_dp=dp_25, f3_trial_d_hi=d_hi, f3_trial_d_lo=d_lo,
    )


# =============================================================================
# MASTER BLIND RUNNER (31 VARIANTS + 1,000 CARTESIAN COMBINATIONS)
# =============================================================================

def run_all(target_dir=None):
    data = load_pack(target_dir)
    branches = data["branches"]
    costs = data["firm_costs"]

    def combine(c1, c2, c3):
        return {b: c1[b] + c2[b] + c3[b] - costs[b] for b in branches}

    s1_gold, s1_meta = fit_s1(data, "golden")
    s2_gold, s2_meta = fit_s2(data, "golden")
    s3_gold, s3_meta = fit_s3(data, "golden")
    gold_surp = combine(s1_gold, s2_gold, s3_gold)

    s1_modes = [
        "golden", "emp_bootstrap", "gamma_mc", "analytic_gamma_compound", "analytic_lognormal_compound",
        "window_48h", "window_96h", "single_linkage_72h", "eb_cluster_lambda", "recent_6y",
        "cat_peril_direct_mle", "cat_peril_multi_mle", "cutoff_n3_n2",
    ]
    s2_modes = [
        "golden", "emp_ratio_boot", "emp_boot_unrescaled", "gamma_stoploss", "gamma_mom_emp_cv",
        "exact_prorata_mc", "pooled_lognormal", "eb_branch_rate", "eb_group_vol", "recent_6y",
        "recent_3y", "t_heavy_tail_df12", "ledger_direct_vol",
    ]
    s3_modes = [
        "golden", "wald_unadj", "wald_unweighted", "full_controls", "stratum_wald",
        "multiplicative_pct_iv", "plant_quarter_2sls", "winsor_99", "plant_count_p2026",
        "include_2025_wave", "twfe_iv_2025", "twfe_plant_year", "prop_log_2sls",
        "unweighted_2sls_pcnt", "trial_2025_2sls",
    ]

    s1_res = {m: fit_s1(data, m) for m in s1_modes}
    s2_res = {m: fit_s2(data, m) for m in s2_modes}
    s3_res = {m: fit_s3(data, m) for m in s3_modes}
    s1_vars = {m: s1_res[m][0] for m in s1_modes}
    s2_vars = {m: s2_res[m][0] for m in s2_modes}
    s3_vars = {m: s3_res[m][0] for m in s3_modes}
    rival_meta = dict(
        s1_catdir_p_hit=s1_res["cat_peril_direct_mle"][1]["p_hit"],
        s1_catdir_lam=s1_res["cat_peril_direct_mle"][1]["lam_pool"],
        s2_emp_cv=s2_meta["emp_cv"],
        s3_twfe_iv_rate=s3_res["twfe_iv_2025"][1]["late_sav_rate"],
        s3_twfe_rate=s3_res["twfe_plant_year"][1]["late_sav_rate"],
        s3_prop_log_pct=s3_res["prop_log_2sls"][1]["late_sav_rate"] * 100.0,
    )

    variants = {}
    for m in s1_modes[1:]:
        variants[f"V_S1_{m}"] = dict(s1=s1_vars[m], s2=s2_gold, s3=s3_gold, surp=combine(s1_vars[m], s2_gold, s3_gold))
    for m in s2_modes[1:]:
        variants[f"V_S2_{m}"] = dict(s1=s1_gold, s2=s2_vars[m], s3=s3_gold, surp=combine(s1_gold, s2_vars[m], s3_gold))
    for m in s3_modes[1:]:
        variants[f"V_S3_{m}"] = dict(s1=s1_gold, s2=s2_gold, s3=s3_vars[m], surp=combine(s1_gold, s2_gold, s3_vars[m]))
    variants["V_J1_boot_boot_wald"] = dict(
        s1=s1_vars["emp_bootstrap"], s2=s2_vars["emp_ratio_boot"], s3=s3_vars["wald_unadj"],
        surp=combine(s1_vars["emp_bootstrap"], s2_vars["emp_ratio_boot"], s3_vars["wald_unadj"]),
    )
    variants["V_J2_gamma_gamma_ctrl"] = dict(
        s1=s1_vars["gamma_mc"], s2=s2_vars["gamma_stoploss"], s3=s3_vars["full_controls"],
        surp=combine(s1_vars["gamma_mc"], s2_vars["gamma_stoploss"], s3_vars["full_controls"]),
    )
    variants["V_J3_analytic_prorata_strat"] = dict(
        s1=s1_vars["analytic_gamma_compound"], s2=s2_vars["exact_prorata_mc"], s3=s3_vars["stratum_wald"],
        surp=combine(s1_vars["analytic_gamma_compound"], s2_vars["exact_prorata_mc"], s3_vars["stratum_wald"]),
    )
    variants["V_J4_eb_eb_mult"] = dict(
        s1=s1_vars["eb_cluster_lambda"], s2=s2_vars["eb_group_vol"], s3=s3_vars["multiplicative_pct_iv"],
        surp=combine(s1_vars["eb_cluster_lambda"], s2_vars["eb_group_vol"], s3_vars["multiplicative_pct_iv"]),
    )

    # Full 13 x 13 x 15 = 2,535 Cartesian call stability sweep
    gold_call = tuple(1 if gold_surp[b] >= THRESHOLD_SURPLUS else 0 for b in branches)
    cart_flips = 0
    cart_total = 0
    for m1 in s1_modes:
        v1 = s1_vars[m1]
        for m2 in s2_modes:
            v2 = s2_vars[m2]
            for m3 in s3_modes:
                v3 = s3_vars[m3]
                cart_total += 1
                c_tup = tuple(1 if (v1[b] + v2[b] + v3[b] - costs[b]) >= THRESHOLD_SURPLUS else 0 for b in branches)
                if c_tup != gold_call:
                    cart_flips += 1

    sh1 = s1_shortcuts(data)
    sh2 = s2_shortcuts(data)
    sh3 = s3_shortcuts(data, s3_meta)
    r1, r2, r3 = sh1["rigorous"], sh2["rigorous"], sh3["rigorous"]

    def blend(a, b_d, w):
        return {k: w * a[k] + (1.0 - w) * b_d[k] for k in branches}

    h1, h2, h3 = blend(s1_gold, r1, 0.20), blend(s2_gold, r2, 0.20), blend(s3_gold, r3, 0.20)

    routes = dict(
        direct=dict(s1=sh1["direct"], s2=sh2["direct"], s3=sh3["direct"], surp=combine(sh1["direct"], sh2["direct"], sh3["direct"])),
        rigorous=dict(s1=r1, s2=r2, s3=r3, surp=combine(r1, r2, r3)),
        cutoff=dict(s1=sh1["cutoff"], s2=sh2["cutoff"], s3=sh3["cutoff"], surp=combine(sh1["cutoff"], sh2["cutoff"], sh3["cutoff"])),
        generous=dict(s1=sh1["over"], s2=sh2["over"], s3=sh3["over"], surp=combine(sh1["over"], sh2["over"], sh3["over"])),
        hedge=dict(s1=h1, s2=h2, s3=h3, surp=combine(h1, h2, h3)),
        ofs_S1=dict(s1=sh1["ofs"], s2=s2_gold, s3=s3_gold, surp=combine(sh1["ofs"], s2_gold, s3_gold)),
        ofs_S2=dict(s1=s1_gold, s2=sh2["ofs"], s3=s3_gold, surp=combine(s1_gold, sh2["ofs"], s3_gold)),
        ofs_S3=dict(s1=s1_gold, s2=s2_gold, s3=sh3["ofs"], surp=combine(s1_gold, s2_gold, sh3["ofs"])),
        over_S1=dict(s1=sh1["over"], s2=s2_gold, s3=s3_gold, surp=combine(sh1["over"], s2_gold, s3_gold)),
        over_S2=dict(s1=s1_gold, s2=sh2["over"], s3=s3_gold, surp=combine(s1_gold, sh2["over"], s3_gold)),
        over_S3=dict(s1=s1_gold, s2=s2_gold, s3=sh3["over"], surp=combine(s1_gold, s2_gold, sh3["over"])),
        single_claim_S1=dict(s1=sh1["single_claim"], s2=s2_gold, s3=s3_gold, surp=combine(sh1["single_claim"], s2_gold, s3_gold)),
    )

    lattice = {
        "S1": dict(s1=r1, s2=s2_gold, s3=s3_gold, surp=combine(r1, s2_gold, s3_gold)),
        "S2": dict(s1=s1_gold, s2=r2, s3=s3_gold, surp=combine(s1_gold, r2, s3_gold)),
        "S3": dict(s1=s1_gold, s2=s2_gold, s3=r3, surp=combine(s1_gold, s2_gold, r3)),
        "S1+S2": dict(s1=r1, s2=r2, s3=s3_gold, surp=combine(r1, r2, s3_gold)),
        "S1+S3": dict(s1=r1, s2=s2_gold, s3=r3, surp=combine(r1, s2_gold, r3)),
        "S2+S3": dict(s1=s1_gold, s2=r2, s3=r3, surp=combine(s1_gold, r2, r3)),
        "S1+S2+S3": dict(s1=r1, s2=r2, s3=r3, surp=combine(r1, r2, r3)),
    }

    fal = compute_falsification(data)

    return dict(
        data=data,
        s1_gold=s1_gold, s2_gold=s2_gold, s3_gold=s3_gold, gold_surp=gold_surp,
        s1_meta=s1_meta, s2_meta=s2_meta, s3_meta=s3_meta, sh3_meta=sh3,
        rival_meta=rival_meta,
        variants=variants,
        cartesian=dict(n_combos=cart_total, n_flips=cart_flips),
        routes=routes,
        lattice=lattice,
        falsification=fal,
    )


if __name__ == "__main__":
    res = run_all()
    print(f"Blind analysis OK: {len(res['variants'])} variants, Cartesian {res['cartesian']['n_flips']}/{res['cartesian']['n_combos']} flips.")
    for b in res["data"]["branches"]:
        print(
            f"  {b:10s}: S1={res['s1_gold'][b]:5.2f} S2={res['s2_gold'][b]:5.2f} "
            f"S3={res['s3_gold'][b]:5.2f} Cost={res['data']['firm_costs'][b]:4.2f} "
            f"Surp={res['gold_surp'][b]:+6.2f}"
        )
