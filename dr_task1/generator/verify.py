#!/usr/bin/env python3
"""dr_task1/generator/verify.py: 100% independent verifier for dr_task1.

Imports ZERO code from generator/core.py or generator/build.py.
Reads ONLY dr_task1/target.zip (plus dr_task1/golden.zip and generator/figures.json to assert exact agreement)
and recomputes every single graded figure, accounting closure (0 integer-share error, 0.0000% billing error),
NAV compounding closure, causal placebo, 5-day excess markouts, CBOE + pure trapezoidal MFIV integrals,
and ALL shortcut / valid-route / Wrong Approach figures cited in submission.md from the raw shipped files alone.
"""
import csv
import io
import json
import math
import os
import statistics
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict

import numpy as np
import openpyxl
import pyarrow.parquet as pq
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_JSON = os.path.join(HERE, "figures.json")

LEGACY_SLEEVES = ("HELVETIA_CORE", "DACH_QUALITY", "RHEIN_INCOME")
HURDLE_BPS = 200.0
INTERNAL_BOX_BPS = 15.0
Z_95_ONE_SIDED = 1.6448536269514722
TRACK_YEARS = 5.0
DELTA_GRID = [round(0.48 + 0.01 * j, 2) for j in range(17)]


def signed_pow(x, d):
    if x == 0.0:
        return 0.0
    return math.copysign(abs(x) ** d, x)


def ols_fit(X, y):
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    return beta, float(np.dot(resid, resid))


def bl_mfiv(ks, otm, fwd, T, disc, rule="cboe"):
    """Exact discrete Breeden-Litzenberger MFIV (CBOE midpoint-dK or pure trapezoidal) with forward adjustment."""
    n = len(ks)
    total = 0.0
    if rule == "pure_trapz":
        for i in range(n - 1):
            y0 = otm[i] / (ks[i] * ks[i])
            y1 = otm[i + 1] / (ks[i + 1] * ks[i + 1])
            total += 0.5 * (y0 + y1) * (ks[i + 1] - ks[i])
    else:
        for i in range(n):
            if i == 0:
                dk = ks[1] - ks[0]
            elif i == n - 1:
                dk = ks[-1] - ks[-2]
            else:
                dk = 0.5 * (ks[i + 1] - ks[i - 1])
            total += dk * otm[i] / (ks[i] * ks[i])
    k0 = ks[0]
    for kv in ks:
        if kv <= fwd + 1e-12:
            k0 = kv
    return max(1e-6, (2.0 / (T * disc)) * total - (1.0 / T) * ((fwd / k0 - 1.0) ** 2))


def verify():
    assert os.path.exists(TARGET_ZIP), f"missing {TARGET_ZIP}"
    assert os.path.exists(GOLDEN_ZIP), f"missing {GOLDEN_ZIP}"
    assert os.path.exists(FIGURES_JSON), f"missing {FIGURES_JSON}"
    figs = json.load(open(FIGURES_JSON, encoding="utf-8"))

    tmp = tempfile.mkdtemp(prefix="verify-dr_task1-")
    try:
        with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
            names = [i.filename for i in zf.infolist() if not i.is_dir()]
            assert len(names) == 17, f"expected 17 files in target.zip, got {len(names)}"
            zf.extractall(tmp)

        # ---- 0. Parse corporate_actions_registry.xml ----
        ca_root = ET.parse(os.path.join(tmp, "corporate_actions_registry.xml")).getroot()
        old_to_new_isin = {}
        split_on_date = {}
        delisted_isins = set()
        n_splits, n_ipos, n_delists = 0, 0, 0
        for act in ca_root.findall("Action"):
            atype = act.attrib["type"]
            eff = act.findtext("EffectiveDate")
            if atype == "SPLIT":
                n_splits += 1
                oisin = act.findtext("OldISIN")
                nisin = act.findtext("NewISIN")
                ratio = int(round(float(act.findtext("SplitRatio"))))
                old_to_new_isin[oisin] = nisin
                split_on_date[(nisin, eff)] = ratio
            elif atype == "IPO_LISTING":
                n_ipos += 1
            elif atype == "ACQUISITION_DELIST":
                n_delists += 1
                delisted_isins.add(act.findtext("ISIN"))
        assert (n_splits, n_ipos, n_delists) == (18, 14, 11), f"CA counts {(n_splits, n_ipos, n_delists)}"

        def canon_isin(isin):
            return old_to_new_isin.get(isin, isin)

        # ---- 1. Read custodian_daily_nav_2022_2026.csv ----
        dates = []
        month_of = {}
        pilot_nav_chf = {}
        cust_act_bps = {}
        bmk_ret = {}
        tot_ret_bps = {}
        with open(os.path.join(tmp, "custodian_daily_nav_2022_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                td = row["trade_date"]
                dates.append(td)
                month_of[td] = row["month_id"]
                pilot_nav_chf[td] = float(row["alpine_nav_chf_m"]) * 1e6
                cust_act_bps[td] = float(row["alpine_gross_active_ret_bps"])
                bmk_ret[td] = float(row["benchmark_daily_ret_bps"]) / 10000.0
                tot_ret_bps[td] = float(row["alpine_total_daily_ret_bps"])
        n_days = len(dates)
        assert n_days == figs["n_trading_days"], f"expected {figs['n_trading_days']} trading days, got {n_days}"
        assert dates[-1] == "2026-12-30", f"expected last SIX trading day 2026-12-30, got {dates[-1]}"

        # Verify exact Alpine NAV compounding across all trading days
        max_nav_err = 0.0
        for d_i in range(1, n_days):
            pred = pilot_nav_chf[dates[d_i - 1]] * (1.0 + tot_ret_bps[dates[d_i]] / 10000.0)
            max_nav_err = max(max_nav_err, abs(pred - pilot_nav_chf[dates[d_i]]) / pilot_nav_chf[dates[d_i]] * 10000.0)
        assert max_nav_err < 0.05, f"Alpine NAV compounding drift: {max_nav_err:.4f} bps"

        custodian_headline_bps = statistics.mean(cust_act_bps[td] for td in dates) * 252.0
        assert abs(custodian_headline_bps - figs["step1"]["custodian_headline_bps"]) < 0.02

        # ---- 2. Independent Step 1A: Omnibus fill-slice replay ----
        oms_omni = {}
        solo_orders = []
        sector_prog_alp = defaultdict(float)
        with open(os.path.join(tmp, "oms_order_staging_2022_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                mode = row["execution_mode"]
                if mode == "OMNIBUS_BLOCK":
                    oms_omni[row["omnibus_block_id"]] = {
                        "trade_date": row["trade_date"],
                        "release_time": row["oms_release_time"],
                        "side": 1 if row["side"] == "BUY" else -1,
                        "alp_filled_chf": float(row["filled_notional_chf"]),
                        "day_ref_px": float(row["day_ref_px_chf"]),
                        "booked_px": float(row["booked_exec_px_chf"]),
                    }
                elif mode == "SOLO_ALGO":
                    sd = 1 if row["side"] == "BUY" else -1
                    arr_px = float(row["arrival_px_chf"])
                    exe_px = float(row["booked_exec_px_chf"])
                    solo_orders.append({
                        "trade_date": row["trade_date"],
                        "isin": canon_isin(row["isin"]),
                        "sector": row["sector"],
                        "side": sd,
                        "notional_chf": float(row["filled_notional_chf"]),
                        "is_bps": sd * (exe_px / arr_px - 1.0) * 10000.0,
                    })
                elif mode == "SECTOR_PROGRAM":
                    sd = 1 if row["side"] == "BUY" else -1
                    not_chf = float(row["filled_notional_chf"])
                    badv = float(row["sector_bench_adv_chf"])
                    sector_prog_alp[(row["trade_date"], row["sector"])] += sd * (not_chf / badv)

        assert len(oms_omni) == figs["n_co_traded_blocks"]
        assert len(solo_orders) == figs["n_solo_orders"]

        pb_blocks = defaultdict(list)
        with open(os.path.join(tmp, "pb_omnibus_executions_2022_2026.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                pb_blocks[row["omnibus_block_id"]].append({
                    "slice_no": int(row["slice_no"]),
                    "slice_time": row["slice_time_cet"],
                    "ref_px": float(row["day_ref_px_chf"]),
                    "slice_px": float(row["slice_exec_px_chf"]),
                    "slice_not": float(row["slice_filled_notional_chf"]),
                    "alp_fill": float(row["block_alpine_filled_chf"]),
                    "leg_fill": float(row["block_legacy_filled_chf"]),
                    "omni_px": float(row["block_omnibus_avg_px_chf"]),
                    "side": 1 if row["side"] == "BUY" else -1,
                    "trade_date": row["trade_date"],
                })
        assert len(pb_blocks) == figs["n_co_traded_blocks"]

        fill_sub_bps_day = defaultdict(float)
        fill_sub_tpr_day = defaultdict(float)
        fill_sub_worst_day = defaultdict(float)
        max_not_err = 0.0
        max_vwap_err = 0.0
        for blk_id, slices in pb_blocks.items():
            slices.sort(key=lambda r: r["slice_no"])
            meta = oms_omni[blk_id]
            rel_t = meta["release_time"]
            afill = slices[0]["alp_fill"]
            lfill = slices[0]["leg_fill"]
            tot_sl = sum(s["slice_not"] for s in slices)
            max_not_err = max(max_not_err, abs(tot_sl - (afill + lfill)))
            vwap_all = sum(s["slice_not"] * s["slice_px"] for s in slices) / tot_sl
            max_vwap_err = max(max_vwap_err, abs(vwap_all - slices[0]["omni_px"]) / slices[0]["ref_px"] * 10000.0)

            rem_a, rem_l = afill, lfill
            a_val, a_not = 0.0, 0.0
            # Target-weighted pro-rata (Valid Route 1)
            rem_a_tp, a_val_tp = afill, 0.0
            tot_w = afill + lfill
            post_signed_pxs = []
            sd = meta["side"]
            for idx_s, s in enumerate(slices):
                st_not = s["slice_not"]
                if s["slice_time"] < rel_t:
                    rem_l = max(0.0, rem_l - st_not)
                else:
                    post_signed_pxs.append(sd * (s["slice_px"] - slices[0]["omni_px"]) / slices[0]["ref_px"] * 10000.0)
                    denom = rem_a + rem_l
                    wa = (rem_a / denom) if denom > 1e-9 else 0.0
                    take_a = min(rem_a, st_not * wa)
                    take_l = min(rem_l, st_not - take_a)
                    a_val += take_a * s["slice_px"]
                    a_not += take_a
                    rem_a = max(0.0, rem_a - take_a)
                    rem_l = max(0.0, rem_l - take_l)

                    take_tp = rem_a_tp if idx_s == len(slices) - 1 else min(rem_a_tp, st_not * (afill / tot_w))
                    a_val_tp += take_tp * s["slice_px"]
                    rem_a_tp = max(0.0, rem_a_tp - take_tp)

            alp_stand_px = a_val / max(a_not, 1e-9)
            alp_tp_px = a_val_tp / max(afill, 1e-9)
            td = meta["trade_date"]
            sub_bps = sd * (alp_stand_px - slices[0]["omni_px"]) / slices[0]["ref_px"] * 10000.0
            sub_tp = sd * (alp_tp_px - slices[0]["omni_px"]) / slices[0]["ref_px"] * 10000.0
            fill_sub_bps_day[td] += sub_bps * afill / pilot_nav_chf[td]
            fill_sub_tpr_day[td] += sub_tp * afill / pilot_nav_chf[td]
            fill_sub_worst_day[td] += max(post_signed_pxs) * afill / pilot_nav_chf[td]

        assert max_not_err < 1.0
        assert max_vwap_err < 0.05
        fill_subsidy_ann = statistics.mean(fill_sub_bps_day[td] for td in dates) * 252.0
        assert abs(fill_subsidy_ann - figs["step1"]["fill_subsidy_bps"]) < 0.02

        # ---- 3. Independent Step 1B: Daily whole-share T+2 short-locate rebuild ----
        mkt_tbl = pq.read_table(os.path.join(tmp, "market_daily_bars_2022_2026.parquet"))
        mkt_td = mkt_tbl["trade_date"].to_pylist()
        mkt_mid = mkt_tbl["month_id"].to_pylist()
        mkt_isin = [canon_isin(x) for x in mkt_tbl["isin"].to_pylist()]
        mkt_sec = mkt_tbl["sector"].to_pylist()
        mkt_px = mkt_tbl["close_px_chf"].to_pylist()
        mkt_ret = mkt_tbl["adj_daily_ret"].to_pylist()
        mkt_bmk = mkt_tbl["benchmark_daily_ret"].to_pylist()
        mkt_iw = mkt_tbl["index_weight"].to_pylist()
        mkt_adv = mkt_tbl["adv_chf"].to_pylist()
        mkt_hsp = mkt_tbl["half_spread_bps"].to_pylist()
        mkt_vol = mkt_tbl["daily_vol_bps"].to_pylist()

        px_by_day_isin = {}
        bar_lookup = {}
        sec_day_ex = defaultdict(list)
        day_iw_sum = defaultdict(float)
        month_weighted_r2 = defaultdict(float)
        month_day_cnt = defaultdict(int)
        all_isins_set = set()
        for idx_r in range(len(mkt_td)):
            td = mkt_td[idx_r]
            ci = mkt_isin[idx_r]
            all_isins_set.add(ci)
            px_by_day_isin[(td, ci)] = mkt_px[idx_r]
            bar_lookup[(td, ci)] = (mkt_adv[idx_r], mkt_hsp[idx_r], mkt_vol[idx_r])
            day_iw_sum[td] += mkt_iw[idx_r]
            sec_day_ex[(td, mkt_sec[idx_r])].append(mkt_ret[idx_r] - mkt_bmk[idx_r])
            month_weighted_r2[mkt_mid[idx_r]] += mkt_iw[idx_r] * (mkt_ret[idx_r] ** 2)
        for td in dates:
            month_day_cnt[month_of[td]] += 1
            assert abs(day_iw_sum[td] - 1.0) < 1e-6, f"daily active weights do not sum to 1 on {td}: {day_iw_sum[td]}"

        slb_tbl = pq.read_table(os.path.join(tmp, "six_slb_market_rates_2022_2026.parquet"))
        slb_td = slb_tbl["rate_date"].to_pylist()
        slb_isin = [canon_isin(x) for x in slb_tbl["isin"].to_pylist()]
        slb_rate = slb_tbl["external_slb_rate_bps"].to_pylist()
        slb_lookup = {(slb_td[i], slb_isin[i]): slb_rate[i] for i in range(len(slb_td))}
        slb_rates_by_day = defaultdict(list)
        for i in range(len(slb_td)):
            slb_rates_by_day[slb_td[i]].append(slb_rate[i])

        billed_tsv = {}
        with open(os.path.join(tmp, "pb_omnibus_borrow_billing.tsv"), encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                billed_tsv[row["billing_date"]] = float(row["total_billed_borrow_chf"])
        assert len(billed_tsv) == n_days

        hold_tbl = pq.read_table(os.path.join(tmp, "custodian_holdings_monthend.parquet"))
        h_dt = hold_tbl["snapshot_date"].to_pylist()
        h_slv = hold_tbl["sleeve_id"].to_pylist()
        h_isin = [canon_isin(x) for x in hold_tbl["isin"].to_pylist()]
        h_sh = hold_tbl["settled_shares"].to_pylist()

        pos = defaultdict(int)
        me_snaps = defaultdict(dict)
        alp_long_cnt, alp_short_cnt = 0, 0
        for i in range(len(h_dt)):
            sh_int = int(h_sh[i])
            if h_slv[i] == "ALPINE_SYS":
                if sh_int > 0:
                    alp_long_cnt += 1
                elif sh_int < 0:
                    alp_short_cnt += 1
            if h_dt[i] == "2021-12-30":
                pos[(h_slv[i], h_isin[i])] = sh_int
            else:
                me_snaps[h_dt[i]][(h_slv[i], h_isin[i])] = sh_int
        assert len(me_snaps) == 60
        assert alp_long_cnt > 5000 and alp_short_cnt > 4000, f"ALPINE_SYS 130/30 check failed: {alp_long_cnt}/{alp_short_cnt}"

        tr_tbl = pq.read_table(os.path.join(tmp, "custodian_settled_trades_2022_2026.parquet"))
        tr_sdate = tr_tbl["settlement_date"].to_pylist()
        tr_slv = tr_tbl["sleeve_id"].to_pylist()
        tr_isin = [canon_isin(x) for x in tr_tbl["isin"].to_pylist()]
        tr_dsh = tr_tbl["signed_shares"].to_pylist()
        trades_by_day = defaultdict(list)
        for i in range(len(tr_sdate)):
            trades_by_day[tr_sdate[i]].append((tr_slv[i], tr_isin[i], int(tr_dsh[i])))

        all_isins = sorted(all_isins_set)
        all_sleeves = ("ALPINE_SYS",) + LEGACY_SLEEVES
        max_me_share_err = 0
        sum_billed_model = 0.0
        sum_billed_tsv = 0.0
        sum_billed_abs_err = 0.0
        sum_p88_borrow = 0.0
        borrow_sub_bps_day = {}
        borrow_sub_p88_day = {}
        me_billed_list = []
        me_sub_list = []

        for td in dates:
            for ci in all_isins:
                mult = split_on_date.get((ci, td), 1)
                if mult != 1:
                    for slv in all_sleeves:
                        if (slv, ci) in pos:
                            pos[(slv, ci)] *= mult
            for slv, ci, dsh in trades_by_day[td]:
                pos[(slv, ci)] += dsh
            if td in me_snaps:
                snap = me_snaps[td]
                for key_s, ref_sh in snap.items():
                    max_me_share_err = max(max_me_share_err, abs(pos[key_s] - ref_sh))
                for key_p, cur_sh in pos.items():
                    if cur_sh != 0:
                        max_me_share_err = max(max_me_share_err, abs(cur_sh - snap.get(key_p, 0)))

            p88_r = float(np.percentile(slb_rates_by_day[td], 88.0))
            billed_day = 0.0
            stand_day = 0.0
            p88_day = 0.0
            for ci in all_isins:
                a_sh = pos[("ALPINE_SYS", ci)]
                if a_sh >= 0:
                    continue
                px = px_by_day_isin[(td, ci)]
                ash = (-a_sh) * px
                llong = sum(max(0, pos[(slv, ci)]) * px for slv in LEGACY_SLEEVES)
                boxed = min(ash, llong)
                ext = ash - boxed
                rb = slb_lookup[(td, ci)]
                billed_day += (boxed * INTERNAL_BOX_BPS + ext * rb) / 10000.0 / 360.0
                stand_day += (ash * rb) / 10000.0 / 360.0
                p88_day += (ash * p88_r) / 10000.0 / 360.0
            sum_billed_model += billed_day
            sum_billed_tsv += billed_tsv[td]
            sum_billed_abs_err += abs(billed_day - billed_tsv[td])
            sum_p88_borrow += p88_day
            borrow_sub_bps_day[td] = (stand_day - billed_day) / pilot_nav_chf[td] * 10000.0
            borrow_sub_p88_day[td] = (p88_day - billed_day) / pilot_nav_chf[td] * 10000.0
            if td in me_snaps:
                me_billed_list.append(billed_day)
                me_sub_list.append(borrow_sub_bps_day[td])

        billing_err_pct = 100.0 * sum_billed_abs_err / sum_billed_tsv
        assert max_me_share_err == 0, f"exact whole-share closure failed: {max_me_share_err}"
        assert billing_err_pct < 0.005, f"omnibus borrow billing closure error: {billing_err_pct:.4f}%"

        borrow_subsidy_ann = statistics.mean(borrow_sub_bps_day[td] for td in dates) * 252.0
        f1_subsidy = fill_subsidy_ann + borrow_subsidy_ann
        f1_alpha = custodian_headline_bps - f1_subsidy
        assert abs(borrow_subsidy_ann - figs["step1"]["borrow_subsidy_bps"]) < 0.02
        assert abs(f1_subsidy - figs["F1_subsidy"]) < 0.02
        assert abs(f1_alpha - figs["F1_alpha"]) < 0.02

        # Verify Step 1 Valid Route 1 (target-weighted pro-rata) & Wrong Approaches 1 & 2 verbatim!
        tpr_sub = statistics.mean(fill_sub_tpr_day[td] for td in dates) * 252.0 + borrow_subsidy_ann
        assert abs((custodian_headline_bps - tpr_sub) - figs["step1"]["variants"]["var_target_prorata"]["alpha_bps"]) < 0.03
        rig_alpha = custodian_headline_bps - statistics.mean(me_sub_list) * 252.0
        rig_bill_err = abs(statistics.mean(me_billed_list) * n_days - sum_billed_tsv) / sum_billed_tsv * 100.0
        assert abs(rig_alpha - figs["step1"]["variants"]["rigorous"]["alpha_bps"]) < 0.03
        assert abs(rig_bill_err - figs["step1"]["rigorous_billing_err_pct"]) < 0.05
        over_alpha = custodian_headline_bps - (
            statistics.mean(fill_sub_worst_day[td] for td in dates) * 252.0
            + statistics.mean(borrow_sub_p88_day[td] for td in dates) * 252.0
        )
        over_bill_err = abs(sum_p88_borrow - sum_billed_tsv) / sum_billed_tsv * 100.0
        assert abs(over_alpha - figs["step1"]["variants"]["over"]["alpha_bps"]) < 0.05
        assert abs(over_bill_err - figs["step1"]["over_billing_err_pct"]) < 0.15

        # ---- 4. Independent Step 2: Causal cross-impact & market-adjusted 5-day excess markouts ----
        leg_ov = defaultdict(float)
        leg_po = defaultdict(float)
        with open(os.path.join(tmp, "endowment_sleeve_cashflows.csv"), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                val = float(row["signed_sector_flow_chf"]) / float(row["sector_bench_adv_chf"])
                key = (row["trade_date"], row["sector"])
                if row["exec_window"] == "09:00-12:00":
                    leg_ov[key] += val
                elif row["exec_window"] == "13:30-16:30":
                    leg_po[key] += val

        n_solo = len(solo_orders)
        y_is = np.array([o["is_bps"] for o in solo_orders], dtype=np.float64)
        hsp_arr = np.zeros(n_solo)
        sig_arr = np.zeros(n_solo)
        phi_arr = np.zeros(n_solo)
        sd_arr = np.array([o["side"] for o in solo_orders], dtype=np.float64)
        pl_ov = np.zeros(n_solo)
        pl_po = np.zeros(n_solo)
        pa_ov = np.zeros(n_solo)
        sec_names = sorted({o["sector"] for o in solo_orders})
        sec_idx_map = {s: i for i, s in enumerate(sec_names)}
        sec_arr = np.array([sec_idx_map[o["sector"]] for o in solo_orders], dtype=np.int32)
        for i, o in enumerate(solo_orders):
            adv_c, hsp_c, vol_c = bar_lookup[(o["trade_date"], o["isin"])]
            hsp_arr[i] = hsp_c
            sig_arr[i] = vol_c
            phi_arr[i] = o["notional_chf"] / adv_c
            key = (o["trade_date"], o["sector"])
            pl_ov[i] = leg_ov[key]
            pl_po[i] = leg_po[key]
            pa_ov[i] = sector_prog_alp[key]

        best_sse, best_b, best_d, best_X = float("inf"), None, None, None
        for d in DELTA_GRID:
            xs = sig_arr * (phi_arr ** d)
            xl = sig_arr * sd_arr * np.array([signed_pow(v, d) for v in pl_ov])
            xa = sig_arr * sd_arr * np.array([signed_pow(v, d) for v in pa_ov])
            X = np.column_stack([hsp_arr, xs, xl, xa])
            beta, sse = ols_fit(X, y_is)
            if sse < best_sse:
                best_sse, best_b, best_d, best_X = sse, beta, d, X

        k0_h, lam_s_h, lam_c_h, lam_a_h = best_b
        assert abs(best_d - figs["step2"]["delta_hat"]) < 1e-6
        xp = sig_arr * sd_arr * np.array([signed_pow(v, best_d) for v in pl_po])
        resid_s2 = y_is - best_X @ best_b
        placebo_slope = abs(float(np.dot(xp, resid_s2) / np.dot(xp, xp)))
        assert abs(placebo_slope - figs["step2"]["placebo_slope"]) < 0.001, (
            f"placebo mismatch: {placebo_slope:.4f} vs {figs['step2']['placebo_slope']}"
        )

        # Exact equal-weighted t+1..t+5 market-adjusted sector excess markouts (ZERO arbitrary cutoff!)
        sec_mean_ex = {k: statistics.mean(v) for k, v in sec_day_ex.items()}
        leg_m5, alp_m5 = [], []
        for d_idx in range(n_days - 5):
            td = dates[d_idx]
            for sec in sec_names:
                f5 = sum(sec_mean_ex[(dates[d_idx + h], sec)] for h in range(1, 6)) * 10000.0
                lv = leg_ov.get((td, sec), 0.0)
                if abs(lv) > 1e-12:
                    leg_m5.append(math.copysign(1.0, lv) * f5)
                av = sector_prog_alp.get((td, sec), 0.0)
                if abs(av) > 1e-12:
                    alp_m5.append(math.copysign(1.0, av) * f5)
        leg_fwd5 = statistics.mean(leg_m5)
        alp_fwd5 = statistics.mean(alp_m5)
        assert abs(leg_fwd5 - figs["step2"]["legacy_fwd5_bps"]) < 0.05
        assert abs(alp_fwd5 - figs["step2"]["alpine_fwd5_bps"]) < 0.05

        # Project over fy2027_target_rebalance_blueprint.xlsx (pure concave, 0 delisted stocks!)
        wb_bp = openpyxl.load_workbook(os.path.join(tmp, "fy2027_target_rebalance_blueprint.xlsx"), data_only=True)
        ws_tp = wb_bp["Tier_Parameters"]
        tp_hdrs = [c.value for c in next(ws_tp.iter_rows(min_row=1, max_row=1))]
        assert "concurrent_sector_waves" not in tp_hdrs, "concurrent_sector_waves should be removed!"
        tiers_bp = {}
        for row in ws_tp.iter_rows(min_row=2, values_only=True):
            if row[0] is not None:
                tiers_bp[row[0]] = {"aum": float(row[1]), "turnover": float(row[3])}

        ws_po = wb_bp["Planned_Orders_FY2027"]
        bp_orders = []
        for row in ws_po.iter_rows(min_row=2, values_only=True):
            if row[0] is not None:
                isin_b = canon_isin(str(row[1]))
                assert isin_b not in delisted_isins, f"delisted stock in FY2027 blueprint: {isin_b}"
                bp_orders.append({
                    "w": float(row[4]), "sig": float(row[5]),
                    "Pilot_84M": (float(row[6]), float(row[7])),
                    "CHF_140M": (float(row[8]), float(row[9])),
                    "CHF_235M": (float(row[10]), float(row[11])),
                    "CHF_285M": (float(row[12]), float(row[13])),
                    "CHF_340M": (float(row[14]), float(row[15])),
                })
        assert len(bp_orders) == 1200

        def project_concave(ls, lc, d_val, include_cross=True):
            turn = tiers_bp["Pilot_84M"]["turnover"]
            base_s = turn * ls * sum(o["w"] * o["sig"] * (o["Pilot_84M"][0] ** d_val) for o in bp_orders)
            base_c = turn * lc * sum(o["w"] * o["sig"] * (o["Pilot_84M"][1] ** d_val) for o in bp_orders) if include_cross else 0.0
            res = {}
            for tid in ("CHF_140M", "CHF_235M", "CHF_285M", "CHF_340M"):
                ts = turn * ls * sum(o["w"] * o["sig"] * (o[tid][0] ** d_val) for o in bp_orders)
                tc = turn * lc * sum(o["w"] * o["sig"] * (o[tid][1] ** d_val) for o in bp_orders) if include_cross else 0.0
                res[tid] = max(0.0, (ts + tc) - (base_s + base_c))
            return res

        drags = project_concave(lam_s_h, lam_c_h, best_d, include_cross=True)
        assert abs(drags["CHF_140M"] - figs["F2_drag140"]) < 0.05
        assert abs(drags["CHF_235M"] - figs["F2_drag235"]) < 0.05
        assert abs(drags["CHF_285M"] - figs["step2"]["drag_285_bps"]) < 0.05
        assert abs(drags["CHF_340M"] - figs["F2_drag340"]) < 0.05

        # Verify Step 2 Wrong Approach 1 (single-stock AC + sector FE) & Wrong Approach 2 (pooled total-peer OLS) verbatim!
        sec_fe_cols = [np.where(sec_arr == g, 1.0, 0.0) for g in range(8)]
        rig_sse, rig_b, rig_d, rig_X = float("inf"), None, None, None
        for d in DELTA_GRID:
            Xr = np.column_stack([hsp_arr, sig_arr * (phi_arr ** d)] + sec_fe_cols)
            br, sser = ols_fit(Xr, y_is)
            if sser < rig_sse:
                rig_sse, rig_b, rig_d, rig_X = sser, br, d, Xr
        rig_drags = project_concave(rig_b[1], 0.0, rig_d, include_cross=False)
        assert abs(rig_drags["CHF_140M"] - figs["step2"]["variants"]["rigorous"]["CHF_140M"]) < 0.05
        assert abs(rig_drags["CHF_340M"] - figs["step2"]["variants"]["rigorous"]["CHF_340M"]) < 0.05

        tot_sse, tot_b, tot_d = float("inf"), None, None
        for d in DELTA_GRID:
            xt = sig_arr * sd_arr * np.array([signed_pow(pl_ov[i] + pa_ov[i], d) for i in range(n_solo)])
            Xt = np.column_stack([hsp_arr, sig_arr * (phi_arr ** d), xt])
            bt, sset = ols_fit(Xt, y_is)
            if sset < tot_sse:
                tot_sse, tot_b, tot_d = sset, bt, d
        tot_drags = project_concave(tot_b[1], tot_b[2], tot_d, include_cross=True)
        assert abs(tot_drags["CHF_140M"] - figs["step2"]["variants"]["over"]["CHF_140M"]) < 0.05
        assert abs(tot_drags["CHF_340M"] - figs["step2"]["variants"]["over"]["CHF_340M"]) < 0.05

        # ---- 5. Independent Step 3: CBOE midpoint-dK + pure trapezoidal MFIV & asymmetric VRP ----
        opt_tbl = pq.read_table(os.path.join(tmp, "eurex_option_surface_2022_2026.parquet"))
        o_mid = opt_tbl["month_id"].to_pylist()
        o_ut = opt_tbl["underlying_type"].to_pylist()
        o_tm = opt_tbl["tenor_months"].to_pylist()
        o_ty = opt_tbl["tenor_years"].to_pylist()
        o_fwd = opt_tbl["forward_level"].to_pylist()
        o_k = opt_tbl["strike"].to_pylist()
        o_px = opt_tbl["otm_mid_price"].to_pylist()
        o_iv = opt_tbl["implied_vol"].to_pylist()
        o_disc = opt_tbl["discount_factor"].to_pylist()

        chains = defaultdict(list)
        for i in range(len(o_mid)):
            chains[(o_mid[i], o_ut[i], o_tm[i])].append((o_k[i], o_px[i], o_fwd[i], o_ty[i], o_disc[i], o_iv[i]))

        months = sorted({month_of[td] for td in dates})
        assert len(months) == 60
        idx_mfiv_q, stk_mfiv_q = [], []
        idx_mfiv_tr, stk_mfiv_tr = [], []
        for mid in months:
            ri, rs, rit, rst = [], [], [], []
            for tm in (3, 6, 12):
                for ut, dst_c, dst_t in (("INDEX", ri, rit), ("CONSTITUENT_STRIP", rs, rst)):
                    pts = sorted(chains[(mid, ut, tm)], key=lambda x: x[0])
                    ks = [p[0] for p in pts]
                    pxs = [p[1] for p in pts]
                    dst_c.append(bl_mfiv(ks, pxs, pts[0][2], pts[0][3], pts[0][4], rule="cboe"))
                    dst_t.append(bl_mfiv(ks, pxs, pts[0][2], pts[0][3], pts[0][4], rule="pure_trapz"))
            idx_mfiv_q.append(ri); stk_mfiv_q.append(rs)
            idx_mfiv_tr.append(rit); stk_mfiv_tr.append(rst)

        rv_idx_m, rv_stk_m, rv_disp_m, act_vol_m = [], [], [], []
        for mid in months:
            mdays = [td for td in dates if month_of[td] == mid]
            nd = float(len(mdays))
            v_idx = (252.0 / nd) * sum(bmk_ret[td] ** 2 for td in mdays)
            v_stk = (252.0 / nd) * month_weighted_r2[mid]
            rv_idx_m.append(v_idx)
            rv_stk_m.append(v_stk)
            rv_disp_m.append(max(1e-6, v_stk - v_idx))
            a_vals = [cust_act_bps[td] / 10000.0 for td in mdays]
            mu_a = sum(a_vals) / nd
            var_a = sum((v - mu_a) ** 2 for v in a_vals) / max(1.0, nd - 1.0)
            act_vol_m.append(math.sqrt(252.0 * var_a))

        def fwd_avg(arr, h):
            return [sum(arr[t + 1: t + 1 + h]) / float(h) for t in range(len(arr) - h)]

        def pooled_vrp_disp(qim, qsm):
            ti = (sum(qim[t][0] for t in range(57)) + sum(qim[t][1] for t in range(54)) + sum(qim[t][2] for t in range(48))) / (
                sum(fwd_avg(rv_idx_m, 3)) + sum(fwd_avg(rv_idx_m, 6)) + sum(fwd_avg(rv_idx_m, 12)))
            ts = (sum(qsm[t][0] for t in range(57)) + sum(qsm[t][1] for t in range(54)) + sum(qsm[t][2] for t in range(48))) / (
                sum(fwd_avg(rv_stk_m, 3)) + sum(fwd_avg(rv_stk_m, 6)) + sum(fwd_avg(rv_stk_m, 12)))
            return ti, ts, math.sqrt(max(1e-6, qsm[-1][2] / ts - qim[-1][2] / ti))

        th_idx, th_stk, disp_27 = pooled_vrp_disp(idx_mfiv_q, stk_mfiv_q)
        f3_disp27 = disp_27 * 100.0
        _, _, disp_27_tr = pooled_vrp_disp(idx_mfiv_tr, stk_mfiv_tr)

        X_psi = np.column_stack([np.ones(60), np.sqrt(np.array(rv_disp_m))])
        psi_b, _ = ols_fit(X_psi, np.array(act_vol_m))
        f3_h95 = Z_95_ONE_SIDED * (float(psi_b[0] + psi_b[1] * disp_27) * 10000.0) / math.sqrt(TRACK_YEARS)
        f3_h95_tr = Z_95_ONE_SIDED * (float(psi_b[0] + psi_b[1] * disp_27_tr) * 10000.0) / math.sqrt(TRACK_YEARS)

        assert abs(f3_disp27 - figs["F3_disp27"]) < 0.03
        assert abs(f3_h95 - figs["F3_h95"]) < 0.10
        assert abs(f3_h95_tr - figs["step3"]["variants"]["var_pure_trapz_mfiv"]["h95_bps"]) < 0.10

        # Verify Step 3 Wrong Approach 1 (flat index IV) & Wrong Approach 2 (mean strike constituent IV) verbatim!
        mean_q12 = statistics.mean(idx_mfiv_q[m][2] for m in range(60))
        disp_rig = statistics.mean(math.sqrt(v) for v in rv_disp_m) * math.sqrt(idx_mfiv_q[-1][2] / mean_q12)
        h95_rig = Z_95_ONE_SIDED * (float(psi_b[0] + psi_b[1] * disp_rig) * 10000.0) / math.sqrt(TRACK_YEARS)
        assert abs(h95_rig - figs["step3"]["variants"]["rigorous"]["h95_bps"]) < 0.10

        mean_iv_dec26 = statistics.mean(p[5] for p in chains[(months[-1], "CONSTITUENT_STRIP", 12)])
        h95_over = Z_95_ONE_SIDED * (float(psi_b[0] + psi_b[1] * mean_iv_dec26) * 10000.0) / math.sqrt(TRACK_YEARS)
        assert abs(h95_over - figs["step3"]["variants"]["over"]["h95_bps"]) < 0.10

        # ---- 6. Combine call verification ----
        lcbs = {tid: f1_alpha - drags[tid] - f3_h95 for tid in ("CHF_140M", "CHF_235M", "CHF_285M", "CHF_340M")}
        assert lcbs["CHF_140M"] >= HURDLE_BPS
        for tid in ("CHF_235M", "CHF_285M", "CHF_340M"):
            assert lcbs[tid] < HURDLE_BPS

        # ---- 7. Verify golden.zip deliverables match recomputed numbers ----
        with zipfile.ZipFile(GOLDEN_ZIP, "r") as zfg:
            g_names = sorted(i.filename for i in zfg.infolist() if not i.is_dir())
            assert g_names == ["alpine_capacity_analysis.xlsx", "fy2027_mandate_sizing_deck.pptx"]
            xlsx_bytes = zfg.read("alpine_capacity_analysis.xlsx")
            pptx_bytes = zfg.read("fy2027_mandate_sizing_deck.pptx")

        wb_g = openpyxl.load_workbook(io.BytesIO(xlsx_bytes), data_only=True)
        ws1 = wb_g["Mandate Decision Summary"]
        assert "Authorize the CHF 140 million" in str(ws1["B4"].value)
        assert abs(float(ws1["C8"].value) - figs["F1_alpha"]) < 0.01
        assert abs(float(ws1["D8"].value) - figs["F2_drag140"]) < 0.01
        assert abs(float(ws1["D9"].value) - figs["F2_drag235"]) < 0.01
        assert abs(float(ws1["D11"].value) - figs["F2_drag340"]) < 0.01
        assert abs(float(ws1["F8"].value) - figs["F3_h95"]) < 0.01
        assert abs(float(ws1["G8"].value) - figs["combine"]["lcb95_golden_bps"]["CHF_140M"]) < 0.02
        assert str(ws1["I8"].value) == "AUTHORIZE"
        assert str(ws1["I9"].value).startswith("REJECT")

        prs = Presentation(io.BytesIO(pptx_bytes))
        assert len(prs.slides) == 6
        deck_text = "\n".join(sh.text for sl in prs.slides for sh in sl.shapes if hasattr(sh, "text"))
        for token in (
            "Authorize CHF 140",
            f"{figs['F1_alpha']:.2f}",
            f"{figs['F1_subsidy']:.2f}",
            f"{figs['F2_drag140']:.2f}",
            f"{figs['F2_drag235']:.2f}",
            f"{figs['F2_drag340']:.2f}",
            f"{figs['F3_disp27']:.2f}%",
            f"{figs['F3_h95']:.2f}",
        ):
            assert token in deck_text, f"missing {token} in golden deck"

        print(
            f"PASS verify.py (100% independent raw-file reconstruction from target.zip, {n_days} SIX days):\n"
            f"  Step 1: headline={custodian_headline_bps:.2f}, fill_sub={fill_subsidy_ann:.2f}, "
            f"borrow_sub={borrow_subsidy_ann:.2f}, F1_subsidy={f1_subsidy:.2f}, F1_alpha={f1_alpha:.2f} "
            f"(max_me_share_err={max_me_share_err}, billing_err={billing_err_pct:.4f}%, max_nav_err={max_nav_err:.4f} bps)\n"
            f"  Step 2: delta={best_d:.2f}, lam_self={lam_s_h:.4f}, lam_cross={lam_c_h:.4f}, "
            f"placebo={placebo_slope:.4f}, markout_5d_ex=(Legacy {leg_fwd5:+.2f}, Alpine {alp_fwd5:+.2f} bps), "
            f"drags=({drags['CHF_140M']:.2f}, {drags['CHF_235M']:.2f}, {drags['CHF_340M']:.2f})\n"
            f"  Step 3: theta_idx={th_idx:.3f}, theta_stk={th_stk:.3f}, F3_disp27={f3_disp27:.2f}%, F3_h95={f3_h95:.2f} "
            f"(pure_trapz={f3_h95_tr:.2f})\n"
            f"  Combine LCBs: 140M={lcbs['CHF_140M']:+.2f}, 235M={lcbs['CHF_235M']:+.2f}, "
            f"285M={lcbs['CHF_285M']:+.2f}, 340M={lcbs['CHF_340M']:+.2f} -> Authorize CHF 140 million"
        )
        return 0
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(verify())
