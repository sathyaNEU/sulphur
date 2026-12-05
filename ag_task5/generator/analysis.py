"""Parse ag_task5/target/ strictly from shipped production files (D1..D6) and run all blind estimators, variants & shortcuts."""
import csv
import json
import os
import sys

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

GW_TO_IDX = {"GW-METRO-1": 0, "GW-REG-WEST": 1, "GW-REG-EAST": 2}
BACKWARD_PAIRS = {
    ("NIGHT_2200", "AFTERNOON_1400"),
    ("AFTERNOON_1400", "DAY_0600"),
    ("DAY_0600", "NIGHT_2200"),
}


def tier_label(rate):
    if rate >= C.TIER_LINES[1]:
        return "Console Split & Roster Redesign"
    if rate >= C.TIER_LINES[0]:
        return "Targeted Roster Stagger"
    return "Routine Monitoring"


def load_pack(target_dir):
    # 1. Crosswalk
    xwalk = {}
    with open(os.path.join(target_dir, "desk_code_crosswalk.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            xwalk[r["legacy_vline_code"]] = r["canonical_desk_id"]
            xwalk[r["canonical_desk_id"]] = r["canonical_desk_id"]

    # 2. D3: console_topology_amalgamations_2026.xlsx
    wb_top = openpyxl.load_workbook(os.path.join(target_dir, "console_topology_amalgamations_2026.xlsx"), data_only=True)
    gw_rules = {}
    for row in list(wb_top["Gateway_Routing"].iter_rows(values_only=True))[1:]:
        d, w0, w1, gname = row[0], int(row[1]), int(row[2]), row[3]
        gw_rules.setdefault(d, []).append((w0, w1, GW_TO_IDX[gname]))

    def _lookup_gw(desk, wk):
        for w0, w1, g_i in gw_rules[desk]:
            if w0 <= wk <= w1:
                return g_i
        raise KeyError((desk, wk))

    night_pairs = {}
    for row in list(wb_top["Night_Pairing_Blocks"].iter_rows(values_only=True))[1:]:
        bid, desks_str = row[0], row[3]
        night_pairs[bid] = tuple(desks_str.split(";"))

    night_trains = {}
    for row in list(wb_top["Night_Train_Volumes"].iter_rows(values_only=True))[1:]:
        bid, desk, mv = row[0], row[1], float(row[2])
        night_trains.setdefault(bid, {})[desk] = mv

    # 3. D6: timetable_2027_roster_plan.xlsx (retain APPROVED only!)
    wb_tt = openpyxl.load_workbook(os.path.join(target_dir, "timetable_2027_roster_plan.xlsx"), data_only=True)
    tt_approved = {}
    draft_excluded = 0
    for row in list(wb_tt["Timetable_2027_Roster"].iter_rows(values_only=True))[1:]:
        if row[2] != "APPROVED":
            draft_excluded += 1
            continue
        tt_approved[row[0]] = {
            "hours_2027_k": float(row[3]),
            "s1_alarms_per_1k": float(row[4]),
            "s2_partner": str(row[5]),
            "s2_night_trains_per_shift": float(row[6]),
            "s2_2027_blocks": int(row[7]),
            "s3_base_trans": float(row[8]),
            "s3_back_share_27": float(row[9]),
            "s3_swap_share_27": float(row[10]),
            "mean_shift_hr_27": float(row[11]),
        }

    # 4. D4: scada_gateway_diagnostics_2026.json (convert ms -> s!)
    diag_raw = json.load(open(os.path.join(target_dir, "scada_gateway_diagnostics_2026.json"), encoding="utf-8"))
    by_g = {0: [[], []], 1: [[], []], 2: [[], []]}
    ms_converted = 0
    for rec in diag_raw["diagnostics"]:
        g = GW_TO_IDX[rec["gateway_id"]]
        lat = float(rec["ping_latency"])
        if rec["latency_unit"] == "ms":
            lat /= 1000.0
            ms_converted += 1
        by_g[g][0].append(float(rec["burst_load_rho"]))
        by_g[g][1].append(lat)
    d4_gw = [{"gw": g, "rho": np.array(by_g[g][0]), "lat_obs": np.array(by_g[g][1])} for g in range(3)]

    # 5. D1: scada_alarm_acknowledgements_2026.csv
    s1_raw = {d: {"wks": [], "gw": [], "rho": [], "rec_ack": [], "is_sup": []} for d in C.DESKS}
    s1_legacy_rows = 0
    with open(os.path.join(target_dir, "scada_alarm_acknowledgements_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            raw_d = r["desk_code"]
            if raw_d.startswith("VL-"):
                s1_legacy_rows += 1
            d = xwalk[raw_d]
            wk = int(r["week_num"])
            s1_raw[d]["wks"].append(wk)
            s1_raw[d]["gw"].append(_lookup_gw(d, wk))
            s1_raw[d]["rho"].append(float(r["gateway_burst_load"]))
            s1_raw[d]["rec_ack"].append(float(r["recorded_ack_sec"]))
            s1_raw[d]["is_sup"].append(1 if r["ack_mode"] == "AUTO_SUPPRESS" else 0)
    s1_alarms = {
        d: {k: np.array(v, dtype=(int if k in ("wks", "gw", "is_sup") else float)) for k, v in s1_raw[d].items()}
        for d in C.DESKS
    }

    # 6. D5: locomotive_atp_triggers_2026.csv
    atp_pairs = []
    with open(os.path.join(target_dir, "locomotive_atp_triggers_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            atp_pairs.append({
                "desk": xwalk[r["desk_code"]],
                "gw": GW_TO_IDX[r["gateway_id"]],
                "rho": float(r["gateway_burst_load"]),
                "rec_ack": float(r["scada_recorded_ack_sec"]),
                "is_sup": 1 if r["ack_mode"] == "AUTO_SUPPRESS" else 0,
                "atp_human": float(r["atp_human_response_sec"]),
                "true_over15": 1 if r["atp_sla_breach"] == "Y" else 0,
            })

    # 7. D1-Night + D3: night_console_amalgamation_log_2026.csv
    night_shifts = []
    with open(os.path.join(target_dir, "night_console_amalgamation_log_2026.csv"), encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f)):
            bid = r["block_id"]
            grp = night_pairs[bid]
            tr = night_trains[bid]
            night_shifts.append({
                "shift_idx": i, "desks": grp, "trains": tr,
                "tot_trains": float(sum(tr.values())),
                "y_pool": int(r["console_overrun_count"]),
            })

    # 8. D2: roster_shift_chains_2026.csv
    s3_raw = {d: {"is_back": [], "is_swap": [], "shift_len_hr": [], "y_ov": []} for d in C.DESKS}
    s3_legacy_rows = 0
    with open(os.path.join(target_dir, "roster_shift_chains_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            raw_d = r["desk_code"]
            if raw_d.startswith("VL-"):
                s3_legacy_rows += 1
            d = xwalk[raw_d]
            is_b = 1 if (r["prev_shift_band"], r["curr_shift_band"]) in BACKWARD_PAIRS else 0
            is_sw = 1 if r["cover_type"] == "CROSS_DESK_SWAP" else 0
            s3_raw[d]["is_back"].append(is_b)
            s3_raw[d]["is_swap"].append(is_sw)
            s3_raw[d]["shift_len_hr"].append(float(r["shift_length_hr"]))
            s3_raw[d]["y_ov"].append(1 if r["handover_sla_breach"] == "Y" else 0)
    s3_shifts = {
        d: {k: np.array(v, dtype=(float if k == "shift_len_hr" else int)) for k, v in s3_raw[d].items()}
        for d in C.DESKS
    }

    pack_stats = {
        "scada_alarm_rows": sum(len(s1_alarms[d]["wks"]) for d in C.DESKS),
        "s1_legacy_rows": s1_legacy_rows,
        "roster_handover_rows": sum(len(s3_shifts[d]["y_ov"]) for d in C.DESKS),
        "s3_legacy_rows": s3_legacy_rows,
        "night_amalg_blocks": len(night_shifts),
        "gateway_ping_rows": sum(len(r["rho"]) for r in d4_gw),
        "ms_converted_pings": ms_converted,
        "atp_trigger_rows": len(atp_pairs),
        "draft_timetable_excluded": draft_excluded,
        "total_2027_hours_k": round(sum(tt_approved[d]["hours_2027_k"] for d in C.DESKS), 2),
        "geel_switch_week": next(w0 for w0, _, g in gw_rules["GEEL-COR"] if g == 0),
    }

    return {
        "d4_gw": d4_gw, "s1": s1_alarms, "atp": atp_pairs,
        "s2_night": night_shifts, "s3": s3_shifts,
        "timetable": tt_approved, "pack_stats": pack_stats,
    }


def run_from_pack(target_dir):
    data = load_pack(target_dir)
    c1_g, s1_p, f1_g = C.fit_s1_golden(data)
    c2_g, s2_p, f2_g = C.fit_s2_golden(data)
    c3_g, s3_p, f3_g = C.fit_s3_golden(data)
    gv, gf = C.assemble(c1_g, c2_g, c3_g)

    s1_sc = C.fit_s1_shortcuts(data)
    s2_sc = C.fit_s2_shortcuts(data)
    s3_sc = C.fit_s3_shortcuts(data)
    c1_dir, f1_dir = s1_sc["direct"]
    c1_flt, f1_flt = s1_sc["flat_mean_gw"]
    c1_ofs, f1_ofs = s1_sc["ofs_all_suppress"]
    c1_ovr, f1_ovr = s1_sc["over"]
    c2_dir, f2_dir = s2_sc["direct"]
    c2_eq, f2_eq = s2_sc["equal_split"]
    c2_ofs, f2_ofs = s2_sc["ofs_prop_trains"]
    c2_ovr, f2_ovr = s2_sc["over"]
    c3_dir, f3_dir = s3_sc["direct"]
    c3_hr, f3_hr = s3_sc["hours_only"]
    c3_ofs, f3_ofs = s3_sc["ofs_back_only"]
    c3_ovr, f3_ovr = s3_sc["over"]

    variants_dict, cart_env = C.run_variant_battery(data, return_cartesian=True)
    named_variants = [(k, v["vals"], v["figs"]) for k, v in variants_dict.items()]

    lattice_keys = [
        ("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]
    lattice_asm = {}
    for lk, l1, l2, l3 in lattice_keys:
        v, f = C.assemble(c1_flt if l1 else c1_g, c2_eq if l2 else c2_g, c3_hr if l3 else c3_g)
        lattice_asm[lk] = {"vals": v, "figs": f}

    def _pack_asm(a1, a2, a3):
        v, f = C.assemble(a1, a2, a3)
        return {"vals": v, "figs": f}

    def _fcomp(f1, f2, f3):
        return round(float(np.mean([f1 / f1_g, f2 / f2_g, f3 / f3_g])), 2)

    falsification = {
        "golden": {"f1_s": round(f1_g, 3), "f2_pool": round(f2_g, 3), "f3_pp": round(f3_g, 3), "composite": 1.00},
        "direct": {"f1_s": round(f1_dir, 3), "f2_pool": round(f2_dir, 3), "f3_pp": round(f3_dir, 3), "composite": _fcomp(f1_dir, f2_dir, f3_dir)},
        "rigorous": {"f1_s": round(f1_flt, 3), "f2_pool": round(f2_eq, 3), "f3_pp": round(f3_hr, 3), "composite": _fcomp(f1_flt, f2_eq, f3_hr)},
        "cutoff": {"f1_s": round(f1_dir, 3), "f2_pool": round(f2_dir, 3), "f3_pp": round(f3_dir, 3), "composite": _fcomp(f1_dir, f2_dir, f3_dir)},
        "over_all": {"f1_s": round(f1_ovr, 3), "f2_pool": round(f2_ovr, 3), "f3_pp": round(f3_ovr, 3), "composite": _fcomp(f1_ovr, f2_ovr, f3_ovr)},
    }

    hedge = _pack_asm(
        {d: 0.35 * c1_g[d] + 0.65 * c1_flt[d] for d in C.DESKS},
        {d: 0.35 * c2_g[d] + 0.65 * c2_eq[d] for d in C.DESKS},
        {d: 0.35 * c3_g[d] + 0.65 * c3_hr[d] for d in C.DESKS},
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
        "generous": _pack_asm(c1_ovr, c2_ovr, c3_ovr),
        "over_all": _pack_asm(c1_ovr, c2_ovr, c3_ovr),
        "cutoff": _pack_asm(c1_dir, c2_dir, c3_dir),
        "hedge": hedge,
        "over": {"S1": _pack_asm(c1_ovr, c2_g, c3_g), "S2": _pack_asm(c1_g, c2_ovr, c3_g), "S3": _pack_asm(c1_g, c2_g, c3_ovr)},
        "ofs": {"S1": _pack_asm(c1_ofs, c2_g, c3_g), "S2": _pack_asm(c1_g, c2_ofs, c3_g), "S3": _pack_asm(c1_g, c2_g, c3_ofs)},
        "falsification": falsification,
    }
