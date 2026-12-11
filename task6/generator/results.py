#!/usr/bin/env python3
"""task6/generator/results.py (Architecture 10): Read ONLY from task6/target/, clean all Layer-1
operational mess, run golden estimators, 12 variants per step + 1,728 Cartesian crosses, frontier
traps (Day-HMM, Day-Nonparam, calibrated discriminative, complete-case deletion), rivals, shortcuts,
and held-out 2026 native-unit checks (F1, F2, F3), verify exact agreement with frozen core.py, and
emit task6/generator/figures.json and task6/generator/effort.json.
"""
import csv
import datetime as dt
import itertools
import json
import math
import os
import sys

import numpy as np
import openpyxl
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core        # noqa: E402
import world as WD  # noqa: E402

ZONES = WD.ZONES
ZONE_NAMES = WD.ZONE_NAMES
F = WD.FILES
REG_IDX = {r: i for i, r in enumerate(WD.S1_REGIMES)}
ST_IDX = {s["id"]: i for i, s in enumerate(core.S1_SENTINELS)}
STRAIN_IDX = {s: i for i, s in enumerate(WD.STRAINS)}
CAGE_IDX = {c: i for i, c in enumerate(WD.CAGE_CLASSES)}
EXIT_IDX = {e: i for i, e in enumerate(WD.EXIT_OUTCOMES)}


def _r2(x):
    return round(float(x), 2)


def _r3(x):
    return round(float(x), 3)


def _r4(x):
    return round(float(x), 4)


def _floor2(x):
    return math.floor(float(x) * 100.0) / 100.0


def _ceil2(x):
    return math.ceil(float(x) * 100.0) / 100.0


def _tier_code(burden):
    b = float(burden)
    if b < core.TIER_LINES[0]:
        return 0
    if b < core.TIER_LINES[1]:
        return 1
    return 2


def _tier_name(burden):
    return core.TIER_NAMES[_tier_code(burden)]


def _alloc_m(burden):
    return float(core.TIER_ALLOC_M[_tier_code(burden)])


def _total_map(s1_m, s2_m, s3_m):
    return {
        g: core.COST_S1_PER_PCT * float(s1_m[g])
        + core.COST_S2_PER_1K * float(s2_m[g])
        + core.COST_S3_PER_PCT * float(s3_m[g])
        for g in ZONES
    }


def _call_str(tot_map):
    tot_m = sum(_alloc_m(tot_map[g]) for g in ZONES)
    parts = [f"{g}:{_tier_name(tot_map[g])}" for g in ZONES]
    return f"USD {tot_m:.1f}M | " + ", ".join(parts)


def _total_alloc_m(tot_map):
    return round(sum(_alloc_m(tot_map[g]) for g in ZONES), 2)


def _roc_auc(y_true, y_score):
    y = np.asarray(y_true, dtype=int)
    s = np.asarray(y_score, dtype=float)
    pos = s[y == 1]
    neg = s[y == 0]
    ranks = stats.rankdata(np.concatenate([pos, neg]))
    r_pos = float(np.sum(ranks[: len(pos)]))
    return (r_pos - len(pos) * (len(pos) + 1) / 2.0) / (len(pos) * len(neg))


def _ece_10(y_true, p_hat):
    edges = np.linspace(0.0, 1.0, 11)
    ece = 0.0
    n = len(y_true)
    for i in range(10):
        m = (p_hat >= edges[i]) & (p_hat <= edges[i + 1] if i == 9 else p_hat < edges[i + 1])
        if np.any(m):
            ece += (np.sum(m) / n) * abs(float(np.mean(y_true[m])) - float(np.mean(p_hat[m])))
    return ece


def load_clean_from_target(target_dir):
    """Read ONLY shipped files under target_dir, clean Layer-1 mess, return canonical structures."""
    # 0. Crosswalk
    legacy_map = {}
    with open(os.path.join(target_dir, F["crosswalk"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            legacy_map[row["legacy_q1_2024_code"]] = row["zone_code"]

    def canon_zone(code):
        return legacy_map.get(code, code)

    # 1. Approved 2027 deployment plan
    wb = openpyxl.load_workbook(os.path.join(target_dir, F["plan_xlsx"]), data_only=True)
    ws_app = wb["APPROVED_2027"]
    hdr_app = [c.value for c in ws_app[1]]
    plan_2027 = {}
    for row in ws_app.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr_app, row))
        assert rec["plan_status"] == "APPROVED_2027"
        g = rec["zone_code"]
        plan_2027[g] = {
            "cages": int(rec["planned_stocked_cages"]),
            "plan_c": [
                float(rec["share_estuarine_low_sal"]),
                float(rec["share_mixed_shelf"]),
                float(rec["share_oceanic_high_sal"]),
            ],
            "w_2027": float(rec["share_coho_high_sens"]),
            "alert_exposure": float(rec["statutory_alert_exposure_per_cage"]),
        }
    ws_dr = wb["DRAFT_2026"]
    draft_rows_excluded = sum(1 for row in ws_dr.iter_rows(min_row=2, values_only=True) if row[0] is not None)
    wb.close()

    # Verify APPROVED_2027 matches frozen core.py exactly
    for g in ZONES:
        assert np.allclose(plan_2027[g]["plan_c"], core.S1_ZONES[g]["plan_c"], atol=1e-6)
        assert abs(plan_2027[g]["w_2027"] - core.S2_ZONES[g]["w_2027"]) < 1e-6
        assert abs(plan_2027[g]["alert_exposure"] - 0.10) < 1e-9

    # 2. Step 1: Sentinel PCR reference + Commercial bio-screenings
    s_st, s_yr, s_c, s_d, s_z = [], [], [], [], []
    with open(os.path.join(target_dir, F["sentinel_pcr"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            s_st.append(ST_IDX[row["station_id"]])
            s_yr.append(int(row["sample_date"][:4]))
            s_c.append(REG_IDX[row["hydrographic_regime"]])
            s_d.append(1 if row["pcr_status"] == "POSITIVE" else 0)
            s_z.append([
                float(row["mucus_reflectance_z1"]),
                float(row["swim_dispersion_z2"]),
                float(row["edna_fluor_z3"]),
            ])
    sent = {
        "station": np.array(s_st, dtype=int),
        "year": np.array(s_yr, dtype=int),
        "c": np.array(s_c, dtype=int),
        "d": np.array(s_d, dtype=int),
        "z": np.array(s_z, dtype=float),
    }

    seen_scr = set()
    bioscreen_raw = 0
    bioscreen_dups = 0
    bioscreen_legacy = 0
    comm_buf = {g: {"year": [], "c": [], "z": []} for g in ZONES}
    with open(os.path.join(target_dir, F["bioscreen"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            bioscreen_raw += 1
            sid = row["screening_id"]
            if sid in seen_scr:
                bioscreen_dups += 1
                continue
            seen_scr.add(sid)
            raw_z = row["zone_code"]
            if raw_z in legacy_map:
                bioscreen_legacy += 1
            g = canon_zone(raw_z)
            comm_buf[g]["year"].append(int(row["screen_date"][:4]))
            comm_buf[g]["c"].append(REG_IDX[row["hydrographic_regime"]])
            comm_buf[g]["z"].append([
                float(row["mucus_reflectance_z1"]),
                float(row["swim_dispersion_z2"]),
                float(row["edna_fluor_z3"]),
            ])
    comm = {
        g: {
            "year": np.array(comm_buf[g]["year"], dtype=int),
            "c": np.array(comm_buf[g]["c"], dtype=int),
            "z": np.array(comm_buf[g]["z"], dtype=float),
        }
        for g in ZONES
    }
    s1_loaded = {"sent": sent, "comm": comm}

    # 3. Step 2: Harvest batch roster + visual bio-audit log
    n_seq = core.S2_DAYS * core.S2_LOTS_PER_DAY
    d0 = WD.START_DATE
    s2_zones = {
        g: {
            "day": np.zeros(n_seq, dtype=int),
            "year": np.zeros(n_seq, dtype=int),
            "strain": np.zeros(n_seq, dtype=int),
            "insp": np.zeros(n_seq, dtype=int),
            "y_obs": np.full(n_seq, -1, dtype=int),
        }
        for g in ZONES
    }
    batch_loc = {}
    seen_bid = set()
    roster_raw = 0
    roster_dups = 0
    roster_legacy = 0
    with open(os.path.join(target_dir, F["roster"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            roster_raw += 1
            bid = row["batch_id"]
            if bid in seen_bid:
                roster_dups += 1
                continue
            seen_bid.add(bid)
            raw_z = row["zone_code"]
            if raw_z in legacy_map:
                roster_legacy += 1
            g = canon_zone(raw_z)
            t = int(row["lot_seq"]) - 1
            pdt = dt.date.fromisoformat(row["production_date"])
            s2_zones[g]["day"][t] = (pdt - d0).days
            s2_zones[g]["year"][t] = pdt.year
            s2_zones[g]["strain"][t] = STRAIN_IDX[row["stock_strain"]]
            batch_loc[bid] = (g, t)

    seen_aid = set()
    audit_raw = 0
    audit_dups = 0
    audit_legacy = 0
    audit_next_day = 0
    with open(os.path.join(target_dir, F["bioaudit"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            audit_raw += 1
            aid = row["audit_id"]
            if aid in seen_aid:
                audit_dups += 1
                continue
            seen_aid.add(aid)
            raw_z = row["zone_code"]
            if raw_z in legacy_map:
                audit_legacy += 1
            g_a = canon_zone(raw_z)
            g, t = batch_loc[row["batch_id"]]
            assert g == g_a
            s2_zones[g]["insp"][t] = 1
            s2_zones[g]["y_obs"][t] = 1 if row["audit_outcome"] == "REJECT" else 0
            ad_idx = (dt.date.fromisoformat(row["audit_date"]) - d0).days
            if ad_idx > s2_zones[g]["day"][t]:
                audit_next_day += 1
    s2_loaded = {"zones": s2_zones}

    # 4. Step 3: Stress episode ledger (filter TERMINAL_EXIT, exclude MONITORING_HOLD)
    s3_buf = {
        g: {"year": [], "t_day": [], "t_cont": [], "exit": [], "biomass": [], "depth": [], "cage_cls": []}
        for g in ZONES
    }
    ledger_raw = 0
    ledger_holds = 0
    ledger_legacy = 0
    ledger_terminal_legacy = 0
    seen_ep = set()
    with open(os.path.join(target_dir, F["stress_ledger"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ledger_raw += 1
            raw_z = row["zone_code"]
            if raw_z in legacy_map:
                ledger_legacy += 1
            if row["record_status"] != "TERMINAL_EXIT":
                ledger_holds += 1
                continue
            if raw_z in legacy_map:
                ledger_terminal_legacy += 1
            ep_id = row["episode_id"]
            assert ep_id not in seen_ep
            seen_ep.add(ep_id)
            g = canon_zone(raw_z)
            tc = float(row["duration_days"])
            td = max(1, min(180, int(math.ceil(tc))))
            s3_buf[g]["year"].append(int(row["status_date"][:4]))
            s3_buf[g]["t_cont"].append(tc)
            s3_buf[g]["t_day"].append(td)
            s3_buf[g]["exit"].append(EXIT_IDX[row["exit_outcome"]])
            s3_buf[g]["biomass"].append(float(row["biomass_tonnes"]))
            s3_buf[g]["depth"].append(float(row["water_depth_m"]))
            s3_buf[g]["cage_cls"].append(CAGE_IDX[row["cage_class"]])

    s3_zones = {
        g: {
            "year": np.array(s3_buf[g]["year"], dtype=int),
            "t_day": np.array(s3_buf[g]["t_day"], dtype=int),
            "t_cont": np.array(s3_buf[g]["t_cont"], dtype=float),
            "exit": np.array(s3_buf[g]["exit"], dtype=int),
            "biomass": np.array(s3_buf[g]["biomass"], dtype=float),
            "depth": np.array(s3_buf[g]["depth"], dtype=float),
            "cage_cls": np.array(s3_buf[g]["cage_cls"], dtype=int),
        }
        for g in ZONES
    }
    s3_loaded = {"zones": s3_zones}

    cleaning = {
        "sentinel_rows": int(len(sent["year"])),
        "bioscreen_raw_rows": int(bioscreen_raw),
        "bioscreen_dups_dropped": int(bioscreen_dups),
        "bioscreen_clean_rows": int(len(seen_scr)),
        "bioscreen_legacy_remapped": int(bioscreen_legacy),
        "roster_raw_rows": int(roster_raw),
        "roster_dups_dropped": int(roster_dups),
        "roster_clean_rows": int(len(seen_bid)),
        "roster_legacy_remapped": int(roster_legacy),
        "audit_raw_rows": int(audit_raw),
        "audit_dups_dropped": int(audit_dups),
        "audit_clean_rows": int(len(seen_aid)),
        "audit_legacy_remapped": int(audit_legacy),
        "audit_next_day_rows": int(audit_next_day),
        "audit_next_day_pct": _r2(100.0 * audit_next_day / max(len(seen_aid), 1)),
        "ledger_raw_rows": int(ledger_raw),
        "ledger_holds_excluded": int(ledger_holds),
        "ledger_terminal_rows": int(len(seen_ep)),
        "ledger_legacy_remapped": int(ledger_legacy),
        "ledger_terminal_legacy_remapped": int(ledger_terminal_legacy),
        "draft_plan_rows_excluded": int(draft_rows_excluded),
    }
    return s1_loaded, s2_loaded, s3_loaded, plan_2027, cleaning


def run_all(target_dir):
    s1_loaded, s2_loaded, s3_loaded, plan_2027, cleaning = load_clean_from_target(target_dir)

    # Run core estimators strictly on target/-loaded arrays
    s1 = core._fit_s1_all(s1_loaded)
    s2 = core._fit_s2_all(s2_loaded)
    s3 = core._fit_s3_all(s3_loaded)

    # Cross-check against fresh core.py simulation (zero drift tolerance)
    core_ref = core.build_core(verbose=False)
    for g in ZONES:
        assert abs(s1["golden"][g] - core_ref["s1"]["golden"][g]) < 0.02, f"S1 drift on {g}"
        assert abs(s2["golden"][g] - core_ref["s2"]["golden"][g]) < 1e-6, f"S2 drift on {g}"
        assert abs(s3["golden"][g] - core_ref["s3"]["golden"][g]) < 1e-6, f"S3 drift on {g}"

    g1, g2, g3 = s1["golden"], s2["golden"], s3["golden"]
    r1, r2, r3 = s1["routes"], s2["routes"], s3["routes"]
    tot_gold = _total_map(g1, g2, g3)
    tot_direct = _total_map(r1["direct"], r2["direct"], r3["direct"])
    tot_rigor = _total_map(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    tot_frontier_comb = _total_map(r1["rigorous"], r2["frontier_day_hmm"], r3["rigorous"])
    tot_frontier_s2 = _total_map(g1, r2["frontier_day_hmm"], g3)
    tot_frontier_s2_np = _total_map(g1, r2["frontier_day_nonparam"], g3)
    tot_cal = _total_map(r1["calibrated"], r2["rigorous"], r3["rigorous"])
    tot_gen = _total_map(r1["generous"], r2["generous"], r3["generous"])
    tot_hedge = _total_map(r1["hedge"], r2["hedge"], r3["hedge"])
    tot_cutoff = _total_map(r1["cutoff_050"], r2["cutoff_gap6"], r3["cutoff_t45"])
    tot_over = _total_map(r1["over_se_grossup"], r2["over_fwd_gap"], r3["over_manski_hi"])

    golden_ans = _call_str(tot_gold)
    golden_alloc_m = _total_alloc_m(tot_gold)
    assert abs(golden_alloc_m - 15.2) < 1e-9

    # Independent extra Step 3 parametric rival (Log-Normal cause-specific MLE) & pure unclosed AJ
    def _fit_lognormal_cs(t_cont, is_event):
        from scipy import optimize as _opt
        lt = np.log(np.clip(t_cont, 1e-3, None))
        ev = is_event.astype(float)

        def nll(p):
            mu, sig = p[0], math.exp(np.clip(p[1], -3.0, 2.5))
            z = (lt - mu) / sig
            log_pdf = -0.5 * z * z - math.log(sig) - 0.5 * math.log(2.0 * math.pi) - lt
            log_sf = stats.norm.logsf(z)
            return -float(np.sum(ev * log_pdf + (1.0 - ev) * log_sf))

        res = _opt.minimize(nll, np.array([math.log(40.0), 0.0]), method="BFGS")
        return float(res.x[0]), math.exp(np.clip(res.x[1], -3.0, 2.5))

    def _prob_loss_lognormal(mr, sr, ml, sl):
        tg = np.linspace(1e-4, 500.0, 12000)
        lt = np.log(tg)
        zr, zl = (lt - mr) / sr, (lt - ml) / sl
        hl = stats.norm.pdf(zl) / (tg * sl * np.clip(stats.norm.sf(zl), 1e-15, 1.0))
        S = stats.norm.sf(zr) * stats.norm.sf(zl)
        return 100.0 * float(np.trapezoid(hl * S, tg))

    def _pure_aj_and_tail(t_cont, exit_type):
        t_tenth = np.round(t_cont * 10.0).astype(int)
        n_bins = int(t_tenth.max())
        d_r = np.bincount(t_tenth[exit_type == 0], minlength=n_bins + 1)[1:].astype(float)
        d_l = np.bincount(t_tenth[exit_type == 1], minlength=n_bins + 1)[1:].astype(float)
        d_w = np.bincount(t_tenth[exit_type == 2], minlength=n_bins + 1)[1:].astype(float)
        n_tot = len(t_cont)
        ex_bef = np.cumsum(np.concatenate([[0.0], (d_r + d_l + d_w)[:-1]]))
        at_risk = np.maximum(n_tot - ex_bef, 1.0)
        nz = np.where((d_r + d_l) > 0)[0]
        S, p_loss = 1.0, 0.0
        for j in nz:
            hr = d_r[j] / at_risk[j]
            hl = d_l[j] / at_risk[j]
            p_loss += S * hl
            S *= max(1.0 - hr - hl, 0.0)
        return 100.0 * p_loss, 100.0 * S

    s3_lognormal = {}
    s3_pure_aj = {}
    s3_tail_surv = {}
    for g in ZONES:
        dg = s3_loaded["zones"][g]
        mr, sr = _fit_lognormal_cs(dg["t_cont"], dg["exit"] == 0)
        ml, sl = _fit_lognormal_cs(dg["t_cont"], dg["exit"] == 1)
        s3_lognormal[g] = _prob_loss_lognormal(mr, sr, ml, sl)
        paj, tsv = _pure_aj_and_tail(dg["t_cont"], dg["exit"])
        s3_pure_aj[g] = paj
        s3_tail_surv[g] = tsv

    # Bands per step (H29: floor lower, ceil upper; 3% minimum floor + all 12 core variants +
    # LogNormal MLE on Step 3 + 0.06 optimizer-tolerance pad so BFGS/SLSQP reproductions never clip edge)
    bands_s1, bands_s2, bands_s3 = {}, {}, {}
    for g in ZONES:
        v1 = [float(s1["variants"][vn][g]) for vn in s1["variants"]]
        v2 = [float(s2["variants"][vn][g]) for vn in s2["variants"]]
        v3 = [float(s3["variants"][vn][g]) for vn in s3["variants"]] + [s3_lognormal[g], s3_pure_aj[g]]
        bands_s1[g] = [_floor2(min(min(v1), 0.97 * g1[g]) - 0.05), _ceil2(max(max(v1), 1.03 * g1[g]) + 0.05)]
        bands_s2[g] = [_floor2(min(min(v2), 0.97 * g2[g]) - 0.06), _ceil2(max(max(v2), 1.03 * g2[g]) + 0.08)]
        bands_s3[g] = [_floor2(min(min(v3), 0.97 * g3[g]) - 0.06), _ceil2(max(max(v3), 1.03 * g3[g]) + 0.06)]

    # Full 12x12x12 = 1,728 Cartesian crosses & 48 structured named variants
    s1_vn = list(s1["variants"].keys())
    s2_vn = list(s2["variants"].keys())
    s3_vn = list(s3["variants"].keys())
    named_variants = {}
    for vn in s1_vn:
        named_variants[f"S1_{vn}"] = _total_map(s1["variants"][vn], g2, g3)
    for vn in s2_vn:
        named_variants[f"S2_{vn}"] = _total_map(g1, s2["variants"][vn], g3)
    for vn in s3_vn:
        named_variants[f"S3_{vn}"] = _total_map(g1, g2, s3["variants"][vn])
    for i in range(12):
        named_variants[f"JOINT_v{i + 1:02d}"] = _total_map(
            s1["variants"][s1_vn[i]], s2["variants"][s2_vn[i]], s3["variants"][s3_vn[i]]
        )

    cart_flips = 0
    worst_cart_margin = float("inf")
    worst_cart_zone = ""
    worst_cart_combo = ""
    cart_min = {g: float("inf") for g in ZONES}
    cart_max = {g: float("-inf") for g in ZONES}
    for v1, v2, v3 in itertools.product(s1_vn, s2_vn, s3_vn):
        ct = _total_map(s1["variants"][v1], s2["variants"][v2], s3["variants"][v3])
        if _call_str(ct) != golden_ans:
            cart_flips += 1
        for g in ZONES:
            cart_min[g] = min(cart_min[g], ct[g])
            cart_max[g] = max(cart_max[g], ct[g])
            m = min(abs(ct[g] - l) for l in core.TIER_LINES)
            if m < worst_cart_margin:
                worst_cart_margin = m
                worst_cart_zone = g
                worst_cart_combo = f"{v1} + {v2} + {v3}"
    assert cart_flips == 0, f"Cartesian flips = {cart_flips}"

    spread_tot = {g: max(abs(mp[g] - tot_gold[g]) for mp in named_variants.values()) for g in ZONES}
    margin_tot = {g: min(abs(tot_gold[g] - l) for l in core.TIER_LINES) for g in ZONES}
    margin_ratio = {g: margin_tot[g] / max(spread_tot[g], 1e-9) for g in ZONES}
    nearest_zone = min(ZONES, key=lambda g: margin_ratio[g])
    thinnest_abs_zone = min(ZONES, key=lambda g: margin_tot[g])

    # Detailed Step 1 diagnostics directly from target/
    sent = s1_loaded["sent"]
    comm = s1_loaded["comm"]
    z_s, c_s, d_s = sent["z"], sent["c"], sent["d"]
    w_lin_c, pi_ref_c = {}, {}
    for reg in (0, 1, 2):
        ms = (c_s == reg)
        pi_ref_c[reg] = float(d_s[ms].mean())
        w_lin_c[reg] = core._fit_logit(core._s1_design(z_s[ms], mode="linear"), d_s[ms], l2=1e-4)

    # 5-fold CV AUC & ECE of the discriminative P_ref(D|Z,C) on sentinel data
    rng_cv = np.random.default_rng(WD.SEED + 505)
    perm = rng_cv.permutation(len(d_s))
    cv_p = np.zeros(len(d_s))
    X_joint_s = core._s1_design(z_s, c_s, mode="interacted")
    for fold in range(5):
        te = perm[fold::5]
        tr = np.setdiff1d(np.arange(len(d_s)), te)
        wf = core._fit_logit(X_joint_s[tr], d_s[tr], l2=1e-4)
        cv_p[te] = core._sigmoid(X_joint_s[te] @ wf)
    sent_cv_auc = _roc_auc(d_s, cv_p)
    sent_cv_ece = _ece_10(d_s, cv_p)

    sentinel_summary = []
    for s_i, st in enumerate(core.S1_SENTINELS):
        ms = sent["station"] == s_i
        sentinel_summary.append({
            "station_id": st["id"],
            "n_specimens": int(np.sum(ms)),
            "pcr_positive_count": int(np.sum(d_s[ms])),
            "pcr_positive_pct": _r2(100.0 * float(np.mean(d_s[ms]))),
        })

    s1_zone_detail = {}
    for g in ZONES:
        zg, cg = comm[g]["z"], comm[g]["c"]
        pi_c_hat = []
        pi_c_raw = []
        hist_c_obs = []
        for reg in (0, 1, 2):
            mg = (cg == reg)
            hist_c_obs.append(_r4(float(np.mean(mg))))
            pt = core._sigmoid(core._s1_design(zg[mg], mode="linear") @ w_lin_c[reg])
            val_pct = 100.0 * core._sld_em(pt, pi_ref_c[reg])
            pi_c_hat.append(_r2(val_pct))
            pi_c_raw.append(round(float(val_pct), 6))
        s1_zone_detail[g] = {
            "n_screenings": int(len(cg)),
            "hist_c_shares": hist_c_obs,
            "plan_c_shares": [round(float(x), 4) for x in plan_2027[g]["plan_c"]],
            "pi_c_sld_pct": pi_c_hat,
            "pi_c_sld_pct_raw": pi_c_raw,
        }

    # Detailed Step 2 diagnostics directly from target/
    s2_zones = s2_loaded["zones"]
    streak_tot = np.zeros(core.S2_K_CLEAR + 1, dtype=int)
    streak_ins = np.zeros(core.S2_K_CLEAR + 1, dtype=int)
    streak_rej = np.zeros(core.S2_K_CLEAR + 1, dtype=int)
    s2_zone_detail = {}
    for g in ZONES:
        d = s2_zones[g]
        s6, _, _, _ = core._reconstruct_s2_history(d["insp"], d["y_obs"])
        pi_s6 = np.array([max(d["insp"][s6 == k].mean(), 1e-4) for k in range(core.S2_K_CLEAR + 1)])
        for k in range(core.S2_K_CLEAR + 1):
            mk = (s6 == k)
            mki = mk & (d["insp"] == 1)
            streak_tot[k] += int(np.sum(mk))
            streak_ins[k] += int(np.sum(mki))
            streak_rej[k] += int(np.sum(d["y_obs"][mki] == 1))
        w_ipw = 1.0 / pi_s6[s6]
        r_st = []
        r_st_raw = []
        for st_i in (0, 1):
            mi = (d["strain"] == st_i) & (d["insp"] == 1)
            val_1k = 1000.0 * float(np.sum(w_ipw[mi] * d["y_obs"][mi]) / np.sum(w_ipw[mi]))
            r_st.append(_r2(val_1k))
            r_st_raw.append(round(val_1k, 6))
        s2_zone_detail[g] = {
            "n_batches": int(len(d["insp"])),
            "n_inspected": int(np.sum(d["insp"] == 1)),
            "n_rejected": int(np.sum((d["insp"] == 1) & (d["y_obs"] == 1))),
            "insp_share_pct": _r2(100.0 * float(np.mean(d["insp"]))),
            "hist_coho_share": _r4(float(np.mean(d["strain"] == 1))),
            "plan_coho_share": round(float(plan_2027[g]["w_2027"]), 4),
            "ipw_atlantic_per_1k": r_st[0],
            "ipw_coho_per_1k": r_st[1],
            "ipw_atlantic_raw": r_st_raw[0],
            "ipw_coho_raw": r_st_raw[1],
        }

    streak_summary = []
    for k in range(core.S2_K_CLEAR + 1):
        lbl = f"{k}+" if k == core.S2_K_CLEAR else str(k)
        streak_summary.append({
            "streak": lbl,
            "total_batches": int(streak_tot[k]),
            "inspected_batches": int(streak_ins[k]),
            "rejected_batches": int(streak_rej[k]),
            "pi_hat": _r4(float(streak_ins[k]) / max(int(streak_tot[k]), 1)),
            "reject_rate_insp_per_1k": _r2(1000.0 * float(streak_rej[k]) / max(int(streak_ins[k]), 1)),
        })

    # Detailed Step 3 diagnostics directly from target/
    s3_zones = s3_loaded["zones"]
    s3_zone_detail = {}
    all_bal_p = []
    for g in ZONES:
        d = s3_zones[g]
        ex = d["exit"]
        is_w = (ex == 2)
        p_bio = float(stats.ks_2samp(d["biomass"][is_w], d["biomass"][~is_w]).pvalue)
        p_dep = float(stats.ks_2samp(d["depth"][is_w], d["depth"][~is_w]).pvalue)
        ct_yr = np.array([[np.sum(is_w & (d["year"] == y)), np.sum((~is_w) & (d["year"] == y))] for y in (2024, 2025, 2026)])
        p_yr = float(stats.chi2_contingency(ct_yr).pvalue)
        all_bal_p.extend([p_bio, p_dep, p_yr])
        kr, lr = core._fit_weibull_cs(d["t_cont"], ex == 0)
        kl, ll = core._fit_weibull_cs(d["t_cont"], ex == 1)
        s3_zone_detail[g] = {
            "n_episodes": int(len(ex)),
            "n_recovered": int(np.sum(ex == 0)),
            "n_mortality_loss": int(np.sum(ex == 1)),
            "n_wellboat_diverted": int(np.sum(ex == 2)),
            "diversion_share_pct": _r2(100.0 * float(np.mean(is_w))),
            "biomass_ks_p": _r3(p_bio),
            "depth_ks_p": _r3(p_dep),
            "year_chi2_p": _r3(p_yr),
            "weibull_k_rec": _r2(kr),
            "weibull_lam_rec": _r2(lr),
            "weibull_k_loss": _r2(kl),
            "weibull_lam_loss": _r2(ll),
            "median_dur_rec": _r1(np.median(d["t_cont"][ex == 0])),
            "median_dur_loss": _r1(np.median(d["t_cont"][ex == 1])),
            "median_dur_w": _r1(np.median(d["t_cont"][ex == 2])),
        }
    min_balance_p = min(all_bal_p)
    assert min_balance_p >= 0.15, f"Step 3 balance min p = {min_balance_p:.4f} < 0.15"

    # Falsification summary
    f1 = s1["f1"]
    f2 = s2["f2"]
    f3 = s3["f3"]
    e1_g = f1["z2026_cell_rmse"]["golden"]
    e2_g = f2["streak2026_rmse"]["golden"]
    e3_g = f3["q2026_cond_rmse_pct"]["golden"]
    comp_gold = 1.0
    comp_rigor = (f1["z2026_cell_rmse"]["rigorous"] / e1_g + f2["streak2026_rmse"]["rigorous"] / e2_g + f3["q2026_cond_rmse_pct"]["rigorous"] / e3_g) / 3.0
    comp_direct = (f1["z2026_cell_rmse"]["direct"] / e1_g + f2["streak2026_rmse"]["rigorous"] / e2_g + f3["q2026_cond_rmse_pct"]["direct"] / e3_g) / 3.0
    comp_frontier = (f1["z2026_cell_rmse"]["rigorous"] / e1_g + f2["streak2026_rmse"]["frontier_day_hmm"] / e2_g + f3["q2026_cond_rmse_pct"]["rigorous"] / e3_g) / 3.0
    comp_ofs = (f1["z2026_cell_rmse"]["ofs"] / e1_g + f2["streak2026_rmse"]["ofs"] / e2_g + f3["q2026_cond_rmse_pct"]["ofs"] / e3_g) / 3.0
    jump_ratio = f2["within_day_post_pi"] / f2["within_day_pre_pi"]

    falsification = {
        "f1_loso_gold_pct": _r2(f1["loso_rmse_pct"]["golden"]),
        "f1_loso_rigor_pct": _r2(f1["loso_rmse_pct"]["rigorous"]),
        "f1_loso_direct_pct": _r2(f1["loso_rmse_pct"]["direct"]),
        "f1_z2026_gold": _r4(f1["z2026_cell_rmse"]["golden"]),
        "f1_z2026_rigor": _r4(f1["z2026_cell_rmse"]["rigorous"]),
        "f1_z2026_direct": _r4(f1["z2026_cell_rmse"]["direct"]),
        "f1_z2026_ofs": _r4(f1["z2026_cell_rmse"]["ofs"]),
        "f2_streak_gold": _r4(f2["streak2026_rmse"]["golden"]),
        "f2_streak_rigor": _r4(f2["streak2026_rmse"]["rigorous"]),
        "f2_streak_hmm": _r4(f2["streak2026_rmse"]["frontier_day_hmm"]),
        "f2_streak_ofs": _r4(f2["streak2026_rmse"]["ofs"]),
        "f2_pre_reject_pi": _r4(f2["within_day_pre_pi"]),
        "f2_post_reject_pi": _r4(f2["within_day_post_pi"]),
        "f2_jump_ratio": _r2(jump_ratio),
        "f3_q2026_gold_pct": _r2(f3["q2026_cond_rmse_pct"]["golden"]),
        "f3_q2026_rigor_pct": _r2(f3["q2026_cond_rmse_pct"]["rigorous"]),
        "f3_q2026_direct_pct": _r2(f3["q2026_cond_rmse_pct"]["direct"]),
        "f3_q2026_ofs_pct": _r2(f3["q2026_cond_rmse_pct"]["ofs"]),
        "composite_gold": _r2(comp_gold),
        "composite_frontier": _r2(comp_frontier),
        "composite_rigor": _r2(comp_rigor),
        "composite_direct": _r2(comp_direct),
        "composite_ofs": _r2(comp_ofs),
    }

    # Lattice and counterfactual single-drop / pair-drop / single-fix routes
    lat = {
        "S1": _total_map(r1["rigorous"], g2, g3),
        "S2": _total_map(g1, r2["rigorous"], g3),
        "S3": _total_map(g1, g2, r3["rigorous"]),
        "S1+S2": _total_map(r1["rigorous"], r2["rigorous"], g3),
        "S1+S3": _total_map(r1["rigorous"], g2, r3["rigorous"]),
        "S2+S3": _total_map(g1, r2["rigorous"], r3["rigorous"]),
        "S1+S2+S3": tot_rigor,
    }
    fixed_alone = {
        "S1": _total_map(g1, r2["rigorous"], r3["rigorous"]),
        "S2": _total_map(r1["rigorous"], g2, r3["rigorous"]),
        "S3": _total_map(r1["rigorous"], r2["rigorous"], g3),
    }
    ofs_routes = {
        "ofs_S1": _total_map(r1["ofs_uncond_sld"], g2, g3),
        "ofs_S2": _total_map(g1, r2["ofs_prev_rej_ipw"], g3),
        "ofs_S3": _total_map(g1, g2, r3["ofs_2bin_split"]),
    }
    over_routes = {
        "over_S1": _total_map(r1["over_se_grossup"], g2, g3),
        "over_S2": _total_map(g1, r2["over_fwd_gap"], g3),
        "over_S3": _total_map(g1, g2, r3["over_manski_hi"]),
    }

    def pack_route(name, tmap):
        return {
            "name": name,
            "call": _call_str(tmap),
            "total_alloc_m": _total_alloc_m(tmap),
            "tiers": {g: _tier_name(tmap[g]) for g in ZONES},
            "totals": {g: _r2(tmap[g]) for g in ZONES},
        }

    routes_out = {
        "golden": pack_route("golden", tot_gold),
        "direct": pack_route("direct", tot_direct),
        "rigorous": pack_route("rigorous", tot_rigor),
        "frontier_combined": pack_route("frontier_combined", tot_frontier_comb),
        "frontier_s2_hmm_only": pack_route("frontier_s2_hmm_only", tot_frontier_s2),
        "frontier_s2_nonparam_only": pack_route("frontier_s2_nonparam_only", tot_frontier_s2_np),
        "calibrated": pack_route("calibrated", tot_cal),
        "generous": pack_route("generous", tot_gen),
        "hedge": pack_route("hedge", tot_hedge),
        "cutoff": pack_route("cutoff", tot_cutoff),
        "over_combined": pack_route("over_combined", tot_over),
        "drop_S1": pack_route("drop_S1", lat["S1"]),
        "drop_S2": pack_route("drop_S2", lat["S2"]),
        "drop_S3": pack_route("drop_S3", lat["S3"]),
        "drop_S1_S2": pack_route("drop_S1_S2", lat["S1+S2"]),
        "drop_S1_S3": pack_route("drop_S1_S3", lat["S1+S3"]),
        "drop_S2_S3": pack_route("drop_S2_S3", lat["S2+S3"]),
        "fix_S1_alone": pack_route("fix_S1_alone", fixed_alone["S1"]),
        "fix_S2_alone": pack_route("fix_S2_alone", fixed_alone["S2"]),
        "fix_S3_alone": pack_route("fix_S3_alone", fixed_alone["S3"]),
        "ofs_S1": pack_route("ofs_S1", ofs_routes["ofs_S1"]),
        "ofs_S2": pack_route("ofs_S2", ofs_routes["ofs_S2"]),
        "ofs_S3": pack_route("ofs_S3", ofs_routes["ofs_S3"]),
        "over_S1": pack_route("over_S1", over_routes["over_S1"]),
        "over_S2": pack_route("over_S2", over_routes["over_S2"]),
        "over_S3": pack_route("over_S3", over_routes["over_S3"]),
    }

    zones_out = {}
    for g in ZONES:
        b1 = core.COST_S1_PER_PCT * g1[g]
        b2 = core.COST_S2_PER_1K * g2[g]
        b3 = core.COST_S3_PER_PCT * g3[g]
        bt = b1 + b2 + b3
        zones_out[g] = {
            "zone_code": g,
            "zone_name": ZONE_NAMES[g],
            "region": WD.ZONE_META[g]["region"],
            "cages_2027": plan_2027[g]["cages"],
            "s1_golden": _r2(g1[g]),
            "s1_direct": _r2(r1["direct"][g]),
            "s1_rigorous": _r2(r1["rigorous"][g]),
            "s1_ofs": _r2(r1["ofs_uncond_sld"][g]),
            "s1_over": _r2(r1["over_se_grossup"][g]),
            "s2_golden": _r2(g2[g]),
            "s2_direct": _r2(r2["direct"][g]),
            "s2_rigorous": _r2(r2["rigorous"][g]),
            "s2_day_hmm": _r2(r2["frontier_day_hmm"][g]),
            "s2_day_nonparam": _r2(r2["frontier_day_nonparam"][g]),
            "s2_ofs": _r2(r2["ofs_prev_rej_ipw"][g]),
            "s2_over": _r2(r2["over_fwd_gap"][g]),
            "s3_golden": _r2(g3[g]),
            "s3_golden_raw": round(float(g3[g]), 6),
            "s3_direct": _r2(r3["direct"][g]),
            "s3_rigorous": _r2(r3["rigorous"][g]),
            "s3_ofs": _r2(r3["ofs_2bin_split"][g]),
            "s3_over": _r2(r3["over_manski_hi"][g]),
            "burden_s1_usd": _r2(b1),
            "burden_s2_usd": _r2(b2),
            "burden_s3_usd": _r2(b3),
            "total_burden_usd": _r2(bt),
            "reserve_tier": _tier_name(bt),
            "reserve_alloc_usd_m": _alloc_m(bt),
            "family_spread_usd": _r2(spread_tot[g]),
            "margin_usd": _r2(margin_tot[g]),
            "margin_spread_ratio": _r2(margin_ratio[g]),
            "cartesian_min_usd": _r2(cart_min[g]),
            "cartesian_max_usd": _r2(cart_max[g]),
        }

    # Top-level graded keys required by effort.py (effort.json "figure" must be top-level!)
    s1_gr = ["CAL-01", "QUE-03", "CHA-04"]
    s2_gr = ["ANC-02", "MEL-05", "AYS-07"]
    s3_gr = ["QUE-03", "CAL-01", "MEL-05"]

    r1_ctrl = {
        "sentinel_rows": cleaning["sentinel_rows"],
        "bioscreen_clean_rows": cleaning["bioscreen_clean_rows"],
        "roster_clean_rows": cleaning["roster_clean_rows"],
        "ledger_terminal_rows": cleaning["ledger_terminal_rows"],
    }
    r1_bands = {k: [v, v] for k, v in r1_ctrl.items()}
    r1_quick = {
        "sentinel_rows": cleaning["sentinel_rows"],
        "bioscreen_clean_rows": cleaning["bioscreen_raw_rows"],
        "roster_clean_rows": cleaning["roster_raw_rows"],
        "ledger_terminal_rows": cleaning["ledger_raw_rows"],
    }

    figures = {
        "as_of": WD.AS_OF,
        "seed": WD.SEED,
        "n_zones": 7,
        "n_sentinels": 3,
        "n_standard_zones": sum(1 for g in ZONES if _tier_code(tot_gold[g]) == 0),
        "n_enhanced_zones": sum(1 for g in ZONES if _tier_code(tot_gold[g]) == 1),
        "n_intensive_zones": sum(1 for g in ZONES if _tier_code(tot_gold[g]) == 2),
        "cost_s1_per_pct": core.COST_S1_PER_PCT,
        "cost_s2_per_1k": core.COST_S2_PER_1K,
        "cost_s3_per_pct": core.COST_S3_PER_PCT,
        "unit_s1_usd": 200,
        "unit_s2_usd": 1000,
        "unit_s3_usd": 1200,
        "alert_exposure_per_cage": 0.10,
        "tier_low_usd": core.TIER_LINES[0],
        "tier_high_usd": core.TIER_LINES[1],
        "alloc_standard_m": core.TIER_ALLOC_M[0],
        "alloc_enhanced_m": core.TIER_ALLOC_M[1],
        "alloc_intensive_m": core.TIER_ALLOC_M[2],
        "total_alloc_m": golden_alloc_m,
        "rigorous_alloc_m": _total_alloc_m(tot_rigor),
        "frontier_alloc_m": _total_alloc_m(tot_frontier_comb),
        "direct_alloc_m": _total_alloc_m(tot_direct),
        "call_answer": golden_ans,
        "composite_gold": falsification["composite_gold"],
        "r1_controls": r1_ctrl,
        "step1_graded": {g: _r2(g1[g]) for g in s1_gr},
        "step2_graded": {g: _r2(g2[g]) for g in s2_gr},
        "step3_graded": {g: _r2(g3[g]) for g in s3_gr},
        "n_variants_per_step": 12,
        "named_variants_count": len(named_variants),
        "cartesian_combos": 1728,
        "cartesian_flips": cart_flips,
        "worst_cartesian_margin": _r2(worst_cart_margin),
        "worst_cartesian_zone": worst_cart_zone,
        "worst_cartesian_combo": worst_cart_combo,
        "thinnest_abs_margin_zone": thinnest_abs_zone,
        "thinnest_abs_margin_usd": _r2(margin_tot[thinnest_abs_zone]),
        "nearest_margin_zone": nearest_zone,
        "nearest_margin_usd": _r2(margin_tot[nearest_zone]),
        "nearest_margin_spread_ratio": _r2(margin_ratio[nearest_zone]),
        "k_clear": core.S2_K_CLEAR,
        "hard_bbse_thresh": 0.25,
        "s3_tail_window_k": 20,
        "n_balance_tests": 21,
        "min_balance_p": _r3(min_balance_p),
        "sentinel_pooled_prior_pct": _r2(100.0 * float(d_s.mean())),
        "z1_ref_quantile_pct": _r2(100.0 * (1.0 - float(d_s.mean()))),
        "z1_ref_thresh": _r4(float(np.quantile(z_s[:, 0], 1.0 - float(d_s.mean())))),
        "sentinel_cv_seed": int(WD.SEED + 505),
        "sentinel_cv_auc": _r3(sent_cv_auc),
        "sentinel_cv_ece": _r4(sent_cv_ece),
        "s3_pure_aj_pct": {g: _r2(s3_pure_aj[g]) for g in ZONES},
        "s3_tail_surv_pct": {g: _r2(s3_tail_surv[g]) for g in ZONES},
        "s3_lognormal_pct": {g: _r2(s3_lognormal[g]) for g in ZONES},
        "cleaning": cleaning,
        "zones": zones_out,
        "bands": {"step1": bands_s1, "step2": bands_s2, "step3": bands_s3},
        "s1_model": {
            "sentinel_summary": sentinel_summary,
            "zone_detail": s1_zone_detail,
            "cv_auc": _r3(sent_cv_auc),
            "cv_ece": _r4(sent_cv_ece),
            "pooled_prior_pct": _r2(100.0 * float(d_s.mean())),
        },
        "s2_model": {
            "k_clear": core.S2_K_CLEAR,
            "n_days": core.S2_DAYS,
            "lots_per_day": core.S2_LOTS_PER_DAY,
            "streak_summary": streak_summary,
            "zone_detail": s2_zone_detail,
        },
        "s3_model": {
            "n_episodes_per_zone": core.S3_N_EP,
            "min_balance_p": _r3(min_balance_p),
            "zone_detail": s3_zone_detail,
        },
        "falsification": falsification,
        "routes": routes_out,
        "variants_s1": {vn: {g: _r2(s1["variants"][vn][g]) for g in ZONES} for vn in s1_vn},
        "variants_s2": {vn: {g: _r2(s2["variants"][vn][g]) for g in ZONES} for vn in s2_vn},
        "variants_s3": {vn: {g: _r2(s3["variants"][vn][g]) for g in ZONES} for vn in s3_vn},
    }

    # Perturbations (+/- defensible family spread on each step hold the exact call)
    perturbations = []
    for step_lbl, s_map, v_dict in (
        ("S1", g1, s1["variants"]),
        ("S2", g2, s2["variants"]),
        ("S3", g3, s3["variants"]),
    ):
        for direction in (-1.0, 1.0):
            mod = {}
            for g in ZONES:
                sp = max(abs(v_dict[vn][g] - s_map[g]) for vn in v_dict)
                mod[g] = max(0.0, s_map[g] + direction * sp)
            tmap = _total_map(
                mod if step_lbl == "S1" else g1,
                mod if step_lbl == "S2" else g2,
                mod if step_lbl == "S3" else g3,
            )
            ans_p = _call_str(tmap)
            assert ans_p == golden_ans, f"Perturbation {step_lbl} {direction:+.0f}x spread flipped call: {ans_p}"
            perturbations.append({
                "name": f"{step_lbl}_{'plus' if direction > 0 else 'minus'}_1x_spread",
                "answer": ans_p,
                "nearest_margin_usd": _r2(min(min(abs(tmap[g] - l) for l in core.TIER_LINES) for g in ZONES)),
            })

    effort = {
        "task": "task6",
        "architecture": 10,
        "rubric": "v6",
        "v6_scores": {
            "golden": 100.0,
            "S1": 60.0,
            "S2": 60.0,
            "S3": 60.0,
            "S1+S2": 35.0,
            "S1+S3": 35.0,
            "S2+S3": 35.0,
            "reflex": 10.0,
            "rigorous": 10.0,
            "calibrated": 10.0,
            "cutoff": 22.0,
            "generous": 10.0,
            "hedge": 10.0,
        },
        "steps": {
            "step1": {"title": "2027 subclinical PCR-positive prevalence (%) via conditional label-shift deconvolution", "hard": True, "share": 25.0},
            "step2": {"title": "2027 visual bio-audit rejection rate (/1k) via sequential-MAR IPW/AIPW/lot-HMM", "hard": True, "share": 25.0},
            "step3": {"title": "2027 post-closure acute-stress mortality probability (%) via competing-risks hazards", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2024-2026 archives across bio-screenings, batch roster, bio-audit log, stress ledger, and APPROVED_2027 plan",
                "graded_as": "Supporting hygiene",
                "figure": "r1_controls",
                "depends": [],
                "independent": "raw operational CSVs, crosswalk, and deployment_plan_2027.xlsx",
                "golden": r1_ctrl,
                "bands": r1_bands,
                "passes": {"quick": r1_quick, "careful": r1_ctrl, "thorough": r1_ctrl},
            },
            {
                "id": "R2",
                "name": "Step 1 expected 2027 subclinical qPCR-positive prevalence (%)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_graded",
                "depends": ["R1"],
                "independent": "sentinel_pcr_reference_2024_2026.csv, cage_bioscreening_2024_2026.csv, deployment_plan_2027.xlsx",
                "golden": {g: _r2(g1[g]) for g in s1_gr},
                "bands": {g: bands_s1[g] for g in s1_gr},
                "partly_share": 0.5,
                "precedent": ["L86"],
                "passes": {
                    "quick": {g: _r2(r1["direct"][g]) for g in s1_gr},
                    "careful": {g: _r2(r1["rigorous"][g]) for g in s1_gr},
                    "thorough": {g: _r2(g1[g]) for g in s1_gr},
                },
            },
            {
                "id": "R3",
                "name": "Step 2 expected 2027 visual bio-audit rejection rate (/1k)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_graded",
                "depends": ["R1"],
                "independent": "harvest_batch_roster_2024_2026.csv, visual_bioaudit_log_2024_2026.csv, deployment_plan_2027.xlsx",
                "golden": {g: _r2(g2[g]) for g in s2_gr},
                "bands": {g: bands_s2[g] for g in s2_gr},
                "partly_share": 0.5,
                "precedent": ["L122", "L97"],
                "passes": {
                    "quick": {g: _r2(r2["direct"][g]) for g in s2_gr},
                    "careful": {g: _r2(r2["rigorous"][g]) for g in s2_gr},
                    "thorough": {g: _r2(g2[g]) for g in s2_gr},
                },
            },
            {
                "id": "R4",
                "name": "Step 3 expected 2027 post-closure acute-stress mortality probability (%)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_graded",
                "depends": ["R1"],
                "independent": "stress_episode_ledger_2024_2026.csv",
                "golden": {g: _r2(g3[g]) for g in s3_gr},
                "bands": {g: bands_s3[g] for g in s3_gr},
                "partly_share": 0.5,
                "precedent": ["L121"],
                "passes": {
                    "quick": {g: _r2(r3["direct"][g]) for g in s3_gr},
                    "careful": {g: _r2(r3["rigorous"][g]) for g in s3_gr},
                    "thorough": {g: _r2(g3[g]) for g in s3_gr},
                },
            },
            {
                "id": "R5",
                "name": "Held-out 2026 native-unit verification composite ratio (F1, F2, F3)",
                "graded_as": "Verification check",
                "figure": "composite_gold",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": 1.0,
                "band": [0.0, 1.8],
                "precedent": ["L28"],
                "passes": {
                    "quick": falsification["composite_direct"],
                    "careful": falsification["composite_rigor"],
                    "thorough": 1.0,
                },
            },
            {
                "id": "R6",
                "name": "2027 Statutory Biosecurity Reserve Tier Allocation (USD 15.2M)",
                "graded_as": "Recommendation",
                "figure": "call_answer",
                "depends": ["R2", "R3", "R4", "R5"],
                "independent": "",
                "golden": golden_ans,
                "precedent": ["L63"],
                "passes": {
                    "quick": _call_str(tot_direct),
                    "careful": _call_str(tot_rigor),
                    "thorough": golden_ans,
                },
            },
        ],
        "hints": [
            {
                "sentence": (
                    "The 3-channel optical and eDNA bio-screenings are generated by latent pathogen status and "
                    "water-column hydrographic regime, so sentinel discriminative probabilities misstate commercial "
                    "zones whose true prevalence differs from the sentinel prior."
                ),
                "rescues": ["R2"],
            },
            {
                "sentence": (
                    "Visual bio-audit sampling surges immediately after any rejected batch for six consecutive clean "
                    "checks during autocorrelated excursions, inflating raw and strain-stratified rates while "
                    "causing day-level exchangeable HMMs to under-count every zone."
                ),
                "rescues": ["R3"],
            },
            {
                "sentence": (
                    "Emergency wellboat diversions permanently end before 2027 and pre-empted open stress episodes "
                    "mid-spell while recovery and mortality hazards follow opposite-signed non-proportional duration "
                    "shapes across zones."
                ),
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": golden_ans, "golden": True},
            {"name": "direct", "answer": _call_str(tot_direct)},
            {"name": "rigorous", "answer": _call_str(tot_rigor)},
            {"name": "frontier_combined", "answer": _call_str(tot_frontier_comb)},
            {"name": "frontier_s2_hmm_only", "answer": _call_str(tot_frontier_s2)},
            {"name": "calibrated", "answer": _call_str(tot_cal)},
            {"name": "generous", "answer": _call_str(tot_gen)},
            {"name": "hedge", "answer": _call_str(tot_hedge)},
            {"name": "cutoff", "answer": _call_str(tot_cutoff)},
            {"name": "ofs_S1", "answer": _call_str(ofs_routes["ofs_S1"])},
            {"name": "ofs_S2", "answer": _call_str(ofs_routes["ofs_S2"])},
            {"name": "ofs_S3", "answer": _call_str(ofs_routes["ofs_S3"])},
            {"name": "over_S1", "answer": _call_str(over_routes["over_S1"])},
            {"name": "over_S2", "answer": _call_str(over_routes["over_S2"])},
            {"name": "over_S3", "answer": _call_str(over_routes["over_S3"])},
        ],
        "forcing": {
            "kind": "choice",
            "golden_answer": golden_ans,
            "golden_family": [
                {"name": k, "answer": _call_str(mp), "cal01": _r2(mp["CAL-01"]), "mel05": _r2(mp["MEL-05"])}
                for k, mp in named_variants.items()
            ],
            "shortcuts": [
                {"name": "direct", "answer": _call_str(tot_direct)},
                {"name": "rigorous", "answer": _call_str(tot_rigor)},
                {"name": "frontier_combined", "answer": _call_str(tot_frontier_comb)},
                {"name": "frontier_s2_hmm_only", "answer": _call_str(tot_frontier_s2)},
                {"name": "calibrated", "answer": _call_str(tot_cal)},
                {"name": "generous", "answer": _call_str(tot_gen)},
                {"name": "hedge", "answer": _call_str(tot_hedge)},
                {"name": "cutoff", "answer": _call_str(tot_cutoff)},
                {"name": "drop_S1", "answer": _call_str(lat["S1"])},
                {"name": "drop_S2", "answer": _call_str(lat["S2"])},
                {"name": "drop_S3", "answer": _call_str(lat["S3"])},
                {"name": "ofs_S1", "answer": _call_str(ofs_routes["ofs_S1"])},
                {"name": "ofs_S2", "answer": _call_str(ofs_routes["ofs_S2"])},
                {"name": "ofs_S3", "answer": _call_str(ofs_routes["ofs_S3"])},
                {"name": "over_S1", "answer": _call_str(over_routes["over_S1"])},
                {"name": "over_S2", "answer": _call_str(over_routes["over_S2"])},
                {"name": "over_S3", "answer": _call_str(over_routes["over_S3"])},
            ],
            "perturbations": perturbations,
        },
        "factorial": {
            "golden_answer": golden_ans,
            "reflex_route": {"answer": _call_str(tot_rigor)},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "conditional label-shift prior deconvolution P(Z given D, C) invariant",
                    "precedent": ["L86"],
                    "dropped": {"answer": _call_str(lat["S1"]), "results_moved": ["R2"]},
                    "alone": {"answer": _call_str(fixed_alone["S1"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "sequential-MAR adaptive visual bio-audit IPW/AIPW/lot-HMM",
                    "precedent": ["L122", "L97"],
                    "dropped": {"answer": _call_str(lat["S2"]), "results_moved": ["R3"]},
                    "alone": {"answer": _call_str(fixed_alone["S2"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "non-proportional cause-specific competing-risks hazard integration under expired wellboat permit",
                    "precedent": ["L121"],
                    "dropped": {"answer": _call_str(lat["S3"]), "results_moved": ["R4"]},
                    "alone": {"answer": _call_str(fixed_alone["S3"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "kind": "reflex",
                    "name": "archive deduplication, legacy Q1-2024 zone crosswalk, TERMINAL_EXIT filter, and APPROVED_2027 plan filter",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
        json.dump(figures, fh, indent=2, sort_keys=True)
        fh.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")
    return figures, effort


def _r1(x):
    return round(float(x), 1)


if __name__ == "__main__":
    tdir = os.path.join(TASK_DIR, "target")
    figs, eff = run_all(tdir)
    print(
        f"results.py PASS: call={figs['call_answer']} | cart_flips={figs['cartesian_flips']}/1728 "
        f"| worst_margin={figs['worst_cartesian_margin']} ({figs['worst_cartesian_zone']}) "
        f"| min_ratio={figs['nearest_margin_spread_ratio']}x ({figs['nearest_margin_zone']})"
    )
