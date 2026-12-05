"""Load and analyze ag_task4/target/ strictly from raw files on disk (zero access to core.simulate_world).

Resolves all Layer 1 municipal transit engineering processes:
- Mixed European DD.MM.YYYY and Swedish ISO YYYY-MM-DD dates
- Legacy Gothenburg route codes (GBG-11..GBG-77) via corridor_code_crosswalk.csv
- Pre-2023 substation trenching lengths in meters -> kilometers (/1,000)
- Superseded draft 2027 schedule revisions (schedule_status == APPROVED)
- Daily channel boarding aggregation to 52 corridor-weeks
"""
import csv
import datetime as dt
import os

import numpy as np
import openpyxl

import core as C
import pack as PK


def _parse_date(s):
    s = s.strip()
    if "." in s:
        d, m, y = s.split(".")
        return dt.date(int(y), int(m), int(d))
    return dt.date.fromisoformat(s)


def _flag(v):
    return 1 if str(v).strip().upper() in ("Y", "YES", "1", "TRUE") else 0


def load_pack(target_dir):
    F = PK.FILES

    # 1. corridor_code_crosswalk.csv
    code_to_r = {}
    cycle_min_map = {}
    grade_map = {}
    with open(os.path.join(target_dir, F["xwalk"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["status"].strip() != "ACTIVE":
                continue
            cid = r["corridor_id"].strip()
            code_to_r[cid] = cid
            code_to_r[r["legacy_route_code"].strip()] = cid
            cycle_min_map[cid] = float(r["cycle_duration_min"])
            grade_map[cid] = float(r["route_grade_pct"])

    # 2. capital_works_schedule_2027.xlsx (APPROVED only)
    wb = openpyxl.load_workbook(os.path.join(target_dir, F["schedule_xlsx"]), data_only=True)
    sched = {}
    n_draft_sched = 0
    for row in list(wb["Corridor_Schedule_2027"].iter_rows(values_only=True))[1:]:
        status = str(row[13]).strip()
        if status != "APPROVED":
            n_draft_sched += 1
            continue
        cid = str(row[0]).strip()
        sched[cid] = {
            "corridor_name": str(row[1]).strip(),
            "cycle_min": float(row[2]),
            "grade_pct": float(row[3]),
            "load_ton": float(row[4]),
            "swap_val_per_pp": float(row[5]),
            "plan_month": float(row[6]),
            "trench_km": float(row[7]),
            "heritage": _flag(row[8]),
            "hi_kv": _flag(row[9]),
            "queue_depth": int(row[10]),
            "full_yr_elec_m": float(row[11]),
            "annual_mode_rev_m": float(row[12]),
        }
    pol = {str(row[0]).strip(): float(row[2]) for row in list(wb["Allocation_Policy_2027"].iter_rows(values_only=True))[1:]}

    # 3. fleet_battery_telemetry_2026.csv (25,200 clock-hour polls)
    s1_raw = {r: {"phi": [], "temp_c": [], "load_t": [], "soc_obs": []} for r in C.CORRIDORS}
    n_tel = 0
    n_tel_legacy = 0
    with open(os.path.join(target_dir, F["telemetry"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_tel += 1
            raw_c = r["corridor_code"].strip()
            cid = code_to_r[raw_c]
            if raw_c != cid:
                n_tel_legacy += 1
            phi_v = float(r["cycle_elapsed_min"]) / sched[cid]["cycle_min"]
            s1_raw[cid]["phi"].append(phi_v)
            s1_raw[cid]["temp_c"].append(float(r["ambient_temp_c"]))
            s1_raw[cid]["load_t"].append(float(r["payload_tons"]))
            s1_raw[cid]["soc_obs"].append(float(r["soc_observed_pct"]))
    s1_polls = {
        r: {k: np.array(v, dtype=float) for k, v in s1_raw[r].items()}
        for r in C.CORRIDORS
    }

    # 4. municipal_substation_works_2021_2026.csv (convert meters -> km via /1000)
    t_km, herit, hi_kv, qdep, obs_s, comp, vint = [], [], [], [], [], [], []
    n_works = 0
    n_meters_conv = 0
    n_censored = 0
    with open(os.path.join(target_dir, F["works"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_works += 1
            tl = float(r["trenching_length"])
            if r["trenching_unit"].strip() == "meters":
                tl /= 1000.0
                n_meters_conv += 1
            cflag = _flag(r["completed_flag"])
            if cflag == 0:
                n_censored += 1
            t_km.append(tl)
            herit.append(_flag(r["heritage_permit_flag"]))
            hi_kv.append(_flag(r["high_voltage_tier_flag"]))
            qdep.append(int(r["utility_queue_depth"]))
            obs_s.append(float(r["observed_slippage_months"]))
            comp.append(cflag)
            vint.append(int(r["vintage_year"]))
    s2_log = {
        "trench_km": np.array(t_km, dtype=float),
        "heritage": np.array(herit, dtype=int),
        "hi_kv": np.array(hi_kv, dtype=int),
        "queue_depth": np.array(qdep, dtype=int),
        "obs_slip": np.array(obs_s, dtype=float),
        "completed": np.array(comp, dtype=int),
        "vintage_year": np.array(vint, dtype=int),
    }

    # 5. daily_fare_channel_boardings_2026.csv -> aggregate to 52 weeks x 3 channels per corridor
    ch_idx = {ch: i for i, ch in enumerate(C.CHANNELS)}
    ch_b = {r: np.zeros((52, 3), dtype=float) for r in C.CORRIDORS}
    pil_on = {r: np.zeros(52, dtype=int) for r in C.CORRIDORS}
    n_brd_rows = 0
    n_brd_legacy = 0
    with open(os.path.join(target_dir, F["boardings"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_brd_rows += 1
            raw_c = r["corridor_code"].strip()
            cid = code_to_r[raw_c]
            if raw_c != cid:
                n_brd_legacy += 1
            wi = int(r["week_index"]) - 1
            ki = ch_idx[r["payment_channel"].strip()]
            ch_b[cid][wi, ki] += float(r["boardings"])
            pil_on[cid][wi] = _flag(r["pilot_active_flag"])

    s3_pilot = {
        r: {
            "pilot_on": pil_on[r],
            "ch_board": ch_b[r],
            "tot_board": ch_b[r].sum(axis=1),
        }
        for r in C.CORRIDORS
    }

    # 6. regional_tariff_adjustments_2024_2025.csv
    s3_tariff = []
    with open(os.path.join(target_dir, F["tariffs"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ev = r["effective_quarter"].strip()
            s3_tariff.append({
                "corridor": r["corridor_id"].strip(),
                "event": ev,
                "channel": ch_idx[r["payment_channel"].strip()],
                "dlog_p": float(r["log_fare_change"]),
                "dlog_q": float(r["log_boardings_change"]),
                "is_2025": ev.startswith("2025"),
            })

    return {
        "s1": s1_polls,
        "s2": s2_log,
        "s3_pilot": s3_pilot,
        "s3_tariff": s3_tariff,
        "sched": sched,
        "policy": pol,
        "pack_stats": {
            "telemetry_polls": n_tel,
            "telemetry_legacy_rows": n_tel_legacy,
            "substation_works_rows": n_works,
            "meters_converted_rows": n_meters_conv,
            "censored_ongoing_works": n_censored,
            "daily_boarding_rows": n_brd_rows,
            "boarding_legacy_rows": n_brd_legacy,
            "tariff_event_rows": len(s3_tariff),
            "draft_schedule_excluded": n_draft_sched,
        },
    }


def tier_label(val, lines=(25.0, 42.0)):
    if val >= lines[1]:
        return "Full Depot & E-Bus Conversion"
    if val >= lines[0]:
        return "Standard E-Bus Fleet Upgrade"
    return "Defer to 2028"


def run_from_pack(target_dir):
    data = load_pack(target_dir)
    pol = data["policy"]
    assert abs(pol["CAPITAL_ENVELOPE_SEK_M"] - C.BUDGET_SEK_M) < 1e-6
    assert abs(pol["TIER_FULL_CONV_MIN"] - C.TIER_LINES[1]) < 1e-6
    assert abs(pol["TIER_STD_UPGRADE_MIN"] - C.TIER_LINES[0]) < 1e-6

    g_g, s1_par, f1_g = C.fit_s1_golden(data)
    e_g, s2_par, f2_g = C.fit_s2_golden(data)
    m_g, s3_par, f3_g = C.fit_s3_golden(data)
    gold_vals, gold_figs = C.combine_eval(g_g, e_g, m_g)

    s1_sc = C.fit_s1_shortcuts(data)
    s2_sc = C.fit_s2_shortcuts(data)
    s3_sc = C.fit_s3_shortcuts(data)

    g_dir, f1_dir = s1_sc["direct"]
    g_std, f1_std = s1_sc["phase_avg_ols"]
    g_ofs, f1_ofs = s1_sc["ofs_linear_phase"]
    g_ovr, f1_ovr = s1_sc["over"]

    e_sched, f2_sched = s2_sc["schedule"]
    e_pool, f2_pool = s2_sc["pooled_mean"]
    e_ovr, f2_ovr = s2_sc["over"]

    m_did, f3_did = s3_sc["pilot_total_did"]
    m_ofs, f3_ofs = s3_sc["ofs_flat_grossup"]
    m_ovr, f3_ovr = s3_sc["over"]

    variants_dict, env_variants = C.run_variant_battery(data, return_cartesian=True)
    named_variants = [(k, v["vals"], v["figs"]) for k, v in variants_dict.items()]

    lattice_keys = [
        ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]
    lattice_asm = {}
    for lk, l1, l2, l3 in lattice_keys:
        v, f = C.combine_eval(g_std if l1 else g_g, e_sched if l2 else e_g, m_did if l3 else m_g)
        lattice_asm[lk] = {"vals": v, "figs": f}

    direct_v, direct_f = C.combine_eval(g_dir, e_sched, m_did)
    rigorous_v, rigorous_f = C.combine_eval(g_std, e_pool, m_did)
    generous_v, generous_f = C.combine_eval(g_ovr, e_sched, m_ovr)
    cutoff_v, cutoff_f = C.combine_eval(g_dir, e_ovr, m_did)
    over_all_v, over_all_f = C.combine_eval(g_ovr, e_ovr, m_ovr)

    ge_h = {r: 0.35 * g_g[r] + 0.65 * g_std[r] for r in C.CORRIDORS}
    ee_h = {r: 0.35 * e_g[r] + 0.65 * e_sched[r] for r in C.CORRIDORS}
    me_h = {r: 0.35 * m_g[r] + 0.65 * m_did[r] for r in C.CORRIDORS}
    hedge_v, hedge_f = C.combine_eval(ge_h, ee_h, me_h)

    over = {
        "S1": dict(zip(("vals", "figs"), C.combine_eval(g_ovr, e_g, m_g))),
        "S2": dict(zip(("vals", "figs"), C.combine_eval(g_g, e_ovr, m_g))),
        "S3": dict(zip(("vals", "figs"), C.combine_eval(g_g, e_g, m_ovr))),
    }
    ofs = {
        "S1": dict(zip(("vals", "figs"), C.combine_eval(g_ofs, e_g, m_g))),
        "S2": dict(zip(("vals", "figs"), C.combine_eval(g_g, e_pool, m_g))),
        "S3": dict(zip(("vals", "figs"), C.combine_eval(g_g, e_g, m_ofs))),
    }

    def _fal(f1, f2, f3):
        return float((f1 / f1_g + f2 / f2_g + f3 / f3_g) / 3.0)

    falsification = {
        "golden": {"composite": 1.0, "f1_pp": f1_g, "f2_mo": f2_g, "f3_dlogq": f3_g},
        "direct": {"composite": _fal(f1_dir, f2_sched, f3_did), "f1_pp": f1_dir, "f2_mo": f2_sched, "f3_dlogq": f3_did},
        "rigorous": {"composite": _fal(f1_std, f2_pool, f3_did), "f1_pp": f1_std, "f2_mo": f2_pool, "f3_dlogq": f3_did},
        "cutoff": {"composite": _fal(f1_dir, f2_ovr, f3_did), "f1_pp": f1_dir, "f2_mo": f2_ovr, "f3_dlogq": f3_did},
        "over_all": {"composite": _fal(f1_ovr, f2_ovr, f3_ovr), "f1_pp": f1_ovr, "f2_mo": f2_ovr, "f3_dlogq": f3_ovr},
    }

    return {
        "data": data,
        "g_g": g_g, "e_g": e_g, "m_g": m_g,
        "s1_par": s1_par, "s2_par": s2_par, "s3_par": s3_par,
        "gold": {"vals": gold_vals, "figs": gold_figs},
        "direct": {"vals": direct_v, "figs": direct_f},
        "rigorous": {"vals": rigorous_v, "figs": rigorous_f},
        "generous": {"vals": generous_v, "figs": generous_f},
        "cutoff": {"vals": cutoff_v, "figs": cutoff_f},
        "over_all": {"vals": over_all_v, "figs": over_all_f},
        "hedge": {"vals": hedge_v, "figs": hedge_f},
        "lattice_asm": lattice_asm,
        "over": over,
        "ofs": ofs,
        "named_variants": named_variants,
        "env_variants": env_variants,
        "falsification": falsification,
    }
