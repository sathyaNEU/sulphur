#!/usr/bin/env python3
"""Generate ag_task2/generator/figures.json and ag_task2/generator/effort.json strictly from blind target/."""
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


def compute_all(target_dir=None):
    target_dir = target_dir or os.path.join(TASK_DIR, "target")
    res = analysis.solve_all(target_dir, dedup=True)
    raw_res = analysis.solve_all(target_dir, dedup=False)

    data = res["data"]
    plan, pol, ctrl = data["plan"], data["policy"], data["controls"]
    t1, t2, fund = pol["line_t1"], pol["line_t2"], pol["fund_eur_m"]
    ranked = res["ranked"]
    tiers = res["gold_tiers"]
    g1, g2, g3 = res["s1_gold"], res["s2_gold"], res["s3_gold"]
    tot_all = sum(res["gold_tot"].values())

    districts_out = {}
    for rk_i, r in enumerate(ranked, start=1):
        m = plan[r]
        e1, e2, e3 = float(g1[r]), float(g2[r]), float(g3[r])
        tot = e1 + e2 + e3
        alloc = float(res["gold_alloc"][r])
        share_pct = 100.0 * tot / tot_all
        tl = tiers[r]
        margin = (tot - t1) if tl == "TIER_1_EXPANSION" else (min(tot - t2, t1 - tot) if tl == "TIER_2_STANDARD" else (tot - t2))
        hh = data["s2"]["pop_frame_2027"][r]
        tr_tot = sum(res["r3"]["L_2026"][(r, g)] for g in analysis.INST_GROUPS)
        districts_out[r] = {
            "rank": rk_i,
            "schedule_id": m["schedule_id"],
            "district_code": r,
            "district_name": m["district_name"],
            "e1_corp_k": _r(e1, 4), "e1_band": res["s1_bands"][r],
            "hh_metro_k": _r(hh["METRO_CORE"], 1), "hh_rural_k": _r(hh["REGIONAL_RURAL"], 1),
            "e2_micro_k": _r(e2, 4), "e2_band": res["s2_bands"][r],
            "treasury_total_2026_k": _r(tr_tot, 3),
            "e3_public_k": _r(e3, 4), "e3_band": res["s3_bands"][r],
            "total_active_k": _r(tot, 4),
            "fund_share_pct": _r(share_pct, 4),
            "fund_alloc_eur_m": _r(alloc, 4),
            "margin_vs_nearest_line_k": _r(margin, 4),
            "grant_tier": tl,
            "hist_direct_e1_k": _r(res["r1"]["direct"][r], 2),
            "hist_rigorous_e1_k": _r(res["r1"]["rigorous"][r], 2),
            "hist_ofs_e1_k": _r(res["r1"]["ofs"][r], 2),
            "hist_over_e1_k": _r(res["r1"]["over"][r], 2),
            "hist_direct_e2_k": _r(res["r2"]["direct"][r], 2),
            "hist_rigorous_e2_k": _r(res["r2"]["rigorous"][r], 2),
            "hist_ofs_e2_k": _r(res["r2"]["ofs"][r], 2),
            "hist_over_e2_k": _r(res["r2"]["over"][r], 2),
            "hist_direct_e3_k": _r(res["r3"]["direct"][r], 2),
            "hist_rigorous_e3_k": _r(res["r3"]["rigorous"][r], 2),
            "hist_ofs_e3_k": _r(res["r3"]["ofs"][r], 2),
            "hist_over_e3_k": _r(res["r3"]["over"][r], 2),
        }

    def _ve(step_lbl, name, s1m, s2m, s3m):
        nm = analysis.combine_tot(s1m, s2m, s3m)
        td = analysis.call_dict(nm, t1, t2)
        al = analysis.allocate_fund(nm, fund)
        clr = min(min(abs(nm[r] - t1), abs(nm[r] - t2)) for r in analysis.REGIONS)
        return {
            "step": step_lbl, "name": name, "tiers": td, "min_clearance_k": _r(clr, 3),
            "s1": {r: _r(s1m[r], 2) for r in analysis.REGIONS},
            "s2": {r: _r(s2m[r], 2) for r in analysis.REGIONS},
            "s3": {r: _r(s3m[r], 2) for r in analysis.REGIONS},
            "tot": {r: _r(nm[r], 3) for r in analysis.REGIONS},
            "alloc": {r: _r(al[r], 2) for r in analysis.REGIONS},
        }

    variants_out = {}
    for vn, vm in res["r1"]["variants"].items(): variants_out[vn] = _ve("Step1", vn, vm, g2, g3)
    for vn, vm in res["r2"]["variants"].items(): variants_out[vn] = _ve("Step2", vn, g1, vm, g3)
    for vn, vm in res["r3"]["variants"].items(): variants_out[vn] = _ve("Step3", vn, g1, g2, vm)
    variants_out["V_JOINT_robust"] = _ve(
        "Joint", "V_JOINT_robust",
        res["r1"]["variants"]["V_S1_cell_wmean_direct"],
        res["r2"]["variants"]["V_S2_np_allw_overlap"],
        res["r3"]["variants"]["V_S3_cell_hw_all3yr"],
    )

    fam_tots = [v["tot"] for v in variants_out.values()]
    fam_allocs = [v["alloc"] for v in variants_out.values()]
    fam_spread_k = {r: _r(max(abs(ft[r] - res["gold_tot"][r]) for ft in fam_tots), 4) for r in analysis.REGIONS}
    alloc_bands = {}
    for r in analysis.REGIONS:
        als = [fa[r] for fa in fam_allocs]
        lo, hi = min(als + [res["gold_alloc"][r]]), max(als + [res["gold_alloc"][r]])
        pad = max(0.25 * (hi - lo), 0.35)
        alloc_bands[r] = [round(lo - pad, 2), round(hi + pad, 2)]
        districts_out[r]["alloc_band_eur_m"] = alloc_bands[r]

    min_clr = min(min(abs(res["gold_tot"][r] - t1), abs(res["gold_tot"][r] - t2)) for r in analysis.REGIONS)

    routes_out = {}
    for rname, rv in res["routes"].items():
        routes_out[rname] = {
            "tiers": rv["tiers"],
            "s1": {r: _r(rv["s1"][r], 2) for r in analysis.REGIONS},
            "s2": {r: _r(rv["s2"][r], 2) for r in analysis.REGIONS},
            "s3": {r: _r(rv["s3"][r], 2) for r in analysis.REGIONS},
            "tot": {r: _r(rv["tot"][r], 4) for r in analysis.REGIONS},
            "alloc": {r: _r(rv["alloc"][r], 2) for r in analysis.REGIONS},
        }

    lattice_out = {k: {"tiers": analysis.call_dict(nm, t1, t2), "tot": {r: _r(nm[r], 3) for r in analysis.REGIONS}} for k, nm in res["lattice"].items()}

    f1, f2, f3 = res["r1"]["f1"], res["r2"]["f2"], res["r3"]["f3"]
    _comp = lambda k: _r((f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0, 2)
    falsification = {
        "f1": {k: _r(v, 3) for k, v in f1.items()},
        "f2": {k: _r(v, 3) for k, v in f2.items()},
        "f3": {k: _r(v, 3) for k, v in f3.items()},
        "composite": {k: _comp(k) for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")},
    }

    s1_tot, s2_tot, s3_tot = sum(g1.values()), sum(g2.values()), sum(g3.values())
    r1_controls = {
        "active_districts": ctrl["active_districts"],
        "drafts_dropped_plan": ctrl["drafts_dropped_plan"],
        "drafts_dropped_hh": ctrl["drafts_dropped_hh"],
        "s1_payroll_clean": ctrl["s1_payroll_clean"],
        "s2_clean_rows": ctrl["s2_clean_rows"],
        "s3_clean_rows": ctrl["s3_clean_rows"],
    }
    r1_quick = {
        "active_districts": ctrl["active_districts"] + ctrl["drafts_dropped_plan"],
        "drafts_dropped_plan": 0, "drafts_dropped_hh": 0,
        "s1_payroll_clean": ctrl["s1_payroll_raw"], "s2_clean_rows": ctrl["s2_raw_rows"], "s3_clean_rows": ctrl["s3_raw_rows"],
    }

    s1_key_g = {"UUSI-HEL": _r(g1["UUSI-HEL"], 2), "VARS-TUR": _r(g1["VARS-TUR"], 2)}
    s2_key_g = {"POHJ-OUL": _r(g2["POHJ-OUL"], 2), "UUSI-HEL": _r(g2["UUSI-HEL"], 2)}
    s3_key_g = {"PIRK-TAM": _r(g3["PIRK-TAM"], 2), "VARS-TUR": _r(g3["VARS-TUR"], 2)}

    t1_list = [r for r in ranked if tiers[r] == "TIER_1_EXPANSION"]
    t2_list = [r for r in ranked if tiers[r] == "TIER_2_STANDARD"]
    t3_list = [r for r in ranked if tiers[r] == "TIER_3_MAINTENANCE"]

    def _fmt_call(tmap):
        g_1 = sorted(r for r, t in tmap.items() if t == "TIER_1_EXPANSION")
        g_2 = sorted(r for r, t in tmap.items() if t == "TIER_2_STANDARD")
        g_3 = sorted(r for r, t in tmap.items() if t == "TIER_3_MAINTENANCE")
        return f"T1:{','.join(g_1)}|T2:{','.join(g_2)}|T3:{','.join(g_3)}"

    call_summary_g = _fmt_call(tiers)

    figures = {
        "task": "ag_task2", "architecture": "v2",
        "organization": "Finnish Municipal Statistics and Register Office", "as_of": "2026-12-31",
        "fund_eur_m": fund, "line_t1_k": t1, "line_t2_k": t2,
        "equalization_year": 2027, "fte_to_k_divisor": 1000, "qtrs_per_year": 4, "qtrs_x_k_divisor": 4000,
        "ranked_districts": ranked, "call_tiers": tiers, "call_summary": call_summary_g,
        "call_tier1": t1_list, "call_tier2": t2_list, "call_tier3": t3_list,
        "dedup_neutral_tiers": raw_res["gold_tiers"],
        "districts": districts_out,
        "step1_e1_k": {r: _r(g1[r], 2) for r in analysis.REGIONS},
        "step1_total_k": _r(s1_tot, 2), "step1_key_k": s1_key_g,
        "step2_e2_k": {r: _r(g2[r], 2) for r in analysis.REGIONS},
        "step2_total_k": _r(s2_tot, 2), "step2_key_k": s2_key_g,
        "step3_e3_k": {r: _r(g3[r], 2) for r in analysis.REGIONS},
        "step3_total_k": _r(s3_tot, 2), "step3_key_k": s3_key_g,
        "national_total_active_k": _r(tot_all, 2),
        "fund_alloc_eur_m": {r: _r(res["gold_alloc"][r], 2) for r in analysis.REGIONS},
        "step_bands": {"S1": res["s1_bands"], "S2": res["s2_bands"], "S3": res["s3_bands"], "ALLOC": alloc_bands},
        "family_spread_k": fam_spread_k, "min_clearance_k": _r(min_clr, 3),
        "r1_controls": r1_controls, "controls": ctrl,
        "n_step_variants": len(res["r1"]["variants"]) + len(res["r2"]["variants"]) + len(res["r3"]["variants"]),
        "s3_cell_table": {
            f"{r}__{g}": {"L_2026_k": _r(res["r3"]["L_2026"][(r, g)], 4), "p_core_2026": _r(res["r3"]["p_26_hw"][(r, g)], 4)}
            for r in analysis.REGIONS for g in analysis.INST_GROUPS
        },
        "fitted_params": {
            "s1": {k: (_r(v, 3) if isinstance(v, float) else v) for k, v in res["r1"]["params"].items()},
            "s2": {k: _r(v, 3) for k, v in res["r2"]["params"].items()},
            "s3": {k: _r(v, 4) for k, v in res["r3"]["params"].items()},
        },
        "falsification": falsification, "composite_falsification_golden": 1.00,
        "variants": variants_out, "routes": routes_out, "lattice": lattice_out,
        "cartesian": {"n_combos": res["cart_n"], "n_flips": res["cart_flips"], "min_margin_k": _r(res["cart_min_margin"], 3)},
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
        "task": "ag_task2", "rubric": "v6",
        "steps": {
            "step1": {"name": "Conformed 2027 corporate payroll physical-workplace active employment E1 (k FTE)", "kind": "hard", "share": 25.0},
            "step2": {"name": "Harmonized 2027 Wave-1 CAPI-equivalent micro-enterprise employment E2 (k FTE)", "kind": "hard", "share": 25.0},
            "step3": {"name": "Two-source cell-stratified 2027 public core-statutory employment E3 (k FTE)", "kind": "hard", "share": 25.0},
        },
        "results": [
            {
                "id": "R1", "name": "Conformed Finnish payroll, workplace directory, micro-enterprise survey, Treasury frame, and e-HR extracts",
                "graded_as": "Step-by-Step", "step": "prep", "figure": "r1_controls",
                "depends": [], "independent": "equalization_district_plan_2027.xlsx and district_code_crosswalk.csv",
                "golden": r1_controls, "precedent": ["R01", "R06"],
                "passes": {"quick": r1_quick, "careful": r1_controls, "thorough": r1_controls},
            },
            {
                "id": "R2", "name": "Conformed 2027 corporate payroll physical-workplace active employment E1 (k FTE)",
                "graded_as": "Step 1 (Ask 1)", "step": "step1", "figure": "step1_key_k",
                "depends": [], "independent": "incomes_register_payroll_2024_2026.csv, workplace_establishment_directory_2024_2026.csv, site_workforce_reconciliation_2025_2026.csv",
                "golden": s1_key_g,
                "bands": {"UUSI-HEL": res["s1_bands"]["UUSI-HEL"], "VARS-TUR": res["s1_bands"]["VARS-TUR"]},
                "partly_share": 0.5, "precedent": ["L13", "L14", "L39"],
                "passes": {
                    "quick": {"UUSI-HEL": routes_out["direct"]["s1"]["UUSI-HEL"], "VARS-TUR": routes_out["direct"]["s1"]["VARS-TUR"]},
                    "careful": {"UUSI-HEL": routes_out["rigorous"]["s1"]["UUSI-HEL"], "VARS-TUR": routes_out["rigorous"]["s1"]["VARS-TUR"]},
                    "thorough": s1_key_g,
                },
            },
            {
                "id": "R3", "name": "Harmonized 2027 Wave-1 CAPI-equivalent micro-enterprise employment E2 (k FTE)",
                "graded_as": "Step 2 (Ask 2)", "step": "step2", "figure": "step2_key_k",
                "depends": [], "independent": "micro_labour_panel_survey_2024_2026.csv and household_frame_2027.xlsx",
                "golden": s2_key_g,
                "bands": {"POHJ-OUL": res["s2_bands"]["POHJ-OUL"], "UUSI-HEL": res["s2_bands"]["UUSI-HEL"]},
                "partly_share": 0.5, "precedent": ["L11", "L82", "L17"],
                "passes": {
                    "quick": {"POHJ-OUL": routes_out["direct"]["s2"]["POHJ-OUL"], "UUSI-HEL": routes_out["direct"]["s2"]["UUSI-HEL"]},
                    "careful": {"POHJ-OUL": routes_out["rigorous"]["s2"]["POHJ-OUL"], "UUSI-HEL": routes_out["rigorous"]["s2"]["UUSI-HEL"]},
                    "thorough": s2_key_g,
                },
            },
            {
                "id": "R4", "name": "Two-source cell-stratified 2027 public core-statutory employment E3 (k FTE)",
                "graded_as": "Step 3 (Ask 3)", "step": "step3", "figure": "step3_key_k",
                "depends": [], "independent": "municipal_treasury_headcount_totals_2024_2026.csv and public_hr_detailed_subregister_2024_2026.csv",
                "golden": s3_key_g,
                "bands": {"PIRK-TAM": res["s3_bands"]["PIRK-TAM"], "VARS-TUR": res["s3_bands"]["VARS-TUR"]},
                "partly_share": 0.5, "precedent": ["L23", "L21", "L03"],
                "passes": {
                    "quick": {"PIRK-TAM": routes_out["direct"]["s3"]["PIRK-TAM"], "VARS-TUR": routes_out["direct"]["s3"]["VARS-TUR"]},
                    "careful": {"PIRK-TAM": routes_out["rigorous"]["s3"]["PIRK-TAM"], "VARS-TUR": routes_out["rigorous"]["s3"]["VARS-TUR"]},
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
                "id": "R6", "name": "Conformed 2027 district active employment totals, EUR 300.0M equalization fund allocations, and statutory grant tiers",
                "graded_as": "Recommendation", "step": "rec", "figure": "call_summary",
                "depends": ["R2", "R3", "R4", "R5"], "independent": "",
                "golden": call_summary_g, "precedent": ["L11"],
                "passes": {"quick": _fmt_call(routes_out["direct"]["tiers"]), "careful": _fmt_call(routes_out["rigorous"]["tiers"]), "thorough": call_summary_g},
            },
        ],
        "hints": [
            {"sentence": "Multi-site corporate payroll filings book at headquarters or TILI_KESKUS_BUREAU in UUSI-HEL while directory records retain closed branches and unequal HQ concentration, so neither raw filing district nor equal site splitting recovers true physical workplace E1.", "rescues": ["R2"]},
            {"sentence": "The Q3-2025 CAPI_4WK to WEB_FIRST_1WK survey redesign drops rural response rates sharply and steepens web rotation fatigue W1-W5, so neither raw 2026 rates nor one pooled national parallel-run bridge recovers Wave-1 CAPI-equivalent E2.", "rescues": ["R3"]},
            {"sentence": "Partial e-HR onboarding correlates in opposite directions with institution-group core-statutory shares across districts, so neither raw e-HR core counts nor regional pooled shares on Treasury totals avoid Simpson coverage bias in E3.", "rescues": ["R4"]},
        ],
        "routes": [{"name": "golden", "answer": tiers, "golden": True}] + shortcuts,
        "forcing": {
            "kind": "map", "golden_answer": tiers, "golden_family": golden_family,
            "shortcuts": shortcuts, "perturbations": perturb_list,
        },
        "factorial": {
            "golden_answer": tiers,
            "reflex_route": {"answer": lattice_out["S1+S2+S3"]["tiers"]},
            "judgments": [
                {
                    "id": "S1", "kind": "stump", "step": "step1",
                    "name": "physical-workplace re-attribution excluding closed sites with calibrated HQ/floor weights (recorded_at_billing_location)",
                    "precedent": ["L13", "L14", "L39"],
                    "dropped": {"answer": lattice_out["S1"]["tiers"], "results_moved": ["R2"]},
                    "alone": {"answer": lattice_out["S2+S3"]["tiers"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2", "kind": "stump", "step": "step2",
                    "name": "mode-by-stratum and wave-by-mode parallel-run survey redesign bridge (survey_design_change)",
                    "precedent": ["L11", "L82", "L17"],
                    "dropped": {"answer": lattice_out["S2"]["tiers"], "results_moved": ["R3"]},
                    "alone": {"answer": lattice_out["S1+S3"]["tiers"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "kind": "stump", "step": "step3",
                    "name": "two-source cell-stratified complete Treasury level x institution-group e-HR core share (level_and_mix_from_two_sources)",
                    "precedent": ["L23", "L21", "L03"],
                    "dropped": {"answer": lattice_out["S3"]["tiers"], "results_moved": ["R4"]},
                    "alone": {"answer": lattice_out["S1+S2"]["tiers"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1", "kind": "reflex",
                    "name": "deduplication, European slash dates, legacy FI-D1..D6 crosswalk, DRAFT_2026 and distractor exclusion",
                    "precedent": ["R01", "R06"],
                },
            ],
        },
    }

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures, f, indent=2); f.write("\n")
    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2); f.write("\n")
    print(f"Wrote figures.json and effort.json: T1={t1_list}, T2={t2_list}, T3={t3_list}, cart_flips={res['cart_flips']}/{res['cart_n']}, pert_flips={figures['n_flips_perturbations']}.")
    return figures


if __name__ == "__main__":
    compute_all()
