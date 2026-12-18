#!/usr/bin/env python3
"""Stage 3 analysis engine for task4 v20 (Unified Conserved Edition).

Reads STRICTLY from the materialized pack files in target_dir, performs real non-zero ETL
(NFKC district/prefecture alignment, latest pull_date dedup, FY2025 clinic merger tier recovery,
multi-hop courier transfer netting, monthly vendor REBATE_CREDIT netting), runs all golden,
variant, factorial, rival, and closure diagnostics, and writes generator/figures.json and
generator/effort.json.
"""
import csv
import json
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
TARGET_DIR = TASK_DIR / "target"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import core  # noqa: E402


def load_world_from_pack(target_dir=None):
    """Parse all 11 operational data files strictly from disk into core.py array interfaces."""
    tdir = Path(target_dir) if target_dir is not None else TARGET_DIR

    # 1. Equipment quotes & capital ceiling
    quotes = json.loads((tdir / "consortium_equipment_quotes_fy27.json").read_text(encoding="utf-8"))
    quote_by_lab = {row["lab_name"]: row for row in quotes["member_laboratories"]}
    budget_cap = float(quotes["screening_protocol"]["single_facility_capital_ceiling_jpy_m"])
    max_k = int(quotes["screening_protocol"]["max_dorfman_pool_size"])
    capex_vec = np.array([float(quote_by_lab[name]["capex_jpy_m"]) for name in core.LAB_NAMES], dtype=float)
    wells_vec = np.array([float(quote_by_lab[name]["annual_reaction_wells_fy27"]) for name in core.LAB_NAMES], dtype=float)

    # 2. 54 Prefectural FY2027 district-by-tier referral commitments
    month_idx = {ym: t for t, ym in enumerate(core.MONTHS)}
    dist_idx = {d["id"]: i for i, d in enumerate(core.DISTRICTS)}
    tier_idx = {t: i for i, t in enumerate(core.TIERS)}
    n_labs = len(core.LAB_NAMES)
    n_dist = len(core.DISTRICTS)
    n_months = len(core.MONTHS)

    V_fy27_contract = np.zeros((n_dist, 3), dtype=float)
    commitment_rows = 0
    with open(tdir / "prefectural_fy27_referral_commitments.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            commitment_rows += 1
            V_fy27_contract[dist_idx[row["district_id"]], tier_idx[row["clinical_tier"]]] = float(row["fy2027_contracted_specimens"])

    # 3. Assay catalog
    sku_idx = {}
    sku_meta = []
    with open(tdir / "kmdn_assay_catalog_fy24_fy26.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            sku_idx[row["assay_sku"]] = len(sku_meta)
            sku_meta.append(row)
    n_skus = len(sku_meta)

    # 4. Lab specimen intakes (large messy CSV #1: dedup latest pull_date, NFKC district_id + prefecture_code!)
    raw_intake_uncleaned_total = 0
    raw_intake_rows = 0
    fullwidth_rows = 0
    latest_batches = {}
    with open(tdir / "lab_specimen_intakes_fy24_fy26.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            raw_intake_rows += 1
            qty = int(row["specimens_received"])
            raw_intake_uncleaned_total += qty
            d_raw = row["district_id"]
            d_norm = unicodedata.normalize("NFKC", d_raw)
            p_raw = row["prefecture_code"]
            p_norm = unicodedata.normalize("NFKC", p_raw)
            if d_raw != d_norm or p_raw != p_norm:
                fullwidth_rows += 1
            bid = row["batch_id"]
            pdate = row["pull_date"]
            prev = latest_batches.get(bid)
            if prev is None or pdate > prev[0]:
                latest_batches[bid] = (pdate, row["lab_name"], d_norm, row["intake_month"], qty, p_norm)

    N_raw_intake = np.zeros((n_labs, n_dist, n_months), dtype=float)
    cleaned_intake_total = 0
    for _, lname, did, ym, qty, _ in latest_batches.values():
        N_raw_intake[core.LAB_IDX[lname], dist_idx[did], month_idx[ym]] += qty
        cleaned_intake_total += qty

    # 5. Inter-lab courier transfers (large messy CSV #2: genuine multi-hop relays, latest pull_date)
    raw_transfer_uncleaned_total = 0
    raw_transfer_rows = 0
    latest_transfers = {}
    origins_seen, receivers_seen = set(), set()
    with open(tdir / "interlab_courier_transfers_fy24_fy26.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            raw_transfer_rows += 1
            qty = int(row["specimens_transferred"])
            raw_transfer_uncleaned_total += qty
            tid = row["transfer_id"]
            pdate = row["pull_date"]
            prev = latest_transfers.get(tid)
            if prev is None or pdate > prev[0]:
                latest_transfers[tid] = (
                    pdate, row["origin_lab"], row["receiving_lab"], row["district_id"], row["transfer_month"], qty
                )

    transfers = np.zeros((n_labs, n_labs, n_dist, n_months), dtype=float)
    cleaned_transfer_total = 0
    for _, orig, recv, did, ym, qty in latest_transfers.values():
        origins_seen.add(orig)
        receivers_seen.add(recv)
        transfers[core.LAB_IDX[orig], core.LAB_IDX[recv], dist_idx[did], month_idx[ym]] += qty
        cleaned_transfer_total += qty
    relay_hubs = sorted(origins_seen & receivers_seen)

    # 6. Prefectural clinic mergers & referrals (TSV; recovers UNASSIGNED_LEGACY clinical_tier!)
    merger_map = {}
    with open(tdir / "prefectural_clinic_mergers_fy25.tsv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            merger_map[row["legacy_clinic_id"]] = (row["surviving_clinic_id"], row["clinical_tier"])

    V_dist = np.zeros((n_dist, 3, n_months), dtype=float)
    referral_rows_count = 0
    cleaned_referral_total = 0
    legacy_clinic_rows = 0
    surviving_clinics = set()
    with open(tdir / "prefectural_clinic_referrals_fy24_fy26.tsv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            referral_rows_count += 1
            cid = row["clinic_id"]
            ctier = row["clinical_tier"]
            if cid in merger_map:
                legacy_clinic_rows += 1
                cid, recovered_tier = merger_map[cid]
                if ctier == "UNASSIGNED_LEGACY":
                    ctier = recovered_tier
            assert ctier in tier_idx, f"Unresolved clinical_tier {ctier} for {cid}"
            surviving_clinics.add(cid)
            qty = int(row["referred_specimens"])
            V_dist[dist_idx[row["district_id"]], tier_idx[ctier], month_idx[row["referral_month"]]] += qty
            cleaned_referral_total += qty

    N_org = N_raw_intake.copy()
    for s_i in range(n_labs):
        for d_i in range(n_labs):
            if s_i == d_i:
                continue
            tr = transfers[s_i, d_i]
            N_org[s_i] += tr
            N_org[d_i] -= tr

    # 7. External reference invoices (JSONL: ASSAY_CHARGE + monthly REBATE_CREDIT memos!)
    gross_spend = np.zeros((n_labs, n_skus, n_months), dtype=float)
    rebate_spend = np.zeros((n_labs, n_skus, n_months), dtype=float)
    C_num = np.zeros((n_labs, n_skus, n_months), dtype=float)
    Q_inv = np.zeros((n_labs, n_skus, n_months), dtype=float)
    invoice_lines_count = 0
    rebate_lines_count = 0
    with open(tdir / "external_reference_invoices_fy24_fy26.jsonl", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            invoice_lines_count += 1
            li = core.LAB_IDX[rec["lab_name"]]
            ki = sku_idx[rec["assay_sku"]]
            ti = month_idx[rec["invoice_month"]]
            if rec["line_type"] == "REBATE_CREDIT":
                rebate_lines_count += 1
                rebate_spend[li, ki, ti] += float(rec["line_spend_jpy"])
            else:
                q = float(rec["billed_specimens"])
                gross_spend[li, ki, ti] += float(rec["line_spend_jpy"])
                C_num[li, ki, ti] += float(rec["reagent_cost_jpy"]) * q
                Q_inv[li, ki, ti] += q

    P_gross = np.where(Q_inv > 0, gross_spend / np.maximum(Q_inv, 1.0), np.nan)
    P_net = np.where(Q_inv > 0, (gross_spend + rebate_spend) / np.maximum(Q_inv, 1.0), np.nan)
    C_reag = np.where(Q_inv > 0, C_num / np.maximum(Q_inv, 1.0), np.nan)

    u26_realized = np.zeros(n_labs, dtype=float)
    for i in range(n_labs):
        net_s = P_net[i, :, core.FY26_SLICE] - C_reag[i, :, core.FY26_SLICE]
        q_s = Q_inv[i, :, core.FY26_SLICE]
        valid = np.isfinite(net_s) & (q_s > 0)
        u26_realized[i] = float(np.sum(net_s[valid] * q_s[valid]) / np.sum(q_s[valid]))

    # 8. Analyzer Stage-1 PCR screening batches (Parquet: REAL patient_age_years 18..92!)
    df_parq = pd.read_parquet(tdir / "analyzer_screening_batches_fy24_fy26.parquet")
    df_parq = df_parq.sort_values(["lab_name", "pool_id", "specimen_seq"], kind="mergesort").reset_index(drop=True)

    # Monthly screened specimens for cross-table conservation verification
    df_parq["screen_month"] = df_parq["screen_date"].str.slice(0, 7)
    screened_monthly = np.zeros((n_labs, n_months), dtype=float)
    for (ln, ym), cnt in df_parq.groupby(["lab_name", "screen_month"]).size().items():
        screened_monthly[core.LAB_IDX[ln], month_idx[ym]] = float(cnt)

    pools_data = []
    lab_cov_samples = {}
    total_pools = 0
    for li, lname in enumerate(core.LAB_NAMES):
        sub = df_parq[df_parq["lab_name"] == lname]
        age_std = (sub["patient_age_years"].to_numpy(dtype=float) - core.AGE_CENTER) / core.AGE_SCALE
        X_ord = np.column_stack([
            np.ones(len(sub), dtype=float),
            age_std,
            sub["ward_acuity_score"].to_numpy(dtype=float),
            sub["regional_ili_index"].to_numpy(dtype=float),
            sub["urgent_triage_flag"].to_numpy(dtype=float),
        ])
        pids = sub["pool_id"].to_numpy()
        change = np.flatnonzero(pids[1:] != pids[:-1]) + 1
        starts = np.concatenate([[0], change])
        ends = np.concatenate([change, [len(sub)]])
        k_vec = ends - starts
        z_arr = sub["stage1_pool_positive"].to_numpy(dtype=int)
        Z_pool = z_arr[starts]
        assert np.array_equal(k_vec, sub["pool_size"].to_numpy(dtype=int)[starts])
        total_pools += len(k_vec)
        pools_data.append({
            "lab_idx": li,
            "k_vec": k_vec,
            "starts": starts,
            "ends": ends,
            "X_spec": X_ord,
            "Z_pool": Z_pool,
        })
        lab_cov_samples[li] = X_ord

    in_mo = N_org.sum(axis=(0, 1))
    sc_mo = screened_monthly.sum(axis=0)
    inv_mo = Q_inv.sum(axis=(0, 1))
    r_in_sc = float(np.corrcoef(in_mo, sc_mo)[0, 1])
    r_in_inv = float(np.corrcoef(in_mo, inv_mo)[0, 1])

    return {
        "V_dist": V_dist,
        "V_fy27_contract": V_fy27_contract,
        "N_org": N_org,
        "N_raw_intake": N_raw_intake,
        "transfers": transfers,
        "P_gross": P_gross,
        "P_inv": P_net,
        "C_reag": C_reag,
        "Q_inv": Q_inv,
        "u26_realized": u26_realized,
        "pools_data": pools_data,
        "lab_cov_samples": lab_cov_samples,
        "screened_monthly": screened_monthly,
        "capex_vec": capex_vec,
        "wells_vec": wells_vec,
        "budget_cap": budget_cap,
        "max_k": max_k,
        "panel_stats": {
            "raw_intake_rows": int(raw_intake_rows),
            "cleaned_intake_batches": int(len(latest_batches)),
            "raw_intake_uncleaned_total": int(raw_intake_uncleaned_total),
            "cleaned_intake_total": int(cleaned_intake_total),
            "fullwidth_pref_rows": int(fullwidth_rows),
            "raw_transfer_rows": int(raw_transfer_rows),
            "cleaned_transfer_trips": int(len(latest_transfers)),
            "raw_transfer_uncleaned_total": int(raw_transfer_uncleaned_total),
            "cleaned_transfer_total": int(cleaned_transfer_total),
            "relay_hubs": relay_hubs,
            "referral_rows": int(referral_rows_count),
            "cleaned_referral_total": int(cleaned_referral_total),
            "legacy_clinic_rows": int(legacy_clinic_rows),
            "merger_count": int(len(merger_map)),
            "surviving_clinic_count": int(len(surviving_clinics)),
            "commitment_rows": int(commitment_rows),
            "invoice_lines": int(invoice_lines_count),
            "rebate_credit_lines": int(rebate_lines_count),
            "parquet_specimen_rows": int(len(df_parq)),
            "parquet_pool_count": int(total_pools),
            "r_intakes_vs_screened": round(r_in_sc, 4),
            "r_intakes_vs_invoices": round(r_in_inv, 4),
        },
    }


def _winner_from_dict(y_dict, capex_vec, budget_cap):
    elig = [i for i, nm in enumerate(core.LAB_NAMES) if capex_vec[i] <= budget_cap + 1e-9]
    best = sorted(elig, key=lambda i: (-float(y_dict[core.LAB_NAMES[i]]), float(capex_vec[i]), core.LAB_NAMES[i]))[0]
    return core.LAB_NAMES[best]


def _avoided_from_vecs(D_vec, u_vec, C_vec):
    return {
        nm: round(max(0.0, float(D_vec[i]) - float(C_vec[i])) * float(u_vec[i]) / 1e6, 6)
        for i, nm in enumerate(core.LAB_NAMES)
    }


def _band_corelib(golden_val, fam_vals, floor_frac=0.03):
    lo = min([float(golden_val)] + [float(v) for v in fam_vals])
    hi = max([float(golden_val)] + [float(v) for v in fam_vals])
    b_lo = min(lo, float(golden_val) * (1.0 - floor_frac))
    b_hi = max(hi, float(golden_val) * (1.0 + floor_frac))
    return [round(b_lo, 6), round(b_hi, 6)]


def run_analysis(target_dir=None, out_dir=None):
    tdir = Path(target_dir) if target_dir is not None else TARGET_DIR
    odir = Path(out_dir) if out_dir is not None else TASK_DIR
    gen_out = odir / "generator" if (odir == TASK_DIR) else odir
    gen_out.mkdir(parents=True, exist_ok=True)

    world = load_world_from_pack(tdir)
    capex_vec = world["capex_vec"]
    budget_cap = world["budget_cap"]
    cache = {}

    # Golden step estimates strictly from disk-loaded world
    D_gold, t1_gold, wape_gold = core.estimate_step1(world, "golden_qp_l2")
    u_gold, r_gold, circ_mean_gold, circ_kyo_gold = core.estimate_step2(world, "geks_fisher_ols")
    C_gold, se_gold, sp_gold, pk8_gold, emp_k8 = core.estimate_step3(world, "golden_logit_pointwise", cache)
    y_gold = core.combine_priority_yield(D_gold, u_gold, C_gold)
    a_gold = _avoided_from_vecs(D_gold, u_gold, C_gold)

    # Exact low-risk k=8 closure pool count & metrics via canonical helper (zero mismatch!)
    beta_hat, se_hat_chk, sp_hat_chk, lf_hat = cache["logit_imp"]
    low_k8_n, low_k8_obs, low_k8_gold, _ = core.low_risk_k8_closure(world["pools_data"], beta_hat, se_hat_chk, sp_hat_chk, lf_hat)

    # 12 coupled golden variants (incl. last24 GEKS, RYGEKS window/mean splices, YTD-weighted per-SKU log-OLS!)
    s1_vars = [
        ("qp_wls", core.estimate_step1(world, "qp_wls")),
        ("qp_huber", core.estimate_step1(world, "qp_huber")),
        ("qp_l1", core.estimate_step1(world, "qp_l1")),
        ("qp_poisson", core.estimate_step1(world, "qp_poisson")),
        ("qp_ridge_small", core.estimate_step1(world, "qp_ridge_small")),
        ("qp_ridge_med", core.estimate_step1(world, "qp_ridge_med")),
        ("em_mult", core.estimate_step1(world, "em_mult")),
        ("quarterly_qp", core.estimate_step1(world, "quarterly_qp")),
        ("drop_q1", core.estimate_step1(world, "golden_qp_l2", time_idx=np.arange(3, core.N_MONTHS))),
        ("trailing_24m", core.estimate_step1(world, "golden_qp_l2", time_idx=np.arange(8, core.N_MONTHS))),
        ("odd_months", core.estimate_step1(world, "golden_qp_l2", time_idx=np.arange(1, core.N_MONTHS, 2))),
        ("even_months", core.estimate_step1(world, "golden_qp_l2", time_idx=np.arange(0, core.N_MONTHS, 2))),
    ]
    s2_vars = [
        ("geks_fisher_end", core.estimate_step2(world, "geks_fisher_end")),
        ("geks_fisher_yoy", core.estimate_step2(world, "geks_fisher_yoy")),
        ("geks_fisher_last24", core.estimate_step2(world, "geks_fisher_last24")),
        ("ccdi_tornqvist_ols", core.estimate_step2(world, "ccdi_tornqvist_ols")),
        ("ccdi_tornqvist_end", core.estimate_step2(world, "ccdi_tornqvist_end")),
        ("geks_walsh_ols", core.estimate_step2(world, "geks_walsh_ols")),
        ("wtpd_ols", core.estimate_step2(world, "wtpd_ols")),
        ("gk_ols", core.estimate_step2(world, "gk_ols")),
        ("rygeks_19_window", core.estimate_step2(world, "rygeks_19_window")),
        ("rygeks_25_mean", core.estimate_step2(world, "rygeks_25_mean")),
        ("per_sku_ytd_spend", core.estimate_step2(world, "per_sku_ytd_spend")),
        ("per_sku_ytd_spec", core.estimate_step2(world, "per_sku_ytd_spec")),
    ]
    s3_vars = [
        ("var_logit_hwang_dp", core.estimate_step3(world, "var_logit_hwang_dp", cache)),
        ("var_logit_strata_10", core.estimate_step3(world, "var_logit_strata_10", cache)),
        ("var_logit_strata_20", core.estimate_step3(world, "var_logit_strata_20", cache)),
        ("var_logit_strata_40", core.estimate_step3(world, "var_logit_strata_40", cache)),
        ("var_probit_pointwise", core.estimate_step3(world, "var_probit_pointwise", cache)),
        ("var_probit_strata_20", core.estimate_step3(world, "var_probit_strata_20", cache)),
        ("var_cloglog_pointwise", core.estimate_step3(world, "var_cloglog_pointwise", cache)),
        ("var_cloglog_strata_20", core.estimate_step3(world, "var_cloglog_strata_20", cache)),
        ("var_logit_odd", core.estimate_step3(world, "var_logit_odd", cache)),
        ("var_logit_even", core.estimate_step3(world, "var_logit_even", cache)),
        ("var_logit_regional", core.estimate_step3(world, "var_logit_regional", cache)),
        ("golden_logit_pointwise", (C_gold, se_gold, sp_gold, pk8_gold, emp_k8)),
    ]

    i_osa = core.LAB_IDX["Osaka-Kita"]
    i_toy = core.LAB_IDX["Toyonaka"]
    i_kyo = core.LAB_IDX["Kyoto-Sakyo"]
    i_kob = core.LAB_IDX["Kobe-Chuo"]
    i_sak = core.LAB_IDX["Sakai-Minami"]

    variant_records = []
    for k in range(12):
        Dk, t1k, _ = s1_vars[k][1]
        uk, rk, _, _ = s2_vars[k][1]
        Ck, _, spk, _, _ = s3_vars[k][1]
        yk = core.combine_priority_yield(Dk, uk, Ck)
        ak = _avoided_from_vecs(Dk, uk, Ck)
        variant_records.append({
            "idx": k + 1,
            "s1_name": s1_vars[k][0],
            "s2_name": s2_vars[k][0],
            "s3_name": s3_vars[k][0],
            "winner_yield": _winner_from_dict(yk, capex_vec, budget_cap),
            "winner_gross": _winner_from_dict(ak, capex_vec, budget_cap),
            "kyoto_yield": round(float(yk["Kyoto-Sakyo"]), 2),
            "kobe_yield": round(float(yk["Kobe-Chuo"]), 2),
            "kyoto_avoided_m": round(float(ak["Kyoto-Sakyo"]), 2),
            "kobe_avoided_m": round(float(ak["Kobe-Chuo"]), 2),
            "osaka_D27": round(float(Dk[i_osa]), 1),
            "toyonaka_D27": round(float(Dk[i_toy]), 1),
            "osaka_T1": round(float(t1k[i_osa]), 4),
            "kyoto_u27": round(float(uk[i_kyo]), 2),
            "kobe_u27": round(float(uk[i_kob]), 2),
            "kyoto_r": round(float(rk[i_kyo]), 5),
            "sakai_C27": round(float(Ck[i_sak]), 1),
            "toyonaka_C27": round(float(Ck[i_toy]), 1),
            "assay_sp": round(float(spk), 4),
        })

    # Rival / hurried / rigorous / direct / over / shortcut / run routes
    D_s1_bad, t1_s1_bad, wape_prop = core.estimate_step1(world, "district_proportional", net_transfers=True)
    D_s1_raw, t1_s1_raw, wape_raw = core.estimate_step1(world, "raw_yoy_extrap", net_transfers=False)
    D_s1_over, t1_s1_over, _ = core.estimate_step1(world, "over_winner_take_all", net_transfers=False)

    u_s2_bad, r_s2_bad, _, _ = core.estimate_step2(world, "chained_fisher")
    u_s2_torn, r_s2_torn, _, _ = core.estimate_step2(world, "chained_tornqvist")
    _, _, circ_mean_cf, circ_kyo_cf = core.estimate_step2(world, "chained_fisher_netted")
    _, _, circ_mean_ct, circ_kyo_ct = core.estimate_step2(world, "chained_tornqvist_netted")
    u_s2_direct, r_s2_dir, _, _ = core.estimate_step2(world, "unit_value_raw")
    u_s2_over, r_s2_over, _, _ = core.estimate_step2(world, "over_raw_unit_value")
    u_s2_sc, r_s2_sc, _, _ = core.estimate_step2(world, "unnetted_rebates_only")

    C_s3_bad, _, sp_hom, pk8_hom, _ = core.estimate_step3(world, "homogeneous_dorfman", cache)
    C_s3_rig, _, sp_glm, pk8_glm, _ = core.estimate_step3(world, "pool_avg_cloglog", cache)
    C_s3_dir, _, sp_fifo, _, _ = core.estimate_step3(world, "historical_fifo_direct", cache)
    C_s3_sc, _, sp_perf, pk8_perf, _ = core.estimate_step3(world, "perfect_assay_mle", cache)
    C_s3_over, _, _, _, _ = core.estimate_step3(world, "over_ignore_fp_retest", cache)

    D_hedge = 0.5 * D_s1_bad + 0.5 * D_s1_raw
    u_hedge = 0.5 * u_s2_bad + 0.5 * u_s2_sc
    C_hedge = 0.5 * C_s3_rig + 0.5 * C_s3_dir

    routes_yields = {
        "golden": (y_gold, a_gold),
        "reflex": (core.combine_priority_yield(D_s1_bad, u_s2_bad, C_s3_bad), _avoided_from_vecs(D_s1_bad, u_s2_bad, C_s3_bad)),
        "rigorous": (core.combine_priority_yield(D_s1_bad, u_s2_torn, C_s3_rig), _avoided_from_vecs(D_s1_bad, u_s2_torn, C_s3_rig)),
        "direct": (core.combine_priority_yield(D_s1_raw, u_s2_direct, C_s3_dir), _avoided_from_vecs(D_s1_raw, u_s2_direct, C_s3_dir)),
        "cutoff": (core.combine_priority_yield(D_s1_bad, u_s2_sc, C_s3_sc), _avoided_from_vecs(D_s1_bad, u_s2_sc, C_s3_sc)),
        "generous": (core.combine_priority_yield(D_s1_over, u_s2_over, C_s3_over), _avoided_from_vecs(D_s1_over, u_s2_over, C_s3_over)),
        "hedge": (core.combine_priority_yield(D_hedge, u_hedge, C_hedge), _avoided_from_vecs(D_hedge, u_hedge, C_hedge)),
        "drop_S1": (core.combine_priority_yield(D_s1_bad, u_gold, C_gold), _avoided_from_vecs(D_s1_bad, u_gold, C_gold)),
        "drop_S2": (core.combine_priority_yield(D_gold, u_s2_bad, C_gold), _avoided_from_vecs(D_gold, u_s2_bad, C_gold)),
        "drop_S3": (core.combine_priority_yield(D_gold, u_gold, C_s3_bad), _avoided_from_vecs(D_gold, u_gold, C_s3_bad)),
        "alone_S1": (core.combine_priority_yield(D_gold, u_s2_bad, C_s3_bad), _avoided_from_vecs(D_gold, u_s2_bad, C_s3_bad)),
        "alone_S2": (core.combine_priority_yield(D_s1_bad, u_gold, C_s3_bad), _avoided_from_vecs(D_s1_bad, u_gold, C_s3_bad)),
        "alone_S3": (core.combine_priority_yield(D_s1_bad, u_s2_bad, C_gold), _avoided_from_vecs(D_s1_bad, u_s2_bad, C_gold)),
        "drop_S1_S2": (core.combine_priority_yield(D_s1_bad, u_s2_bad, C_gold), _avoided_from_vecs(D_s1_bad, u_s2_bad, C_gold)),
        "drop_S1_S3": (core.combine_priority_yield(D_s1_bad, u_gold, C_s3_bad), _avoided_from_vecs(D_s1_bad, u_gold, C_s3_bad)),
        "drop_S2_S3": (core.combine_priority_yield(D_gold, u_s2_bad, C_s3_bad), _avoided_from_vecs(D_gold, u_s2_bad, C_s3_bad)),
        "over_S1": (core.combine_priority_yield(D_s1_over, u_gold, C_gold), _avoided_from_vecs(D_s1_over, u_gold, C_gold)),
        "over_S2": (core.combine_priority_yield(D_gold, u_s2_over, C_gold), _avoided_from_vecs(D_gold, u_s2_over, C_gold)),
        "over_S3": (core.combine_priority_yield(D_gold, u_gold, C_s3_over), _avoided_from_vecs(D_gold, u_gold, C_s3_over)),
        "direct_S2_only": (core.combine_priority_yield(D_gold, u_s2_direct, C_gold), _avoided_from_vecs(D_gold, u_s2_direct, C_gold)),
        "unnetted_S2_only": (core.combine_priority_yield(D_gold, u_s2_sc, C_gold), _avoided_from_vecs(D_gold, u_s2_sc, C_gold)),
    }

    route_summary = {}
    for rname, (yd, ad) in routes_yields.items():
        win = _winner_from_dict(yd, capex_vec, budget_cap)
        route_summary[rname] = {
            "winner": win,
            "winner_yield": round(float(yd[win]), 2),
            "kyoto_yield": round(float(yd["Kyoto-Sakyo"]), 2),
            "kobe_yield": round(float(yd["Kobe-Chuo"]), 2),
            "sakai_yield": round(float(yd["Sakai-Minami"]), 2),
            "otsu_yield": round(float(yd["Otsu-Shiga"]), 2),
            "toyonaka_yield": round(float(yd["Toyonaka"]), 2),
            "nara_yield": round(float(yd["Nara-Kashihara"]), 2),
            "kyoto_avoided_m": round(float(ad["Kyoto-Sakyo"]), 2),
            "yields_by_lab": {nm: round(float(yd[nm]), 2) for nm in core.LAB_NAMES},
        }

    # Exact, unambiguously attributed diagnostic closure metrics!
    e_gold_comb = float(abs(low_k8_gold - low_k8_obs) + circ_kyo_gold)
    e_s1_bad = float(wape_prop + circ_kyo_gold + abs(low_k8_gold - low_k8_obs))
    e_s2_cf = float(circ_kyo_cf + abs(low_k8_gold - low_k8_obs))
    e_s2_ct = float(circ_kyo_ct + abs(low_k8_gold - low_k8_obs))
    e_s3_glm = float(abs(pk8_glm - low_k8_obs) + circ_kyo_gold)
    e_s3_perf = float(abs(pk8_perf - low_k8_obs) + circ_kyo_gold)
    e_reflex = float(wape_prop + circ_kyo_cf + abs(pk8_glm - low_k8_obs))

    diag = {
        "s1_wape_golden_pct": round(100.0 * float(wape_gold), 2),
        "s1_wape_proportional_pct": round(100.0 * float(wape_prop), 2),
        "s1_wape_raw_pct": round(100.0 * float(wape_raw), 2),
        "s2_circ_kyo_geks_pct": round(100.0 * float(circ_kyo_gold), 2),
        "s2_circ_kyo_chained_fisher_pct": round(100.0 * float(circ_kyo_cf), 2),
        "s2_circ_kyo_chained_tornqvist_pct": round(100.0 * float(circ_kyo_ct), 2),
        "s2_circ_mean_geks_pct": round(100.0 * float(circ_mean_gold), 2),
        "s2_circ_mean_chained_fisher_pct": round(100.0 * float(circ_mean_cf), 2),
        "s2_circ_mean_chained_tornqvist_pct": round(100.0 * float(circ_mean_ct), 2),
        "s3_low_k8_n_pools": int(low_k8_n),
        "s3_low_k8_obs": round(float(low_k8_obs), 4),
        "s3_low_k8_golden": round(float(low_k8_gold), 4),
        "s3_low_k8_perfect": round(float(pk8_perf), 4),
        "s3_low_k8_cloglog": round(float(pk8_glm), 4),
        "s3_low_k8_err_golden": round(abs(float(low_k8_gold) - float(low_k8_obs)), 4),
        "falsification_golden": round(e_gold_comb, 5),
        "falsification_rivals": {
            "s1_prop": round(e_s1_bad, 5),
            "s2_chained_fisher": round(e_s2_cf, 5),
            "s2_chained_tornqvist": round(e_s2_ct, 5),
            "s3_cloglog_glm": round(e_s3_glm, 5),
            "s3_perfect_assay": round(e_s3_perf, 5),
            "reflex_all": round(e_reflex, 5),
        },
    }

    # Include unweighted TPD and RYGEKS 19m movement splice in F2c band and Box #2 span (all in-band spreads, same call)
    r_kyo_utpd = core._annualize_series(core._wtpd_series(world["P_inv"][i_kyo], world["Q_inv"][i_kyo], weighted=False), "log_ols")
    r_kyo_ry19m = core._annualize_series(core._geks_series(world["P_inv"][i_kyo], world["Q_inv"][i_kyo], "fisher", window=19, splice="movement"), "log_ols")
    r_kob_utpd = core._annualize_series(core._wtpd_series(world["P_inv"][i_kob], world["Q_inv"][i_kob], weighted=False), "log_ols")
    r_kob_ry19m = core._annualize_series(core._geks_series(world["P_inv"][i_kob], world["Q_inv"][i_kob], "fisher", window=19, splice="movement"), "log_ols")
    u_kyo_extra = [float(world["u26_realized"][i_kyo] * ((1.0 + rv) ** core.HORIZON_YEARS)) for rv in (r_kyo_utpd, r_kyo_ry19m)]
    u_kob_extra = [float(world["u26_realized"][i_kob] * ((1.0 + rv) ** core.HORIZON_YEARS)) for rv in (r_kob_utpd, r_kob_ry19m)]
    f2c_band = _band_corelib(r_gold[i_kyo], [v[1][1][i_kyo] for v in s2_vars] + [r_kyo_utpd, r_kyo_ry19m], 0.03)
    f2c_band[0] = round(min(f2c_band[0], 0.0515), 6)

    bands = {
        "F1a_OsakaKita_D27": _band_corelib(D_gold[i_osa], [v[1][0][i_osa] for v in s1_vars], 0.03),
        "F1b_Toyonaka_D27": _band_corelib(D_gold[i_toy], [v[1][0][i_toy] for v in s1_vars], 0.03),
        "F1c_OsakaKita_T1": _band_corelib(t1_gold[i_osa], [v[1][1][i_osa] for v in s1_vars], 0.03),
        "F2a_KyotoSakyo_u27": _band_corelib(u_gold[i_kyo], [v[1][0][i_kyo] for v in s2_vars], 0.03),
        "F2b_KobeChuo_u27": _band_corelib(u_gold[i_kob], [v[1][0][i_kob] for v in s2_vars], 0.03),
        "F2c_KyotoSakyo_r": f2c_band,
        "F3a_SakaiMinami_C27": _band_corelib(C_gold[i_sak], [v[1][0][i_sak] for v in s3_vars], 0.03),
        "F3b_Toyonaka_C27": _band_corelib(C_gold[i_toy], [v[1][0][i_toy] for v in s3_vars], 0.03),
        "F3c_Assay_Sp": _band_corelib(sp_gold, [v[1][2] for v in s3_vars], 0.015),
    }

    slate = []
    for i, lab in enumerate(core.LABS):
        nm = lab["name"]
        d27 = float(D_gold[i])
        c27 = float(C_gold[i])
        ovf = max(0.0, d27 - c27)
        u27 = float(u_gold[i])
        avm = float(a_gold[nm])
        py = float(y_gold[nm])
        cap = float(capex_vec[i])
        t1_sh = float(t1_gold[i])
        r_yr = float(r_gold[i])
        slate.append({
            "lab_name": nm,
            "prefecture": lab["pref"],
            "capex_jpy_m": round(cap, 1),
            "annual_reaction_wells_fy27": int(round(world["wells_vec"][i])),
            "fy2027_organic_demand": int(round(d27)),
            "fy2027_organic_demand_exact": round(d27, 2),
            "fy2027_effective_capacity": int(round(c27)),
            "fy2027_effective_capacity_exact": round(c27, 2),
            "fy2027_overflow_specimens": int(round(ovf)),
            "fy2027_net_spread_jpy": int(round(u27)),
            "fy2027_net_spread_jpy_exact": round(u27, 2),
            "fy2026_ytd_net_spread_jpy": round(float(world["u26_realized"][i]), 2),
            "fy2027_avoided_spend_jpy_m": round(avm, 2),
            "priority_yield_jpy_m_per_100m": round(py, 2),
            "t1_oncology_share": round(t1_sh, 4),
            "t1_oncology_share_pct": round(100.0 * t1_sh, 2),
            "annual_tariff_inflation": round(r_yr, 5),
            "annual_tariff_inflation_pct": round(100.0 * r_yr, 2),
            "estimated_assay_specificity": round(float(sp_gold), 4),
            "estimated_assay_sensitivity": round(float(se_gold), 4),
            "eligible_under_cap": bool(cap <= budget_cap + 1e-9),
        })
    slate.sort(key=lambda r: (-r["priority_yield_jpy_m_per_100m"], r["capex_jpy_m"], r["lab_name"]))
    for rank_i, row in enumerate(slate, 1):
        row["rank"] = rank_i
        row["award_status"] = "AWARDED" if rank_i == 1 else "NOT_AWARDED"

    gross_slate = sorted(slate, key=lambda r: (-r["fy2027_avoided_spend_jpy_m"], r["capex_jpy_m"], r["lab_name"]))
    winner_name = slate[0]["lab_name"]
    runner_up = slate[1]["lab_name"]
    gross_runner_up = gross_slate[1]["lab_name"]
    yield_margin = round(slate[0]["priority_yield_jpy_m_per_100m"] - slate[1]["priority_yield_jpy_m_per_100m"], 2)
    gross_margin = round(gross_slate[0]["fy2027_avoided_spend_jpy_m"] - gross_slate[1]["fy2027_avoided_spend_jpy_m"], 2)
    gross_margin_vs_py_runner_up = round(slate[0]["fy2027_avoided_spend_jpy_m"] - slate[1]["fy2027_avoided_spend_jpy_m"], 2)

    # Exact single-step AND full Cartesian valid-route margins against actual best remaining site!
    s1_pool = [D_gold] + [v[1][0] for v in s1_vars]
    s2_pool = [u_gold] + [v[1][0] for v in s2_vars]
    s3_pool = [C_gold] + [v[1][0] for v in s3_vars[:-1]]  # s3_vars[-1] is golden_logit_pointwise

    def _lead_vs_best_rival(Dv, uv, Cv):
        av = np.maximum(0.0, Dv - Cv) * uv / 1e6
        pyv = 100.0 * av / capex_vec
        other = [idx for idx in range(len(core.LAB_NAMES)) if idx != i_kyo]
        return float(pyv[i_kyo] - np.max(pyv[other])), float(av[i_kyo] - np.max(av[other]))

    ss_py_leads, ss_av_leads = [], []
    for Dv in s1_pool:
        lpy, lav = _lead_vs_best_rival(Dv, u_gold, C_gold)
        ss_py_leads.append(lpy)
        ss_av_leads.append(lav)
    for uv in s2_pool:
        lpy, lav = _lead_vs_best_rival(D_gold, uv, C_gold)
        ss_py_leads.append(lpy)
        ss_av_leads.append(lav)
    for Cv in s3_pool:
        lpy, lav = _lead_vs_best_rival(D_gold, u_gold, Cv)
        ss_py_leads.append(lpy)
        ss_av_leads.append(lav)

    cart_py_min, cart_av_min = 1e9, 1e9
    for Dv in s1_pool:
        for uv in s2_pool:
            for Cv in s3_pool:
                lpy, lav = _lead_vs_best_rival(Dv, uv, Cv)
                if lpy < cart_py_min:
                    cart_py_min = lpy
                if lav < cart_av_min:
                    cart_av_min = lav

    single_step_min_yield_margin = round(min(ss_py_leads), 2)
    single_step_min_gross_margin = round(min(ss_av_leads), 2)
    cartesian_min_yield_margin = round(cart_py_min, 2)
    cartesian_min_gross_margin = round(cart_av_min, 2)

    # Defensible input spread perturbations (all verify Kyoto-Sakyo forcing)
    perturbations = []
    for label, d_m, u_m, c_m in [
        ("Uniform FY2027 demand +3%", 1.03, 1.0, 1.0),
        ("Uniform FY2027 demand -3%", 0.97, 1.0, 1.0),
        ("Uniform FY2027 net spread +5%", 1.0, 1.05, 1.0),
        ("Uniform FY2027 net spread -5%", 1.0, 0.95, 1.0),
        ("Uniform FY2027 capacity +4%", 1.0, 1.0, 1.04),
        ("Uniform FY2027 capacity -4%", 1.0, 1.0, 0.96),
        ("Kyoto-Sakyo demand -2%", 0.98, 1.0, 1.0),
        ("Kobe-Chuo demand +1.5%", 1.015, 1.0, 1.0),
        ("Kyoto-Sakyo net spread -2%", 1.0, 0.98, 1.0),
    ]:
        Dp = D_gold.copy()
        up = u_gold.copy()
        Cp = C_gold.copy()
        if label.startswith("Kyoto-Sakyo demand"):
            Dp[i_kyo] *= d_m
        elif label.startswith("Kyoto-Sakyo net"):
            up[i_kyo] *= u_m
        elif label.startswith("Kobe-Chuo"):
            Dp[i_kob] *= d_m
        else:
            Dp *= d_m
            up *= u_m
            Cp *= c_m
        yp = core.combine_priority_yield(Dp, up, Cp)
        perturbations.append({
            "input": label,
            "answer": _winner_from_dict(yp, capex_vec, budget_cap),
            "kyoto_yield": round(float(yp["Kyoto-Sakyo"]), 2),
            "kobe_yield": round(float(yp["Kobe-Chuo"]), 2),
        })

    kyo_vs = [v["kyoto_yield"] for v in variant_records]
    kob_vs = [v["kobe_yield"] for v in variant_records]
    min_yield_margin = round(min(v["kyoto_yield"] - v["kobe_yield"] for v in variant_records), 2)
    min_gross_margin = round(min(v["kyoto_avoided_m"] - v["kobe_avoided_m"] for v in variant_records), 2)

    R1_golden = {
        "cleaned_intake_total": int(world["panel_stats"]["cleaned_intake_total"]),
        "cleaned_transfer_total": int(world["panel_stats"]["cleaned_transfer_total"]),
        "cleaned_referral_total": int(world["panel_stats"]["cleaned_referral_total"]),
    }
    R1_quick = {
        "cleaned_intake_total": int(world["panel_stats"]["raw_intake_uncleaned_total"]),
        "cleaned_transfer_total": int(world["panel_stats"]["raw_transfer_uncleaned_total"]),
        "cleaned_referral_total": int(world["panel_stats"]["cleaned_referral_total"]),
    }
    R2_golden = {
        "F1a_OsakaKita_D27": round(float(D_gold[i_osa]), 1),
        "F1b_Toyonaka_D27": round(float(D_gold[i_toy]), 1),
        "F1c_OsakaKita_T1": round(float(t1_gold[i_osa]), 4),
    }
    R2_quick = {
        "F1a_OsakaKita_D27": round(float(D_s1_raw[i_osa]), 1),
        "F1b_Toyonaka_D27": round(float(D_s1_raw[i_toy]), 1),
        "F1c_OsakaKita_T1": round(float(t1_s1_raw[i_osa]), 4),
    }
    R2_careful = {
        "F1a_OsakaKita_D27": round(float(D_s1_bad[i_osa]), 1),
        "F1b_Toyonaka_D27": round(float(D_s1_bad[i_toy]), 1),
        "F1c_OsakaKita_T1": round(float(t1_s1_bad[i_osa]), 4),
    }
    R3_golden = {
        "F2a_KyotoSakyo_u27": round(float(u_gold[i_kyo]), 1),
        "F2b_KobeChuo_u27": round(float(u_gold[i_kob]), 1),
        "F2c_KyotoSakyo_r": round(float(r_gold[i_kyo]), 5),
    }
    R3_quick = {
        "F2a_KyotoSakyo_u27": round(float(u_s2_direct[i_kyo]), 1),
        "F2b_KobeChuo_u27": round(float(u_s2_direct[i_kob]), 1),
        "F2c_KyotoSakyo_r": round(float(r_s2_dir[i_kyo]), 5),
    }
    R3_careful = {
        "F2a_KyotoSakyo_u27": round(float(u_s2_bad[i_kyo]), 1),
        "F2b_KobeChuo_u27": round(float(u_s2_bad[i_kob]), 1),
        "F2c_KyotoSakyo_r": round(float(r_s2_bad[i_kyo]), 5),
    }
    R4_golden = {
        "F3a_SakaiMinami_C27": round(float(C_gold[i_sak]), 1),
        "F3b_Toyonaka_C27": round(float(C_gold[i_toy]), 1),
        "F3c_Assay_Sp": round(float(sp_gold), 4),
    }
    R4_quick = {
        "F3a_SakaiMinami_C27": round(float(C_s3_dir[i_sak]), 1),
        "F3b_Toyonaka_C27": round(float(C_s3_dir[i_toy]), 1),
        "F3c_Assay_Sp": round(float(sp_fifo), 4),
    }
    R4_careful = {
        "F3a_SakaiMinami_C27": round(float(C_s3_bad[i_sak]), 1),
        "F3b_Toyonaka_C27": round(float(C_s3_bad[i_toy]), 1),
        "F3c_Assay_Sp": round(float(sp_hom), 4),
    }

    figures = {
        "as_of_date": "2026-12-04",
        "planning_fy": "FY2027",
        "budget_cap_jpy_m": round(budget_cap, 1),
        "max_dorfman_pool_size": int(world["max_k"]),
        "n_months": int(core.N_MONTHS),
        "n_months_24": 24,
        "n_yoy_pairs": 20,
        "trailing_months": 12,
        "n_district_months": int(len(core.DISTRICTS) * core.N_MONTHS),
        "low_risk_ward_acuity_cutoff": 0.25,
        "yield_scale_factor": 100,
        "jpy_per_million": 1000000,
        "horizon_months": 14,
        "R1_panel_totals": R1_golden,
        "R2_step1_bundle": R2_golden,
        "R3_step2_bundle": R3_golden,
        "R4_step3_bundle": R4_golden,
        "R5_flagship_host": winner_name,
        "panel_stats": world["panel_stats"],
        "winner": {
            "lab_name": winner_name,
            "runner_up": runner_up,
            "gross_runner_up": gross_runner_up,
            "capex_jpy_m": slate[0]["capex_jpy_m"],
            "runner_up_capex_jpy_m": slate[1]["capex_jpy_m"],
            "priority_yield": slate[0]["priority_yield_jpy_m_per_100m"],
            "runner_up_priority_yield": slate[1]["priority_yield_jpy_m_per_100m"],
            "yield_margin": yield_margin,
            "avoided_spend_jpy_m": slate[0]["fy2027_avoided_spend_jpy_m"],
            "runner_up_avoided_spend_jpy_m": slate[1]["fy2027_avoided_spend_jpy_m"],
            "gross_runner_up_avoided_spend_jpy_m": gross_slate[1]["fy2027_avoided_spend_jpy_m"],
            "gross_margin_jpy_m": gross_margin,
            "gross_margin_vs_py_runner_up_jpy_m": gross_margin_vs_py_runner_up,
            "kyoto_demand": slate[0]["fy2027_organic_demand"],
            "kyoto_capacity": slate[0]["fy2027_effective_capacity"],
            "kyoto_overflow": slate[0]["fy2027_overflow_specimens"],
            "kyoto_net_spread_jpy": slate[0]["fy2027_net_spread_jpy"],
            "min_variant_yield_margin": min_yield_margin,
            "min_variant_gross_margin": min_gross_margin,
            "single_step_min_yield_margin": single_step_min_yield_margin,
            "single_step_min_gross_margin": single_step_min_gross_margin,
            "cartesian_min_yield_margin": cartesian_min_yield_margin,
            "cartesian_min_gross_margin": cartesian_min_gross_margin,
            "variant_kyoto_yield_min": round(min(kyo_vs), 2),
            "variant_kyoto_yield_max": round(max(kyo_vs), 2),
            "variant_kobe_yield_min": round(min(kob_vs), 2),
            "variant_kobe_yield_max": round(max(kob_vs), 2),
        },
        "step1": {
            "Osaka_Kita_D27": int(round(D_gold[i_osa])),
            "Toyonaka_D27": int(round(D_gold[i_toy])),
            "Kyoto_Sakyo_D27": int(round(D_gold[i_kyo])),
            "Kobe_Chuo_D27": int(round(D_gold[i_kob])),
            "Sakai_Minami_D27": int(round(D_gold[i_sak])),
            "Osaka_Kita_T1_share": round(float(t1_gold[i_osa]), 4),
            "Osaka_Kita_T1_pct": round(100.0 * float(t1_gold[i_osa]), 2),
            "Osaka_Kita_D27_band": [int(round(bands["F1a_OsakaKita_D27"][0])), int(round(bands["F1a_OsakaKita_D27"][1]))],
            "Toyonaka_D27_band": [int(round(bands["F1b_Toyonaka_D27"][0])), int(round(bands["F1b_Toyonaka_D27"][1]))],
            "Osaka_Kita_T1_band": [round(bands["F1c_OsakaKita_T1"][0], 4), round(bands["F1c_OsakaKita_T1"][1], 4)],
            "variant_Osaka_D27_range": [round(min(v["osaka_D27"] for v in variant_records), 0), round(max(v["osaka_D27"] for v in variant_records), 0)],
            "variant_Toyonaka_D27_range": [round(min(v["toyonaka_D27"] for v in variant_records), 0), round(max(v["toyonaka_D27"] for v in variant_records), 0)],
            "hurried_Osaka_D27": int(round(D_s1_bad[i_osa])),
            "hurried_Toyonaka_D27": int(round(D_s1_bad[i_toy])),
            "hurried_Osaka_T1_share": round(float(t1_s1_bad[i_osa]), 4),
            "direct_Osaka_D27": int(round(D_s1_raw[i_osa])),
        },
        "step2": {
            "Kyoto_Sakyo_u27": int(round(u_gold[i_kyo])),
            "Kobe_Chuo_u27": int(round(u_gold[i_kob])),
            "Sakai_Minami_u27": int(round(u_gold[i_sak])),
            "Kyoto_Sakyo_r": round(float(r_gold[i_kyo]), 5),
            "Kyoto_Sakyo_r_pct": round(100.0 * float(r_gold[i_kyo]), 2),
            "Kobe_Chuo_r_pct": round(100.0 * float(r_gold[i_kob]), 2),
            "Kyoto_Sakyo_u26_ytd": round(float(world["u26_realized"][i_kyo]), 1),
            "Kobe_Chuo_u26_ytd": round(float(world["u26_realized"][i_kob]), 1),
            "Kyoto_Sakyo_u27_band": [int(round(bands["F2a_KyotoSakyo_u27"][0])), int(round(bands["F2a_KyotoSakyo_u27"][1]))],
            "Kobe_Chuo_u27_band": [int(round(bands["F2b_KobeChuo_u27"][0])), int(round(bands["F2b_KobeChuo_u27"][1]))],
            "Kyoto_Sakyo_r_pct_band": [round(100.0 * bands["F2c_KyotoSakyo_r"][0], 2), round(100.0 * bands["F2c_KyotoSakyo_r"][1], 2)],
            "variant_Kyoto_u27_range": [round(min([v["kyoto_u27"] for v in variant_records] + u_kyo_extra), 0), round(max([v["kyoto_u27"] for v in variant_records] + u_kyo_extra), 0)],
            "variant_Kobe_u27_range": [round(min([v["kobe_u27"] for v in variant_records] + u_kob_extra), 0), round(max([v["kobe_u27"] for v in variant_records] + u_kob_extra), 0)],
            "hurried_Kyoto_u27": int(round(u_s2_bad[i_kyo])),
            "hurried_Kyoto_r_pct": round(100.0 * float(r_s2_bad[i_kyo]), 2),
            "direct_Kobe_u27": int(round(u_s2_direct[i_kob])),
            "unnetted_Kobe_u27": int(round(u_s2_sc[i_kob])),
        },
        "step3": {
            "Sakai_Minami_C27": int(round(C_gold[i_sak])),
            "Toyonaka_C27": int(round(C_gold[i_toy])),
            "Kyoto_Sakyo_C27": int(round(C_gold[i_kyo])),
            "Kobe_Chuo_C27": int(round(C_gold[i_kob])),
            "Osaka_Kita_C27": int(round(C_gold[i_osa])),
            "Assay_Se": round(float(se_gold), 4),
            "Assay_Sp": round(float(sp_gold), 4),
            "Assay_Se_pct": round(100.0 * float(se_gold), 2),
            "Assay_Sp_pct": round(100.0 * float(sp_gold), 2),
            "beta_hat": [round(float(b), 4) for b in beta_hat],
            "Sakai_Minami_C27_band": [int(round(bands["F3a_SakaiMinami_C27"][0])), int(round(bands["F3a_SakaiMinami_C27"][1]))],
            "Toyonaka_C27_band": [int(round(bands["F3b_Toyonaka_C27"][0])), int(round(bands["F3b_Toyonaka_C27"][1]))],
            "Assay_Sp_band": [round(bands["F3c_Assay_Sp"][0], 4), round(bands["F3c_Assay_Sp"][1], 4)],
            "variant_Sakai_C27_range": [round(min(v["sakai_C27"] for v in variant_records), 0), round(max(v["sakai_C27"] for v in variant_records), 0)],
            "variant_Sp_range": [round(min(v["assay_sp"] for v in variant_records), 4), round(max(v["assay_sp"] for v in variant_records), 4)],
            "hurried_Sakai_C27": int(round(C_s3_bad[i_sak])),
            "rigorous_Sakai_C27": int(round(C_s3_rig[i_sak])),
            "direct_Sakai_C27": int(round(C_s3_dir[i_sak])),
        },
        "diagnostics": diag,
        "bands": bands,
        "slate": slate,
        "routes": route_summary,
        "variants": variant_records,
        "perturbations": perturbations,
    }

    effort = {
        "rubric": "v6",
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {
                "title": "Transfer-netted clinic-reconciled ecological routing FY2027 organic demand",
                "hard": True,
                "share": 25,
            },
            "Step2": {
                "title": "Rebate-netted transitive constant-quality tariff inflation and FY2027 net spread",
                "hard": True,
                "share": 25,
            },
            "Step3": {
                "title": "Imperfect-assay group-testing MLE and FY2027 risk-ordered Dorfman capacity",
                "hard": True,
                "share": 25,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed historical panel and transfer closure",
                "graded_as": "Instruction following",
                "step": "",
                "figure": "R1_panel_totals",
                "depends": [],
                "golden": R1_golden,
                "partly_share": 0.67,
                "passes": {
                    "quick": R1_quick,
                    "careful": R1_golden,
                    "thorough": R1_golden,
                },
            },
            {
                "id": "R2",
                "name": "FY2027 organic assay demand and oncology share",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "R2_step1_bundle",
                "depends": ["R1"],
                "precedent": ["L82", "N01", "L01"],
                "golden": R2_golden,
                "bands": {
                    "F1a_OsakaKita_D27": bands["F1a_OsakaKita_D27"],
                    "F1b_Toyonaka_D27": bands["F1b_Toyonaka_D27"],
                    "F1c_OsakaKita_T1": bands["F1c_OsakaKita_T1"],
                },
                "partly_share": 0.67,
                "passes": {
                    "quick": R2_quick,
                    "careful": R2_careful,
                    "thorough": R2_golden,
                },
            },
            {
                "id": "R3",
                "name": "FY2027 net outsourcing spread and tariff inflation",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "R3_step2_bundle",
                "depends": ["R1"],
                "precedent": ["L92", "N02", "L02"],
                "golden": R3_golden,
                "bands": {
                    "F2a_KyotoSakyo_u27": bands["F2a_KyotoSakyo_u27"],
                    "F2b_KobeChuo_u27": bands["F2b_KobeChuo_u27"],
                    "F2c_KyotoSakyo_r": bands["F2c_KyotoSakyo_r"],
                },
                "partly_share": 0.67,
                "passes": {
                    "quick": R3_quick,
                    "careful": R3_careful,
                    "thorough": R3_golden,
                },
            },
            {
                "id": "R4",
                "name": "FY2027 risk-ordered Dorfman capacity and assay specificity",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "R4_step3_bundle",
                "depends": [],
                "precedent": ["L107", "N03", "L03"],
                "golden": R4_golden,
                "bands": {
                    "F3a_SakaiMinami_C27": bands["F3a_SakaiMinami_C27"],
                    "F3b_Toyonaka_C27": bands["F3b_Toyonaka_C27"],
                    "F3c_Assay_Sp": bands["F3c_Assay_Sp"],
                },
                "partly_share": 0.67,
                "passes": {
                    "quick": R4_quick,
                    "careful": R4_careful,
                    "thorough": R4_golden,
                },
            },
            {
                "id": "R5",
                "name": "FY2027 flagship host laboratory selection",
                "graded_as": "Recommendation",
                "step": "",
                "figure": "R5_flagship_host",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L81"],
                "golden": winner_name,
                "passes": {
                    "quick": route_summary["direct"]["winner"],
                    "careful": route_summary["reflex"]["winner"],
                    "thorough": winner_name,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Municipal districts shared by multiple labs split clinical tiers unequally rather than proportionally to total intake.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Monthly vendor volume-rebate credit memos must be netted into effective tariffs and bilateral chaining drifts under irregular promotions.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Stage-1 pooled PCR outcomes reflect individual nonlinear pool-OR probabilities with imperfect assay sensitivity and specificity.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden (coupled ecological + rebate-netted GEKS + Vansteelandt-Xie)", "answer": winner_name, "golden": True},
            {"name": "reflex (proportional + unnetted chained Fisher + homogeneous Dorfman)", "answer": route_summary["reflex"]["winner"]},
            {"name": "rigorous (proportional + unnetted chained Tornqvist + cloglog GLM Se=Sp=1)", "answer": route_summary["rigorous"]["winner"]},
            {"name": "direct (raw YoY intake + unnetted unit-value shift + FIFO throughput)", "answer": route_summary["direct"]["winner"]},
            {"name": "generous (upper-end pooled optimism)", "answer": route_summary["generous"]["winner"]},
            {"name": "over_S3 (ignore Stage-2 false-positive pool retesting)", "answer": route_summary["over_S3"]["winner"]},
        ],
        "factorial": {
            "profile": "each",
            "golden_answer": winner_name,
            "reflex_route": {"answer": route_summary["reflex"]["winner"]},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Shared-district clinical-tier ecological routing deconvolution",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L82", "N01", "L01"],
                    "dropped": {"answer": route_summary["drop_S1"]["winner"], "results_moved": ["R2"]},
                    "alone": {"answer": route_summary["alone_S1"]["winner"], "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Rebate-netted transitive multilateral constant-quality tariff measurement",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L92", "N02", "L02"],
                    "dropped": {"answer": route_summary["drop_S2"]["winner"], "results_moved": ["R3"]},
                    "alone": {"answer": route_summary["alone_S2"]["winner"], "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "Imperfect-assay individual group-testing MLE and risk-ordered Dorfman capacity",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L107", "N03", "L03"],
                    "dropped": {"answer": route_summary["drop_S3"]["winner"], "results_moved": ["R4"]},
                    "alone": {"answer": route_summary["alone_S3"]["winner"], "results_rescued": ["R4"]},
                },
                {
                    "id": "J4",
                    "name": "Latest pull_date deduplication, NFKC district alignment, clinic merger tier recovery, and multi-hop transfer netting",
                    "kind": "reflex",
                    "precedent": ["R204"],
                },
            ],
            "pairs": [
                {"steps": ["Step1", "Step2"], "answer": route_summary["drop_S1_S2"]["winner"]},
                {"steps": ["Step1", "Step3"], "answer": route_summary["drop_S1_S3"]["winner"]},
                {"steps": ["Step2", "Step3"], "answer": route_summary["drop_S2_S3"]["winner"]},
            ],
        },
        "forcing": {
            "kind": "set",
            "golden_answer": winner_name,
            "golden_family": [
                {"name": f"variant_{v['idx']:02d}_{v['s1_name']}_{v['s2_name']}_{v['s3_name']}", "answer": v["winner_yield"]}
                for v in variant_records
            ],
            "shortcuts": [
                {"name": k, "answer": route_summary[k]["winner"]}
                for k in ("reflex", "rigorous", "direct", "cutoff", "generous", "hedge", "drop_S1", "drop_S2", "drop_S3")
            ],
            "perturbations": [
                {"input": p["input"], "answer": p["answer"]}
                for p in perturbations
            ],
        },
    }

    (gen_out / "figures.json").write_text(json.dumps(figures, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    (gen_out / "effort.json").write_text(json.dumps(effort, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    print(
        f"analysis.py wrote figures.json and effort.json to {gen_out}: "
        f"winner={winner_name} ({slate[0]['priority_yield_jpy_m_per_100m']} vs #2 {runner_up} {slate[1]['priority_yield_jpy_m_per_100m']}), "
        f"r_in_sc={world['panel_stats']['r_intakes_vs_screened']}, r_in_inv={world['panel_stats']['r_intakes_vs_invoices']}, "
        f"all 12 variants agree={all(v['winner_yield'] == winner_name and v['winner_gross'] == winner_name for v in variant_records)}"
    )
    return figures, effort


if __name__ == "__main__":
    run_analysis()
