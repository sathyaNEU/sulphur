#!/usr/bin/env python3
"""100% blind analytical solver for ag_task1 v2 (Nordhavn Systematic Capital A/S).

Reads ONLY raw input files in target/ (NEVER imports core.py or hardcodes true parameters).
Reconstructs all three independent hard steps, all 45 blind variants (16 S1, 15 S2, 14 S3),
3,360 Cartesian cross-specification combinations, all rivals, lattice drops, and native-unit
out-of-time falsification diagnostics F1-F3.
"""
import csv
import datetime as dt
import itertools
import math
import os
import warnings

import numpy as np
import openpyxl
from scipy import optimize, special

warnings.filterwarnings("ignore")

SLEEVES = ["OREN-VAL", "KATT-VOL", "JYLL-QUAL", "NORD-MOM", "SKAG-REV", "BALT-CAR"]
HURDLE_NET_PCT = 4.50
TARGET_AUM_EUR_M = 250.0


def _norm_ppf(p):
    return float(special.ndtri(np.clip(p, 1e-12, 1.0 - 1e-12)))


def _parse_date(s):
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d))


def load_blind_inputs(target_dir, dedup=True):
    # 1. Crosswalk
    xwalk = {}
    with open(os.path.join(target_dir, "sleeve_code_crosswalk.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            xwalk[row["legacy_sleeve_code"].strip()] = row["canonical_sleeve_id"].strip()
            xwalk[row["canonical_sleeve_id"].strip()] = row["canonical_sleeve_id"].strip()

    # 2. Deployment plan (PROPOSED_2027 only; drop DRAFT_2026)
    wb = openpyxl.load_workbook(os.path.join(target_dir, "sleeve_deployment_plan_2027.xlsx"), data_only=True)
    ws = wb["Production_Deployment_2027"]
    hdr = [c.value for c in ws[1]]
    plan = {}
    drafts_dropped = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr, row))
        if str(rec["status"]).strip() != "PROPOSED_2027":
            drafts_dropped += 1
            continue
        sl = str(rec["sleeve_id"]).strip()
        plan[sl] = {
            "proposal_id": str(rec["proposal_id"]).strip(),
            "sleeve_id": sl,
            "sleeve_name": str(rec["sleeve_name"]).strip(),
            "pilot_aum_eur_m": float(rec["pilot_aum_eur_m"]),
            "target_aum_eur_m": float(rec["target_aum_eur_m"]),
            "turnover_2027": float(rec["planned_annual_turnover_2027"]),
            "target_short_gross_eur_m": float(rec["target_short_gross_eur_m"]),
            "hurdle_pct": float(rec["hurdle_net_active_return_pct"]),
        }

    # 3. Step 1: Champion registry + backtest trials (55,920 rows)
    champions = {}
    with open(os.path.join(target_dir, "sleeve_champion_registry_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            sl = row["sleeve_id"].strip()
            champions[sl] = {
                "champion_model_id": row["champion_model_id"].strip(),
                "n_trials": int(row["candidate_models_evaluated"]),
                "raw_ann_pct": float(row["champion_ann_gross_return_pct"]),
            }

    s1_raw_rows = 0
    s1_legacy_mapped = 0
    trials_by_sl = {sl: {} for sl in SLEEVES}
    dates_by_sl = {sl: set() for sl in SLEEVES}
    with open(os.path.join(target_dir, "research_backtest_trials_2017_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s1_raw_rows += 1
            raw_code = row["sleeve_code"].strip()
            sl = xwalk[raw_code]
            if raw_code != sl:
                s1_legacy_mapped += 1
            mid = row["model_id"].strip()
            d_str = _parse_date(row["month_end_date"]).isoformat()
            val = float(row["monthly_gross_active_return_pct"])
            dates_by_sl[sl].add(d_str)
            trials_by_sl[sl].setdefault(mid, {})[d_str] = val

    s1_panel = {}
    for sl in SLEEVES:
        d_sorted = sorted(dates_by_sl[sl])
        m_sorted = sorted(trials_by_sl[sl].keys())
        R = np.empty((len(d_sorted), len(m_sorted)), dtype=float)
        for mi, mid in enumerate(m_sorted):
            mp = trials_by_sl[sl][mid]
            for ti, ds in enumerate(d_sorted):
                R[ti, mi] = mp[ds]
        champ_mid = champions[sl]["champion_model_id"]
        cidx = m_sorted.index(champ_mid)
        s1_panel[sl] = {
            "r_monthly": R,
            "ann_means": 12.0 * R.mean(axis=0),
            "model_ids": m_sorted,
            "champ_idx": cidx,
            "champ_model_id": champ_mid,
            "n_trials": len(m_sorted),
        }

    # 4. Step 2: LP flows + parent execution orders
    flows_by_date = {}
    with open(os.path.join(target_dir, "fund_capital_flows_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            d_iso = _parse_date(row["flow_date"]).isoformat()
            nav = float(row["fund_nav_eur_m"])
            sub = float(row["subscriptions_eur_m"])
            red = float(row["redemptions_eur_m"])
            net = float(row["net_flow_eur_m"])
            flows_by_date[d_iso] = (abs(net) / nav, sub / nav, red / nav)

    sl_idx_map = {sl: i for i, sl in enumerate(SLEEVES)}
    s2_raw = 0
    s2_dups = 0
    s2_legacy = 0
    s2_slash = 0
    seen_ord = set()
    sl_l, yr_l, q_l, adv_l, vol_l, spr_l, pov_l, is_l, fl_l, sub_l, red_l = ([] for _ in range(11))
    with open(os.path.join(target_dir, "execution_parent_orders_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s2_raw += 1
            oid = row["order_id"].strip()
            if dedup:
                if oid in seen_ord:
                    s2_dups += 1
                    continue
                seen_ord.add(oid)
            ds_raw = row["trade_date"].strip()
            if "/" in ds_raw:
                s2_slash += 1
            d_obj = _parse_date(ds_raw)
            d_iso = d_obj.isoformat()
            raw_code = row["sleeve_code"].strip()
            sl = xwalk[raw_code]
            if raw_code != sl:
                s2_legacy += 1
            q_m = float(row["order_notional_eur"]) / 1e6
            adv_m = float(row["adv_eur"]) / 1e6
            fl_p, sub_p, red_p = flows_by_date[d_iso]
            sl_l.append(sl_idx_map[sl])
            yr_l.append(d_obj.year)
            q_l.append(q_m)
            adv_l.append(adv_m)
            vol_l.append(float(row["daily_vol_bps"]))
            spr_l.append(float(row["quoted_half_spread_bps"]))
            pov_l.append(q_m / adv_m)
            is_l.append(float(row["realized_is_bps"]))
            fl_l.append(fl_p)
            sub_l.append(sub_p)
            red_l.append(red_p)

    s2_data = {
        "sleeve": np.array(sl_l, dtype=int),
        "year": np.array(yr_l, dtype=int),
        "q_m": np.array(q_l, dtype=float),
        "adv_m": np.array(adv_l, dtype=float),
        "vol": np.array(vol_l, dtype=float),
        "spr": np.array(spr_l, dtype=float),
        "pov": np.array(pov_l, dtype=float),
        "is_bps": np.array(is_l, dtype=float),
        "flow_pct": np.array(fl_l, dtype=float),
        "sub_pct": np.array(sub_l, dtype=float),
        "red_pct": np.array(red_l, dtype=float),
    }

    # 5. Step 3: Recall notices + borrow invoices + lendable availability + target 2027 short baskets
    recalls_by_inv = {}
    s3_rec_rows = 0
    with open(os.path.join(target_dir, "prime_broker_recall_notices_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s3_rec_rows += 1
            recalls_by_inv[row["invoice_id"].strip()] = float(row["buyin_cost_eur"])

    s3_inv_raw = 0
    s3_inv_dups = 0
    s3_inv_legacy = 0
    seen_inv = set()
    s3_sl, s3_yr, s3_u, s3_not, s3_inv, s3_rec, s3_buy, s3_tot = ([] for _ in range(8))
    with open(os.path.join(target_dir, "prime_broker_borrow_invoices_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s3_inv_raw += 1
            iid = row["invoice_id"].strip()
            if dedup:
                if iid in seen_inv:
                    s3_inv_dups += 1
                    continue
                seen_inv.add(iid)
            raw_code = row["sleeve_code"].strip()
            sl = xwalk[raw_code]
            if raw_code != sl:
                s3_inv_legacy += 1
            yr = int(row["billing_month"].strip()[:4])
            not_eur = float(row["short_notional_eur"])
            u_dec = float(row["market_utilization_pct"]) / 100.0
            fee_eur = float(row["invoiced_borrow_fee_eur"])
            inv_rate = 12.0 * (fee_eur / not_eur) * 100.0
            buy_eur = recalls_by_inv.get(iid, 0.0)
            recalled = 1 if iid in recalls_by_inv else 0
            buy_pct = (buy_eur / not_eur) * 100.0
            tot_rate = inv_rate + 12.0 * buy_pct
            s3_sl.append(sl_idx_map[sl])
            s3_yr.append(yr)
            s3_u.append(u_dec)
            s3_not.append(not_eur / 1e6)
            s3_inv.append(inv_rate)
            s3_rec.append(recalled)
            s3_buy.append(buy_pct)
            s3_tot.append(tot_rate)

    s3_hist = {
        "sleeve": np.array(s3_sl, dtype=int),
        "year": np.array(s3_yr, dtype=int),
        "u": np.array(s3_u, dtype=float),
        "notional": np.array(s3_not, dtype=float),
        "inv_rate": np.array(s3_inv, dtype=float),
        "recalled": np.array(s3_rec, dtype=int),
        "buyin_pct": np.array(s3_buy, dtype=float),
        "tot_rate": np.array(s3_tot, dtype=float),
    }

    avail_by_tk = {}
    with open(os.path.join(target_dir, "stock_loan_availability_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            avail_by_tk[row["ticker"].strip()] = {
                "lendable_m": float(row["lendable_supply_eur_m"]),
                "mkt_ex_m": float(row["market_borrowed_ex_nsc_eur_m"]),
                "pilot_m": float(row["nsc_pilot_short_eur_m"]),
            }

    baskets_raw = {sl: [] for sl in SLEEVES}
    with open(os.path.join(target_dir, "target_short_baskets_2027.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            sl = row["sleeve_id"].strip()
            tk = row["ticker"].strip()
            av = avail_by_tk[tk]
            t27 = float(row["target_short_notional_eur_m"])
            baskets_raw[sl].append((
                float(row["short_weight"]),
                t27,
                (av["mkt_ex_m"] + av["pilot_m"]) / av["lendable_m"],
                (av["mkt_ex_m"] + t27) / av["lendable_m"],
            ))

    baskets_2027 = {}
    for sl in SLEEVES:
        arr = np.array(baskets_raw[sl], dtype=float)
        w_n = arr[:, 0] / np.sum(arr[:, 0])
        baskets_2027[sl] = {
            "w": w_n,
            "nsc_short_2027": arr[:, 1],
            "u_pilot": arr[:, 2],
            "u_2027": arr[:, 3],
        }

    controls = {
        "active_sleeves": len(plan),
        "drafts_dropped": drafts_dropped,
        "s1_trial_rows": s1_raw_rows,
        "s1_legacy_mapped": s1_legacy_mapped,
        "s1_total_models": sum(s1_panel[sl]["n_trials"] for sl in SLEEVES),
        "s2_raw_orders": s2_raw,
        "s2_dups_dropped": s2_dups,
        "s2_clean_orders": len(s2_data["sleeve"]),
        "s2_legacy_mapped": s2_legacy,
        "s2_slash_dates": s2_slash,
        "s2_flow_days": len(flows_by_date),
        "s3_inv_raw": s3_inv_raw,
        "s3_inv_dups_dropped": s3_inv_dups,
        "s3_inv_clean": len(s3_hist["u"]),
        "s3_inv_legacy_mapped": s3_inv_legacy,
        "s3_recall_notices": s3_rec_rows,
        "s3_basket_stocks": sum(len(baskets_2027[sl]["w"]) for sl in SLEEVES),
        "s3_u_min_pct": round(float(100.0 * np.min(s3_hist["u"])), 1),
        "s3_u_max_pct": round(float(100.0 * np.max(s3_hist["u"])), 1),
    }

    return {
        "plan": plan,
        "champions": champions,
        "s1_panel": s1_panel,
        "s2_data": s2_data,
        "s3_hist": s3_hist,
        "baskets_2027": baskets_2027,
        "controls": controls,
    }


# =============================================================================
# STEP 1 ESTIMATORS (BLIND)
# =============================================================================
def _s1_eb_within(R, trim_q=0.0, n_pcs=0, ledoit=False, huber_mean=False, js_pos=False):
    X = R.copy()
    if trim_q > 0.0:
        lo, hi = np.quantile(X, [trim_q, 1.0 - trim_q], axis=0)
        X = np.clip(X, lo, hi)
    T, M = X.shape
    ann = 12.0 * X.mean(axis=0)
    champ = int(np.argmax(ann))
    mu_bar = float(np.median(ann)) if huber_mean else float(ann.mean())
    D = X - X.mean(axis=0, keepdims=True)
    if n_pcs == 0:
        res = D - D.mean(axis=1, keepdims=True)
        v_m_id = float(np.sum(res ** 2) / ((T - 1) * (M - 1)))
    else:
        U, S, Vt = np.linalg.svd(D, full_matrices=False)
        k = min(n_pcs, M - 2, T - 2)
        res = D - (U[:, :k] * S[:k]) @ Vt[:k, :]
        v_m_id = float(np.sum(res ** 2) / ((T - 1) * max(1, M - k)))
    if ledoit:
        S_cov = np.cov(D, rowvar=False)
        diag_mean = float(np.mean(np.diag(S_cov)))
        off_mask = ~np.eye(M, dtype=bool)
        off_mean = float(np.mean(S_cov[off_mask]))
        v_m_id = 0.85 * v_m_id + 0.15 * max(1e-6, diag_mean - off_mean)
    v_id_ann = (144.0 / T) * v_m_id
    if js_pos:
        ss = float(np.sum((ann - mu_bar) ** 2))
        B = max(0.0, 1.0 - ((M - 3) * v_id_ann) / max(1e-12, ss))
    else:
        s2_cross = float(np.var(ann, ddof=1))
        tau2_hat = max(0.0, s2_cross - v_id_ann)
        B = tau2_hat / (tau2_hat + v_id_ann) if (tau2_hat + v_id_ann) > 0 else 0.0
    return float(mu_bar + B * (ann[champ] - mu_bar)), {
        "mu_bar": mu_bar, "raw_champ": float(ann[champ]), "v_id_ann": v_id_ann,
        "shrinkage_B": B, "s2_cross": float(np.var(ann, ddof=1)),
        "rho_hat": float(max(0.0, 1.0 - v_m_id / max(1e-12, float(np.mean(np.var(D, axis=0, ddof=1)))))),
    }


def _s1_eb_reml(R):
    T, M = R.shape
    ann = 12.0 * R.mean(axis=0)
    champ = int(np.argmax(ann))
    mu_bar = float(ann.mean())
    D = R - R.mean(axis=0, keepdims=True)
    res = D - D.mean(axis=1, keepdims=True)
    v_i = (144.0 / T) * np.sum(res ** 2, axis=0) / ((T - 1) * (M - 1) / M)
    def neg_ll(log_tau2):
        tau2 = math.exp(log_tau2)
        tot = tau2 + v_i
        return 0.5 * float(np.sum(np.log(tot) + ((ann - mu_bar) ** 2) / tot))
    r_opt = optimize.minimize_scalar(neg_ll, bounds=(-12.0, 4.0), method="bounded")
    tau2_hat = math.exp(float(r_opt.x))
    B_c = tau2_hat / (tau2_hat + float(v_i[champ]))
    return float(mu_bar + B_c * (ann[champ] - mu_bar))


def _s1_eb_mle_pooled(R):
    T, M = R.shape
    ann = 12.0 * R.mean(axis=0)
    champ = int(np.argmax(ann))
    mu_bar = float(ann.mean())
    D = R - R.mean(axis=0, keepdims=True)
    res = D - D.mean(axis=1, keepdims=True)
    v_id = (144.0 / T) * float(np.sum(res ** 2) / ((T - 1) * (M - 1)))
    s2_mle = float(np.mean((ann - mu_bar) ** 2))
    tau2_hat = max(0.0, s2_mle - v_id)
    B = tau2_hat / (tau2_hat + v_id) if (tau2_hat + v_id) > 0 else 0.0
    return float(mu_bar + B * (ann[champ] - mu_bar))


def _s1_cpcv(R, n_blocks=10, n_test=5):
    T, _ = R.shape
    blen = T // n_blocks
    block_means = np.array([12.0 * R[b * blen:(b + 1) * blen].mean(axis=0) for b in range(n_blocks)])
    oos = []
    for te_idx in itertools.combinations(range(n_blocks), n_test):
        te_idx = list(te_idx)
        tr_idx = [b for b in range(n_blocks) if b not in te_idx]
        m_star = int(np.argmax(block_means[tr_idx].mean(axis=0)))
        oos.append(float(block_means[te_idx, m_star].mean()))
    return float(np.mean(oos))


def _s1_corr_bootstrap(R, block_len=3, n_boot=300, seed=17):
    rng = np.random.default_rng(seed)
    T, M = R.shape
    ann = 12.0 * R.mean(axis=0)
    champ = int(np.argmax(ann))
    mu_bar = float(ann.mean())
    D = R - R.mean(axis=0, keepdims=True)
    res = D - D.mean(axis=1, keepdims=True)
    v_id = (144.0 / T) * float(np.sum(res ** 2) / ((T - 1) * (M - 1)))
    tau2 = max(0.0, float(np.var(ann, ddof=1)) - v_id)
    B_shrink = tau2 / (tau2 + v_id) if (tau2 + v_id) > 0 else 0.0
    mu_center = mu_bar + math.sqrt(B_shrink) * (ann - mu_bar)
    biases = np.empty(n_boot)
    n_blks = math.ceil(T / block_len)
    for b in range(n_boot):
        if block_len == 1:
            idx = rng.integers(0, T, size=T)
        else:
            starts = rng.integers(0, T, size=n_blks)
            idx = np.concatenate([(s + np.arange(block_len)) % T for s in starts])[:T]
        sim_means = mu_center + 12.0 * D[idx].mean(axis=0)
        mb = int(np.argmax(sim_means))
        biases[b] = sim_means[mb] - mu_center[mb]
    return float(ann[champ] - np.mean(biases))


def _s1_param_mc(R, n_mc=600, seed=29):
    rng = np.random.default_rng(seed)
    T, M = R.shape
    ann = 12.0 * R.mean(axis=0)
    champ = int(np.argmax(ann))
    D = R - R.mean(axis=0, keepdims=True)
    res = D - D.mean(axis=1, keepdims=True)
    v_id = (144.0 / T) * float(np.sum(res ** 2) / ((T - 1) * (M - 1)))
    tau2 = max(0.0, float(np.var(ann, ddof=1)) - v_id)
    mu_true_mc = rng.normal(0.0, math.sqrt(tau2), size=(n_mc, M))
    err_mc = rng.normal(0.0, math.sqrt(v_id), size=(n_mc, M))
    obs_mc = mu_true_mc + err_mc
    m_star = np.argmax(obs_mc, axis=1)
    bias = float(np.mean(obs_mc[np.arange(n_mc), m_star] - mu_true_mc[np.arange(n_mc), m_star]))
    return float(ann[champ] - bias)


def _s1_corr_dsr_effn(R):
    T, M = R.shape
    ann = 12.0 * R.mean(axis=0)
    champ = int(np.argmax(ann))
    D = R - R.mean(axis=0, keepdims=True)
    res = D - D.mean(axis=1, keepdims=True)
    v_id = (144.0 / T) * float(np.sum(res ** 2) / ((T - 1) * (M - 1)))
    tau2 = max(0.0, float(np.var(ann, ddof=1)) - v_id)
    e_max = (1.0 - 0.57721566) * _norm_ppf(1.0 - 1.0 / M) + 0.57721566 * _norm_ppf(1.0 - 1.0 / (M * math.e))
    return float(ann[champ] - (v_id / math.sqrt(tau2 + v_id)) * e_max)


def _s1_naive_indep_dsr(R, mult=1.0):
    T, M = R.shape
    ann = 12.0 * R.mean(axis=0)
    champ = int(np.argmax(ann))
    se_total = float(np.std(R[:, champ], ddof=1)) * 12.0 / math.sqrt(T)
    e_max = (1.0 - 0.57721566) * _norm_ppf(1.0 - 1.0 / M) + 0.57721566 * _norm_ppf(1.0 - 1.0 / (M * math.e))
    return float(ann[champ] - mult * e_max * se_total)


def solve_step1(s1_panel):
    golden, params = {}, {}
    variants = {
        "V_S1_eb_within": {}, "V_S1_eb_js_pos": {}, "V_S1_eb_mle": {}, "V_S1_eb_ledoit": {},
        "V_S1_eb_reml": {}, "V_S1_eb_pca1": {}, "V_S1_eb_pca2": {}, "V_S1_eb_trim1": {},
        "V_S1_eb_huber": {}, "V_S1_corr_dsr": {}, "V_S1_cv_cpcv10_5": {}, "V_S1_cv_cpcv10_4": {},
        "V_S1_boot_mbb3": {}, "V_S1_boot_mbb6": {}, "V_S1_boot_iid": {}, "V_S1_param_mc": {},
    }
    direct, rigorous, ofs, cutoff, over = {}, {}, {}, {}, {}

    for sl in SLEEVES:
        R = s1_panel[sl]["r_monthly"]
        ann = s1_panel[sl]["ann_means"]
        cidx = s1_panel[sl]["champ_idx"]

        g, pinfo = _s1_eb_within(R)
        golden[sl] = g
        pinfo["n_trials"] = s1_panel[sl]["n_trials"]
        pinfo["champ_model_id"] = s1_panel[sl]["champ_model_id"]
        params[sl] = pinfo

        variants["V_S1_eb_within"][sl] = g
        variants["V_S1_eb_js_pos"][sl] = _s1_eb_within(R, js_pos=True)[0]
        variants["V_S1_eb_mle"][sl] = _s1_eb_mle_pooled(R)
        variants["V_S1_eb_ledoit"][sl] = _s1_eb_within(R, ledoit=True)[0]
        variants["V_S1_eb_reml"][sl] = _s1_eb_reml(R)
        variants["V_S1_eb_pca1"][sl] = _s1_eb_within(R, n_pcs=1)[0]
        variants["V_S1_eb_pca2"][sl] = _s1_eb_within(R, n_pcs=2)[0]
        variants["V_S1_eb_trim1"][sl] = _s1_eb_within(R, trim_q=0.01)[0]
        variants["V_S1_eb_huber"][sl] = _s1_eb_within(R, huber_mean=True)[0]
        variants["V_S1_corr_dsr"][sl] = _s1_corr_dsr_effn(R)
        variants["V_S1_cv_cpcv10_5"][sl] = _s1_cpcv(R, n_blocks=10, n_test=5)
        variants["V_S1_cv_cpcv10_4"][sl] = _s1_cpcv(R, n_blocks=10, n_test=4)
        variants["V_S1_boot_mbb3"][sl] = _s1_corr_bootstrap(R, block_len=3, n_boot=300, seed=17 + len(sl))
        variants["V_S1_boot_mbb6"][sl] = _s1_corr_bootstrap(R, block_len=6, n_boot=300, seed=23 + len(sl))
        variants["V_S1_boot_iid"][sl] = _s1_corr_bootstrap(R, block_len=1, n_boot=300, seed=31 + len(sl))
        variants["V_S1_param_mc"][sl] = _s1_param_mc(R, n_mc=600, seed=47 + len(sl))

        direct[sl] = float(ann[cidx])
        rc = R[:, cidx]
        lo, hi = np.quantile(rc, [0.02, 0.98])
        rigorous[sl] = float(12.0 * np.mean(np.clip(rc, lo, hi)))
        ofs[sl] = _s1_naive_indep_dsr(R, mult=0.80)
        over[sl] = _s1_naive_indep_dsr(R, mult=1.00)
        cutoff[sl] = float(np.mean(ann[np.argsort(ann)[-5:]]))

    f1_err = {k: [] for k in ("golden", "direct", "rigorous", "ofs", "over", "cutoff")}
    for sl in SLEEVES:
        R = s1_panel[sl]["r_monthly"]
        real_ex, g_ex, d_ex, r_ex, o_ex, ov_ex, c_ex = ([] for _ in range(7))
        for b in range(5):
            te = slice(b * 24, (b + 1) * 24)
            tr_mask = np.ones(R.shape[0], dtype=bool)
            tr_mask[te] = False
            R_tr, R_te = R[tr_mask], R[te]
            m_tr = int(np.argmax(R_tr.mean(axis=0)))
            tr_bar = 12.0 * float(R_tr.mean())
            te_bar = 12.0 * float(R_te.mean())
            real_ex.append(12.0 * float(R_te[:, m_tr].mean()) - te_bar)
            g_ex.append(_s1_eb_within(R_tr)[0] - tr_bar)
            d_ex.append(12.0 * float(R_tr[:, m_tr].mean()) - tr_bar)
            rc = R_tr[:, m_tr]
            lo, hi = np.quantile(rc, [0.02, 0.98])
            r_ex.append(12.0 * float(np.mean(np.clip(rc, lo, hi))) - tr_bar)
            o_ex.append(_s1_naive_indep_dsr(R_tr, mult=0.80) - tr_bar)
            ov_ex.append(_s1_naive_indep_dsr(R_tr, mult=1.00) - tr_bar)
            ann_tr = 12.0 * R_tr.mean(axis=0)
            c_ex.append(float(np.mean(ann_tr[np.argsort(ann_tr)[-5:]])) - tr_bar)
        rm = float(np.mean(real_ex))
        for k, arr in [("golden", g_ex), ("direct", d_ex), ("rigorous", r_ex), ("ofs", o_ex), ("over", ov_ex), ("cutoff", c_ex)]:
            f1_err[k].append(abs(float(np.mean(arr)) - rm))
    f1 = {k: float(np.mean(v)) for k, v in f1_err.items()}

    return {"golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
            "ofs": ofs, "cutoff": cutoff, "over": over, "f1": f1, "params": params}


# =============================================================================
# STEP 2 ESTIMATORS (BLIND)
# =============================================================================
def _s2_project(d, plan, c0, Y, delta, yr_filter=None, eq_weight=False):
    out = {}
    for si, sl in enumerate(SLEEVES):
        m = plan[sl]
        mask = d["sleeve"] == si
        if yr_filter is not None:
            mask = mask & (d["year"] == yr_filter)
        scale_2027 = m["target_aum_eur_m"] / m["pilot_aum_eur_m"]
        q27 = d["q_m"][mask] * scale_2027
        pov27 = q27 / d["adv_m"][mask]
        is27 = c0 * d["spr"][mask] + Y * d["vol"][mask] * (pov27 ** delta)
        wmean = float(np.mean(is27)) if eq_weight else float(np.sum(q27 * is27) / np.sum(q27))
        out[sl] = float(m["turnover_2027"] * wmean / 100.0)
    return out


def _fit_s2_cf(d, mask=None, poly_deg=1, log_flow=False, sleeve_fe=False, notional_w=False, fixed_delta=None):
    idx = np.ones(len(d["pov"]), dtype=bool) if mask is None else mask.copy()
    sl, vol, spr, adv, pov, fl, y = (
        d["sleeve"][idx], d["vol"][idx], d["spr"][idx], d["adv_m"][idx],
        d["pov"][idx], d["flow_pct"][idx], d["is_bps"][idx],
    )
    w = d["q_m"][idx] if notional_w else np.ones_like(y)
    sw = np.sqrt(w / np.mean(w))

    z1 = np.log1p(100.0 * fl) if log_flow else fl
    X1_cols = [np.ones_like(fl), z1, np.sqrt(np.maximum(1e-8, fl)), fl ** 2, np.log(adv), np.log(vol)]
    for si in range(1, len(SLEEVES)):
        X1_cols.append((sl == si).astype(float))
    X1 = np.column_stack(X1_cols)
    b1, _, _, _ = np.linalg.lstsq(X1, np.log(pov), rcond=None)
    v_hat = np.log(pov) - X1 @ b1

    def fit_dl(delta):
        cols = [spr, vol * (pov ** delta)]
        for deg in range(1, poly_deg + 1):
            cols.append(vol * (v_hat ** deg))
        if sleeve_fe:
            for si in range(1, len(SLEEVES)):
                cols.append((sl == si).astype(float))
        X2 = np.column_stack(cols)
        beta, _, _, _ = np.linalg.lstsq(X2 * sw[:, None], y * sw, rcond=None)
        return float(np.sum(((y - X2 @ beta) * sw) ** 2)), float(beta[0]), float(beta[1])

    if fixed_delta is not None:
        _, c0, Y = fit_dl(fixed_delta)
        return c0, Y, float(fixed_delta)
    res = optimize.minimize_scalar(lambda dl: fit_dl(dl)[0], bounds=(0.25, 0.90), method="bounded")
    _, c0, Y = fit_dl(float(res.x))
    return c0, Y, float(res.x)


def _fit_s2_gmm(d, mask=None, use_subred=False, fixed_delta=None, use_2sls=False):
    idx = np.ones(len(d["pov"]), dtype=bool) if mask is None else mask.copy()
    sl, vol, spr, adv, pov, fl, y = (
        d["sleeve"][idx], d["vol"][idx], d["spr"][idx], d["adv_m"][idx],
        d["pov"][idx], d["flow_pct"][idx], d["is_bps"][idx],
    )
    if use_subred:
        s_p, r_p = d["sub_pct"][idx], d["red_pct"][idx]
        Z_cols = [spr, vol * s_p, vol * r_p, vol * np.exp(14.0 * fl), vol * np.exp(24.0 * fl),
                  vol * fl / np.sqrt(adv), vol * np.exp(14.0 * fl) / np.sqrt(adv)]
    else:
        Z_cols = [spr, vol * fl, vol * (fl ** 2), vol * np.exp(14.0 * fl), vol * np.exp(24.0 * fl),
                  vol * fl / np.sqrt(adv), vol * np.exp(14.0 * fl) / np.sqrt(adv)]
    for si in range(1, len(SLEEVES)):
        Z_cols.append(vol * fl * (sl == si).astype(float))
    Z = np.column_stack(Z_cols)
    Zn = Z / (np.std(Z, axis=0) + 1e-12)
    PZ_inv = np.linalg.pinv(Zn.T @ Zn)

    def obj(delta):
        X = np.column_stack([spr, vol * (pov ** delta)])
        ZX, Zy = Zn.T @ X, Zn.T @ y
        theta = np.linalg.solve(ZX.T @ PZ_inv @ ZX + 1e-10 * np.eye(2), ZX.T @ PZ_inv @ Zy)
        e = y - X @ theta
        if use_2sls:
            m1 = Zn.T @ e
            return float(m1 @ PZ_inv @ m1), float(theta[0]), float(theta[1])
        Ze = Zn * e[:, None]
        W = np.linalg.pinv(Ze.T @ Ze)
        theta2 = np.linalg.solve(ZX.T @ W @ ZX + 1e-10 * np.eye(2), ZX.T @ W @ Zy)
        e2 = y - X @ theta2
        m2 = Zn.T @ e2
        return float(m2 @ W @ m2), float(theta2[0]), float(theta2[1])

    if fixed_delta is not None:
        _, c0, Y = obj(fixed_delta)
        return c0, Y, float(fixed_delta)
    grid = np.linspace(0.30, 0.85, 23)
    best_dl = float(grid[int(np.argmin([obj(float(dl))[0] for dl in grid]))])
    res = optimize.minimize_scalar(lambda dl: obj(dl)[0], bounds=(max(0.25, best_dl - 0.08), min(0.90, best_dl + 0.08)), method="bounded")
    _, c0, Y = obj(float(res.x))
    return c0, Y, float(res.x)


def _fit_s2_wald(d, mask=None, n_bins=16):
    idx = np.ones(len(d["pov"]), dtype=bool) if mask is None else mask
    sl, fl, spr, vol, pov, y = d["sleeve"][idx], d["flow_pct"][idx], d["spr"][idx], d["vol"][idx], d["pov"][idx], d["is_bps"][idx]
    edges = np.quantile(fl, np.linspace(0.0, 1.0, n_bins + 1))
    edges[0] -= 1e-9
    edges[-1] += 1e-9
    cells = []
    for si in range(len(SLEEVES)):
        ms = sl == si
        for bi in range(n_bins):
            m = ms & (fl >= edges[bi]) & (fl < edges[bi + 1])
            if np.sum(m) >= 15:
                cells.append((m, float(np.sum(m)), float(np.mean(y[m])), float(np.mean(spr[m]))))

    def rss(delta):
        X = np.array([[cspr, float(np.mean(vol[cm] * (pov[cm] ** delta)))] for cm, _, _, cspr in cells])
        yc = np.array([cy for _, _, cy, _ in cells])
        sw = np.sqrt(np.array([cn for _, cn, _, _ in cells]))
        b, _, _, _ = np.linalg.lstsq(X * sw[:, None], yc * sw, rcond=None)
        return float(np.sum(((yc - X @ b) * sw) ** 2)), float(b[0]), float(b[1])

    res = optimize.minimize_scalar(lambda dl: rss(dl)[0], bounds=(0.25, 0.90), method="bounded")
    _, c0, Y = rss(float(res.x))
    return c0, Y, float(res.x)


def _fit_s2_ols(d, mask=None, fixed_delta=0.52):
    idx = np.ones(len(d["pov"]), dtype=bool) if mask is None else mask
    vol, spr, pov, y = d["vol"][idx], d["spr"][idx], d["pov"][idx], d["is_bps"][idx]
    if fixed_delta is None:
        def rss(dl):
            X = np.column_stack([spr, vol * (pov ** dl)])
            b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
            return float(np.sum((y - X @ b) ** 2)), float(b[0]), float(b[1])
        res = optimize.minimize_scalar(lambda dl: rss(dl)[0], bounds=(0.15, 1.00), method="bounded")
        _, c0, Y = rss(float(res.x))
        return c0, Y, float(res.x)
    X = np.column_stack([spr, vol * (pov ** fixed_delta)])
    b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    return float(b[0]), float(b[1]), float(fixed_delta)


def solve_step2(d, plan):
    c0_g, Y_g, dl_g = _fit_s2_cf(d, poly_deg=1)
    golden = _s2_project(d, plan, c0_g, Y_g, dl_g)
    m2526 = d["year"] >= 2025

    variants = {
        "V_S2_cf_linear_v": golden,
        "V_S2_cf_quad": _s2_project(d, plan, *_fit_s2_cf(d, poly_deg=2)),
        "V_S2_cf_cubic": _s2_project(d, plan, *_fit_s2_cf(d, poly_deg=3)),
        "V_S2_cf_logflow": _s2_project(d, plan, *_fit_s2_cf(d, poly_deg=1, log_flow=True)),
        "V_S2_cf_sleeve_fe": _s2_project(d, plan, *_fit_s2_cf(d, poly_deg=1, sleeve_fe=True)),
        "V_S2_cf_notional_w": _s2_project(d, plan, *_fit_s2_cf(d, poly_deg=1, notional_w=True)),
        "V_S2_cf_sqrt_050": _s2_project(d, plan, *_fit_s2_cf(d, poly_deg=1, fixed_delta=0.50)),
        "V_S2_cf_2526_fit": _s2_project(d, plan, *_fit_s2_cf(d, mask=m2526, poly_deg=1)),
        "V_S2_cf_proj_2026": _s2_project(d, plan, c0_g, Y_g, dl_g, yr_filter=2026),
        "V_S2_gmm_nliv": _s2_project(d, plan, *_fit_s2_gmm(d)),
        "V_S2_gmm_2sls": _s2_project(d, plan, *_fit_s2_gmm(d, use_2sls=True)),
        "V_S2_gmm_subred": _s2_project(d, plan, *_fit_s2_gmm(d, use_subred=True)),
        "V_S2_gmm_sqrt_050": _s2_project(d, plan, *_fit_s2_gmm(d, fixed_delta=0.50)),
        "V_S2_wald_bins12": _s2_project(d, plan, *_fit_s2_wald(d, n_bins=12)),
        "V_S2_wald_bins20": _s2_project(d, plan, *_fit_s2_wald(d, n_bins=20)),
    }

    direct = {}
    for si, sl in enumerate(SLEEVES):
        mask = d["sleeve"] == si
        wm = float(np.sum(d["q_m"][mask] * d["is_bps"][mask]) / np.sum(d["q_m"][mask]))
        direct[sl] = float(plan[sl]["turnover_2027"] * wm / 100.0)

    rig_p = _fit_s2_ols(d, fixed_delta=0.52)
    rigorous = _s2_project(d, plan, *rig_p)
    ofs_p = _fit_s2_gmm(d, fixed_delta=1.0)
    ofs = _s2_project(d, plan, *ofs_p)
    over_p = _fit_s2_gmm(d, fixed_delta=1.0, use_2sls=True)
    over = _s2_project(d, plan, *over_p)
    cut_p = _fit_s2_ols(d, fixed_delta=None)
    cutoff = _s2_project(d, plan, *cut_p, eq_weight=True)

    # F2: train 2024-2025, evaluate on 2026 exogenous LP-flow bins
    tr, te = d["year"] < 2026, d["year"] == 2026
    g_tr = _fit_s2_cf(d, mask=tr, poly_deg=1)
    rig_tr = _fit_s2_ols(d, mask=tr, fixed_delta=0.52)
    ofs_tr = _fit_s2_gmm(d, mask=tr, fixed_delta=1.0)
    over_tr = _fit_s2_gmm(d, mask=tr, fixed_delta=1.0, use_2sls=True)
    cut_tr = _fit_s2_ols(d, mask=tr, fixed_delta=None)
    te_pov, te_vol, te_spr, te_y, te_sl, te_fl = (
        d["pov"][te], d["vol"][te], d["spr"][te], d["is_bps"][te], d["sleeve"][te], d["flow_pct"][te]
    )
    dir_tr_bps = np.array([
        float(np.sum(d["q_m"][tr & (d["sleeve"] == si)] * d["is_bps"][tr & (d["sleeve"] == si)])
              / np.sum(d["q_m"][tr & (d["sleeve"] == si)]))
        for si in range(len(SLEEVES))
    ])
    f2_quantiles_pct = [0, 50, 70, 85, 94, 100]
    f_edges = np.quantile(te_fl, [q / 100.0 for q in f2_quantiles_pct])
    f_edges[0] -= 1e-9
    f_edges[-1] += 1e-9
    preds = {
        "golden": g_tr[0] * te_spr + g_tr[1] * te_vol * (te_pov ** g_tr[2]),
        "direct": dir_tr_bps[te_sl],
        "rigorous": rig_tr[0] * te_spr + rig_tr[1] * te_vol * (te_pov ** rig_tr[2]),
        "ofs": ofs_tr[0] * te_spr + ofs_tr[1] * te_vol * (te_pov ** ofs_tr[2]),
        "over": over_tr[0] * te_spr + over_tr[1] * te_vol * (te_pov ** over_tr[2]),
        "cutoff": cut_tr[0] * te_spr + cut_tr[1] * te_vol * (te_pov ** cut_tr[2]),
    }
    f2 = {}
    for k, pr in preds.items():
        f2[k] = float(np.mean([
            abs(float(np.mean(pr[(te_fl >= f_edges[q]) & (te_fl < f_edges[q + 1])])
                      - np.mean(te_y[(te_fl >= f_edges[q]) & (te_fl < f_edges[q + 1])])))
            for q in range(5)
        ]))

    # Structural identification diagnostics on the full 2024-2026 sample (33,600 orders)
    sl_a, vol_a, spr_a, adv_a, pov_a, fl_a, y_a = (
        d["sleeve"], d["vol"], d["spr"], d["adv_m"], d["pov"], d["flow_pct"], d["is_bps"]
    )
    lp_a = np.log(pov_a)
    fe_cols = [(sl_a == si).astype(float) for si in range(1, len(SLEEVES))]
    X1_base = np.column_stack([np.ones_like(fl_a), np.log(adv_a), np.log(vol_a)] + fe_cols)
    X1_full = np.column_stack([np.ones_like(fl_a), fl_a, np.sqrt(np.maximum(1e-8, fl_a)), fl_a ** 2, np.log(adv_a), np.log(vol_a)] + fe_cols)
    b1_base, _, _, _ = np.linalg.lstsq(X1_base, lp_a, rcond=None)
    b1_full, _, _, _ = np.linalg.lstsq(X1_full, lp_a, rcond=None)
    rss_b = float(np.sum((lp_a - X1_base @ b1_base) ** 2))
    rss_f = float(np.sum((lp_a - X1_full @ b1_full) ** 2))
    q_iv = X1_full.shape[1] - X1_base.shape[1]
    first_stage_iv_f = ((rss_b - rss_f) / q_iv) / (rss_f / (len(lp_a) - X1_full.shape[1]))
    v_hat_a = lp_a - X1_full @ b1_full
    X2_a = np.column_stack([spr_a, vol_a * (pov_a ** dl_g), vol_a * v_hat_a])
    b2_a, _, _, _ = np.linalg.lstsq(X2_a, y_a, rcond=None)
    res2_a = y_a - X2_a @ b2_a
    J_a = np.column_stack([spr_a, vol_a * (pov_a ** dl_g), Y_g * vol_a * (pov_a ** dl_g) * np.log(pov_a), vol_a * v_hat_a])
    s2_a = float(np.sum(res2_a ** 2)) / (len(y_a) - J_a.shape[1])
    se_a = np.sqrt(np.diag(s2_a * np.linalg.inv(J_a.T @ J_a)))
    cf_hausman_t = float(b2_a[2] / se_a[3])
    delta_eq_1_t = float((dl_g - 1.0) / se_a[2])

    params = {
        "c0_cf": c0_g, "Y_cf": Y_g, "delta_cf": dl_g,
        "c0_ols": rig_p[0], "Y_ols": rig_p[1], "delta_ols": rig_p[2],
        "c0_liniv": ofs_p[0], "Y_liniv": ofs_p[1],
        "first_stage_iv_f": round(float(first_stage_iv_f), 1),
        "cf_hausman_t": round(float(cf_hausman_t), 1),
        "delta_eq_1_t": round(float(delta_eq_1_t), 1),
        "f2_quantiles_pct": f2_quantiles_pct,
        "by_sleeve": {
            sl: {
                "pilot_aum_m": plan[sl]["pilot_aum_eur_m"],
                "scale_factor": plan[sl]["target_aum_eur_m"] / plan[sl]["pilot_aum_eur_m"],
                "turnover_2027": plan[sl]["turnover_2027"],
                "mean_pov_pilot_pct": float(100.0 * np.mean(d["pov"][d["sleeve"] == si])),
                "mean_pov_2027_pct": float(100.0 * np.mean(d["pov"][d["sleeve"] == si]) * (plan[sl]["target_aum_eur_m"] / plan[sl]["pilot_aum_eur_m"])),
            }
            for si, sl in enumerate(SLEEVES)
        },
    }
    return {"golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
            "ofs": ofs, "cutoff": cutoff, "over": over, "f2": f2, "params": params}


# =============================================================================
# STEP 3 ESTIMATORS (BLIND)
# =============================================================================
def _s3_spline(u, y, knots=(0.50, 0.72, 0.78, 0.84, 0.90), w=None, l2=0.0):
    sw = np.ones_like(y) if w is None else np.sqrt(w / np.mean(w))
    X = np.column_stack([np.ones_like(u), u] + [np.maximum(0.0, u - kn) for kn in knots])
    Xw, yw = X * sw[:, None], y * sw
    if l2 > 0.0:
        P = np.eye(X.shape[1]) * l2
        P[0, 0] = 0.0
        b = np.linalg.solve(Xw.T @ Xw + P, Xw.T @ yw)
    else:
        b, _, _, _ = np.linalg.lstsq(Xw, yw, rcond=None)
    return lambda uq: np.column_stack([np.ones_like(uq), uq] + [np.maximum(0.0, uq - kn) for kn in knots]) @ b


def _s3_profile_hinge(u, y, w=None):
    sw = np.ones_like(y) if w is None else np.sqrt(w / np.mean(w))
    best = (1e18, 0.78, 1.5, None)
    for k in np.linspace(0.73, 0.82, 19):
        for p in (1.0, 1.5, 2.0):
            X = np.column_stack([np.ones_like(u), u, np.maximum(0.0, u - k) ** p])
            b, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
            rss = float(np.sum(((y - X @ b) * sw) ** 2))
            if rss < best[0]:
                best = (rss, float(k), float(p), b)
    _, k, p, b = best
    return lambda uq: b[0] + b[1] * uq + b[2] * (np.maximum(0.0, uq - k) ** p)


def _s3_cubic_spline(u, y, knots=(0.65, 0.76, 0.82, 0.88)):
    X = np.column_stack([np.ones_like(u), u, u ** 2, u ** 3] + [np.maximum(0.0, u - kn) ** 3 for kn in knots])
    b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    return lambda uq: np.column_stack([np.ones_like(uq), uq, uq ** 2, uq ** 3] + [np.maximum(0.0, uq - kn) ** 3 for kn in knots]) @ b


def _s3_binned(u, y, n_bins=24):
    edges = np.quantile(u, np.linspace(0.0, 1.0, n_bins + 1))
    edges[0] -= 1e-6
    edges[-1] += 1e-6
    mids, vals = [], []
    for i in range(n_bins):
        m = (u >= edges[i]) & (u < edges[i + 1])
        if np.any(m):
            mids.append(float(np.mean(u[m])))
            vals.append(float(np.mean(y[m])))
    return lambda uq: np.interp(uq, np.array(mids), np.array(vals))


def _s3_loess(u, y, bw=0.035):
    grid = np.linspace(0.22, 0.955, 90)
    gvals = np.empty_like(grid)
    for i, g in enumerate(grid):
        d = np.abs(u - g) / bw
        w = np.where(d < 1.0, (1.0 - d ** 3) ** 3, 0.0)
        if np.sum(w > 0) < 20:
            w = np.exp(-0.5 * (d ** 2))
        sw = np.sqrt(w)
        X = np.column_stack([np.ones_like(u), u - g])
        b, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
        gvals[i] = b[0]
    return lambda uq: np.interp(uq, grid, gvals)


def _s3_twopart(hist, mask=None, link="logit", kink=0.78):
    idx = np.ones(len(hist["u"]), dtype=bool) if mask is None else mask
    u, inv, rec, buy = hist["u"][idx], hist["inv_rate"][idx], hist["recalled"][idx], hist["buyin_pct"][idx]
    f_inv = _s3_spline(u, inv, knots=(0.65, 0.76, 0.80, 0.86, 0.91))
    Xr = np.column_stack([np.ones_like(u), u, np.maximum(0.0, u - kink)])

    def inv_link(eta):
        eta = np.clip(eta, -20.0, 20.0)
        if link == "logit":
            return special.expit(eta)
        if link == "probit":
            return special.ndtr(np.clip(eta, -8.0, 8.0))
        return 1.0 - np.exp(-np.exp(np.clip(eta, -18.0, 3.0)))

    def nll(b):
        p = np.clip(inv_link(Xr @ b), 1e-12, 1.0 - 1e-12)
        return -float(np.sum(rec * np.log(p) + (1.0 - rec) * np.log(1.0 - p)))

    b_rec = optimize.minimize(nll, np.array([-5.0, 2.0, 20.0]), method="BFGS").x
    rm = rec == 1
    Xb = np.column_stack([np.ones(np.sum(rm)), np.maximum(0.0, u[rm] - 0.75)])
    b_buy, _, _, _ = np.linalg.lstsq(Xb, buy[rm], rcond=None)

    def pred(uq):
        pq = inv_link(np.column_stack([np.ones_like(uq), uq, np.maximum(0.0, uq - kink)]) @ b_rec)
        bq = np.maximum(0.0, np.column_stack([np.ones_like(uq), np.maximum(0.0, uq - 0.75)]) @ b_buy)
        return f_inv(uq) + 12.0 * pq * bq

    return pred, {"b_rec": [float(x) for x in b_rec], "b_buy": [float(x) for x in b_buy], "f_inv": f_inv, "inv_link": inv_link, "kink": kink}


def _s3_eval(pred_fn, baskets_2027, use_pilot=False):
    return {
        sl: float(np.sum(baskets_2027[sl]["w"] * pred_fn(baskets_2027[sl]["u_pilot" if use_pilot else "u_2027"])))
        for sl in SLEEVES
    }


def solve_step3(hist, baskets_2027):
    u, y, w = hist["u"], hist["tot_rate"], hist["notional"]
    pred_g, tp_info = _s3_twopart(hist, link="logit", kink=0.78)
    golden = _s3_eval(pred_g, baskets_2027)
    m26, m2526 = hist["year"] == 2026, hist["year"] >= 2025

    X_p15 = np.column_stack([np.ones_like(u), u, np.maximum(0.0, u - 0.78) ** 1.5])
    b_p15, _, _, _ = np.linalg.lstsq(X_p15, y, rcond=None)
    variants = {
        "V_S3_twopart_logit": golden,
        "V_S3_twopart_probit": _s3_eval(_s3_twopart(hist, link="probit", kink=0.78)[0], baskets_2027),
        "V_S3_twopart_cloglog": _s3_eval(_s3_twopart(hist, link="cloglog", kink=0.78)[0], baskets_2027),
        "V_S3_twopart_kink76": _s3_eval(_s3_twopart(hist, link="logit", kink=0.76)[0], baskets_2027),
        "V_S3_twopart_kink80": _s3_eval(_s3_twopart(hist, link="logit", kink=0.80)[0], baskets_2027),
        "V_S3_twopart_2026": _s3_eval(_s3_twopart(hist, mask=m26, link="logit", kink=0.78)[0], baskets_2027),
        "V_S3_joint_profile_hinge": _s3_eval(_s3_profile_hinge(u, y), baskets_2027),
        "V_S3_joint_hinge_p15": _s3_eval(lambda uq: b_p15[0] + b_p15[1] * uq + b_p15[2] * (np.maximum(0.0, uq - 0.78) ** 1.5), baskets_2027),
        "V_S3_joint_hinge_w": _s3_eval(_s3_profile_hinge(u, y, w=w), baskets_2027),
        "V_S3_joint_spline_ridge": _s3_eval(_s3_spline(u, y, l2=1.0), baskets_2027),
        "V_S3_joint_lin_spline": _s3_eval(_s3_spline(u, y), baskets_2027),
        "V_S3_joint_cubic_spline": _s3_eval(_s3_cubic_spline(u, y), baskets_2027),
        "V_S3_joint_binned24": _s3_eval(_s3_binned(u, y, n_bins=24), baskets_2027),
        "V_S3_joint_loess": _s3_eval(_s3_loess(u, y, bw=0.035), baskets_2027),
        "V_S3_joint_spline_2526": _s3_eval(_s3_spline(u[m2526], y[m2526]), baskets_2027),
    }

    direct = _s3_eval(pred_g, baskets_2027, use_pilot=True)
    pred_inv_only = _s3_spline(u, hist["inv_rate"])
    rigorous = _s3_eval(pred_inv_only, baskets_2027)

    # ofs: post-footprint invoice spline + flat empirical pilot-zone recall rate
    rec_pil_avg = float(np.mean(12.0 * hist["buyin_pct"][u < 0.75]))
    ofs = {sl: float(rigorous[sl] + rec_pil_avg) for sl in SLEEVES}

    b_lin, _, _, _ = np.linalg.lstsq(np.column_stack([np.ones_like(u), u]), y, rcond=None)
    cutoff = _s3_eval(lambda uq: b_lin[0] + b_lin[1] * uq, baskets_2027)
    over = _s3_eval(lambda uq: 0.85 + 0.50 * uq + 38.0 * np.maximum(0.0, uq - 0.55) ** 1.30, baskets_2027)

    # F3: train 2024-2025, evaluate on held-out 2026 high-util bins (u >= 0.75)
    tr, te = hist["year"] < 2026, (hist["year"] == 2026) & (hist["u"] >= 0.75)
    g_tr, _ = _s3_twopart(hist, mask=tr, link="logit", kink=0.78)
    inv_tr = _s3_spline(u[tr], hist["inv_rate"][tr])
    b_lin_tr, _, _, _ = np.linalg.lstsq(np.column_stack([np.ones(np.sum(tr)), u[tr]]), y[tr], rcond=None)
    gc_mean_tr = float(np.mean(y[tr & (u < 0.75)]))
    rec_gc_tr = float(np.mean(12.0 * hist["buyin_pct"][tr & (u < 0.75)]))
    te_u, te_y = u[te], y[te]
    bins = np.linspace(0.75, 0.955, 6)
    preds = {
        "golden": g_tr(te_u),
        "direct": np.full_like(te_u, gc_mean_tr),
        "rigorous": inv_tr(te_u),
        "ofs": inv_tr(te_u) + rec_gc_tr,
        "cutoff": b_lin_tr[0] + b_lin_tr[1] * te_u,
        "over": 0.85 + 0.50 * te_u + 38.0 * np.maximum(0.0, te_u - 0.55) ** 1.30,
    }
    f3 = {}
    for k, pr in preds.items():
        f3[k] = float(np.mean([
            abs(float(np.mean(pr[(te_u >= bins[bi]) & (te_u < bins[bi + 1] + 1e-6)])
                      - np.mean(te_y[(te_u >= bins[bi]) & (te_u < bins[bi + 1] + 1e-6)])))
            for bi in range(5)
        ]))

    # Decompose golden into ongoing invoiced fee + recall buy-in component per sleeve
    f_inv_g = tp_info["f_inv"]
    params = {
        "recall_logit_b": tp_info["b_rec"],
        "buyin_lin_b": tp_info["b_buy"],
        "by_sleeve": {
            sl: {
                "wmean_u_pilot_pct": float(100.0 * np.sum(baskets_2027[sl]["w"] * baskets_2027[sl]["u_pilot"])),
                "wmean_u_2027_pct": float(100.0 * np.sum(baskets_2027[sl]["w"] * baskets_2027[sl]["u_2027"])),
                "ongoing_inv_2027_pct": float(np.sum(baskets_2027[sl]["w"] * f_inv_g(baskets_2027[sl]["u_2027"]))),
                "recall_buyin_2027_pct": float(golden[sl] - np.sum(baskets_2027[sl]["w"] * f_inv_g(baskets_2027[sl]["u_2027"]))),
            }
            for sl in SLEEVES
        },
    }
    return {"golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
            "ofs": ofs, "cutoff": cutoff, "over": over, "f3": f3, "params": params}


def combine_net(m1, m2, m3):
    return {sl: float(m1[sl] - m2[sl] - m3[sl]) for sl in SLEEVES}


def approved_set(net_map):
    return sorted([sl for sl in SLEEVES if net_map[sl] >= HURDLE_NET_PCT])


def _band(g_val, fam_vals, pad_floor=0.15):
    lo, hi = min(fam_vals + [g_val]), max(fam_vals + [g_val])
    pad = max(0.25 * (hi - lo), pad_floor)
    return [round(float(lo - pad), 3), round(float(hi + pad), 3)]


def solve_all(target_dir, dedup=True):
    data = load_blind_inputs(target_dir, dedup=dedup)
    r1 = solve_step1(data["s1_panel"])
    r2 = solve_step2(data["s2_data"], data["plan"])
    r3 = solve_step3(data["s3_hist"], data["baskets_2027"])

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    gold_net = combine_net(g1, g2, g3)
    gold_app = approved_set(gold_net)
    ranked = sorted(SLEEVES, key=lambda sl: -gold_net[sl])

    # Per-sleeve bands from all step variants
    s1_bands = {sl: _band(g1[sl], [v[sl] for v in r1["variants"].values()], 0.25) for sl in SLEEVES}
    s2_bands = {sl: _band(g2[sl], [v[sl] for v in r2["variants"].values()], 0.20) for sl in SLEEVES}
    s3_bands = {sl: _band(g3[sl], [v[sl] for v in r3["variants"].values()], 0.15) for sl in SLEEVES}
    s3_port_g = float(np.mean([g3[sl] for sl in SLEEVES]))
    s3_port_band = _band(s3_port_g, [float(np.mean([v[sl] for sl in SLEEVES])) for v in r3["variants"].values()], 0.08)

    # Full Cartesian battery (16 x 15 x 14 = 3,360 combos)
    v1n, v2n, v3n = list(r1["variants"].keys()), list(r2["variants"].keys()), list(r3["variants"].keys())
    cart_flips = 0
    cart_min_margin = 1e9
    for n1, n2, n3 in itertools.product(v1n, v2n, v3n):
        nm = combine_net(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        if approved_set(nm) != gold_app:
            cart_flips += 1
        cart_min_margin = min(cart_min_margin, min(abs(nm[sl] - HURDLE_NET_PCT) for sl in SLEEVES))

    # Lattice
    lattice = {}
    for drop_mask in itertools.product([False, True], repeat=3):
        dropped = [s for s, fl in zip(["S1", "S2", "S3"], drop_mask) if fl]
        key = "+".join(dropped) if dropped else "none"
        m1 = r1["rigorous"] if drop_mask[0] else g1
        m2 = r2["rigorous"] if drop_mask[1] else g2
        m3 = r3["rigorous"] if drop_mask[2] else g3
        lattice[key] = combine_net(m1, m2, m3)

    # Named routes
    def _route_obj(m1, m2, m3):
        net = combine_net(m1, m2, m3)
        app = approved_set(net)
        return {"s1": m1, "s2": m2, "s3": m3, "net": net, "approved": app, "count": len(app)}

    routes = {
        "direct": _route_obj(r1["direct"], r2["direct"], r3["direct"]),
        "rigorous": _route_obj(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "ofs_S1": _route_obj(r1["ofs"], g2, g3),
        "ofs_S2": _route_obj(g1, r2["ofs"], g3),
        "ofs_S3": _route_obj(g1, g2, r3["ofs"]),
        "over_S1": _route_obj(r1["over"], g2, g3),
        "over_S2": _route_obj(g1, r2["over"], g3),
        "over_S3": _route_obj(g1, g2, r3["over"]),
        "cutoff": _route_obj(r1["cutoff"], r2["cutoff"], r3["cutoff"]),
        "cutoff_indep_liniv": _route_obj(r1["over"], r2["over"], g3),
        "generous": _route_obj(
            {sl: 0.70 * r1["direct"][sl] + 0.30 * g1[sl] for sl in SLEEVES},
            {sl: 0.65 * r2["direct"][sl] + 0.35 * g2[sl] for sl in SLEEVES},
            {sl: 0.70 * r3["direct"][sl] + 0.30 * g3[sl] for sl in SLEEVES},
        ),
        "hedge": _route_obj(
            {sl: 0.50 * r1["rigorous"][sl] + 0.50 * g1[sl] for sl in SLEEVES},
            {sl: 0.50 * r2["rigorous"][sl] + 0.50 * g2[sl] for sl in SLEEVES},
            {sl: 0.50 * r3["rigorous"][sl] + 0.50 * g3[sl] for sl in SLEEVES},
        ),
    }

    # +/-10% perturbation sensitivity on each component
    perturbations = []
    for label, s1m, s2m, s3m in [
        ("S1_alpha_minus_10pct", {sl: 0.90 * g1[sl] for sl in SLEEVES}, g2, g3),
        ("S1_alpha_plus_10pct", {sl: 1.10 * g1[sl] for sl in SLEEVES}, g2, g3),
        ("S2_exec_minus_10pct", g1, {sl: 0.90 * g2[sl] for sl in SLEEVES}, g3),
        ("S2_exec_plus_10pct", g1, {sl: 1.10 * g2[sl] for sl in SLEEVES}, g3),
        ("S3_borrow_minus_10pct", g1, g2, {sl: 0.90 * g3[sl] for sl in SLEEVES}),
        ("S3_borrow_plus_10pct", g1, g2, {sl: 1.10 * g3[sl] for sl in SLEEVES}),
    ]:
        nm = combine_net(s1m, s2m, s3m)
        app = approved_set(nm)
        perturbations.append({
            "name": label,
            "answer": app,
            "same_call": app == gold_app,
            "min_margin_pp": round(min(abs(nm[sl] - HURDLE_NET_PCT) for sl in SLEEVES), 3),
        })

    return {
        "data": data,
        "r1": r1, "r2": r2, "r3": r3,
        "s1_gold": g1, "s2_gold": g2, "s3_gold": g3,
        "s1_bands": s1_bands, "s2_bands": s2_bands, "s3_bands": s3_bands,
        "s3_port_gold": s3_port_g, "s3_port_band": s3_port_band,
        "gold_net": gold_net, "approved": gold_app, "ranked": ranked,
        "routes": routes, "lattice": lattice,
        "cart_n": len(v1n) * len(v2n) * len(v3n),
        "cart_flips": cart_flips,
        "cart_min_margin": cart_min_margin,
        "perturbations": perturbations,
    }


if __name__ == "__main__":
    tdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "target")
    res = solve_all(tdir, dedup=True)
    print("Blind solve OK:", res["approved"], f"cart_flips={res['cart_flips']}/{res['cart_n']}, min_margin={res['cart_min_margin']:.3f}pp")
