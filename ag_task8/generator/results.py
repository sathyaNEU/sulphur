#!/usr/bin/env python3
"""Generate ag_task8/generator/figures.json and effort.json strictly from blind target/."""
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
    line = pol["line_rate"]
    ranked = res["ranked"]
    tiers = res["gold_tiers"]
    g1, g2, g3 = res["s1_gold"], res["s2_gold"], res["s3_gold"]

    regions_out = {}
    for rk_i, r in enumerate(ranked, start=1):
        rm = roster[r]
        f1_v, f2_v, f3_v = float(g1[r]), float(g2[r]), float(g3[r])
        tot = f1_v + f2_v + f3_v
        pl = data["s2"]["plan_2027"][r]
        regions_out[r] = {
            "rank": rk_i,
            "roster_id": rm["roster_id"],
            "region_code": r,
            "region_name": rm["region_name"],
            "hub_city": rm["hub_city"],
            "pharmacies": rm["pharmacies"],
            "mix_2027": [round(float(x), 4) for x in data["s1"]["mix_2027"][r]],
            "mix_2027_c56_pct": _r(100.0 * (data["s1"]["mix_2027"][r][4] + data["s1"]["mix_2027"][r][5]), 1),
            "s1_alpha_offset": _r(res["r1"]["alpha_r"][r], 4),
            "plan_enr_k": _r(pl["enr_k"], 2),
            "plan_teams": int(pl["teams"]),
            "s2_alpha_base": _r(res["r2"]["alpha_r"][r], 4),
            "policy_date": data["s3"]["policy_date_str"][r],
            "share_2027": _r(data["s3"]["share_2027"][r], 6),
            "share_2027_pct": _r(100.0 * data["s3"]["share_2027"][r], 1),
            "s3_alpha_leg": _r(res["r3"]["alpha_r"][r], 4),
            "s1_adverse_f1": _r(f1_v, 4), "s1_band": res["s1_bands"][r],
            "s2_lapsing_f2": _r(f2_v, 4), "s2_band": res["s2_bands"][r],
            "s3_formulary_f3": _r(f3_v, 4), "s3_band": res["s3_bands"][r],
            "total_nonpersistence_rate": _r(tot, 4),
            "margin_vs_160": _r(tot - line, 4),
            "classification": tiers[r],
            "hist_direct_s1": _r(res["r1"]["direct"][r], 4),
            "hist_rigorous_s1": _r(res["r1"]["rigorous"][r], 4),
            "hist_ofs_s1": _r(res["r1"]["ofs"][r], 4),
            "hist_over_s1": _r(res["r1"]["over"][r], 4),
            "hist_direct_s2": _r(res["r2"]["direct"][r], 4),
            "hist_rigorous_s2": _r(res["r2"]["rigorous"][r], 4),
            "hist_ofs_s2": _r(res["r2"]["ofs"][r], 4),
            "hist_over_s2": _r(res["r2"]["over"][r], 4),
            "hist_direct_s3": _r(res["r3"]["direct"][r], 4),
            "hist_rigorous_s3": _r(res["r3"]["rigorous"][r], 4),
            "hist_ofs_s3": _r(res["r3"]["ofs"][r], 4),
            "hist_over_s3": _r(res["r3"]["over"][r], 4),
        }

    def _v_entry(step_lbl, name, m1, m2, m3):
        nm = analysis.combine_tot(m1, m2, m3)
        td = analysis.call_dict(nm, line)
        clr = min(abs(nm[r] - line) for r in analysis.REGIONS)
        return {
            "step": step_lbl, "name": name, "tiers": td, "min_clearance": _r(clr, 3),
            "s1": {r: _r(m1[r], 4) for r in analysis.REGIONS},
            "s2": {r: _r(m2[r], 4) for r in analysis.REGIONS},
            "s3": {r: _r(m3[r], 4) for r in analysis.REGIONS},
            "tot": {r: _r(nm[r], 4) for r in analysis.REGIONS},
        }

    variants_out = {}
    for vn, vm in res["r1"]["variants"].items(): variants_out[vn] = _v_entry("Step1", vn, vm, g2, g3)
    for vn, vm in res["r2"]["variants"].items(): variants_out[vn] = _v_entry("Step2", vn, g1, vm, g3)
    for vn, vm in res["r3"]["variants"].items(): variants_out[vn] = _v_entry("Step3", vn, g1, g2, vm)
    variants_out["V_JOINT_robust"] = _v_entry(
        "Joint", "V_JOINT_robust",
        res["r1"]["variants"]["V_S1_wls_add_fe"],
        res["r2"]["variants"]["V_S2_wls_seas"],
        res["r3"]["variants"]["V_S3_wls_cell"],
    )

    fam_tots = [v["tot"] for v in variants_out.values()]
    fam_spread = {r: _r(max(abs(ft[r] - res["gold_tot"][r]) for ft in fam_tots), 4) for r in analysis.REGIONS}
    min_clr = min(abs(res["gold_tot"][r] - line) for r in analysis.REGIONS)

    routes_out = {}
    for rname, rv in res["routes"].items():
        routes_out[rname] = {
            "tiers": rv["tiers"],
            "s1": {r: _r(rv["s1"][r], 4) for r in analysis.REGIONS},
            "s2": {r: _r(rv["s2"][r], 4) for r in analysis.REGIONS},
            "s3": {r: _r(rv["s3"][r], 4) for r in analysis.REGIONS},
            "tot": {r: _r(rv["tot"][r], 4) for r in analysis.REGIONS},
        }

    lattice_out = {}
    for k, nmap in res["lattice"].items():
        lattice_out[k] = {"tiers": analysis.call_dict(nmap, line), "tot": {r: _r(nmap[r], 3) for r in analysis.REGIONS}}

    f1, f2, f3 = res["r1"]["f1"], res["r2"]["f2"], res["r3"]["f3"]
    _comp = lambda k: _r((f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0, 2)
    falsification = {
        "f1": {k: _r(v, 3) for k, v in f1.items()},
        "f2": {k: _r(v, 3) for k, v in f2.items()},
        "f3": {k: _r(v, 3) for k, v in f3.items()},
        "composite": {k: _comp(k) for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")},
    }

    s1_mean = sum(g1.values()) / len(analysis.REGIONS)
    s2_mean = sum(g2.values()) / len(analysis.REGIONS)
    s3_mean = sum(g3.values()) / len(analysis.REGIONS)
    int_list = [r for r in ranked if tiers[r] == "INTERVENTION_REQUIRED"]
    std_list = [r for r in ranked if tiers[r] == "STANDARD_MONITORING"]

    def _fmt_call(tmap):
        i_s = sorted(r for r, t in tmap.items() if t == "INTERVENTION_REQUIRED")
        s_s = sorted(r for r, t in tmap.items() if t == "STANDARD_MONITORING")
        return f"INT:{','.join(i_s)}|STD:{','.join(s_s)}"

    call_summary_g = _fmt_call(tiers)

    r1_controls = {
        "active_regions": ctrl["active_regions"],
        "drafts_dropped_total": ctrl["drafts_dropped_total"],
        "s1_clean_rows": ctrl["s1_clean_rows"],
        "s2_clean_rows": ctrl["s2_clean_rows"],
        "s3_clean_rows": ctrl["s3_clean_rows"],
    }
    r1_quick = {
        "active_regions": ctrl["active_regions"] + ctrl["drafts_dropped_roster"],
        "drafts_dropped_total": 0,
        "s1_clean_rows": ctrl["s1_raw_rows"],
        "s2_clean_rows": ctrl["s2_raw_rows"],
        "s3_clean_rows": ctrl["s3_raw_rows"],
    }

    s1_key_g = {"ROSK-SJA": _r(g1["ROSK-SJA"], 2), "KOBE-HOV": _r(g1["KOBE-HOV"], 2)}
    s2_key_g = {"ODEN-SYD": _r(g2["ODEN-SYD"], 2), "AALB-NOR": _r(g2["AALB-NOR"], 2)}
    s3_key_g = {"ESBJ-VES": _r(g3["ESBJ-VES"], 2), "AALB-NOR": _r(g3["AALB-NOR"], 2)}

    figures = {
        "task": "ag_task8", "architecture": "v2",
        "organization": "Danish Regional Pharmacovigilance and Dispensing Network",
        "as_of": "2026-12-31",
        "line_rate": int(line), "rate_basis_py": 1000, "n_cycles": 6, "n_months_year": 12,
        "ranked_regions": ranked, "call_tiers": tiers, "call_summary": call_summary_g,
        "call_intervention": int_list, "call_standard": std_list,
        "dedup_neutral_tiers": raw_res["gold_tiers"],
        "regions": regions_out,
        "step1_theta_k": [_r(x, 4) for x in res["r1"]["theta_k"]],
        "step1_f1": {r: _r(g1[r], 2) for r in analysis.REGIONS},
        "step1_mean": _r(s1_mean, 2), "step1_key_rate": s1_key_g,
        "step2_f2": {r: _r(g2[r], 2) for r in analysis.REGIONS},
        "step2_mean": _r(s2_mean, 2), "step2_key_rate": s2_key_g,
        "step3_f3": {r: _r(g3[r], 2) for r in analysis.REGIONS},
        "step3_mean": _r(s3_mean, 2), "step3_key_rate": s3_key_g,
        "network_mean_rate": _r(s1_mean + s2_mean + s3_mean, 2),
        "intervention_mean_rate": _r(sum(res["gold_tot"][r] for r in int_list) / len(int_list), 2),
        "standard_mean_rate": _r(sum(res["gold_tot"][r] for r in std_list) / len(std_list), 2),
        "step_bands": {"S1": res["s1_bands"], "S2": res["s2_bands"], "S3": res["s3_bands"]},
        "family_spread": fam_spread, "min_clearance": _r(min_clr, 3),
        "r1_controls": r1_controls, "controls": ctrl,
        "n_per_step_variants": len(res["r1"]["variants"]),
        "n_s1_variants": len(res["r1"]["variants"]),
        "n_s2_variants": len(res["r2"]["variants"]),
        "n_s3_variants": len(res["r3"]["variants"]),
        "n_step_variants": len(res["r1"]["variants"]) + len(res["r2"]["variants"]) + len(res["r3"]["variants"]),
        "rosk_s1_only_linear_tot": _r(res["r1"]["rigorous"]["ROSK-SJA"] + g2["ROSK-SJA"] + g3["ROSK-SJA"], 2),
        "fitted_params": {
            "s1": {k: _r(v, 4) for k, v in res["r1"]["params"].items()},
            "s2": {k: _r(v, 4) for k, v in res["r2"]["params"].items()},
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
        "task": "ag_task8", "rubric": "v6",
        "steps": {
            "step1": {"name": "Multi-cycle adverse discontinuation rate F1 (per 1,000 py)", "kind": "hard", "share": 25.0},
            "step2": {"name": "Outreach-adjusted routine lapsing rate F2 (per 1,000 py)", "kind": "hard", "share": 25.0},
            "step3": {"name": "Renewal-cohort formulary conversion discontinuation rate F3 (per 1,000 py)", "kind": "hard", "share": 25.0},
        },
        "results": [
            {
                "id": "R1", "name": "Conformed refill-cycle, outreach-panel, and formulary-renewal archives",
                "graded_as": "Step-by-Step", "step": "prep", "figure": "r1_controls",
                "depends": [], "independent": "regional_pharmacy_roster_2027.xlsx and region_code_crosswalk.csv",
                "golden": r1_controls, "precedent": ["R01", "R06"],
                "passes": {"quick": r1_quick, "careful": r1_controls, "thorough": r1_controls},
            },
            {
                "id": "R2", "name": "Multi-cycle adverse discontinuation rate F1 (per 1,000 py)",
                "graded_as": "Step 1 (Ask 1)", "step": "step1", "figure": "step1_key_rate",
                "depends": [], "independent": "titration_cycle_adverse_events_2024_2026.csv and cohort_cycle_mix_plan_2027.xlsx",
                "golden": s1_key_g,
                "bands": {"ROSK-SJA": res["s1_bands"]["ROSK-SJA"], "KOBE-HOV": res["s1_bands"]["KOBE-HOV"]},
                "partly_share": 0.5, "precedent": ["L21", "L11", "L25"],
                "passes": {
                    "quick": {"ROSK-SJA": _r(routes_out["direct"]["s1"]["ROSK-SJA"], 2), "KOBE-HOV": _r(routes_out["direct"]["s1"]["KOBE-HOV"], 2)},
                    "careful": {"ROSK-SJA": _r(routes_out["rigorous"]["s1"]["ROSK-SJA"], 2), "KOBE-HOV": _r(routes_out["rigorous"]["s1"]["KOBE-HOV"], 2)},
                    "thorough": s1_key_g,
                },
            },
            {
                "id": "R3", "name": "Outreach-adjusted routine lapsing rate F2 (per 1,000 py)",
                "graded_as": "Step 2 (Ask 2)", "step": "step2", "figure": "step2_key_rate",
                "depends": [], "independent": "monthly_outreach_lapsing_panel_2024_2026.csv and outreach_staffing_plan_2027.xlsx",
                "golden": s2_key_g,
                "bands": {"ODEN-SYD": res["s2_bands"]["ODEN-SYD"], "AALB-NOR": res["s2_bands"]["AALB-NOR"]},
                "partly_share": 0.5, "precedent": ["L14", "L06", "L17"],
                "passes": {
                    "quick": {"ODEN-SYD": _r(routes_out["direct"]["s2"]["ODEN-SYD"], 2), "AALB-NOR": _r(routes_out["direct"]["s2"]["AALB-NOR"], 2)},
                    "careful": {"ODEN-SYD": _r(routes_out["rigorous"]["s2"]["ODEN-SYD"], 2), "AALB-NOR": _r(routes_out["rigorous"]["s2"]["AALB-NOR"], 2)},
                    "thorough": s2_key_g,
                },
            },
            {
                "id": "R4", "name": "Renewal-cohort formulary conversion discontinuation rate F3 (per 1,000 py)",
                "graded_as": "Step 3 (Ask 3)", "step": "step3", "figure": "step3_key_rate",
                "depends": [], "independent": "formulary_renewal_discontinuations_2024_2026.csv and formulary_transition_schedule_2027.xlsx",
                "golden": s3_key_g,
                "bands": {"ESBJ-VES": res["s3_bands"]["ESBJ-VES"], "AALB-NOR": res["s3_bands"]["AALB-NOR"]},
                "partly_share": 0.5, "precedent": ["L07", "L23", "L39"],
                "passes": {
                    "quick": {"ESBJ-VES": _r(routes_out["direct"]["s3"]["ESBJ-VES"], 2), "AALB-NOR": _r(routes_out["direct"]["s3"]["AALB-NOR"], 2)},
                    "careful": {"ESBJ-VES": _r(routes_out["rigorous"]["s3"]["ESBJ-VES"], 2), "AALB-NOR": _r(routes_out["rigorous"]["s3"]["AALB-NOR"], 2)},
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
                "id": "R6", "name": "2027 Mandatory Adherence Intervention designations across all six active regions",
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
            {"sentence": "Adverse discontinuation stays flat across consecutive refill cycles 1-4 before jumping sharply at cycles 5-6, so neither raw regional averages nor linear-in-cycle GLMs recover F1 for ROSK-SJA and KOBE-HOV.", "rescues": ["R2"]},
            {"sentence": "Each clinical pharmacist outreach team resolves a fixed absolute count of impending lapses per team-year rather than a constant percentage of panel enrollment, so doubling ODEN-SYD's panel dilutes protection per 1,000 patients in F2.", "rescues": ["R3"]},
            {"sentence": "Biosimilar pen conversion takes effect on each patient's annual prescription renewal anniversary month, so ESBJ-VES's July-2026 rollout exposed only 25% of H2-2026 patient-days versus 87.5% in 2027 in F3.", "rescues": ["R4"]},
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
                    "name": "nonlinear cumulative refill-cycle toxicity response across cycles 1-6 (repeated_exposure_response)",
                    "precedent": ["L21", "L11", "L25"],
                    "dropped": {"answer": lattice_out["S1"]["tiers"], "results_moved": ["R2"]},
                    "alone": {"answer": lattice_out["S2+S3"]["tiers"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2", "kind": "stump", "step": "step2",
                    "name": "fixed-count clinical pharmacist outreach capacity divided by 2027 enrollment (fixed_count_effect_rescaled)",
                    "precedent": ["L14", "L06", "L17"],
                    "dropped": {"answer": lattice_out["S2"]["tiers"], "results_moved": ["R3"]},
                    "alone": {"answer": lattice_out["S1+S3"]["tiers"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "kind": "stump", "step": "step3",
                    "name": "annual prescription renewal-anniversary staggered biosimilar exposure integration (staggered_conversion_at_renewal)",
                    "precedent": ["L07", "L23", "L39"],
                    "dropped": {"answer": lattice_out["S3"]["tiers"], "results_moved": ["R4"]},
                    "alone": {"answer": lattice_out["S1+S2"]["tiers"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1", "kind": "reflex",
                    "name": "deduplication, Danish slash dates, legacy DK-R1..R6 crosswalk, DRAFT_2026 and distractor exclusion",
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
        f"Wrote figures.json and effort.json: int={int_list}, std={std_list}, "
        f"cart_flips={res['cart_flips']}/{res['cart_n']}, pert_flips={figures['n_flips_perturbations']}."
    )
    return figures, effort


if __name__ == "__main__":
    compute_all()
