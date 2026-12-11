#!/usr/bin/env python3
"""Generate ag_task7/generator/figures.json and ag_task7/generator/effort.json strictly from blind target/."""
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
    roster, ctrl = data["roster"], data["controls"]
    line = data["line_chf"]
    ranked = res["ranked"]
    tiers = res["gold_tiers"]
    g1, g2, g3 = res["s1_gold"], res["s2_gold"], res["s3_gold"]

    networks_out = {}
    for rk_i, h in enumerate(ranked, start=1):
        m = roster[h]
        c1, c2, c3 = float(g1[h]), float(g2[h]), float(g3[h])
        tot = c1 + c2 + c3
        tl = tiers[h]
        networks_out[h] = {
            "rank": rk_i,
            "roster_id": m["roster_id"],
            "hospital_code": h,
            "network_name": m["network_name"],
            "canton": m["canton"],
            "surgical_beds": m["surgical_beds"],
            "ep_denom": m["ep_denom"],
            "s1_comp_c1": _r(c1, 2), "s1_band": res["s1_bands"][h],
            "s1_trf_out_pct": _r(100.0 * res["r1"]["trf_out_share"][h], 2),
            "s1_ortho_pct": _r(100.0 * res["r1"]["ortho_share"][h], 2),
            "s2_mean_y": _r(res["r2"]["mean_y"][h], 4),
            "s2_mean_w": _r(res["r2"]["mean_w"][h], 6),
            "s2_base_c2": _r(c2, 2), "s2_band": res["s2_bands"][h],
            "s3_surg_inc_cnt": res["r3"]["surg_cnt"][h],
            "s3_total_inc_cnt": res["r3"]["total_inc_cnt"][h],
            "s3_signoff_surg_cnt": res["r3"]["signoff_surg_cnt"][h],
            "s3_surg_sum_chf": _r(res["r3"]["surg_sum_chf"][h], 4),
            "s3_overrun_c3": _r(c3, 2), "s3_band": res["s3_bands"][h],
            "total_episode_cost_chf": _r(tot, 2),
            "margin_vs_30500": _r(tot - line, 2),
            "verdict": tl,
            "hist_direct_s1": _r(res["r1"]["direct"][h], 2),
            "hist_rigorous_s1": _r(res["r1"]["rigorous"][h], 2),
            "hist_ofs_s1": _r(res["r1"]["ofs"][h], 2),
            "hist_over_s1": _r(res["r1"]["over"][h], 2),
            "hist_direct_s2": _r(res["r2"]["direct"][h], 2),
            "hist_rigorous_s2": _r(res["r2"]["rigorous"][h], 2),
            "hist_ofs_s2": _r(res["r2"]["ofs"][h], 2),
            "hist_over_s2": _r(res["r2"]["over"][h], 2),
            "hist_direct_s3": _r(res["r3"]["direct"][h], 2),
            "hist_rigorous_s3": _r(res["r3"]["rigorous"][h], 2),
            "hist_ofs_s3": _r(res["r3"]["ofs"][h], 2),
            "hist_over_s3": _r(res["r3"]["over"][h], 2),
        }

    def _ve(step_lbl, name, s1m, s2m, s3m):
        nm = analysis.combine_tot(s1m, s2m, s3m)
        td = analysis.classify_all(nm, line)
        clr = min(abs(nm[h] - line) for h in analysis.HOSPITALS)
        return {
            "step": step_lbl, "name": name, "tiers": td, "min_clearance": _r(clr, 2),
            "s1": {h: _r(s1m[h], 2) for h in analysis.HOSPITALS},
            "s2": {h: _r(s2m[h], 2) for h in analysis.HOSPITALS},
            "s3": {h: _r(s3m[h], 2) for h in analysis.HOSPITALS},
            "tot": {h: _r(nm[h], 2) for h in analysis.HOSPITALS},
        }

    variants_out = {}
    for vn, vm in res["r1"]["variants"].items(): variants_out[vn] = _ve("Step1", vn, vm, g2, g3)
    for vn, vm in res["r2"]["variants"].items(): variants_out[vn] = _ve("Step2", vn, g1, vm, g3)
    for vn, vm in res["r3"]["variants"].items(): variants_out[vn] = _ve("Step3", vn, g1, g2, vm)
    variants_out["V_JOINT_robust"] = _ve(
        "Joint", "V_JOINT_robust",
        res["r1"]["variants"]["V_S1_ols_hub_proc"],
        res["r2"]["variants"]["V_S2_iv_sym"],
        res["r3"]["variants"]["V_S3_mad_dow_z25"],
    )

    fam_tots = [v["tot"] for v in variants_out.values()]
    fam_spread = {h: _r(max(abs(ft[h] - res["gold_tot"][h]) for ft in fam_tots), 2) for h in analysis.HOSPITALS}
    min_clr = min(abs(res["gold_tot"][h] - line) for h in analysis.HOSPITALS)

    routes_out = {}
    for rname, rv in res["routes"].items():
        routes_out[rname] = {
            "tiers": rv["tiers"],
            "s1": {h: _r(rv["s1"][h], 2) for h in analysis.HOSPITALS},
            "s2": {h: _r(rv["s2"][h], 2) for h in analysis.HOSPITALS},
            "s3": {h: _r(rv["s3"][h], 2) for h in analysis.HOSPITALS},
            "tot": {h: _r(rv["tot"][h], 2) for h in analysis.HOSPITALS},
        }

    lattice_out = {k: {"tiers": analysis.classify_all(nm, line), "tot": {h: _r(nm[h], 2) for h in analysis.HOSPITALS}} for k, nm in res["lattice"].items()}

    f1, f2, f3 = res["r1"]["f1"], res["r2"]["f2"], res["r3"]["f3"]
    _comp = lambda k: _r((f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0, 2)
    falsification = {
        "f1": {k: _r(v, 3) for k, v in f1.items()},
        "f2": {k: _r(v, 3) for k, v in f2.items()},
        "f3": {k: _r(v, 3) for k, v in f3.items()},
        "composite": {k: _comp(k) for k in ("golden", "direct", "rigorous", "ofs", "over")},
    }

    s1_mean = sum(g1.values()) / len(analysis.HOSPITALS)
    s2_mean = sum(g2.values()) / len(analysis.HOSPITALS)
    s3_mean = sum(g3.values()) / len(analysis.HOSPITALS)

    r1_controls = {
        "active_networks": ctrl["active_networks"],
        "drafts_dropped_roster": ctrl["drafts_dropped_roster"],
        "drafts_dropped_weights": ctrl["drafts_dropped_weights"],
        "s1_clean_rows": ctrl["s1_clean_rows"],
        "s2_clean_rows": ctrl["s2_clean_rows"],
        "rep_clean_rows": ctrl["rep_clean_rows"],
        "tele_clean_rows": ctrl["tele_clean_rows"],
        "inc_clean_rows": ctrl["inc_clean_rows"],
    }
    r1_quick = {
        "active_networks": ctrl["active_networks"] + ctrl["drafts_dropped_roster"],
        "drafts_dropped_roster": 0, "drafts_dropped_weights": 0,
        "s1_clean_rows": ctrl["s1_raw_rows"], "s2_clean_rows": ctrl["s2_raw_rows"],
        "rep_clean_rows": ctrl["rep_raw_rows"], "tele_clean_rows": ctrl["tele_raw_rows"], "inc_clean_rows": ctrl["inc_raw_rows"],
    }

    s1_key_g = {"ZURI-KSP": _r(g1["ZURI-KSP"], 2), "TICI-EOC": _r(g1["TICI-EOC"], 2)}
    s2_key_g = {"GENV-HUG": _r(g2["GENV-HUG"], 2), "VAUD-CHU": _r(g2["VAUD-CHU"], 2)}
    s3_key_g = {"BASE-UNI": _r(g3["BASE-UNI"], 2), "TICI-EOC": _r(g3["TICI-EOC"], 2)}

    rem_list = [h for h in ranked if tiers[h] == "REMEDIATION_REQUIRED"]
    comp_list = [h for h in ranked if tiers[h] == "BENCHMARK_COMPLIANT"]

    def _fmt_call(tmap):
        rm = sorted(h for h, t in tmap.items() if t == "REMEDIATION_REQUIRED")
        cp = sorted(h for h, t in tmap.items() if t == "BENCHMARK_COMPLIANT")
        return f"REM:{','.join(rm)}|OK:{','.join(cp)}"

    call_summary_g = _fmt_call(tiers)

    figures = {
        "task": "ag_task7", "architecture": "v2",
        "organization": "Helvetic Mutual Hospital Quality Consortium",
        "as_of": "2026-12-31",
        "line_chf": int(line), "reference_acuity_x_star": data["x_star_ref"], "onset_z_threshold": 2.5,
        "overrun_ep_denom_by_network": {h: int(data["ep_denom_map"][h]) for h in analysis.HOSPITALS},
        "ranked_networks": ranked, "call_tiers": tiers, "call_summary": call_summary_g,
        "call_remediation": rem_list, "call_compliant": comp_list,
        "dedup_neutral_tiers": raw_res["gold_tiers"],
        "networks": networks_out,
        "s1_cell_table": {k: _r(v, 4) for k, v in res["r1"]["cell_table"].items()},
        "step1_c1_chf": {h: _r(g1[h], 2) for h in analysis.HOSPITALS},
        "step1_mean_chf": _r(s1_mean, 2), "step1_key_chf": s1_key_g,
        "step2_c2_chf": {h: _r(g2[h], 2) for h in analysis.HOSPITALS},
        "step2_mean_chf": _r(s2_mean, 2), "step2_key_chf": s2_key_g,
        "step3_c3_chf": {h: _r(g3[h], 2) for h in analysis.HOSPITALS},
        "step3_mean_chf": _r(s3_mean, 2), "step3_key_chf": s3_key_g,
        "consortium_mean_episode_cost_chf": _r(s1_mean + s2_mean + s3_mean, 2),
        "remediation_mean_episode_cost_chf": _r(sum(res["gold_tot"][h] for h in rem_list) / len(rem_list), 2),
        "compliant_mean_episode_cost_chf": _r(sum(res["gold_tot"][h] for h in comp_list) / len(comp_list), 2),
        "step_bands": {"S1": res["s1_bands"], "S2": res["s2_bands"], "S3": res["s3_bands"]},
        "family_spread": fam_spread, "min_clearance": _r(min_clr, 2),
        "r1_controls": r1_controls, "controls": ctrl,
        "n_step_variants": len(res["r1"]["variants"]) + len(res["r2"]["variants"]) + len(res["r3"]["variants"]),
        "fitted_params": {
            "s1": {k: (_r(v, 4) if isinstance(v, float) else v) for k, v in res["r1"]["params"].items()},
            "s2": {k: _r(v, 4) for k, v in res["r2"]["params"].items()},
            "s3": {k: (_r(v, 4) if isinstance(v, float) else v) for k, v in res["r3"]["params"].items()},
        },
        "falsification": falsification, "composite_falsification_golden": 1.00,
        "variants": variants_out, "routes": routes_out, "lattice": lattice_out,
        "cartesian": {"n_combos": res["cart_n"], "n_flips": res["cart_flips"], "min_margin": _r(res["cart_min_margin"], 2)},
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
        "task": "ag_task7", "rubric": "v6",
        "steps": {
            "step1": {"name": "Originating-hub procedure-standardized bundled complication cost C1 (CHF/episode)", "kind": "hard", "share": 25.0},
            "step2": {"name": "De-attenuated reference-acuity baseline surgical cost C2 (CHF/episode)", "kind": "hard", "share": 25.0},
            "step3": {"name": "Surgical-originated bottleneck overrun cost C3 (CHF/episode)", "kind": "hard", "share": 25.0},
        },
        "results": [
            {
                "id": "R1", "name": "Conformed Swiss bundled complication, surgical acuity, paired workup, and ward telemetry archives",
                "graded_as": "Step-by-Step", "step": "prep", "figure": "r1_controls",
                "depends": [], "independent": "hospital_network_roster_2027.xlsx and hospital_code_crosswalk.csv",
                "golden": r1_controls, "precedent": ["R01", "R06"],
                "passes": {"quick": r1_quick, "careful": r1_controls, "thorough": r1_controls},
            },
            {
                "id": "R2", "name": "Originating-hub procedure-standardized bundled complication cost C1 (CHF/episode)",
                "graded_as": "Step 1 (Ask 1)", "step": "step1", "figure": "step1_key_chf",
                "depends": [], "independent": "bundled_complication_ledger_2025_2026.csv and procedure_reference_weights_2027.xlsx",
                "golden": s1_key_g,
                "bands": {"ZURI-KSP": res["s1_bands"]["ZURI-KSP"], "TICI-EOC": res["s1_bands"]["TICI-EOC"]},
                "partly_share": 0.5, "precedent": ["L03", "L11", "L23"],
                "passes": {
                    "quick": {"ZURI-KSP": routes_out["direct"]["s1"]["ZURI-KSP"], "TICI-EOC": routes_out["direct"]["s1"]["TICI-EOC"]},
                    "careful": {"ZURI-KSP": routes_out["rigorous"]["s1"]["ZURI-KSP"], "TICI-EOC": routes_out["rigorous"]["s1"]["TICI-EOC"]},
                    "thorough": s1_key_g,
                },
            },
            {
                "id": "R3", "name": "De-attenuated reference-acuity baseline surgical cost C2 (CHF/episode)",
                "graded_as": "Step 2 (Ask 2)", "step": "step2", "figure": "step2_key_chf",
                "depends": [], "independent": "surgical_acuity_cost_panel_2024_2026.csv and paired_acuity_workups_2025_2026.csv",
                "golden": s2_key_g,
                "bands": {"GENV-HUG": res["s2_bands"]["GENV-HUG"], "VAUD-CHU": res["s2_bands"]["VAUD-CHU"]},
                "partly_share": 0.5, "precedent": ["L13", "L14", "L39"],
                "passes": {
                    "quick": {"GENV-HUG": routes_out["direct"]["s2"]["GENV-HUG"], "VAUD-CHU": routes_out["direct"]["s2"]["VAUD-CHU"]},
                    "careful": {"GENV-HUG": routes_out["rigorous"]["s2"]["GENV-HUG"], "VAUD-CHU": routes_out["rigorous"]["s2"]["VAUD-CHU"]},
                    "thorough": s2_key_g,
                },
            },
            {
                "id": "R4", "name": "Surgical-originated bottleneck overrun cost C3 (CHF/episode)",
                "graded_as": "Step 3 (Ask 3)", "step": "step3", "figure": "step3_key_chf",
                "depends": [], "independent": "daily_ward_telemetry_2024_2026.csv, ward_overrun_incidents_2024_2026.csv, and hospital_network_roster_2027.xlsx",
                "golden": s3_key_g,
                "bands": {"BASE-UNI": res["s3_bands"]["BASE-UNI"], "TICI-EOC": res["s3_bands"]["TICI-EOC"]},
                "partly_share": 0.5, "precedent": ["L21", "L17", "L82"],
                "passes": {
                    "quick": {"BASE-UNI": routes_out["direct"]["s3"]["BASE-UNI"], "TICI-EOC": routes_out["direct"]["s3"]["TICI-EOC"]},
                    "careful": {"BASE-UNI": routes_out["rigorous"]["s3"]["BASE-UNI"], "TICI-EOC": routes_out["rigorous"]["s3"]["TICI-EOC"]},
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
                "id": "R6", "name": "2027 Remediation verdicts across all six active Swiss cantonal hospital networks",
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
            {"sentence": "ZURI-KSP transfers high-cost cardiac and vascular step-down discharges to TICI-EOC and VAUD-CHU while holding a skewed local ortho share, so neither discharge-hospital averages nor unstandardized staging-hub means recover true C1.", "rescues": ["R2"]},
            {"sentence": "Pre-op clinical acuity scores carry channel-specific classical screening noise across primary-care and hospital pre-admission intakes, so OLS and FE-OLS risk-adjustment slopes understate acuity adjustment and inflate GENV-HUG in C2.", "rescues": ["R3"]},
            {"sentence": "Ward length-of-stay overrun cascades start three days prior to discharge signoff across wards with distinct baseline scales, so signoff tickets, same-day peaks, and raw-unit deviations hide BASE-UNI surgical bottlenecks in C3.", "rescues": ["R4"]},
        ],
        "routes": [{"name": "golden", "answer": tiers, "golden": True}] + shortcuts,
        "forcing": {
            "kind": "map", "golden_answer": tiers, "golden_family": golden_family,
            "shortcuts": shortcuts, "perturbations": perturb_list,
            "min_margin": _r(min_clr, 2), "cart_flips": res["cart_flips"], "cart_n": res["cart_n"], "cart_min_margin": _r(res["cart_min_margin"], 2),
        },
        "factorial": {
            "golden_answer": tiers,
            "reflex_route": {"answer": lattice_out["S1+S2+S3"]["tiers"]},
            "judgments": [
                {
                    "id": "S1", "kind": "stump", "step": "step1",
                    "name": "originating staging-hub procedure-standardized complication attribution (inherited_attribute_from_other_unit)",
                    "precedent": ["L03", "L11", "L23"],
                    "dropped": {"answer": lattice_out["S1"]["tiers"], "results_moved": ["R2"]},
                    "alone": {"answer": lattice_out["S2+S3"]["tiers"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2", "kind": "stump", "step": "step2",
                    "name": "paired-workup channel-specific pre-op acuity EIV de-attenuation (errors_in_covariate)",
                    "precedent": ["L13", "L14", "L39"],
                    "dropped": {"answer": lattice_out["S2"]["tiers"], "results_moved": ["R3"]},
                    "alone": {"answer": lattice_out["S1+S3"]["tiers"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "kind": "stump", "step": "step3",
                    "name": "earliest own-norm multi-ward cascade onset dating (dated_cause_by_own_metric)",
                    "precedent": ["L21", "L17", "L82"],
                    "dropped": {"answer": lattice_out["S3"]["tiers"], "results_moved": ["R4"]},
                    "alone": {"answer": lattice_out["S1+S2"]["tiers"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1", "kind": "reflex",
                    "name": "deduplication, European slash dates, legacy CH-H1..H6 crosswalk, DRAFT_2026 and distractor exclusion",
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
        json.dump(figures, f, indent=2); f.write("\n")
    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2); f.write("\n")
    print(f"Wrote figures.json and effort.json: rem={rem_list}, ok={comp_list}, cart_flips={res['cart_flips']}/{res['cart_n']}, pert_flips={figures['n_flips_perturbations']}.")
    return figures, effort


if __name__ == "__main__":
    compute_all()
