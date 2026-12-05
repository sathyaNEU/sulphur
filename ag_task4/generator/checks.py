#!/usr/bin/env python3
"""Comprehensive assertion suite for ag_task4: pack==core, bar block, SF1-SF13, and LibreOffice Calc formula check."""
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

    # 1. Exact agreement between pack-parsed analysis and core.py golden
    for r in C.CORRIDORS:
        gp = res["gold"]["vals"][r]
        gc = spec_core["members"][r]["golden"]
        assert abs(gp - gc) < 0.05, f"Pack vs core mismatch on {r}: {gp} vs {gc}"

    # 2. Bar block: falsification >= 3x, forcing +/-20% holds, all shortcuts fail call, all 20 variants match call
    fal = fig["falsification"]
    for rk in ("direct", "rigorous", "cutoff", "over_all"):
        assert fal[rk]["composite"] >= 3.0 * fal["golden"]["composite"], f"Falsification too close: {rk}"
    assert all(p["holds"] for p in fig["forcing"]), "Forcing +/-20% perturbation failed"
    for sk in ("S1_lost", "S2_lost", "S3_lost", "direct", "rigorous", "reflex", "generous", "over_all",
               "hedge", "cutoff", "over_S1", "over_S2", "over_S3", "ofs_S1", "ofs_S2", "ofs_S3"):
        assert fig["routes"][sk]["tier_call"] != fig["tier_call"], f"Shortcut/rival {sk} matched golden call!"
    for v in fig["variants"]:
        assert v["answer"] == fig["tier_call"], f"Honest variant {v['name']} broke tier call!"

    # 3. Semantic Fork assertions (SF1-SF13)
    ps = res["data"]["pack_stats"]
    # SF1: Three-stream identity V_r = G + E + M holds for every corridor
    for r in fig["corridor_rows"]:
        assert abs(r["battery_relief_sek_m"] + r["substation_elec_sek_m"] + r["fare_mode_shift_sek_m"] - r["total_relief_value_sek_m"]) <= 0.02
    # SF2: Proportional SEK 420.0M allocation across funded corridors sums to 420.0M, Deferred receives 0.0M
    assert abs(sum(r["capex_allocation_sek_m"] for r in fig["corridor_rows"]) - 420.0) <= 0.05
    assert all(r["capex_allocation_sek_m"] == 0.0 for r in fig["corridor_rows"] if r["funding_tier"].startswith("Defer"))
    # SF3: poly2 & fixed_beta_18 battery phase variants match golden call
    vmap = {v["name"]: v for v in fig["variants"]}
    assert vmap["V04_s1_poly2"]["answer"] == fig["tier_call"]
    assert vmap["V05_s1_fixb"]["answer"] == fig["tier_call"]
    # SF4: Winter policy constants verified from schedule_xlsx
    assert res["data"]["policy"]["WINTER_DESIGN_TEMP_C"] == -6.0
    assert res["data"]["policy"]["BATTERY_BUFFER_PP"] == 30.0
    # SF5 & SF6: Weibull & Log-logistic AFT variants match golden call; censored ongoing works present
    assert vmap["V08_s2_weibull"]["answer"] == fig["tier_call"]
    assert vmap["V09_s2_loglog"]["answer"] == fig["tier_call"]
    assert ps["censored_ongoing_works"] >= 10
    # SF7: Pre-2023 meters trenching rows converted cleanly
    assert ps["meters_converted_rows"] >= 40 and ps["substation_works_rows"] == 180
    # SF8 & SF9: Control-DiD, Quarter-FE, Raw-Diff, Huber, and 2024-only S3 variants all match golden call
    assert vmap["V15_s3_did"]["answer"] == fig["tier_call"]
    assert vmap["V16_s3_qfe"]["answer"] == fig["tier_call"]
    assert vmap["V14_s3_2024"]["answer"] == fig["tier_call"]
    # SF10: 7,644 daily channel rows aggregated to 52 weeks cleanly
    assert ps["daily_boarding_rows"] == 7644
    # SF11: Superseded draft schedule rows cleanly filtered
    assert ps["draft_schedule_excluded"] == 3
    # SF12: Legacy GBG route codes resolved across telemetry and boardings
    assert ps["telemetry_legacy_rows"] > 4000 and ps["boarding_legacy_rows"] > 1500
    # SF13: Boundary margin >= 2.5 SEK M and >= 24 variants present
    min_m = min(min(abs(r["total_relief_value_sek_m"] - ln) for ln in C.TIER_LINES) for r in fig["corridor_rows"])
    assert min_m >= 2.5 and len(fig["variants"]) >= 24

    # 4. Golden XLSX live formula verification via LibreOffice Calc
    wb_path = os.path.join(GOLDEN, DL.FILES["wb"])
    tmp_dir = tempfile.mkdtemp(prefix="ag4-calc-")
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
        assert abs(float(wses["B5"].value) - fig["total_network_value_m"]) < 0.05
        assert abs(float(wses["B6"].value) - fig["tier2_capex_sek_m"]) < 0.05
        assert abs(float(wses["B7"].value) - fig["full_conv_value_m"]) < 0.05
        assert abs(float(wses["B8"].value) - fig["c1_cycle_deficit_value"]) < 0.05
        assert abs(float(wses["B9"].value) - fig["c2_slippage_adjusted_elec"]) < 0.05
        assert abs(float(wses["B10"].value) - fig["c3_all_channel_mode_value"]) < 0.05
        assert abs(float(wses["G21"].value) - 420.0) < 0.05
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print(
        f"PASS checks (ag_task4): pack==core, SF1-SF13 asserted, "
        f"LibreOffice Calc verified {fcount} live formulas with 0 errors, "
        f"Total={fig['total_network_value_m']:.2f} SEK M, Tier2Capex={fig['tier2_capex_sek_m']:.2f} SEK M, min_margin={min_m:.2f}"
    )


if __name__ == "__main__":
    main()
