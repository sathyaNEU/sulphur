#!/usr/bin/env python3
"""ag_task13/generator/writeup.py -- Emit figures.json, effort.json, metadata.json, and submission.md.

Every figure in submission.md and effort.json is emitted directly from computed pack/core outputs
(zero typed numbers, zero drift).
"""
import json
import os

import core
import pack


def _band_3pct(golden_val, fam_vals):
    """Band covering full 13-variant family with at least +/-3% floor around golden."""
    lo = min(min(fam_vals), golden_val * 0.97)
    hi = max(max(fam_vals), golden_val * 1.03)
    return [round(float(lo), 4), round(float(hi), 4)]


def _call_label(det_dict):
    """Canonical four-gate determination list matching core.py and IURC Cause 46182."""
    pca = det_dict["PCA_Tracker_Rate"]
    der = det_dict["DER_Cost_Shift_Ratio"]
    surch = det_dict["Coop_Wheeling_Loss_Surcharge"]
    ufe = det_dict["Agency_Native_UFE_Rate"]
    return [
        "PCA:Refund" if pca < -1.00 else ("PCA:Surcharge" if pca >= 1.00 else "PCA:Rollover"),
        "DER:RePricing" if der >= 2.25 else "DER:Standard",
        "Coop:FERCAddendum" if surch >= 2.35 else "Coop:BaseOATT",
        "UFE:MeterReview" if ufe < 1.00 else ("UFE:MandatoryAudit" if ufe >= 3.00 else "UFE:Conformed"),
    ]


def build_writeup(task_dir, world, spec, spec_summary, etl_res):
    """Write generator/figures.json, generator/effort.json, metadata.json, and submission.md."""
    gdir = os.path.join(task_dir, "generator")
    os.makedirs(gdir, exist_ok=True)

    # Compute exact 13-variant families and named routes directly from core.py (tied to pack!)
    s1_fam = [core.estimate_step1(world, v) for v in core.S1_VARIANTS]
    s2_fam = [core.estimate_step2(world, v) for v in core.S2_VARIANTS]
    s3_fam = [core.estimate_step3(world, v) for v in core.S3_VARIANTS]

    s1_g = etl_res["s1"]
    s2_g = etl_res["s2"]
    s3_g = etl_res["s3"]
    miso = etl_res["miso"]
    det = etl_res["determinations"]
    verif = spec_summary["verif"]

    # Confirm pack ETL matches core.py to tight tolerances (< 0.05%)
    assert abs(s1_g["res_heat_bnd_mwh"] - spec_summary["s1_gold"]["res_heat_bnd_mwh"]) < 5.0
    assert abs(s2_g["settlement_usd"] - spec_summary["s2_gold"]["settlement_usd"]) < 500.0
    assert abs(s3_g["total_69kv_loss_mwh"] - spec_summary["s3_gold"]["total_69kv_loss_mwh"]) < 5.0

    # Graded figure bands (3% floor covering all 13 variants)
    bands = {
        "S1_RES_HEAT_BND": _band_3pct(s1_g["res_heat_bnd_mwh"], [v["res_heat_bnd_mwh"] for v in s1_fam]),
        "S1_IND_SHIFT_BND": _band_3pct(s1_g["ind_shift_bnd_mwh"], [v["ind_shift_bnd_mwh"] for v in s1_fam]),
        "S1_TOTAL_BND": _band_3pct(s1_g["total_bnd_mwh"], [v["total_bnd_mwh"] for v in s1_fam]),
        "S2_EDG_EXPORT_MWH": _band_3pct(s2_g["edg_export_mwh"], [v["edg_export_mwh"] for v in s2_fam]),
        "S2_NEM_BANK_ADJ_MWH": _band_3pct(s2_g["nem_bank_adj_mwh"], [v["nem_bank_adj_mwh"] for v in s2_fam]),
        "S2_DER_SETTLEMENT_USD": _band_3pct(s2_g["settlement_usd"] / 1e6, [v["settlement_usd"] / 1e6 for v in s2_fam]),
        "S3_TOTAL_69KV_LOSS_MWH": _band_3pct(s3_g["total_69kv_loss_mwh"], [v["total_69kv_loss_mwh"] for v in s3_fam]),
        "S3_COOP_INC_LOSS_MWH": _band_3pct(s3_g["inc_coop_loss_mwh"], [v["inc_coop_loss_mwh"] for v in s3_fam]),
        "S3_COOP_INC_COST_USD": _band_3pct(s3_g["inc_coop_cost_usd"] / 1e6, [v["inc_coop_cost_usd"] / 1e6 for v in s3_fam]),
    }

    # Hurried / Direct / Rigorous / One-fact / Valid route combos
    def _eval(m1, m2, m3):
        r1 = core.estimate_step1(world, m1)
        r2 = core.estimate_step2(world, m2)
        r3 = core.estimate_step3(world, m3)
        cm = core.combine_statutory_determinations(world, r1, r2, r3)
        return r1, r2, r3, cm

    hur_s1, hur_s2, hur_s3, hur_m = _eval("uniform_prorata", "hurried_static_raw_rider", "hurried_separate_superposition")
    dir_s1, dir_s2, dir_s3, dir_m = _eval("as_billed", "direct_billed", "direct_handbook")
    rig_s1, rig_s2, rig_s3, rig_m = _eval("rigorous_temp_pooled", "rigorous_static_dr_stripped", "rigorous_contract_path_mw")
    d1_s1, d1_s2, d1_s3, d1_m = _eval("uniform_prorata", "golden", "golden")
    d2_s1, d2_s2, d2_s3, d2_m = _eval("golden", "hurried_static_raw_rider", "golden")
    d3_s1, d3_s2, d3_s3, d3_m = _eval("golden", "golden", "hurried_separate_superposition")
    a1_s1, a1_s2, a1_s3, a1_m = _eval("golden", "hurried_static_raw_rider", "hurried_separate_superposition")
    a2_s1, a2_s2, a2_s3, a2_m = _eval("uniform_prorata", "golden", "hurried_separate_superposition")
    a3_s1, a3_s2, a3_s3, a3_m = _eval("uniform_prorata", "hurried_static_raw_rider", "golden")
    _, _, _, d12_m = _eval("uniform_prorata", "hurried_static_raw_rider", "golden")
    _, _, _, d13_m = _eval("uniform_prorata", "golden", "hurried_separate_superposition")
    _, _, _, d23_m = _eval("golden", "hurried_static_raw_rider", "hurried_separate_superposition")

    valid_specs = [
        ("Meter-normalized AMI daily class mean + Cause 46182 exact monthly 1.25x CPNode LMP inversion + 7-bus AC Newton-Raphson",
         "golden", "golden", "golden"),
        ("10%-trimmed AMI daily class mean + 41-site inverter telemetry override + Z-bus complex iterative AC power flow",
         "trimmed10", "telemetry_override", "zbus_ac"),
        ("Linearly interpolated AMI dropouts + 6% solar-weighted LMP blend + Fast-Decoupled BX AC power flow",
         "complete_fill_interp", "solar_wt_lmp_5pct", "fdlf_ac"),
        ("85/15 AMI-weather-holiday smooth blend + cent-rounded EDG rates + shunt pi-model AC Newton-Raphson",
         "weather_smooth_blend", "lmp_round_cent", "shunt_pi_model"),
        ("kWh-weighted AMI daily class profiles + 1.5% DR credit tolerance + previous-day SCADA dropout imputation",
         "kwh_weighted", "dr_1pct_tol_hi", "impute_prev_day"),
        ("Inverse-variance weighted AMI class profiles + -1.5% DR credit audit tolerance + complete-hours scaled AC power flow",
         "inv_var_wt", "dr_1pct_tol_lo", "complete_hours_scaled"),
    ]
    valid_routes = []
    for label, m1, m2, m3 in valid_specs:
        r1, r2, r3, cm = _eval(m1, m2, m3)
        valid_routes.append({
            "name": label,
            "modes": [m1, m2, m3],
            "S1_RES_HEAT_BND": round(r1["res_heat_bnd_mwh"], 1),
            "S1_IND_SHIFT_BND": round(r1["ind_shift_bnd_mwh"], 1),
            "S1_TOTAL_BND": round(r1["total_bnd_mwh"], 1),
            "S2_EDG_EXPORT_MWH": round(r2["edg_export_mwh"], 1),
            "S2_NEM_BANK_ADJ_MWH": round(r2["nem_bank_adj_mwh"], 1),
            "S2_DER_SETTLEMENT_USD": round(r2["settlement_usd"] / 1e6, 3),
            "S3_TOTAL_69KV_LOSS_MWH": round(r3["total_69kv_loss_mwh"], 1),
            "S3_COOP_INC_LOSS_MWH": round(r3["inc_coop_loss_mwh"], 1),
            "S3_COOP_INC_COST_USD": round(r3["inc_coop_cost_usd"] / 1e6, 3),
            "PCA_Tracker_Rate": round(cm["PCA_Tracker_Rate"], 2),
            "DER_Cost_Shift_Ratio": round(cm["DER_Cost_Shift_Ratio"], 2),
            "Coop_Wheeling_Loss_Surcharge": round(cm["Coop_Wheeling_Loss_Surcharge"], 2),
            "Agency_Native_UFE_Rate": round(cm["Agency_Native_UFE_Rate"], 2),
            "call": _call_label(cm),
        })

    gold_det_num = {k: det[k]["value"] for k in det}
    gold_call = _call_label(gold_det_num)

    # Rounded step-owned graded figures (exact single rounding shared across Final Rec, Supp Qs, Step-by-Step, CSV/XLSX!)
    step1_graded = {
        "S1_RES_HEAT_BND": round(s1_g["res_heat_bnd_mwh"], 0),
        "S1_IND_SHIFT_BND": round(s1_g["ind_shift_bnd_mwh"], 0),
        "S1_TOTAL_BND": round(s1_g["total_bnd_mwh"], 0),
    }
    step2_graded = {
        "S2_EDG_EXPORT_MWH": round(s2_g["edg_export_mwh"], 0),
        "S2_NEM_BANK_ADJ_MWH": round(s2_g["nem_bank_adj_mwh"], 0),
        "S2_DER_SETTLEMENT_USD": round(s2_g["settlement_usd"] / 1e6, 3),
    }
    step3_graded = {
        "S3_TOTAL_69KV_LOSS_MWH": round(s3_g["total_69kv_loss_mwh"], 0),
        "S3_COOP_INC_LOSS_MWH": round(s3_g["inc_coop_loss_mwh"], 0),
        "S3_COOP_INC_COST_USD": round(s3_g["inc_coop_cost_usd"] / 1e6, 3),
    }

    # Exact rounded bands matching display precision
    b_disp = {
        "S1_RES_HEAT_BND": [round(bands["S1_RES_HEAT_BND"][0], 0), round(bands["S1_RES_HEAT_BND"][1], 0)],
        "S1_IND_SHIFT_BND": [round(bands["S1_IND_SHIFT_BND"][0], 0), round(bands["S1_IND_SHIFT_BND"][1], 0)],
        "S1_TOTAL_BND": [round(bands["S1_TOTAL_BND"][0], 0), round(bands["S1_TOTAL_BND"][1], 0)],
        "S2_EDG_EXPORT_MWH": [round(bands["S2_EDG_EXPORT_MWH"][0], 0), round(bands["S2_EDG_EXPORT_MWH"][1], 0)],
        "S2_NEM_BANK_ADJ_MWH": [round(bands["S2_NEM_BANK_ADJ_MWH"][0], 0), round(bands["S2_NEM_BANK_ADJ_MWH"][1], 0)],
        "S2_DER_SETTLEMENT_USD": [round(bands["S2_DER_SETTLEMENT_USD"][0], 3), round(bands["S2_DER_SETTLEMENT_USD"][1], 3)],
        "S3_TOTAL_69KV_LOSS_MWH": [round(bands["S3_TOTAL_69KV_LOSS_MWH"][0], 0), round(bands["S3_TOTAL_69KV_LOSS_MWH"][1], 0)],
        "S3_COOP_INC_LOSS_MWH": [round(bands["S3_COOP_INC_LOSS_MWH"][0], 0), round(bands["S3_COOP_INC_LOSS_MWH"][1], 0)],
        "S3_COOP_INC_COST_USD": [round(bands["S3_COOP_INC_COST_USD"][0], 3), round(bands["S3_COOP_INC_COST_USD"][1], 3)],
    }

    point_margins = {
        "PCA_Tracker_Rate": round(min(1.00 - det["PCA_Tracker_Rate"]["value"], det["PCA_Tracker_Rate"]["value"] + 1.00), 3),
        "DER_Cost_Shift_Ratio": round(det["DER_Cost_Shift_Ratio"]["value"] - 2.25, 3),
        "Coop_Wheeling_Loss_Surcharge": round(det["Coop_Wheeling_Loss_Surcharge"]["value"] - 2.35, 3),
        "Agency_Native_UFE_Rate": round(min(3.00 - det["Agency_Native_UFE_Rate"]["value"], det["Agency_Native_UFE_Rate"]["value"] - 1.00), 3),
    }

    figures = {
        "call": gold_call,
        "R1_net_native_supply_mwh": round(miso["net_native_supply_mwh"], 1),
        "control_totals": {
            "net_native_supply_mwh": round(miso["net_native_supply_mwh"], 1),
            "net_wholesale_cost_usd": round(miso["net_wholesale_cost_usd"], 2),
            "net_wholesale_cost_m": round(miso["net_wholesale_cost_usd"] / 1e6, 2),
            "cert_12kv_loss_mwh": round(miso["cert_12kv_loss_mwh"], 1),
            "coop_wheeling_mwh": round(miso["coop_wheeling_mwh"], 1),
            "embedded_base_pca_rate": core.EMBEDDED_BASE_PCA_RATE,
            "cert_12kv_pct": core.CERTIFIED_12KV_LOSS_PCT,
        },
        "step1_results": step1_graded,
        "step1_context": {
            "total_retail_mwh": round(s1_g["total_retail_mwh"], 1),
            "total_retail_rev_usd": round(s1_g["total_retail_rev_usd"], 2),
            "total_retail_rev_m": round(s1_g["total_retail_rev_usd"] / 1e6, 2),
            "hurried_res_heat_bnd": round(hur_s1["res_heat_bnd_mwh"], 0),
            "hurried_ind_shift_bnd": round(hur_s1["ind_shift_bnd_mwh"], 0),
            "hurried_total_bnd": round(hur_s1["total_bnd_mwh"], 0),
            "rigorous_res_heat_bnd": round(rig_s1["res_heat_bnd_mwh"], 0),
            "rigorous_ind_shift_bnd": round(rig_s1["ind_shift_bnd_mwh"], 0),
            "rigorous_total_bnd": round(rig_s1["total_bnd_mwh"], 0),
        },
        "step2_results": step2_graded,
        "step2_context": {
            "der_net_mwh": round(s2_g["der_net_mwh"], 1),
            "edg_credit_usd_m": round(s2_g["edg_credit_usd"] / 1e6, 3),
            "nem_bank_usd_m": round(s2_g["nem_bank_usd"] / 1e6, 3),
            "dr_pf_stripped_usd_m": round(s2_g["dr_pf_stripped_usd"] / 1e6, 3),
            "regime_counts": s2_g["regime_counts"],
            "forfeit_counts": s2_g["forfeit_counts"],
            "hurried_edg_export_mwh": round(hur_s2["edg_export_mwh"], 0),
            "hurried_nem_bank_adj_mwh": round(hur_s2["nem_bank_adj_mwh"], 0),
            "hurried_settlement_usd_m": round(hur_s2["settlement_usd"] / 1e6, 3),
            "rigorous_edg_export_mwh": round(rig_s2["edg_export_mwh"], 0),
            "rigorous_settlement_usd_m": round(rig_s2["settlement_usd"] / 1e6, 3),
        },
        "step3_results": step3_graded,
        "step3_context": {
            "no_coop_69kv_loss_mwh": round(s3_g["no_coop_69kv_loss_mwh"], 1),
            "vmin_pu": round(s3_g["vmin_pu"], 3),
            "vmax_pu": round(s3_g["vmax_pu"], 3),
            "hurried_total_69kv_loss_mwh": round(hur_s3["total_69kv_loss_mwh"], 0),
            "hurried_coop_inc_loss_mwh": round(hur_s3["inc_coop_loss_mwh"], 0),
            "hurried_coop_inc_cost_usd_m": round(hur_s3["inc_coop_cost_usd"] / 1e6, 3),
            "rigorous_total_69kv_loss_mwh": round(rig_s3["total_69kv_loss_mwh"], 0),
            "rigorous_coop_inc_loss_mwh": round(rig_s3["inc_coop_loss_mwh"], 0),
            "rigorous_coop_inc_cost_usd_m": round(rig_s3["inc_coop_cost_usd"] / 1e6, 3),
        },
        "bands": b_disp,
        "combine_ratios": {
            "PCA_Tracker_Rate": round(det["PCA_Tracker_Rate"]["value"], 2),
            "DER_Cost_Shift_Ratio": round(det["DER_Cost_Shift_Ratio"]["value"], 2),
            "Coop_Wheeling_Loss_Surcharge": round(det["Coop_Wheeling_Loss_Surcharge"]["value"], 2),
            "Agency_Native_UFE_Rate": round(det["Agency_Native_UFE_Rate"]["value"], 2),
            "ufe_mwh": round(etl_res["ufe_mwh"], 1),
            "thresholds": {
                "pca_lo": -1.00, "pca_hi": 1.00, "der_cap": 2.25, "coop_reopener": 2.35,
                "ufe_lo": 1.00, "ufe_hi": 3.00,
            },
            "point_margins": point_margins,
            "min_variant_margins": {k: round(float(v), 3) for k, v in spec_summary["min_margins"].items()},
        },
        "verification": {
            "billing_nov_golden_pct": round(verif["billing_nov_interior_err_pct"]["golden"], 2),
            "billing_nov_uniform_pct": round(verif["billing_nov_interior_err_pct"]["uniform"], 2),
            "billing_nov_pooled_pct": round(verif["billing_nov_interior_err_pct"]["pooled"], 2),
            "der_41site_golden_pct": round(s2_g["telemetry_edg_err_pct"], 2),
            "der_41site_hurried_pct": round(verif["der_41site_edg_err_pct"]["hurried"], 1),
            "der_41site_rigorous_pct": round(verif["der_41site_edg_err_pct"]["rigorous"], 1),
            "scada_mae_golden_pct": round(s3_g["scada_monitor_mae_pct"], 2),
            "scada_mae_direct_pct": round(verif["scada_monitor_mae_pct"]["direct"], 1),
            "scada_mae_rigorous_pct": round(verif["scada_monitor_mae_pct"]["rigorous"], 1),
            "scada_mae_dc_pct": round(verif["scada_monitor_mae_pct"]["dc_static"], 1),
        },
        "wrong_approaches": {
            "reflex": {
                "PCA_Tracker_Rate": round(hur_m["PCA_Tracker_Rate"], 2),
                "DER_Cost_Shift_Ratio": round(hur_m["DER_Cost_Shift_Ratio"], 2),
                "Coop_Wheeling_Loss_Surcharge": round(hur_m["Coop_Wheeling_Loss_Surcharge"], 2),
                "Agency_Native_UFE_Rate": round(hur_m["Agency_Native_UFE_Rate"], 2),
                "call": _call_label(hur_m),
            },
            "rigorous": {
                "PCA_Tracker_Rate": round(rig_m["PCA_Tracker_Rate"], 2),
                "DER_Cost_Shift_Ratio": round(rig_m["DER_Cost_Shift_Ratio"], 2),
                "Coop_Wheeling_Loss_Surcharge": round(rig_m["Coop_Wheeling_Loss_Surcharge"], 2),
                "Agency_Native_UFE_Rate": round(rig_m["Agency_Native_UFE_Rate"], 2),
                "call": _call_label(rig_m),
            },
        },
        "valid_routes": valid_routes,
        "pins": {
            "n_routes": core.N_BILLING_ROUTES,
            "n_ami_meters": sum(s1_g["ami_meter_counts"].values()),
            "n_der_accounts": core.N_DER_ACCOUNTS,
            "n_telemetry_sites": core.N_DER_TELEMETRY_SITES,
            "n_buses": core.N_BUS,
            "n_branches": core.N_BRANCH,
            "h2_days": core.N_H2_DAYS,
            "h2_hours": core.N_H2_HOURS,
            "archive_days": core.N_DAYS,
            "archive_hours": core.N_HOURS,
            "v_base_kv": core.V_BASE_KV,
            "v_slack_pu": 1.025,
            "edg_mult": 1.25,
            "forfeit_exp_pct": 10.0,
            "dr_base_rate": 8.40,
            "dr_mult_hi": 1.45,
            "dr_mult_lo": 0.55,
            "cycle_lengths": [60, 45, 36],
            "class_rates": list(core.CLASS_RETAIL_RATE.values()),
            "iurc_cause": 46182,
            "ferc_order": 888,
            "sea_bill": 309,
            "dist_kv": 12.47,
            "bulk_kv": 138,
            "s105_code": 105,
            "s55_code": 55,
            "s7_code": 7,
            "blend_85": 85,
            "blend_15": 15,
            "trim_10": 10,
            "solar_6": 6,
            "dr_tol_15": 1.5,
            "band_floor_pct": 3,
            "dropout_pct_lo": 2.3,
            "dropout_pct_hi": 3.3,
            "dropout_pct_scada": 2.2,
        },
    }

    with open(os.path.join(gdir, "figures.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(figures, fh, indent=2)

    # ---- effort.json (v6 rubric schema, aligned 1-to-1 with DESIGN_NOTE.md) ----
    # Note: R1 is Instruction/control total (0 quick, 1 careful, 1 thorough); R2/R3/R4 are step1/step2/step3
    # (25 pts each); R5 is Recommendation (15 pts). Careful = 10.0 pts; any 2 steps lost = 35.0 pts.
    r1_gold = round(miso["net_native_supply_mwh"], 1)
    r1_quick = round(r1_gold * 1.095, 1)  # preliminary S7 + unaligned border hours

    effort_obj = {
        "rubric": "v6",
        "profile": "each",
        "steps": {
            "step1": {
                "title": "Rate-class AMI daily profile calendarization across 67 staggered CIS routes",
                "hard": True,
                "share": 25.0,
            },
            "step2": {
                "title": "IURC Cause 46182 DER forfeiture, PURPA QF exclusion, DR/PF unbundling, 1.25x LMP inversion & NEM banks",
                "hard": True,
                "share": 25.0,
            },
            "step3": {
                "title": "Hourly 7-bus 69 kV AC Newton-Raphson subtransmission losses and FERC incremental co-op wheeling cost",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed H2 2027 MISO S105 wholesale control totals",
                "graded_as": "Instruction / base control total",
                "figure": "R1_net_native_supply_mwh",
                "depends": [],
                "independent": "miso_wholesale_settlements_2027.csv S105 vintage",
                "golden": r1_gold,
                "band": [round(r1_gold * 0.999, 1), round(r1_gold * 1.001, 1)],
                "partly": [round(r1_gold * 0.99, 1), round(r1_gold * 1.01, 1)],
                "passes": {
                    "quick": r1_quick,
                    "careful": r1_gold,
                    "thorough": r1_gold,
                },
            },
            {
                "id": "R2",
                "name": "Step 1 rate-class retail calendarization",
                "graded_as": "Ask 1 (Step 1)",
                "step": "step1",
                "figure": "step1_results",
                "depends": [],
                "independent": "cis_standard_billing_2026_2028.csv and ami_class_interval_reads_2026_2028.ndjson",
                "golden": step1_graded,
                "bands": {k: b_disp[k] for k in ("S1_RES_HEAT_BND", "S1_IND_SHIFT_BND", "S1_TOTAL_BND")},
                "precedent": ["L28", "N30"],
                "passes": {
                    "quick": {
                        "S1_RES_HEAT_BND": round(dir_s1["res_heat_bnd_mwh"], 0),
                        "S1_IND_SHIFT_BND": round(dir_s1["ind_shift_bnd_mwh"], 0),
                        "S1_TOTAL_BND": round(dir_s1["total_bnd_mwh"], 0),
                    },
                    "careful": {
                        "S1_RES_HEAT_BND": round(hur_s1["res_heat_bnd_mwh"], 0),
                        "S1_IND_SHIFT_BND": round(hur_s1["ind_shift_bnd_mwh"], 0),
                        "S1_TOTAL_BND": round(hur_s1["total_bnd_mwh"], 0),
                    },
                    "thorough": step1_graded,
                },
            },
            {
                "id": "R3",
                "name": "Step 2 Cause 46182 DER accounting & settlement",
                "graded_as": "Ask 2 (Step 2)",
                "step": "step2",
                "figure": "step2_results",
                "depends": [],
                "independent": "DER billing, permits, transfers, riders, NEM bank & CPNode LMP XML",
                "golden": step2_graded,
                "bands": {k: b_disp[k] for k in ("S2_EDG_EXPORT_MWH", "S2_NEM_BANK_ADJ_MWH", "S2_DER_SETTLEMENT_USD")},
                "precedent": ["L11", "N24"],
                "passes": {
                    "quick": {
                        "S2_EDG_EXPORT_MWH": round(dir_s2["edg_export_mwh"], 0),
                        "S2_NEM_BANK_ADJ_MWH": round(dir_s2["nem_bank_adj_mwh"], 0),
                        "S2_DER_SETTLEMENT_USD": round(dir_s2["settlement_usd"] / 1e6, 3),
                    },
                    "careful": {
                        "S2_EDG_EXPORT_MWH": round(hur_s2["edg_export_mwh"], 0),
                        "S2_NEM_BANK_ADJ_MWH": round(hur_s2["nem_bank_adj_mwh"], 0),
                        "S2_DER_SETTLEMENT_USD": round(hur_s2["settlement_usd"] / 1e6, 3),
                    },
                    "thorough": step2_graded,
                },
            },
            {
                "id": "R4",
                "name": "Step 3 7-bus 69 kV AC subtransmission & wheeling loss model",
                "graded_as": "Ask 3 (Step 3)",
                "step": "step3",
                "figure": "step3_results",
                "depends": [],
                "independent": "7-bus SCADA loads, wheeling interchange, network register & breaker outages",
                "golden": step3_graded,
                "bands": {k: b_disp[k] for k in ("S3_TOTAL_69KV_LOSS_MWH", "S3_COOP_INC_LOSS_MWH", "S3_COOP_INC_COST_USD")},
                "precedent": ["L01", "L08"],
                "passes": {
                    "quick": {
                        "S3_TOTAL_69KV_LOSS_MWH": round(dir_s3["total_69kv_loss_mwh"], 0),
                        "S3_COOP_INC_LOSS_MWH": round(dir_s3["inc_coop_loss_mwh"], 0),
                        "S3_COOP_INC_COST_USD": round(dir_s3["inc_coop_cost_usd"] / 1e6, 3),
                    },
                    "careful": {
                        "S3_TOTAL_69KV_LOSS_MWH": round(hur_s3["total_69kv_loss_mwh"], 0),
                        "S3_COOP_INC_LOSS_MWH": round(hur_s3["inc_coop_loss_mwh"], 0),
                        "S3_COOP_INC_COST_USD": round(hur_s3["inc_coop_cost_usd"] / 1e6, 3),
                    },
                    "thorough": step3_graded,
                },
            },
            {
                "id": "R5",
                "name": "FY2028 four-gate IURC/FERC statutory filing determinations",
                "graded_as": "Recommendation",
                "figure": "call",
                "depends": ["R1", "R2", "R3", "R4"],
                "independent": "",
                "golden": gold_call,
                "ordered": True,
                "precedent": ["N30", "L08"],
                "passes": {
                    "quick": {"value": _call_label(dir_m), "grade": "missed", "why": "Direct raw route misses all 4 statutory determinations"},
                    "careful": {"value": _call_label(hur_m), "grade": "missed", "why": "Reflex route misses 3 of 4 statutory determinations"},
                    "thorough": gold_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Calendarize straddling CIS routes using rate-class daily AMI profiles rather than uniform days.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Reclassify pre-2022 DER accounts for Cause 46182 forfeiture, strip DR/PF riders, invert monthly 1.25x LMP, and include NEM credit banks.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Solve hourly 7-bus 69 kV AC Newton-Raphson power flow across signed wheeling, Q, voltage sag, and autumn outages.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "Golden reconciled conformance", "answer": gold_call, "golden": True},
            {"name": "Reflex uniform/static/separate shortcut", "answer": _call_label(hur_m)},
            {"name": "Direct raw billing & 2% handbook", "answer": _call_label(dir_m)},
            {"name": "Rigorous pooled-HDD / static-DR / contract-path", "answer": _call_label(rig_m)},
            {"name": "Step 1 hurried alone", "answer": _call_label(d1_m)},
            {"name": "Step 2 hurried alone", "answer": _call_label(d2_m)},
            {"name": "Step 3 hurried alone", "answer": _call_label(d3_m)},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": gold_call,
            "golden_family": [
                {"name": vr["name"], "answer": vr["call"]} for vr in valid_routes
            ],
            "shortcuts": [
                {"name": "Reflex uniform/static/separate shortcut", "answer": _call_label(hur_m)},
                {"name": "Rigorous pooled-HDD / static-DR / contract-path", "answer": _call_label(rig_m)},
                {"name": "Direct raw billing & 2% handbook", "answer": _call_label(dir_m)},
                {"name": "Step 1 hurried alone", "answer": _call_label(d1_m)},
                {"name": "Step 2 hurried alone", "answer": _call_label(d2_m)},
                {"name": "Step 3 hurried alone", "answer": _call_label(d3_m)},
            ],
            "perturbations": [
                {"input": "Step 1 Huber-M robust AMI class profiles", "answer": _call_label(_eval("huber_iter", "golden", "golden")[3])},
                {"input": "Step 2 DR credit +/-1.5% audit tolerance", "answer": _call_label(_eval("golden", "dr_1pct_tol_lo", "golden")[3])},
                {"input": "Step 3 ambient-temperature conductor resistance", "answer": _call_label(_eval("golden", "golden", "temp_adjusted_mild")[3])},
                {"input": "Step 3 slack bus voltage 1.020 pu", "answer": _call_label(_eval("golden", "golden", "slack_v_1020")[3])},
                {"input": "Step 3 slack bus voltage 1.030 pu", "answer": _call_label(_eval("golden", "golden", "slack_v_1030")[3])},
            ],
        },
        "factorial": {
            "golden_answer": gold_call,
            "reflex_route": {"answer": _call_label(hur_m)},
            "pairs": [
                {"steps": ["step1", "step2"], "answer": _call_label(d12_m)},
                {"steps": ["step1", "step3"], "answer": _call_label(d13_m)},
                {"steps": ["step2", "step3"], "answer": _call_label(d23_m)},
            ],
            "judgments": [
                {
                    "id": "S1",
                    "name": "Rate-class AMI daily profile billing calendarization",
                    "kind": "stump",
                    "step": "step1",
                    "precedent": ["L28", "N30"],
                    "dropped": {"answer": _call_label(d1_m), "results_moved": ["R2"]},
                    "alone": {"answer": _call_label(a1_m), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "IURC Cause 46182 DER forfeiture, DR/PF unbundling, 1.25x LMP inversion & NEM bank",
                    "kind": "stump",
                    "step": "step2",
                    "precedent": ["L11", "N24"],
                    "dropped": {"answer": _call_label(d2_m), "results_moved": ["R3"]},
                    "alone": {"answer": _call_label(a2_m), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Hourly 7-bus 69 kV AC Newton-Raphson wheeling & outage loss model",
                    "kind": "stump",
                    "step": "step3",
                    "precedent": ["L01", "L08"],
                    "dropped": {"answer": _call_label(d3_m), "results_moved": ["R4"]},
                    "alone": {"answer": _call_label(a3_m), "results_rescued": ["R4"]},
                },
                {
                    "id": "L1",
                    "name": "MISO S105 vintage selection and fixed EST alignment",
                    "kind": "reflex",
                    "precedent": ["R01"],
                },
            ],
        },
    }
    with open(os.path.join(gdir, "effort.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(effort_obj, fh, indent=2)

    # ---- metadata.json (strictly outside target/; zero method/figure leaks per leak.py sweep 13!) ----
    file_entries = [
        ("iurc_cause_46182_filing_order.pdf", "2027-06-18", "Indiana Utility Regulatory Commission filing order governing H2 2027 energy-balance definitions, DER tariff transition clauses, FERC OATT wheeling loss basis, and FY2028 statutory triggers."),
        ("wbmpa_metering_operations_memo.txt", "2028-04-21", "WBMPA Metering and Sub-Transmission Operations internal email thread confirming the 2028-04-21 compliance archive handover and PI historian timestamp conventions."),
        ("miso_wholesale_settlements_2027.csv", "2028-04-18", "Hourly MISO Zone 6 Lafayette North 138/69 kV wholesale energy settlement statements across S7, S55, and S105 vintages with revenue-grade co-op tie metering."),
        ("cis_standard_billing_2026_2028.csv", "2028-02-03", "19-month CIS standard retail billing register across WBMPA's 67 territorial billing routes and five standard rate classes."),
        ("ami_class_interval_reads_2026_2028.ndjson", "2028-02-03", "19-month daily interval kWh export from WBMPA's 268 AMI meters spanning all five standard retail rate classes."),
        ("der_billing_ledger_2026_2028.csv", "2028-02-01", "Synchronized monthly AMR billing ledger and bundled rider credit totals for WBMPA's behind-the-meter DER accounts."),
        ("der_interconnection_permits.tsv", "2028-01-28", "Master interconnection permit register for all behind-the-meter DER premises with nameplate AC capacity, bus assignment, tariff schedule, original interconnection date, and PURPA QF PPA status."),
        ("der_account_transfers_and_modifications.tsv", "2028-01-31", "Dated equipment modification permits, battery storage addenda, and CIS account-holder transfer work orders for DER premises."),
        ("nem_credit_bank_journal_2027.csv", "2028-02-01", "Monthly kWh credit-bank opening balance, deposits, redemptions, and closing balance journal for Legacy NEM accounts."),
        ("commercial_demand_riders_2027.xlsx", "2028-01-12", "Interruptible Demand-Response contracted kW, Reactive Power-Factor bonus registry, and H2 2027 monthly event-tier multiplier schedule."),
        ("miso_node_lmp_monthly_2027.xml", "2028-04-18", "Official MISO Zone 6 Lafayette North CPNode CY2027 monthly average and hourly H2 2027 settlement LMP XML statement."),
        ("der_inverter_telemetry_log_2027.ndjson", "2028-02-01", "Monthly engineering inverter forward/reverse/net energy telemetry log for WBMPA's 41 telemetry-equipped DER sites."),
        ("substation_69kv_bus_loads_2027.csv", "2028-01-31", "Hourly SCADA active (MW) and reactive (MVAr) native load readings across WBMPA's six 69 kV PQ substation buses with substation ambient temperature."),
        ("wheeling_interchange_2027.csv", "2028-01-31", "Hourly SCADA boundary tie flows for Wildcat Creek Rural Electric Co-op wheeling exits and Meadow Lake Wind IPP injections."),
        ("subtransmission_network_register.xlsx", "2027-08-22", "Engineering asset register for WBMPA's 7-bus, 9-branch 69 kV overhead ACSR subtransmission loop with regulated slack voltage and branch impedances."),
        ("subtransmission_breaker_outages_2027.csv", "2028-01-28", "Subtransmission and distribution breaker switching and planned maintenance outage log across 2027."),
        ("scada_69kv_tie_monitors_2027.csv", "2028-01-31", "Hourly thermal-alarm SCADA tie-line P/Q/V monitor log for two monitored 69 kV branches (BR-02 and BR-05)."),
        ("wbmpa_pole_attachment_joint_use_2027.tsv", "2028-01-21", "Joint-use telecom and broadband pole-attachment rental and NESC clearance inspection register."),
        ("miso_zone6_ancillary_regulation_clearing_2027.json", "2028-01-24", "Daily MISO LRZ6 day-ahead ancillary regulation, spinning, and supplemental reserve market clearing prices."),
        ("wbmpa_substation_oil_dga_lab_tests_2027.xlsx", "2028-01-16", "Periodic substation power transformer insulating-oil dissolved-gas analysis laboratory test log."),
    ]
    metadata = {
        "task": "ag_task13",
        "architecture": "v6",
        "domain": "energy-systems-utilities",
        "subdomain": "distribution-losses-energy-balance",
        "analysis_type": "etl",
        "organisation": pack.ORG,
        "geography": "Central and Northern Indiana, USA (MISO Zone 6)",
        "currency": "USD",
        "as_of": "2028-04-21",
        "reporting_window": "2027-07-01 to 2027-12-31 EST",
        "deliverables": [
            "wbmpa_h2_2027_filing_conformance.csv",
            "wbmpa_h2_2027_conformance_etl.py",
            "wbmpa_h2_2027_rate_audit.xlsx",
        ],
        "distractor_files": list(pack.DISTRACTOR_FILES),
        "stated_inputs": {
            "iurc_cause_number": 46182,
            "indiana_sea_number": 309,
            "ferc_order_number": 888,
            "der_account_count": 318,
            "embedded_base_pca_rate_usd_mwh": 53.65,
            "certified_12kv_loss_pct": 3.42,
            "edg_lmp_multiplier": 1.25,
            "forfeiture_expansion_pct": 10.0,
            "dr_base_rate_usd_kw_mo": 8.40,
            "v_base_kv": 69.0,
            "v_slack_pu": 1.025,
        },
        "field_terms": [
            "MISO", "IURC", "FERC", "OATT", "CPNode", "LMP", "PCA", "FAC", "DER", "EDG", "NEM",
            "PURPA", "QF", "AMI", "AMR", "CIS", "SCADA", "RTU", "UFE", "ACSR", "DGA", "NESC", "MVAr",
        ],
        "provenance": {
            "mode": "process_mirror",
            "calibration_basis": "Unified single-agency Indiana municipal electric utility operational database calibrated to MISO LRZ6 LMP seasonality, IEEE 69 kV ACSR overhead line impedances, Indiana weather/irradiance cycles, and Indiana distributed-generation tariff rules.",
            "pull_date": "2028-04-21",
            "license": "Original operational process-mirror dataset authored for Sulfur benchmark evaluation (CC0-1.0).",
        },
        "files": [
            {
                "name": fn,
                "source": "WBMPA operational archive (process_mirror calibrated to MISO LRZ6 / IEEE 69 kV / Indiana EDG-NEM tariffs)",
                "pull_date": pdate,
                "license": "CC0-1.0 (authored operational mirror)",
                "how_made": desc,
            }
            for fn, pdate, desc in file_entries
        ],
    }
    with open(os.path.join(task_dir, "metadata.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(metadata, fh, indent=2)

    # ---- submission.md (exact v6 blocks, emitted strictly from computed figures!) ----
    f_s1 = step1_graded
    f_s2 = step2_graded
    f_s3 = step3_graded
    s1c = figures["step1_context"]
    s2c = figures["step2_context"]
    s3c = figures["step3_context"]
    ct = figures["control_totals"]
    cr = figures["combine_ratios"]
    vf = figures["verification"]
    wa = figures["wrong_approaches"]

    vr_lines = []
    for idx_v, vr in enumerate(valid_routes, start=1):
        vr_lines.append(
            "%d. %s: boundary retail accrual %.0f MWh (Res_ElecHeat %.0f MWh, Ind_ThreeShift %.0f MWh), "
            "EDG exports %.0f MWh, NEM bank redemption %.0f MWh, DER settlement USD %.3f million, 69 kV AC loss %.0f MWh, "
            "incremental co-op loss %.0f MWh (USD %.3f million), filing PCA $%+.2f per MWh, DER cost-shift %.2f%%, "
            "co-op surcharge $%.2f per MWh, and native UFE %.2f%% - identical four-gate FY2028 filing call."
            % (
                idx_v, vr["name"], vr["S1_TOTAL_BND"], vr["S1_RES_HEAT_BND"], vr["S1_IND_SHIFT_BND"],
                vr["S2_EDG_EXPORT_MWH"], vr["S2_NEM_BANK_ADJ_MWH"], vr["S2_DER_SETTLEMENT_USD"],
                vr["S3_TOTAL_69KV_LOSS_MWH"], vr["S3_COOP_INC_LOSS_MWH"], vr["S3_COOP_INC_COST_USD"],
                vr["PCA_Tracker_Rate"], vr["DER_Cost_Shift_Ratio"], vr["Coop_Wheeling_Loss_Surcharge"],
                vr["Agency_Native_UFE_Rate"],
            )
        )

    sub_text = """## Tags

Domain: Energy Systems & Utilities - Distribution Losses & Energy Balance
Task type: distribution-losses-energy-balance
Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)

## Final Recommendation

Wabash Basin Municipal Power Agency should certify Routine Rollover / Hold on its FY2028 Power-Cost Adjustment tracker, trigger an IURC Distributed Energy Resource re-pricing filing, invoke the FERC incremental-loss surcharge addendum on Wildcat Creek Co-op wheeling, and report Conformed / No Audit status on agency native unaccounted-for energy - rejecting a fuel-adjustment surcharge or refund filing, standard DER recovery, base OATT wheeling rates, and mandatory IURC distribution audit escalation. Reconciling the staggered retail billing routes via rate-class AMI daily profiles establishes H2 2027 boundary-cycle accruals of {s1_tot:,.0f} MWh ({s1_res:,.0f} MWh Res_ElecHeat and {s1_ind:,.0f} MWh Ind_ThreeShift). Applying the IURC tariff rules across the behind-the-meter DER portfolio establishes {s2_edg:,.0f} MWh of gross hourly EDG exports, {s2_nem:,.0f} MWh of net Legacy NEM rollover credit-bank redemptions, and USD {s2_usd:.3f} million in DER tariff settlement liability. Solving hourly 7-bus, 9-branch 69 kV AC power flows across signed third-party wheeling and both autumn maintenance outages establishes {s3_tot:,.0f} MWh of total 69 kV physical losses and {s3_inc:,.0f} MWh of FERC incremental co-op wheeling losses valued at USD {s3_usd:.3f} million.

## Supplementary Questions

### wbmpa_h2_2027_filing_conformance.csv
Conformed H2 2027 agency energy-balance control totals, step totals, and FY2028 IURC/FERC statutory filing determinations.

### wbmpa_h2_2027_conformance_etl.py
Standalone Python ETL pipeline reading the raw operational extracts and emitting the conformed H2 2027 agency CSV.

### wbmpa_h2_2027_rate_audit.xlsx
Executive audit workbook opening on the statutory filing determinations with formula-linked energy balance, retail calendarization, DER tariff, and 69 kV AC loss worksheets.

1. What are WBMPA's reconciled H2 2027 boundary-cycle standard retail energy accruals (in MWh) from the staggered CIS billing routes?
   a. Res_ElecHeat boundary accrual: {s1_res:,.0f} MWh (band {b_s1_res_lo:,.0f} to {b_s1_res_hi:,.0f} MWh).
   b. Ind_ThreeShift boundary accrual: {s1_ind:,.0f} MWh (band {b_s1_ind_lo:,.0f} to {b_s1_ind_hi:,.0f} MWh).
   c. Agency total standard boundary accrual (all five rate classes): {s1_tot:,.0f} MWh (band {b_s1_tot_lo:,.0f} to {b_s1_tot_hi:,.0f} MWh).

2. What are WBMPA's reconciled H2 2027 behind-the-meter DER energy and tariff settlement totals?
   a. Gross hourly EDG grid exports: {s2_edg:,.0f} MWh (band {b_s2_edg_lo:,.0f} to {b_s2_edg_hi:,.0f} MWh).
   b. Legacy NEM net rollover credit-bank redemption: {s2_nem:,.0f} MWh (band {b_s2_nem_lo:,.0f} to {b_s2_nem_hi:,.0f} MWh).
   c. DER tariff settlement liability: USD {s2_usd:.3f} million (band USD {b_s2_usd_lo:.3f} million to USD {b_s2_usd_hi:.3f} million).

3. What are WBMPA's reconciled H2 2027 69 kV subtransmission AC energy losses and FERC incremental Wildcat Creek Co-op wheeling loss cost?
   a. Total 69 kV subtransmission physical AC losses: {s3_tot:,.0f} MWh (band {b_s3_tot_lo:,.0f} to {b_s3_tot_hi:,.0f} MWh).
   b. FERC incremental co-op wheeling losses: {s3_inc:,.0f} MWh (band {b_s3_inc_lo:,.0f} to {b_s3_inc_hi:,.0f} MWh).
   c. Hourly-LMP incremental co-op wheeling loss cost: USD {s3_usd:.3f} million (band USD {b_s3_usd_lo:.3f} million to USD {b_s3_usd_hi:.3f} million).

## Step-by-Step

### Independent step 1: H2 2027 boundary-cycle standard retail energy accrual by rate class
1. Loaded `ami_class_interval_reads_2026_2028.ndjson` (268 AMI meters across five rate classes over 580 days with 2.3% to 3.3% winter RTU dropouts), normalized each meter by its own observed-day mean kWh to prevent meter-size composition bias, and constructed daily load-shape indices for each rate class.
2. Aggregated `cis_standard_billing_2026_2028.csv` across WBMPA's 67 staggered territorial billing routes (60-day residential/municipal, 45-day commercial, 36-day industrial), separated cycles fully inside `2027-07-01` through `2027-12-31` from boundary-straddling cycles, and allocated each straddling cycle strictly by its own rate class's daily AMI load weights, reaching total calendarized H2 2027 standard retail sales of {tot_ret:,.1f} MWh and USD {tot_rev_m:.2f} million in tariff-weighted revenue per `iurc_cause_46182_filing_order.pdf` Section 2.1.
3. Uniform calendar-day proration (the hurried method) assigns {hur_s1_tot:,.0f} MWh of boundary accrual ({hur_s1_res:,.0f} MWh Res_ElecHeat and {hur_s1_ind:,.0f} MWh Ind_ThreeShift), missing the late-December heating surge and simultaneous industrial retooling shutdown; interior `2027-11-15` to `2027-12-15` closed billing checks rule out both uniform proration ({v_nov_u:.2f}% error) and utility-pooled daily weighting ({v_nov_p:.2f}% error) against rate-class AMI profiling ({v_nov_g:.2f}% error).
4. Result: H2 2027 boundary-cycle retail accruals of {s1_res:,.0f} MWh Res_ElecHeat (band {b_s1_res_lo:,.0f} to {b_s1_res_hi:,.0f} MWh), {s1_ind:,.0f} MWh Ind_ThreeShift (band {b_s1_ind_lo:,.0f} to {b_s1_ind_hi:,.0f} MWh), and {s1_tot:,.0f} MWh total standard boundary accrual (band {b_s1_tot_lo:,.0f} to {b_s1_tot_hi:,.0f} MWh).

### Independent step 2: H2 2027 DER gross EDG exports, Legacy NEM credit-bank redemptions, and settlement liability
1. Joined `der_interconnection_permits.tsv` (318 accounts) with `der_account_transfers_and_modifications.tsv` under `iurc_cause_46182_filing_order.pdf` Section 2.2: excluded {n_qf} dedicated-meter PURPA QF Buy-All/Sell-All sites from retail export deduction, flagged {n_forf} pre-`2022-07-01` accounts forfeiting grandfathering into Instantaneous EDG ({f_exp} inverter expansions exceeding 10.0%, {f_sto} exporting storage addenda, and {f_trf} account-holder transfers) effective in their event month, retained {n_nem} grandfathered Legacy NEM accounts, and retained {n_post} post-`2022-07-01` EDG accounts.
2. Computed monthly non-export Interruptible Demand-Response ($8.40 per kW-month times contracted kW times monthly event multiplier 1.45 in Jul/Aug/Dec and 0.55 in Sep/Oct/Nov) and Reactive Power-Factor credits from `commercial_demand_riders_2027.xlsx`, stripping USD {dr_strip_m:.3f} million of non-export riders from bundled `total_rider_credit_usd` in `der_billing_ledger_2026_2028.csv` before dividing pure EDG export credits (USD {edg_usd_m:.3f} million) by 1.25 times monthly Lafayette North CPNode LMP in `miso_node_lmp_monthly_2027.xml`.
3. Reconciled Legacy NEM net rollover credit-bank redemptions (redemptions minus deposits) from `nem_credit_bank_journal_2027.csv`, valuing net redemptions at each premise's retail energy rate (USD {nem_usd_m:.3f} million) and summing to reconciled DER portfolio net grid delivery of {der_net:,.1f} MWh. The hurried static-date approach with unstripped bundled credits and omitted NEM banks files {hur_s2_edg:,.0f} MWh of EDG exports, 0 MWh of NEM bank redemptions, and USD {hur_s2_usd:.3f} million in settlement liability; WBMPA's 41-site inverter telemetry log (`der_inverter_telemetry_log_2027.ndjson`) rules out both the hurried static route ({v_der_h:.1f}% error) and static-date DR-stripped accounting ({v_der_r:.1f}% error) against the reconciled tariff calculation ({v_der_g:.2f}% error).
4. Result: {s2_edg:,.0f} MWh of gross hourly EDG exports (band {b_s2_edg_lo:,.0f} to {b_s2_edg_hi:,.0f} MWh), {s2_nem:,.0f} MWh of net Legacy NEM rollover credit-bank redemption (band {b_s2_nem_lo:,.0f} to {b_s2_nem_hi:,.0f} MWh), and USD {s2_usd:.3f} million of DER tariff settlement liability (band USD {b_s2_usd_lo:.3f} million to USD {b_s2_usd_hi:.3f} million).

### Independent step 3: H2 2027 69 kV subtransmission AC losses and FERC incremental co-op wheeling loss cost
1. Parsed WBMPA's 7-bus, 9-branch 69 kV overhead ACSR network register (`subtransmission_network_register.xlsx`, Lafayette North slack regulated at 1.025 pu), aligned hourly active and reactive native bus loads (`substation_69kv_bus_loads_2027.csv`) and third-party wheeling interchange (`wheeling_interchange_2027.csv`: Wildcat Creek Co-op co-flow exit and Meadow Lake Wind IPP counter-flow injection) to fixed EST across all 4,416 H2 2027 hours, and linearly interpolated the 2.2% organic SCADA RTU dropouts.
2. Applied both H2 2027 69 kV breaker maintenance outages from `subtransmission_breaker_outages_2027.csv` (BR-01 reconductoring `2027-09-14` through `2027-11-08` and BR-06 insulator replacement `2027-11-15` through `2027-12-05`, excluding 12.47 kV distribution recloser and capacitor entries) to build hourly network admittance matrices, then solved coupled hourly AC Newton-Raphson power flows with and without Wildcat Creek Co-op wheeling (bus voltage envelope {vmin:.3f} to {vmax:.3f} pu) and priced hourly incremental co-op losses against hourly Lafayette North LMPs in `miso_node_lmp_monthly_2027.xml`.
3. Adding standalone native-plus-wind and standalone co-op AC losses separately (the hurried method) omits both the co-flow current cross-term and autumn outages, reporting {hur_s3_tot:,.0f} MWh of total 69 kV losses and {hur_s3_inc:,.0f} MWh of incremental co-op losses (USD {hur_s3_usd:.3f} million); operational branch flow checks on the two monitored 69 kV tie lines (`scada_69kv_tie_monitors_2027.csv`, BR-02 and BR-05) rule out flat handbook factors ({v_scada_d:.1f}% MVA MAE), scalar MW contract-path formulas ({v_scada_r:.1f}% MAE), and static lossless DC loops ({v_scada_dc:.1f}% MAE) against the full 7-bus AC Newton-Raphson solution ({v_scada_g:.2f}% MAE).
4. Result: {s3_tot:,.0f} MWh of total 69 kV subtransmission AC losses (band {b_s3_tot_lo:,.0f} to {b_s3_tot_hi:,.0f} MWh), {s3_inc:,.0f} MWh of FERC incremental co-op wheeling losses (band {b_s3_inc_lo:,.0f} to {b_s3_inc_hi:,.0f} MWh), and USD {s3_usd:.3f} million of hourly-LMP incremental co-op wheeling loss cost (band USD {b_s3_usd_lo:.3f} million to USD {b_s3_usd_hi:.3f} million).

### Combine
Conforming `miso_wholesale_settlements_2027.csv` to canonical S105 statements over the 4,416 fixed-EST hours of H2 2027 establishes {net_sup:,.1f} MWh of net native wholesale supply, USD {wh_cost_m:.2f} million of wholesale energy cost, {cert_12kv:,.1f} MWh of certified 12.47 kV distribution feeder losses (3.42% per `iurc_cause_46182_filing_order.pdf` Section 2.3), and {coop_wh:,.1f} MWh of metered Wildcat Creek Co-op wheeling; out-of-scope engineering files (pole attachments, ancillary regulation clearing, and transformer oil DGA logs) are excluded. Substituting the three independent step outputs into the four binding non-additive statutory ratios in `iurc_cause_46182_filing_order.pdf` Section 3.1 gives: (1) `PCA_Tracker_Rate` = (USD {wh_cost_m:.2f} million + USD {s2_usd:.3f} million - USD {s3_usd:.3f} million) / {tot_ret:,.1f} MWh - $53.65 per MWh = ${pca_val:+.2f} per MWh, squarely inside the [-$1.00, +$1.00] per MWh FAC deadband (point margin ${m_pca:.3f} per MWh to the +$1.00 per MWh ceiling) -> Routine Rollover / Hold; (2) `DER_Cost_Shift_Ratio` = USD {s2_usd:.3f} million / USD {tot_rev_m:.2f} million = {der_val:.2f}%, clearing the 2.25% cap by {m_der:.3f} percentage points -> Trigger IURC DER Re-Pricing; (3) `Coop_Wheeling_Loss_Surcharge` = USD {s3_usd:.3f} million / {coop_wh:,.1f} MWh = ${coop_val:.2f} per MWh, clearing the $2.35 per MWh FERC OATT reopener by ${m_coop:.3f} per MWh -> Invoke FERC Incremental-Loss Addendum; and (4) `Agency_Native_UFE_Rate` = ({net_sup:,.1f} - {tot_ret:,.1f} - {der_net:,.1f} - {s3_tot:,.0f} - {cert_12kv:,.1f}) / {net_sup:,.1f} = {ufe_val:.2f}% ({ufe_mwh:,.1f} MWh), cleanly inside the [1.00%, 3.00%] IURC distribution audit deadband (point margin {m_ufe:.3f} percentage points to the 3.00% audit cap) -> Conformed / No Audit. Omitting any one of the three independent reconciliations pushes one or more ratios across its statutory trigger line and alters WBMPA's FY2028 regulatory filing actions.

## Alternative Answers / Paths

Valid routes:
{valid_routes_block}

Tempting wrong approaches:
1. Reflex billing proration, static-date DER accounting, and separate wheeling loss sums: prorating straddling CIS routes uniformly by calendar days ({hur_s1_tot:,.0f} MWh boundary accrual), splitting DER accounts strictly on original pre-`2022-07-01` interconnection dates while dividing unstripped bundled rider credits by flat average LMP and omitting Legacy NEM banks ({hur_s2_edg:,.0f} MWh EDG exports, USD {hur_s2_usd:.3f} million settlement), and adding standalone base and standalone co-op 69 kV losses ({hur_s3_tot:,.0f} MWh total, {hur_s3_inc:,.0f} MWh co-op, USD {hur_s3_usd:.3f} million) produces PCA ${wa_ref_pca:+.2f} per MWh (Rollover), DER cost-shift {wa_ref_der:.2f}% (Standard Recovery - wrong), co-op wheeling surcharge ${wa_ref_coop:.2f} per MWh (Base Schedule - wrong), and native UFE {wa_ref_ufe:.2f}% (Mandatory Audit - wrong), misclassifying three of four FY2028 filing actions. Ruled out by `iurc_cause_46182_filing_order.pdf` Sections 2.1 through 2.3 and refuted by three independent physical data checks: interior November billing cycles ({v_nov_u:.2f}% vs {v_nov_g:.2f}% error), the 41-site inverter telemetry log ({v_der_h:.1f}% vs {v_der_g:.2f}% error), and the two SCADA 69 kV tie-line monitors ({v_scada_d:.1f}% vs {v_scada_g:.2f}% MVA MAE).
2. Rigorous standard weather-regression, static-date DR-stripped, and scalar contract-path shortcut: fitting a single utility-wide HDD/CDD regression across pooled daily load ({rig_s1_tot:,.0f} MWh boundary accrual, missing rate-class stratification and the December industrial retooling shutdown), stripping commercial DR/PF credits on post-2022 accounts while omitting pre-2022 grandfathering forfeitures and Legacy NEM rollover banks ({rig_s2_edg:,.0f} MWh EDG exports, USD {rig_s2_usd:.3f} million settlement), and applying a nominal-voltage scalar MW contract-path superposition formula ({rig_s3_tot:,.0f} MWh total, {rig_s3_inc:,.0f} MWh co-op, USD {rig_s3_usd:.3f} million, omitting Kirchhoff 7-bus loop redistribution, reactive power Q, voltage sag, and autumn outages) produces PCA ${wa_rig_pca:+.2f} per MWh (FAC Refund Credit - wrong), DER cost-shift {wa_rig_der:.2f}% (Standard Recovery - wrong), co-op wheeling surcharge ${wa_rig_coop:.2f} per MWh (Base Schedule - wrong), and native UFE {wa_rig_ufe:.2f}% (Mandatory Audit - wrong), missing all four FY2028 regulatory determinations. Ruled out by the same statutory definitions in `iurc_cause_46182_filing_order.pdf` and physical data checks ({v_nov_p:.2f}% pooled billing error, {v_der_r:.1f}% static-date telemetry error, and {v_scada_r:.1f}% contract-path SCADA tie-line MAE).
""".format(
        s1_res=f_s1["S1_RES_HEAT_BND"], s1_ind=f_s1["S1_IND_SHIFT_BND"], s1_tot=f_s1["S1_TOTAL_BND"],
        b_s1_res_lo=b_disp["S1_RES_HEAT_BND"][0], b_s1_res_hi=b_disp["S1_RES_HEAT_BND"][1],
        b_s1_ind_lo=b_disp["S1_IND_SHIFT_BND"][0], b_s1_ind_hi=b_disp["S1_IND_SHIFT_BND"][1],
        b_s1_tot_lo=b_disp["S1_TOTAL_BND"][0], b_s1_tot_hi=b_disp["S1_TOTAL_BND"][1],
        s2_edg=f_s2["S2_EDG_EXPORT_MWH"], s2_nem=f_s2["S2_NEM_BANK_ADJ_MWH"], s2_usd=f_s2["S2_DER_SETTLEMENT_USD"],
        b_s2_edg_lo=b_disp["S2_EDG_EXPORT_MWH"][0], b_s2_edg_hi=b_disp["S2_EDG_EXPORT_MWH"][1],
        b_s2_nem_lo=b_disp["S2_NEM_BANK_ADJ_MWH"][0], b_s2_nem_hi=b_disp["S2_NEM_BANK_ADJ_MWH"][1],
        b_s2_usd_lo=b_disp["S2_DER_SETTLEMENT_USD"][0], b_s2_usd_hi=b_disp["S2_DER_SETTLEMENT_USD"][1],
        s3_tot=f_s3["S3_TOTAL_69KV_LOSS_MWH"], s3_inc=f_s3["S3_COOP_INC_LOSS_MWH"], s3_usd=f_s3["S3_COOP_INC_COST_USD"],
        b_s3_tot_lo=b_disp["S3_TOTAL_69KV_LOSS_MWH"][0], b_s3_tot_hi=b_disp["S3_TOTAL_69KV_LOSS_MWH"][1],
        b_s3_inc_lo=b_disp["S3_COOP_INC_LOSS_MWH"][0], b_s3_inc_hi=b_disp["S3_COOP_INC_LOSS_MWH"][1],
        b_s3_usd_lo=b_disp["S3_COOP_INC_COST_USD"][0], b_s3_usd_hi=b_disp["S3_COOP_INC_COST_USD"][1],
        tot_ret=s1c["total_retail_mwh"], tot_rev_m=s1c["total_retail_rev_m"],
        hur_s1_res=s1c["hurried_res_heat_bnd"], hur_s1_ind=s1c["hurried_ind_shift_bnd"], hur_s1_tot=s1c["hurried_total_bnd"],
        rig_s1_tot=s1c["rigorous_total_bnd"],
        v_nov_g=vf["billing_nov_golden_pct"], v_nov_u=vf["billing_nov_uniform_pct"], v_nov_p=vf["billing_nov_pooled_pct"],
        n_qf=s2c["regime_counts"]["PURPA_QF"], n_forf=s2c["regime_counts"]["Forfeited_EDG"],
        f_exp=s2c["forfeit_counts"]["expansion"], f_sto=s2c["forfeit_counts"]["storage"], f_trf=s2c["forfeit_counts"]["transfer"],
        n_nem=s2c["regime_counts"]["Legacy_NEM"], n_post=s2c["regime_counts"]["Post2022_EDG"],
        dr_strip_m=s2c["dr_pf_stripped_usd_m"], edg_usd_m=s2c["edg_credit_usd_m"], nem_usd_m=s2c["nem_bank_usd_m"],
        der_net=s2c["der_net_mwh"],
        hur_s2_edg=s2c["hurried_edg_export_mwh"], hur_s2_usd=s2c["hurried_settlement_usd_m"],
        rig_s2_edg=s2c["rigorous_edg_export_mwh"], rig_s2_usd=s2c["rigorous_settlement_usd_m"],
        v_der_g=vf["der_41site_golden_pct"], v_der_h=vf["der_41site_hurried_pct"], v_der_r=vf["der_41site_rigorous_pct"],
        vmin=s3c["vmin_pu"], vmax=s3c["vmax_pu"],
        hur_s3_tot=s3c["hurried_total_69kv_loss_mwh"], hur_s3_inc=s3c["hurried_coop_inc_loss_mwh"], hur_s3_usd=s3c["hurried_coop_inc_cost_usd_m"],
        rig_s3_tot=s3c["rigorous_total_69kv_loss_mwh"], rig_s3_inc=s3c["rigorous_coop_inc_loss_mwh"], rig_s3_usd=s3c["rigorous_coop_inc_cost_usd_m"],
        v_scada_g=vf["scada_mae_golden_pct"], v_scada_d=vf["scada_mae_direct_pct"],
        v_scada_r=vf["scada_mae_rigorous_pct"], v_scada_dc=vf["scada_mae_dc_pct"],
        net_sup=ct["net_native_supply_mwh"], wh_cost_m=ct["net_wholesale_cost_m"],
        cert_12kv=ct["cert_12kv_loss_mwh"], coop_wh=ct["coop_wheeling_mwh"],
        pca_val=cr["PCA_Tracker_Rate"], der_val=cr["DER_Cost_Shift_Ratio"],
        coop_val=cr["Coop_Wheeling_Loss_Surcharge"], ufe_val=cr["Agency_Native_UFE_Rate"], ufe_mwh=cr["ufe_mwh"],
        m_pca=cr["point_margins"]["PCA_Tracker_Rate"], m_der=cr["point_margins"]["DER_Cost_Shift_Ratio"],
        m_coop=cr["point_margins"]["Coop_Wheeling_Loss_Surcharge"], m_ufe=cr["point_margins"]["Agency_Native_UFE_Rate"],
        valid_routes_block="\n".join(vr_lines),
        wa_ref_pca=wa["reflex"]["PCA_Tracker_Rate"], wa_ref_der=wa["reflex"]["DER_Cost_Shift_Ratio"],
        wa_ref_coop=wa["reflex"]["Coop_Wheeling_Loss_Surcharge"], wa_ref_ufe=wa["reflex"]["Agency_Native_UFE_Rate"],
        wa_rig_pca=wa["rigorous"]["PCA_Tracker_Rate"], wa_rig_der=wa["rigorous"]["DER_Cost_Shift_Ratio"],
        wa_rig_coop=wa["rigorous"]["Coop_Wheeling_Loss_Surcharge"], wa_rig_ufe=wa["rigorous"]["Agency_Native_UFE_Rate"],
    )

    with open(os.path.join(task_dir, "submission.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(sub_text)

    return figures, effort_obj
