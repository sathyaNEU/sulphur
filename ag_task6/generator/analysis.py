"""Parse ag_task6/target/ strictly from shipped production files (D1..D6, real dates) and run all blind estimators, variants & shortcuts."""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

BASE_2026 = dt.date(2026, 1, 1)


def _parse_date(s):
    s = s.strip()
    if "/" in s:
        return dt.datetime.strptime(s, "%d/%m/%Y").date()
    return dt.datetime.strptime(s, "%Y-%m-%d").date()


def tier_label(val):
    if val >= C.TIER_LINES[1]:
        return "Full Estate Expansion"
    if val >= C.TIER_LINES[0]:
        return "Targeted Sub-Loop Pilot"
    return "Hold at Current Tariff"


def load_pack(target_dir):
    # 1. Crosswalk
    xwalk = {}
    with open(os.path.join(target_dir, "estate_code_crosswalk.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            xwalk[r["legacy_park_code"]] = r["canonical_estate_id"]
            xwalk[r["canonical_estate_id"]] = r["canonical_estate_id"]

    # 2. D6: sipa_2027_tariff_and_dr_schedule.xlsx (retain GAZETTED only)
    wb_t = openpyxl.load_workbook(os.path.join(target_dir, "sipa_2027_tariff_and_dr_schedule.xlsx"), data_only=True)
    sched = {}
    draft_excluded = 0
    for row in list(wb_t["Gazetted_2027_Schedule"].iter_rows(values_only=True))[1:]:
        if row[2] != "GAZETTED":
            draft_excluded += 1
            continue
        sched[row[0]] = {
            "n_tenants_2027": int(row[3]),
            "tariff_rt_hr": float(row[4]),
            "tariff_plant_kwh": float(row[5]),
            "tariff_peak_kw_mo": float(row[6]),
            "sched_peak_curtail_rt": float(row[7]),
        }

    # 3. D3: grant_lottery_enrolment_log_2026.csv
    ten_order = {e: [] for e in C.ESTATES}
    ten_z = {}
    ten_d = {}
    with open(os.path.join(target_dir, "grant_lottery_enrolment_log_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            e = xwalk[r["estate_id"]]
            tid = r["tenant_id"]
            ten_order[e].append(tid)
            ten_z[tid] = 1 if r["grant_queue_group"] == "PRIORITY_WAVE" else 0
            ten_d[tid] = 1 if r["valve_retrofit_installed"] == "Y" else 0

    # 4. D1: estate_chilled_water_meters_2025_2026.csv
    ten_idx = {e: {tid: i for i, tid in enumerate(ten_order[e])} for e in C.ESTATES}
    y_mats = {e: np.zeros((len(ten_order[e]), 52), dtype=float) for e in C.ESTATES}
    wb_wk = np.zeros(52, dtype=float)
    legacy_meter_rows = 0
    meter_rows = 0
    with open(os.path.join(target_dir, "estate_chilled_water_meters_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            meter_rows += 1
            raw_e = r["estate_code"]
            if raw_e.startswith("SG-"):
                legacy_meter_rows += 1
            e = xwalk[raw_e]
            wk = int(r["week_num"]) - 1
            ti = ten_idx[e][r["tenant_id"]]
            y_mats[e][ti, wk] = float(r["weekly_rt_hr"])
            wb_wk[wk] = float(r["weekly_wetbulb_c"])

    post_vec = (np.arange(52) >= 26).astype(float)
    s1_panel = {}
    for e in C.ESTATES:
        s1_panel[e] = {
            "z": np.array([ten_z[t] for t in ten_order[e]], dtype=int),
            "d": np.array([ten_d[t] for t in ten_order[e]], dtype=int),
            "y_rt": y_mats[e],
            "wetbulb": wb_wk,
            "post": post_vec,
        }

    # 5. D2: chiller_plant_daily_dispatch_2026.csv (parsed strictly from dispatch_date)
    s2_plant = {
        e: {k: np.zeros(365, dtype=float) for k in ("pen_day", "dp_day", "wb_day", "net_rt_day", "plant_kwh_day")}
        for e in C.ESTATES
    }
    plant_pk = {e: np.zeros(365, dtype=float) for e in C.ESTATES}
    plant_rows = 0
    with open(os.path.join(target_dir, "chiller_plant_daily_dispatch_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            plant_rows += 1
            e = xwalk[r["estate_id"]]
            j = (_parse_date(r["dispatch_date"]) - BASE_2026).days
            s2_plant[e]["pen_day"][j] = float(r["active_valve_dispatch_share"])
            s2_plant[e]["dp_day"][j] = float(r["loop_diff_pressure_bar"])
            s2_plant[e]["wb_day"][j] = float(r["ambient_wetbulb_c"])
            s2_plant[e]["net_rt_day"][j] = float(r["net_chilled_rt_hr"])
            s2_plant[e]["plant_kwh_day"][j] = float(r["plant_elec_kwh"])
            plant_pk[e][j] = float(r["chiller_feeder_peak_kw"])

    # 6. D4: loop_bypass_valve_inspections_2026.txt (parsed strictly from inspection_date)
    d4_bypass = []
    with open(os.path.join(target_dir, "loop_bypass_valve_inspections_2026.txt"), encoding="utf-8") as f:
        _ = f.readline()
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            j = (_parse_date(parts[1]) - BASE_2026).days
            d4_bypass.append({
                "estate": xwalk[parts[2]],
                "day": j,
                "pen": float(parts[3]),
                "dp_bar": float(parts[4]),
                "bypass_frac_obs": float(parts[5]),
            })

    # 7. D1-Daily: estate_curtailment_events_2026.csv (parsed strictly from event_date, mixed DD/MM/YYYY & ISO)
    curt_rt = {e: np.zeros(365, dtype=float) for e in C.ESTATES}
    curt_rows = 0
    with open(os.path.join(target_dir, "estate_curtailment_events_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            curt_rows += 1
            e = xwalk[r["estate_id"]]
            j = (_parse_date(r["event_date"]) - BASE_2026).days
            curt_rt[e][j] = float(r["peak_window_curtail_rt"])

    # 8. D5: tenant_electric_subbills_2026.csv (exact billing cycle dates; MWh -> kWh!)
    d5_by_e = {e: [] for e in C.ESTATES}
    mwh_converted = 0
    with open(os.path.join(target_dir, "tenant_electric_subbills_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            e = xwalk[r["estate_id"]]
            d0 = (_parse_date(r["cycle_start_date"]) - BASE_2026).days
            d1 = (_parse_date(r["cycle_end_date"]) - BASE_2026).days + 1
            val = float(r["backup_dx_elec"])
            if r["elec_unit"] == "MWh":
                val *= 1000.0
                mwh_converted += 1
            rt_sum = float(np.sum(curt_rt[e][d0:d1]))
            d5_by_e[e].append({
                "cycle_idx": int(r["cycle_num"]) - 1,
                "start_day": d0,
                "end_day": d1,
                "dx_kwh_14d": val,
                "curtail_rt_aligned_14d": rt_sum,
                "curtail_rthr_aligned_14d": float(C.EMA_PEAK_WINDOW_HR * rt_sum),
            })

    s3_async = {}
    for e in C.ESTATES:
        d5_by_e[e].sort(key=lambda x: x["cycle_idx"])
        curt_wk = np.array([float(np.sum(curt_rt[e][7 * w:7 * w + 7])) for w in range(52)])
        s3_async[e] = {
            "curtail_rt_day": curt_rt[e],
            "plant_peak_kw": plant_pk[e],
            "wb_day": s2_plant[e]["wb_day"],
            "curtail_rt_wk": curt_wk,
            "d5_cycles": d5_by_e[e],
        }

    pack_stats = {
        "meter_rows": meter_rows,
        "legacy_meter_rows": legacy_meter_rows,
        "plant_dispatch_rows": plant_rows,
        "curtailment_rows": curt_rows,
        "lottery_tenants": sum(len(ten_order[e]) for e in C.ESTATES),
        "bypass_inspections": len(d4_bypass),
        "subbill_rows": sum(len(d5_by_e[e]) for e in C.ESTATES),
        "mwh_converted_rows": mwh_converted,
        "draft_tariff_excluded": draft_excluded,
        "total_tenants_2027": sum(sched[e]["n_tenants_2027"] for e in C.ESTATES),
    }

    return {
        "wetbulb_wk": wb_wk,
        "s1": s1_panel,
        "s2": s2_plant,
        "d4_bypass": d4_bypass,
        "s3": s3_async,
        "schedule": sched,
        "pack_stats": pack_stats,
    }


def run_from_pack(target_dir):
    data = load_pack(target_dir)
    c1_g, s1_p, f1_g = C.fit_s1_golden(data)
    c2_g, s2_p, f2_g = C.fit_s2_golden(data)
    c3_g, s3_p, f3_g = C.fit_s3_golden(data, s1_p)
    gv, gf = C.assemble(c1_g, c2_g, c3_g)

    s1_sc = C.fit_s1_shortcuts(data)
    s2_sc = C.fit_s2_shortcuts(data)
    s3_sc = C.fit_s3_shortcuts(data)
    c1_dir, f1_dir = s1_sc["direct"]
    c1_itt, f1_itt = s1_sc["itt_unscaled"]
    c1_ofs, f1_ofs = s1_sc["ofs_pooled_iv"]
    c1_ovr, f1_ovr = s1_sc["over"]
    c2_dir, f2_dir = s2_sc["direct"]
    c2_flt, f2_flt = s2_sc["flat_loss"]
    c2_ovr, f2_ovr = s2_sc["over"]
    c3_dir, f3_dir = s3_sc["direct"]
    c3_rig, f3_rig = s3_sc["pooled_dx"]
    c3_ofs, f3_ofs = s3_sc["ofs_unaligned_estate"]
    c3_ovr, f3_ovr = s3_sc["over"]

    variants_dict, cart_env = C.run_variant_battery(data, return_cartesian=True)
    named_variants = [(k, v["vals"], v["figs"]) for k, v in variants_dict.items()]

    lattice_keys = [
        ("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]
    lattice_asm = {}
    for lk, l1, l2, l3 in lattice_keys:
        v, f = C.assemble(c1_itt if l1 else c1_g, c2_flt if l2 else c2_g, c3_rig if l3 else c3_g)
        lattice_asm[lk] = {"vals": v, "figs": f}

    def _pack_asm(a1, a2, a3):
        v, f = C.assemble(a1, a2, a3)
        return {"vals": v, "figs": f}

    def _fcomp(f1, f2, f3):
        return round(float(np.mean([f1 / f1_g, f2 / f2_g, f3 / f3_g])), 2)

    falsification = {
        "golden": {"f1_pp": round(f1_g, 3), "f2_cop": round(f2_g, 3), "f3_kwh": round(f3_g, 1), "composite": 1.00},
        "direct": {"f1_pp": round(f1_dir, 3), "f2_cop": round(f2_dir, 3), "f3_kwh": round(f3_dir, 1), "composite": _fcomp(f1_dir, f2_dir, f3_dir)},
        "rigorous": {"f1_pp": round(f1_itt, 3), "f2_cop": round(f2_flt, 3), "f3_kwh": round(f3_rig, 1), "composite": _fcomp(f1_itt, f2_flt, f3_rig)},
        "cutoff": {"f1_pp": round(f1_dir, 3), "f2_cop": round(f2_ovr, 3), "f3_kwh": round(f3_ovr, 1), "composite": _fcomp(f1_dir, f2_ovr, f3_ovr)},
        "over_all": {"f1_pp": round(f1_ovr, 3), "f2_cop": round(f2_ovr, 3), "f3_kwh": round(f3_ovr, 1), "composite": _fcomp(f1_ovr, f2_ovr, f3_ovr)},
    }

    hedge = _pack_asm(
        {e: 0.35 * c1_g[e] + 0.65 * c1_itt[e] for e in C.ESTATES},
        {e: 0.35 * c2_g[e] + 0.65 * c2_flt[e] for e in C.ESTATES},
        {e: 0.35 * c3_g[e] + 0.65 * c3_rig[e] for e in C.ESTATES},
    )

    return {
        "data": data,
        "c1_g": c1_g, "c2_g": c2_g, "c3_g": c3_g,
        "s1_p": s1_p, "s2_p": s2_p, "s3_p": s3_p,
        "gold": {"vals": gv, "figs": gf},
        "named_variants": named_variants,
        "env_variants": cart_env,
        "lattice_asm": lattice_asm,
        "direct": _pack_asm(c1_dir, c2_dir, c3_dir),
        "rigorous": lattice_asm["S1+S2+S3"],
        "generous": _pack_asm(c1_ovr, c2_dir, c3_dir),
        "over_all": _pack_asm(c1_ovr, c2_ovr, c3_ovr),
        "cutoff": _pack_asm(c1_dir, c2_ovr, c3_ovr),
        "hedge": hedge,
        "over": {"S1": _pack_asm(c1_ovr, c2_g, c3_g), "S2": _pack_asm(c1_g, c2_ovr, c3_g), "S3": _pack_asm(c1_g, c2_g, c3_ovr)},
        "ofs": {"S1": _pack_asm(c1_ofs, c2_g, c3_g), "S2": _pack_asm(c1_g, c2_flt, c3_g), "S3": _pack_asm(c1_g, c2_g, c3_ofs)},
        "falsification": falsification,
    }
