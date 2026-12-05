#!/usr/bin/env python3
"""Comprehensive assertion suite for ag_task6: pack==core, bar block, SF1-SF12, PPTX check, and LibreOffice Calc formula check."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

import openpyxl
from pptx import Presentation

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

    # 1. Exact agreement between pack-parsed analysis and core.py golden + gazetted schedule + 1:1 volume reconciliation
    sched = res["data"]["schedule"]
    for e in C.ESTATES:
        gp = res["gold"]["vals"][e]
        gc = spec_core["members"][e]["golden"]
        assert abs(gp - gc) < 0.05, f"Pack vs core mismatch on {e}: {gp} vs {gc}"
        assert sched[e]["n_tenants_2027"] == C.ESTATE_PARAMS[e]["n_tenants"]
        assert abs(sched[e]["sched_peak_curtail_rt"] - C.ESTATE_PARAMS[e]["sched_peak_curtail_rt"]) < 1e-6
        # Verify 1:1 chilled-water volume reconciliation between tenant meters and central plant dispatch!
        v_ten = float(res["data"]["s1"][e]["y_rt"][:, :26].sum() * 2.0)
        v_pl = float(res["data"]["s2"][e]["net_rt_day"].sum())
        assert abs(v_ten - v_pl) / v_ten < 0.005, f"Volume mismatch on {e}: {v_ten} vs {v_pl}"

    # 2. Bar block: falsification >= 3x, forcing +/-5% holds, all shortcuts fail call, all 22 variants match call, zero straddling bands
    fal = fig["falsification"]
    for rk in ("direct", "rigorous", "cutoff", "over_all"):
        assert fal[rk]["composite"] >= 3.0 * fal["golden"]["composite"], f"Falsification too close: {rk}"
    assert all(p["holds"] for p in fig["forcing"]), "Forcing +/-5% perturbation failed"
    for sk in ("S1_lost", "S2_lost", "S3_lost", "direct", "rigorous", "reflex", "generous", "over_all",
               "hedge", "cutoff", "over_S1", "over_S2", "over_S3", "ofs_S1", "ofs_S2", "ofs_S3"):
        assert fig["routes"][sk]["tier_call"] != fig["tier_call"], f"Shortcut/rival {sk} matched golden call!"
    for v in fig["variants"]:
        assert v["answer"] == fig["tier_call"], f"Honest variant {v['name']} broke rollout call!"
    # Verify NO estate honest band straddles 2.50 or 4.50!
    for r in fig["estate_rows"]:
        lo, hi = r["band_low_sgd_m"], r["band_high_sgd_m"]
        for ln in C.TIER_LINES:
            assert not (lo <= ln <= hi), f"Estate {r['estate_id']} band [{lo}, {hi}] straddles {ln}!"

    # 3. Semantic Fork assertions (SF1-SF12)
    ps = res["data"]["pack_stats"]
    # SF1 & SF2: Exact utility accounting identity Net = C1 - C2 + C3 & published tariffs
    for r in fig["estate_rows"]:
        assert abs(r["commodity_savings_sgd_m"] - r["bypass_penalty_sgd_m"] + r["peak_demand_savings_sgd_m"] - r["net_utility_savings_sgd_m"]) <= 0.02
    assert abs(sched["JURONG-W"]["tariff_rt_hr"] - C.TARIFF_RT_HR_SGD) < 1e-6
    assert abs(sched["JURONG-W"]["tariff_plant_kwh"] - C.TARIFF_PLANT_KWH_SGD) < 1e-6
    assert abs(sched["JURONG-W"]["tariff_peak_kw_mo"] - C.TARIFF_PEAK_KW_MO_SGD) < 1e-6
    # SF3: S1 IV variants hold exact call & strong JURONG-W first stage F > 25
    vmap = {v["name"]: v for v in fig["variants"]}
    for vk in ("V02_s1_nowb", "V04_s1_level_iv", "V05_s1_ratio_iv", "V06_s1_level_did"):
        assert vmap[vk]["answer"] == fig["tier_call"]
    assert fig["s1_params"]["JURONG-W"]["f_first"] >= 25.0
    # SF4: S2 bypass pressure curve variants (power/quad/Huber/soft_l1/insp_fe/quad_dp/plant_fe) hold exact call
    for vk in ("V07_s2_huber", "V08_s2_softl1", "V09_s2_quad_bp", "V10_s2_insp_fe", "V11_s2_quad_dp", "V12_s2_plant_fe", "V13_s2_plant_fe_quad"):
        assert vmap[vk]["answer"] == fig["tier_call"]
    # SF5: S3 coincident-peak daily/weekly/biweekly/fourier2/common_fe aligned variants hold exact call
    for vk in ("V14_s3_huber", "V17_s3_weekly", "V18_s3_biweekly", "V19_s3_fourier2", "V20_s3_common_fe"):
        assert vmap[vk]["answer"] == fig["tier_call"]
    # SF6: Full-dispatch loop pressure dp(1.0) exceeds cracking pressure on WOODL-IND & CHANG-BIZ, stays below on TUAS-STH
    dp_f = fig["s2_params"]["dp_full"]
    assert dp_f["WOODL-IND"] > 3.3 and dp_f["CHANG-BIZ"] > 3.3 and dp_f["TUAS-STH"] < 2.15
    # SF7: Physical peak reduction <= gross chiller specific power on all estates
    for e in C.ESTATES:
        p3 = fig["s3_params"][e]
        assert 0.55 <= p3["gross_kw_per_rt"] <= 0.72 and 0.0 < p3["net_kw_per_rt"] <= p3["gross_kw_per_rt"]
    # SF8: Baseline annual RT-hr evaluated on all active tenants matching gazetted tenants_2027
    assert ps["total_tenants_2027"] == ps["lottery_tenants"]
    # SF9 & SF10: Legacy SG- rows, MWh subbills converted, draft tariff rows excluded
    assert ps["meter_rows"] == ps["total_tenants_2027"] * 52
    assert ps["legacy_meter_rows"] == ps["total_tenants_2027"] * 26
    assert ps["plant_dispatch_rows"] == 2555 and ps["curtailment_rows"] == 2555
    assert ps["bypass_inspections"] == 1820
    assert ps["subbill_rows"] == 175 and ps["mwh_converted_rows"] == 16
    assert ps["draft_tariff_excluded"] == 3
    # SF11: Mixed DD/MM/YYYY and ISO date records parsed cleanly without day_idx helper columns
    assert len(res["data"]["wetbulb_wk"]) == 52
    # SF12: 22 variants present & wide boundary margin
    min_m = min(min(abs(r["net_utility_savings_sgd_m"] - ln) for ln in C.TIER_LINES) for r in fig["estate_rows"])
    assert min_m >= 0.55 and len(fig["variants"]) >= 22

    # 4. Golden PPTX deck check (5 slides, zero em/en dashes, key totals present)
    prs = Presentation(os.path.join(GOLDEN, DL.FILES["pptx"]))
    assert len(prs.slides) == 5, f"Expected 5 slides, got {len(prs.slides)}"
    all_txt = []
    for sl in prs.slides:
        for sh in sl.shapes:
            if sh.has_text_frame:
                all_txt.append(sh.text_frame.text)
            if sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        all_txt.append(cell.text)
    joined = "\n".join(all_txt)
    assert "\u2014" not in joined and "\u2013" not in joined, "Em/en dash found in PPTX!"
    assert f"{fig['portfolio_net_savings_m']:.2f}" in joined
    assert f"{fig['expansion_cohort_savings_m']:.2f}" in joined

    # 5. Golden XLSX live formula verification via LibreOffice Calc
    wb_path = os.path.join(GOLDEN, DL.FILES["wb"])
    tmp_dir = tempfile.mkdtemp(prefix="ag6-calc-")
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
        assert abs(float(wses["B5"].value) - fig["portfolio_net_savings_m"]) < 0.05
        assert abs(float(wses["B6"].value) - fig["expansion_cohort_savings_m"]) < 0.05
        assert abs(float(wses["B7"].value) - fig["pilot_cohort_savings_m"]) < 0.05
        assert abs(float(wses["B8"].value) - fig["c1_jurong_commodity_m"]) < 0.05
        assert abs(float(wses["B9"].value) - fig["c2_highpress_bypass_m"]) < 0.05
        assert abs(float(wses["B10"].value) - fig["c3_tampines_peak_m"]) < 0.05
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print(
        f"PASS checks (ag_task6): pack==core, 1:1 volume, 0 straddling bands, SF1-SF12 asserted, 5-slide PPTX clean, "
        f"LibreOffice Calc verified {fcount} live formulas with 0 errors, "
        f"Portfolio={fig['portfolio_net_savings_m']:.2f} SGD M, Expansion={fig['expansion_cohort_savings_m']:.2f} SGD M, min_margin={min_m:.2f}"
    )


if __name__ == "__main__":
    main()
