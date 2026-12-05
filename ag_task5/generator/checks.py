#!/usr/bin/env python3
"""Comprehensive assertion suite for ag_task5: pack==core, bar block, SF1-SF13, and LibreOffice Calc formula check."""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
sys.path.insert(0, HERE)
import analysis as AN  # noqa: E402
import core as C  # noqa: E402
import deliver as DL  # noqa: E402


def main():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    res = AN.run_from_pack(TARGET)
    spec_core, _ = C.build_spec()

    # 1. Exact agreement between pack-parsed analysis and core.py golden + timetable match
    tt = res["data"]["timetable"]
    for d in C.DESKS:
        gp = res["gold"]["vals"][d]
        gc = spec_core["members"][d]["golden"]
        assert abs(gp - gc) < 0.05, f"Pack vs core mismatch on {d}: {gp} vs {gc}"
        assert abs(tt[d]["hours_2027_k"] - C.DESK_PARAMS[d]["hours_2027_k"]) < 1e-6
        assert abs(tt[d]["s3_back_share_27"] - C.DESK_PARAMS[d]["s3_back_share_27"]) < 1e-6

    # 2. Bar block: falsification >= 3x, forcing +/-10% holds, all shortcuts fail call, all 22 variants match call
    fal = fig["falsification"]
    for rk in ("direct", "rigorous", "cutoff", "over_all"):
        assert fal[rk]["composite"] >= 3.0 * fal["golden"]["composite"], f"Falsification too close: {rk}"
    assert all(p["holds"] for p in fig["forcing"]), "Forcing +/-10% perturbation failed"
    for sk in ("S1_lost", "S2_lost", "S3_lost", "direct", "rigorous", "reflex", "generous", "over_all",
               "hedge", "cutoff", "over_S1", "over_S2", "over_S3", "ofs_S1", "ofs_S2", "ofs_S3"):
        assert fig["routes"][sk]["tier_call"] != fig["tier_call"], f"Shortcut/rival {sk} matched golden call!"
    for v in fig["variants"]:
        assert v["answer"] == fig["tier_call"], f"Honest variant {v['name']} broke tier call!"

    # 3. Semantic Fork assertions (SF1-SF13)
    ps = res["data"]["pack_stats"]
    # SF1 & SF2: Exact three-window conservation C1 + C2 + C3 == Total and annual overruns == Rate * Hours_k
    for r in fig["desk_rows"]:
        assert abs(r["steady_single_desk_rate"] + r["night_amalgamation_rate"] + r["handover_rotation_rate"] - r["total_overrun_rate_2027"]) <= 0.02
        assert abs(r["total_overrun_rate_2027"] * r["active_dispatch_hours_k"] - r["annual_overruns_2027"]) <= 0.25
    # SF3 & SF4: S1 gateway & censored tail variants match call
    vmap = {v["name"]: v for v in fig["variants"]}
    for vk in ("V02_s1_huber_gw", "V04_s1_poly2_gw", "V06_s1_loglog_tail", "V08_s1_atp_blend"):
        assert vmap[vk]["answer"] == fig["tier_call"]
    # SF5: Week-28 Geelong gateway cutover present
    assert ps["geel_switch_week"] == 28
    # SF6: S2 night amalgamation variants (including Shapley) match call
    for vk in ("V09_s2_negbin", "V10_s2_wls", "V11_s2_huber", "V14_s2_shapley"):
        assert vmap[vk]["answer"] == fig["tier_call"]
    # SF7 & SF8: S3 handover variants (probit, LPM, cloglog, nolen, pooled_fe, additive GLMs, Ridge) match call
    for vk in ("V15_s3_probit", "V16_s3_lpm", "V17_s3_cloglog", "V18_s3_nolen", "V19_s3_pooled_fe",
               "V20_s3_add_logit", "V21_s3_add_cloglog", "V22_s3_ridge"):
        assert vmap[vk]["answer"] == fig["tier_call"]
    # SF9 & SF10: Hours-weighted network rate & Split cohort summary
    tot_h = sum(r["active_dispatch_hours_k"] for r in fig["desk_rows"])
    tot_o = sum(r["annual_overruns_2027"] for r in fig["desk_rows"])
    assert abs(tot_o / tot_h - fig["network_overrun_rate"]) <= 0.03
    assert abs(tot_o - fig["total_network_annual_overruns"]) <= 0.6
    # SF11 & SF12: Draft rows excluded, legacy VL- rows resolved, ms pings converted
    assert ps["draft_timetable_excluded"] == 3
    assert ps["s1_legacy_rows"] > 5000 and ps["s3_legacy_rows"] > 3000
    assert ps["ms_converted_pings"] == 130
    assert ps["scada_alarm_rows"] == 28000 and ps["roster_handover_rows"] == 16800
    # SF13: Boundary margin >= 1.0 and 22 variants present
    min_m = min(min(abs(r["total_overrun_rate_2027"] - ln) for ln in C.TIER_LINES) for r in fig["desk_rows"])
    assert min_m >= 1.0 and len(fig["variants"]) >= 22

    # 4. Golden CSV matches figures.json exactly
    with open(os.path.join(GOLDEN, DL.FILES["csv"]), encoding="utf-8") as f:
        csv_rows = list(csv.DictReader(f))
    assert len(csv_rows) == 7
    for cr, fr in zip(csv_rows, fig["desk_rows"]):
        assert cr["desk_id"] == fr["desk_id"]
        assert abs(float(cr["total_overrun_rate_2027"]) - fr["total_overrun_rate_2027"]) < 1e-6
        assert cr["intervention_tier"] == fr["intervention_tier"]

    # 5. Golden XLSX live formula verification via LibreOffice Calc
    wb_path = os.path.join(GOLDEN, DL.FILES["wb"])
    tmp_dir = tempfile.mkdtemp(prefix="ag5-calc-")
    try:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp_dir, wb_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        recalc = os.path.join(tmp_dir, os.path.basename(wb_path))
        wb_e = openpyxl.load_workbook(recalc, data_only=True)
        wb_f = openpyxl.load_workbook(wb_path, data_only=False)
        bad = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:")
        fcount = 0
        for sname in wb_e.sheetnames:
            wse, wsf = wb_e[sname], wb_f[sname]
            for r_i, row in enumerate(wse.iter_rows(values_only=True), 1):
                for c_i, val in enumerate(row, 1):
                    fv = wsf.cell(row=r_i, column=c_i).value
                    if isinstance(fv, str) and fv.startswith("="):
                        fcount += 1
                    if isinstance(val, str) and any(tok in val for tok in bad):
                        raise AssertionError(f"Formula error {val!r} in {sname}!R{r_i}C{c_i}")
        assert fcount >= 75, f"Too few live formulas: {fcount}"
        wses = wb_e["Executive_Summary"]
        assert abs(float(wses["B5"].value) - fig["network_overrun_rate"]) < 0.05
        assert abs(float(wses["B6"].value) - fig["total_network_annual_overruns"]) < 0.6
        assert abs(float(wses["B7"].value) - fig["split_group_mean_rate"]) < 0.05
        assert abs(float(wses["B8"].value) - fig["split_group_annual_overruns"]) < 0.6
        assert abs(float(wses["B9"].value) - fig["c1_bendigo_single_desk_rate"]) < 0.05
        assert abs(float(wses["B10"].value) - fig["c2_ballarat_night_amalg_rate"]) < 0.05
        assert abs(float(wses["B11"].value) - fig["c3_gippsland_rotation_rate"]) < 0.05
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print(
        f"PASS checks (ag_task5): pack==core, SF1-SF13 asserted, CSV matched, "
        f"LibreOffice Calc verified {fcount} live formulas with 0 errors, "
        f"NetworkRate={fig['network_overrun_rate']:.2f}, TotalOverruns={fig['total_network_annual_overruns']:.1f}, min_margin={min_m:.2f}"
    )


if __name__ == "__main__":
    main()
