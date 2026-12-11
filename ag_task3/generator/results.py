#!/usr/bin/env python3
"""Generate ag_task3/generator/figures.json and effort.json strictly from blind target/."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")


def _r(val, nd=4):
    return round(float(val), nd)


def compute_all(target_dir: str | None = None):
    target_dir = target_dir or os.path.join(TASK_DIR, "target")
    res = analysis.solve_all(target_dir, dedup=True)
    raw_res = analysis.solve_all(target_dir, dedup=False)

    data = res["data"]
    roster, pol, ctrl = data["roster"], data["policy"], data["controls"]
    line = pol["line_alert"]
    ranked = res["ranked"]
    tiers = res["gold_tiers"]
    g1, g2, g3 = res["s1_gold"], res["s2_gold"], res["s3_gold"]

    districts_out = {}
    for rk_i, d in enumerate(ranked, start=1):
        rm = roster[d]
        a1, a2, a3 = float(g1[d]), float(g2[d]), float(g3[d])
        tot = a1 + a2 + a3
        districts_out[d] = {
            "rank": rk_i,
            "roster_id": rm["roster_id"],
            "district_code": d,
            "district_name": rm["district_name"],
            "hub_city": rm["hub_city"],
            "clinics": rm["clinics"],
            "pop_100k": rm["pop_100k"],
            "cutover_mo": data["s2"]["cutover_mo"][d],
            "chronic_share_2026_pct": _r(100.0 * res["r2"]["chronic_share_26"][d], 1),
            "n_patients_2026": res["r2"]["n_pat_26"][d],
            "outlook_2027": _r(data["s3"]["outlook_2027"][d], 3),
            "s3_alpha_baseline": _r(res["r3"]["alpha_d"][d], 3),
            "s1_local_a1": _r(a1, 4), "s1_band": res["s1_bands"][d],
            "s2_washout_a2": _r(a2, 4), "s2_band": res["s2_bands"][d],
            "s3_sentinel_a3": _r(a3, 4), "s3_band": res["s3_bands"][d],
            "total_anomaly_index": _r(tot, 4),
            "margin_vs_90": _r(tot - line, 4),
            "designation": tiers[d],
            "hist_direct_s1": _r(res["r1"]["direct"][d], 2),
            "hist_rigorous_s1": _r(res["r1"]["rigorous"][d], 2),
            "hist_ofs_s1": _r(res["r1"]["ofs"][d], 2),
            "hist_over_s1": _r(res["r1"]["over"][d], 2),
            "hist_direct_s2": _r(res["r2"]["direct"][d], 2),
            "hist_rigorous_s2": _r(res["r2"]["rigorous"][d], 2),
            "hist_ofs_s2": _r(res["r2"]["ofs"][d], 2),
            "hist_over_s2": _r(res["r2"]["over"][d], 2),
            "hist_direct_s3": _r(res["r3"]["direct"][d], 2),
            "hist_rigorous_s3": _r(res["r3"]["rigorous"][d], 2),
            "hist_ofs_s3": _r(res["r3"]["ofs"][d], 2),
            "hist_over_s3": _r(res["r3"]["over"][d], 2),
        }

    def _v_entry(step_lbl, name, m1, m2, m3):
        nm = analysis.combine_tot(m1, m2, m3)
        td = analysis.call_dict(nm, line)
        clr = min(abs(nm[d] - line) for d in analysis.DISTRICTS)
        return {
            "step": step_lbl, "name": name, "tiers": td, "min_clearance": _r(clr, 3),
            "s1": {d: _r(m1[d], 2) for d in analysis.DISTRICTS},
            "s2": {d: _r(m2[d], 2) for d in analysis.DISTRICTS},
            "s3": {d: _r(m3[d], 2) for d in analysis.DISTRICTS},
            "tot": {d: _r(nm[d], 3) for d in analysis.DISTRICTS},
        }

    variants_out = {}
    for vn, vm in res["r1"]["variants"].items(): variants_out[vn] = _v_entry("Step1", vn, vm, g2, g3)
    for vn, vm in res["r2"]["variants"].items(): variants_out[vn] = _v_entry("Step2", vn, g1, vm, g3)
    for vn, vm in res["r3"]["variants"].items(): variants_out[vn] = _v_entry("Step3", vn, g1, g2, vm)
    variants_out["V_JOINT_robust"] = _v_entry(
        "Joint", "V_JOINT_robust",
        res["r1"]["variants"]["V_S1_spatial_3lag_four"],
        res["r2"]["variants"]["V_S2_weibull_tier"],
        res["r3"]["variants"]["V_S3_iv_sym"],
    )

    fam_tots = [v["tot"] for v in variants_out.values()]
    fam_spread = {d: _r(max(abs(ft[d] - res["gold_tot"][d]) for ft in fam_tots), 4) for d in analysis.DISTRICTS}
    min_clr = min(abs(res["gold_tot"][d] - line) for d in analysis.DISTRICTS)

    routes_out = {}
    for rname, rv in res["routes"].items():
        routes_out[rname] = {
            "tiers": rv["tiers"],
            "s1": {d: _r(rv["s1"][d], 4) for d in analysis.DISTRICTS},
            "s2": {d: _r(rv["s2"][d], 4) for d in analysis.DISTRICTS},
            "s3": {d: _r(rv["s3"][d], 4) for d in analysis.DISTRICTS},
            "tot": {d: _r(rv["tot"][d], 4) for d in analysis.DISTRICTS},
        }

    lattice_out = {}
    for k, nmap in res["lattice"].items():
        lattice_out[k] = {"tiers": analysis.call_dict(nmap, line), "tot": {d: _r(nmap[d], 3) for d in analysis.DISTRICTS}}

    f1, f2, f3 = res["r1"]["f1"], res["r2"]["f2"], res["r3"]["f3"]
    _comp = lambda k: _r((f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0, 2)
    falsification = {
        "f1": {k: _r(v, 3) for k, v in f1.items()},
        "f2": {k: _r(v, 3) for k, v in f2.items()},
        "f3": {k: _r(v, 3) for k, v in f3.items()},
        "composite": {k: _comp(k) for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")},
    }

    s1_mean = sum(g1.values()) / len(analysis.DISTRICTS)
    s2_mean = sum(g2.values()) / len(analysis.DISTRICTS)
    s3_mean = sum(g3.values()) / len(analysis.DISTRICTS)

    r1_controls = {
        "active_districts": ctrl["active_districts"],
        "drafts_dropped_roster": ctrl["drafts_dropped_roster"],
        "drafts_dropped_outlook": ctrl["drafts_dropped_outlook"],
        "s1_clean_rows": ctrl["s1_clean_rows"],
        "s2_clean_rows": ctrl["s2_clean_rows"],
        "s3_clean_rows": ctrl["s3_clean_rows"],
        "rep_clean_rows": ctrl["rep_clean_rows"],
    }
    r1_quick = {
        "active_districts": ctrl["active_districts"] + ctrl["drafts_dropped_roster"],
        "drafts_dropped_roster": 0, "drafts_dropped_outlook": 0,
        "s1_clean_rows": ctrl["s1_raw_rows"], "s2_clean_rows": ctrl["s2_raw_rows"],
        "s3_clean_rows": ctrl["s3_raw_rows"], "rep_clean_rows": ctrl["rep_raw_rows"],
    }

    s1_key_g = {"LISB-TEJ": _r(g1["LISB-TEJ"], 2), "NORT-POR": _r(g1["NORT-POR"], 2)}
    s2_key_g = {"ALGA-FAR": _r(g2["ALGA-FAR"], 2), "CENT-COI": _r(g2["CENT-COI"], 2)}
    s3_key_g = {"BEIR-VIS": _r(g3["BEIR-VIS"], 2), "ALEN-EVO": _r(g3["ALEN-EVO"], 2)}

    stage2_list = [d for d in ranked if tiers[d] == "STAGE_2_RESPONSE"]
    stage1_list = [d for d in ranked if tiers[d] == "STAGE_1_MONITORING"]

    def _fmt_call(tmap):
        s2_s = sorted(d for d, t in tmap.items() if t == "STAGE_2_RESPONSE")
        s1_s = sorted(d for d, t in tmap.items() if t == "STAGE_1_MONITORING")
        return f"STAGE2:{','.join(s2_s)}|STAGE1:{','.join(s1_s)}"

    call_summary_g = _fmt_call(tiers)

    figures = {
        "task": "ag_task3", "architecture": "v2",
        "organization": "Instituto Regional de Vigilancia Epidemiologica de Portugal",
        "as_of": "2026-12-31",
        "line_alert": int(line), "washout_months": 36, "rate_basis_pop": 100000,
        "months_per_year": 12, "epi_weeks_total": 156, "epi_weeks_est": 154, "epi_week_max_index": 155,
        "clinics_total": 144, "clinics_per_district": 24,
        "ranked_districts": ranked, "call_tiers": tiers, "call_summary": call_summary_g,
        "call_stage2": stage2_list, "call_stage1": stage1_list,
        "dedup_neutral_tiers": raw_res["gold_tiers"],
        "districts": districts_out,
        "step1_a1": {d: _r(g1[d], 2) for d in analysis.DISTRICTS},
        "step1_mean": _r(s1_mean, 2), "step1_key_rate": s1_key_g,
        "step2_a2": {d: _r(g2[d], 2) for d in analysis.DISTRICTS},
        "step2_mean": _r(s2_mean, 2), "step2_key_rate": s2_key_g,
        "step3_a3": {d: _r(g3[d], 2) for d in analysis.DISTRICTS},
        "step3_mean": _r(s3_mean, 2), "step3_key_rate": s3_key_g,
        "network_mean_anomaly_index": _r(s1_mean + s2_mean + s3_mean, 2),
        "stage2_mean_anomaly_index": _r(sum(res["gold_tot"][d] for d in stage2_list) / len(stage2_list), 2),
        "step_bands": {"S1": res["s1_bands"], "S2": res["s2_bands"], "S3": res["s3_bands"]},
        "family_spread": fam_spread, "min_clearance": _r(min_clr, 3),
        "r1_controls": r1_controls, "controls": ctrl,
        "n_per_step_variants": len(res["r1"]["variants"]),
        "n_step_variants": len(res["r1"]["variants"]) + len(res["r2"]["variants"]) + len(res["r3"]["variants"]),
        "fitted_params": {
            "s1": {k: _r(v, 4) for k, v in res["r1"]["params"].items()},
            "s2": {k: (_r(v, 4) if isinstance(v, float) else v) for k, v in res["r2"]["params"].items()},
            "s3": {k: _r(v, 4) for k, v in res["r3"]["params"].items()},
        },
        "falsification": falsification, "composite_falsification_golden": 1.00,
        "variants": variants_out, "routes": routes_out, "lattice": lattice_out,
        "cartesian": {"n_combos": res["cart_n"], "n_flips": res["cart_flips"], "min_margin": _r(res["cart_min_margin"], 3)},
        "perturbations": res["perturbations"],
        "n_flips_perturbations": sum(1 for p in res["perturbations"] if not p["same_call"]),
    }

    golden_family = [{"name": vn, "answer": vv["tiers"]} for vn, vv in variants_out.items()]
    shortcuts = [
        {"name": k, "answer": routes_out[k]["tiers"]}
        for k in ("direct", "rigorous", "ofs_S1", "ofs_S2", "ofs_S3", "over_S1", "over_S2", "over_S3", "cutoff", "cutoff_pool_all", "generous", "hedge")
    ]
    perturb_list = [{"name": p["name"], "answer": p["answer"]} for p in res["perturbations"]]

    effort = {
        "task": "ag_task3", "rubric": "v6",
        "steps": {
            "step1": {"name": "Local-origin transmission anomaly A1 (per 100k resident-months)", "kind": "hard", "share": 25.0},
            "step2": {"name": "36-month washout incident episode excess A2 (per 100k resident-months)", "kind": "hard", "share": 25.0},
            "step3": {"name": "Environmental-sentinel excess incidence A3 (per 100k resident-months)", "kind": "hard", "share": 25.0},
        },
        "results": [
            {
                "id": "R1", "name": "Conformed syndromic, EHR, and sentinel surveillance archives",
                "graded_as": "Step-by-Step", "step": "prep", "figure": "r1_controls",
                "depends": [], "independent": "surveillance_district_roster_2027.xlsx and district_code_crosswalk.csv",
                "golden": r1_controls, "precedent": ["R01", "R06"],
                "passes": {"quick": r1_quick, "careful": r1_controls, "thorough": r1_controls},
            },
            {
                "id": "R2", "name": "Local-origin transmission anomaly A1 (per 100k resident-months)",
                "graded_as": "Step 1 (Ask 1)", "step": "step1", "figure": "step1_key_rate",
                "depends": [], "independent": "clinic_weekly_syndromic_panel_2024_2026.csv and interdistrict_referral_flow_matrix_2026.csv",
                "golden": s1_key_g,
                "bands": {"LISB-TEJ": res["s1_bands"]["LISB-TEJ"], "NORT-POR": res["s1_bands"]["NORT-POR"]},
                "partly_share": 0.5, "precedent": ["L23", "L11", "L21"],
                "passes": {
                    "quick": {"LISB-TEJ": routes_out["direct"]["s1"]["LISB-TEJ"], "NORT-POR": routes_out["direct"]["s1"]["NORT-POR"]},
                    "careful": {"LISB-TEJ": routes_out["rigorous"]["s1"]["LISB-TEJ"], "NORT-POR": routes_out["rigorous"]["s1"]["NORT-POR"]},
                    "thorough": s1_key_g,
                },
            },
            {
                "id": "R3", "name": "36-month washout incident episode excess A2 (per 100k resident-months)",
                "graded_as": "Step 2 (Ask 2)", "step": "step2", "figure": "step2_key_rate",
                "depends": [], "independent": "ehr_patient_encounter_history_2020_2026.csv and ehr_platform_cutover_log_2026.csv",
                "golden": s2_key_g,
                "bands": {"ALGA-FAR": res["s2_bands"]["ALGA-FAR"], "CENT-COI": res["s2_bands"]["CENT-COI"]},
                "partly_share": 0.5, "precedent": ["L07", "L14", "L39"],
                "passes": {
                    "quick": {"ALGA-FAR": routes_out["direct"]["s2"]["ALGA-FAR"], "CENT-COI": routes_out["direct"]["s2"]["CENT-COI"]},
                    "careful": {"ALGA-FAR": routes_out["rigorous"]["s2"]["ALGA-FAR"], "CENT-COI": routes_out["rigorous"]["s2"]["CENT-COI"]},
                    "thorough": s2_key_g,
                },
            },
            {
                "id": "R4", "name": "Environmental-sentinel excess incidence A3 (per 100k resident-months)",
                "graded_as": "Step 3 (Ask 3)", "step": "step3", "figure": "step3_key_rate",
                "depends": [], "independent": "sentinel_exposure_surveillance_2024_2026.csv, paired_assay_qc_panel_2025_2026.csv, and environmental_outlook_2027.xlsx",
                "golden": s3_key_g,
                "bands": {"BEIR-VIS": res["s3_bands"]["BEIR-VIS"], "ALEN-EVO": res["s3_bands"]["ALEN-EVO"]},
                "partly_share": 0.5, "precedent": ["L05", "L13", "L03"],
                "passes": {
                    "quick": {"BEIR-VIS": routes_out["direct"]["s3"]["BEIR-VIS"], "ALEN-EVO": routes_out["direct"]["s3"]["ALEN-EVO"]},
                    "careful": {"BEIR-VIS": routes_out["rigorous"]["s3"]["BEIR-VIS"], "ALEN-EVO": routes_out["rigorous"]["s3"]["ALEN-EVO"]},
                    "thorough": s3_key_g,
                },
            },
            {
                "id": "R5", "name": "Native-unit historical falsification diagnostics F1-F3 (composite error ratio)",
                "graded_as": "Step-by-Step", "step": "val", "figure": "composite_falsification_golden",
                "depends": ["R2", "R3", "R4"], "independent": "",
                "golden": 1.00, "band": [0.0, 1.80], "precedent": ["L28"],
                "passes": {"quick": falsification["composite"]["direct"], "careful": falsification["composite"]["rigorous"], "thorough": 1.00},
            },
            {
                "id": "R6", "name": "Stage 2 Outbreak Response designations across all six active districts",
                "graded_as": "Recommendation", "step": "rec", "figure": "call_summary",
                "depends": ["R2", "R3", "R4", "R5"], "independent": "",
                "golden": call_summary_g, "precedent": ["L11"],
                "passes": {
                    "quick": _fmt_call(routes_out["direct"]["tiers"]),
                    "careful": _fmt_call(routes_out["rigorous"]["tiers"]),
                    "thorough": call_summary_g,
                },
            },
        ],
        "hints": [
            {"sentence": "Downstream commuter and hospital-referral victim LISB-TEJ absorbs 1-2 week lagged outbreak waves imported from NORT-POR and CENT-COI, so neither raw consultation averages nor univariate AR(1) baselines separate endogenous transmission A1.", "rescues": ["R2"]},
            {"sentence": "ALGA-FAR migrated to the national EHR in July 2025 leaving 6-18 months of visible history alongside a higher chronic-patient mix, so neither first-in-file screening nor a common 6-month washout window recovers statutory 36-month washout incidence A2.", "rescues": ["R3"]},
            {"sentence": "Classical assay noise across field-portable and regional-lab sentinel kits attenuates OLS and district-season FE-OLS exposure slopes by roughly two-thirds, so high-load BEIR-VIS stays understated without paired QC replicate de-attenuation in A3.", "rescues": ["R4"]},
        ],
        "routes": [{"name": "golden", "answer": tiers, "golden": True}] + shortcuts,
        "forcing": {
            "kind": "map",
            "golden_answer": tiers,
            "golden_family": golden_family,
            "shortcuts": shortcuts,
            "perturbations": perturb_list,
            "min_margin": _r(min_clr, 3),
            "cart_flips": res["cart_flips"],
            "cart_n": res["cart_n"],
            "cart_min_margin": _r(res["cart_min_margin"], 3),
        },
        "factorial": {
            "golden_answer": tiers,
            "reflex_route": {"answer": lattice_out["S1+S2+S3"]["tiers"]},
            "judgments": [
                {
                    "id": "S1", "kind": "stump", "step": "step1",
                    "name": "directed 2-lag commuter and referral spatial-lag separation (propagation_source_vs_victim)",
                    "precedent": ["L23", "L21", "L03"],
                    "dropped": {"answer": lattice_out["S1"]["tiers"], "results_moved": ["R2"]},
                    "alone": {"answer": lattice_out["S2+S3"]["tiers"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2", "kind": "stump", "step": "step2",
                    "name": "tier-stratified asynchronous EHR cutover 36-month washout equalisation (look_back_equalisation)",
                    "precedent": ["L11", "L82", "L17"],
                    "dropped": {"answer": lattice_out["S2"]["tiers"], "results_moved": ["R3"]},
                    "alone": {"answer": lattice_out["S1+S3"]["tiers"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "kind": "stump", "step": "step3",
                    "name": "paired assay QC replicate measurement-error de-attenuation (measurement_error_attenuation)",
                    "precedent": ["L13", "L14", "L39"],
                    "dropped": {"answer": lattice_out["S3"]["tiers"], "results_moved": ["R4"]},
                    "alone": {"answer": lattice_out["S1+S2"]["tiers"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1", "kind": "reflex",
                    "name": "deduplication, European slash dates, legacy PT-D1..D6 crosswalk, DRAFT_2026 and distractor exclusion",
                    "precedent": ["R01", "R06"],
                },
            ],
        },
        "v6_rubric": {
            "recommendation": 15.0,
            "independent_steps": {"step1": 25.0, "step2": 25.0, "step3": 25.0},
            "instruction_following": 10.0,
            "pair_estimate": 10.0,
        },
    }

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures, f, indent=2)
        f.write("\n")
    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")
    print(
        f"Wrote figures.json and effort.json: stage2={stage2_list}, stage1={stage1_list}, "
        f"cart_flips={res['cart_flips']}/{res['cart_n']}, pert_flips={figures['n_flips_perturbations']}."
    )
    return figures, effort


if __name__ == "__main__":
    compute_all()
