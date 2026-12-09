#!/usr/bin/env python3
"""Compute ag_task10 v4 figures.json and v6-compliant effort.json directly from blind analysis.py."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
sys.path.insert(0, HERE)
import analysis  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")


def _band_2dp(gold_val, vmin, vmax, floor_frac=0.03):
    fl = abs(gold_val) * floor_frac
    lo = min(vmin, gold_val - fl)
    hi = max(vmax, gold_val + fl)
    return [math.floor(float(lo) * 100.0) / 100.0, math.ceil(float(hi) * 100.0) / 100.0]


def _slate_str_list(admitted_list):
    return [f"#{i} {b}" for i, b in enumerate(admitted_list, 1)]


def compute_all(target_dir=None):
    res = analysis.run_blind_analysis(target_dir or TARGET_DIR)
    books = res["books"]
    plan = res["plan"]
    s1_g = res["s1"]["gold"]
    s2_g = res["s2"]["gold"]
    s3_g = res["s3"]["gold"]
    roac_g = res["roac_gold"]
    margin_g = res["margin_gold"]
    admitted_g = res["admitted_gold"]
    rank_order = res["rank_order"]
    g_slate = _slate_str_list(admitted_g)

    s1_bands = {b: _band_2dp(res["bands"]["s1"][b]["golden"], res["bands"]["s1"][b]["low"], res["bands"]["s1"][b]["high"]) for b in books}
    s2_bands = {b: _band_2dp(res["bands"]["s2"][b]["golden"], res["bands"]["s2"][b]["low"], res["bands"]["s2"][b]["high"]) for b in books}
    s3_bands = {b: _band_2dp(res["bands"]["s3"][b]["golden"], res["bands"]["s3"][b]["low"], res["bands"]["s3"][b]["high"]) for b in books}
    roac_bands = {b: [round(res["bands"]["roac"][b]["low"], 2), round(res["bands"]["roac"][b]["high"], 2)] for b in books}

    r_dir = res["routes"]["direct"]
    r_rig = res["routes"]["rigorous"]
    r_inc = res["routes"]["inc_cl_only"]
    r_d1 = res["routes"]["drop_S1"]
    r_d2 = res["routes"]["drop_S2"]
    r_d3 = res["routes"]["drop_S3"]
    r_d12 = res["routes"]["drop_S1_S2"]
    r_d13 = res["routes"]["drop_S1_S3"]
    r_d23 = res["routes"]["drop_S2_S3"]
    r_cut = res["routes"]["cutoff"]
    r_gen = res["routes"]["generous"]
    r_h20 = res["routes"]["hedge20"]
    r_ofs1 = res["routes"]["ofs_S1"]
    r_ofs2 = res["routes"]["ofs_S2"]
    r_ofs3 = res["routes"]["ofs_S3"]
    fal = res["falsification"]

    # Combined OFS route for effort.json forcing table
    ofs_all_roac, _ = analysis._roac_all(plan, books, res["s1"]["ofs"], res["s2"]["ofs"], res["s3"]["ofs"])
    ofs_all_ad, _, _, _ = analysis._admit_slate(plan, books, ofs_all_roac)

    # Book-level detail in priority rank order
    book_detail = {}
    cum_cap = 0.0
    for rk, b in enumerate(rank_order, 1):
        p = plan[b]
        r27 = p["avg_rate_2026"] * (1.0 + p["rate_chg_2027"])
        net_prem_unit = r27 * (1.0 - p["comm_pct"])
        unit_contrib = net_prem_unit - s1_g[b] + s3_g[b]
        is_ad = b in admitted_g
        if is_ad:
            cum_cap = round(cum_cap + p["req_cap_m"], 4)
        status_label = "Admit to 2027 Growth Slate" if is_ad else "Defer (Outside 2027 Cap)"
        action_label = (
            "Release full 2027 regional economic capital allocation and bind approved tariff"
            if is_ad else
            "Hold growth capacity allocation pending 2028 re-underwriting review"
        )
        book_detail[b] = dict(
            priority_rank=rk,
            book_code=b,
            book_name=p["book_name"],
            expiring_units_2026=p["expiring_units_2026"],
            avg_rate_2026_pln=round(p["avg_rate_2026"], 2),
            filed_rate_change_2027_pct=round(p["rate_chg_2027"] * 100.0, 2),
            rate_2027_pln=round(r27, 2),
            commission_pct=round(p["comm_pct"] * 100.0, 2),
            net_premium_per_evy_pln=round(net_prem_unit, 2),
            fixed_overhead_2027_pln_m=round(p["fixed_oh_m"], 2),
            required_capital_2027_pln_m=round(p["req_cap_m"], 2),
            s1_ult_lc_pln=round(s1_g[b], 2),
            s1_ult_lc_exact=float(s1_g[b]),
            s1_band=s1_bands[b],
            s1_paid_cl_pln=round(res["s1"]["rigorous"][b], 2),
            s1_inc_cl_pln=round(res["s1"]["inc_cl"][b], 2),
            s1_direct_pln=round(res["s1"]["direct"][b], 2),
            s2_evy_2027=round(s2_g[b], 2),
            s2_evy_exact=float(s2_g[b]),
            s2_band=s2_bands[b],
            s2_ext_only_evy=round(res["s2"]["rigorous"][b], 2),
            s2_direct_evy=round(res["s2"]["direct"][b], 2),
            s3_subrog_pln=round(s3_g[b], 2),
            s3_subrog_exact=float(s3_g[b]),
            s3_band=s3_bands[b],
            s3_cif_36m_pct=round(res["s3"]["params"][b]["cif_36m"] * 100.0, 2),
            s3_face_per_evy_pln=round(res["s3"]["params"][b]["face_per_evy"], 2),
            s3_km_pln=round(res["s3"]["rigorous"][b], 2),
            s3_closed_only_pln=round(res["s3"]["ofs"][b], 2),
            s3_direct_pln=round(res["s3"]["direct"][b], 2),
            unit_contrib_pln=round(unit_contrib, 2),
            net_margin_2027_pln_m=round(margin_g[b], 4),
            roac_2027_pct=round(roac_g[b], 2),
            roac_2027_exact=float(roac_g[b]),
            roac_band=roac_bands[b],
            roac_rigorous_pct=round(r_rig["roac"][b], 2),
            roac_inc_cl_pct=round(r_inc["roac"][b], 2),
            roac_direct_pct=round(r_dir["roac"][b], 2),
            admission_status=status_label,
            committee_action=action_label,
            cumulative_capital_admitted_pln_m=round(cum_cap, 2) if is_ad else None,
        )

    r2_step1 = {b: round(s1_g[b], 2) for b in ("SLAS-HAUL", "MAZO-DIST")}
    r3_step2 = {b: round(s2_g[b], 2) for b in ("WIEL-AGRI", "DOLN-CONS")}
    r4_step3 = {b: round(s3_g[b], 2) for b in ("LODZ-TRAN", "MALO-COLD")}

    rank3_book = rank_order[2]
    rank4_book = rank_order[3]
    rank3_rank4_gap = round(roac_g[rank3_book] - roac_g[rank4_book], 2)

    figures_payload = {
        "task": "ag_task10",
        "architecture": "v4",
        "organization": "Wisla Transport Indemnity S.A.",
        "currency": "PLN",
        "as_of": "2026-12-31",
        "cap_pln_m": analysis.CAP_PLN_M,
        "hurdle_roac_pct": analysis.HURDLE_ROAC,
        "hinge_knot_dr": 0.04,
        "phi_k": 1.5,
        "days_in_year": 365,
        "civil_code_article": 819,
        "statutory_limit_months": 36,
        "pln_million_scale": 1000000,
        "pct_scale": 100,
        "n_admitted": len(admitted_g),
        "admitted_slate": admitted_g,
        "admitted_slate_ranked": g_slate,
        "deferred_books": [b for b in rank_order if b not in admitted_g],
        "rank_order": rank_order,
        "capital_deployed_pln_m": round(res["capital_deployed_m"], 2),
        "capital_headroom_pln_m": round(res["capital_headroom_m"], 2),
        "admitted_total_margin_pln_m": round(sum(margin_g[b] for b in admitted_g), 4),
        "admitted_blended_roac_pct": round(100.0 * sum(margin_g[b] for b in admitted_g) / res["capital_deployed_m"], 2),
        "rank3_rank4_gap_pp": rank3_rank4_gap,
        "r1_clean_claim_rows": res["controls"]["clean_claim_rows"],
        "r2_step1_ult_lc": r2_step1,
        "r3_step2_evy_2027": r3_step2,
        "r4_step3_subrog_offset": r4_step3,
        "r5_fal_composite": round(fal["composite"]["golden"], 2),
        "r6_admitted_slate": g_slate,
        "controls": res["controls"],
        "fitted_params": {
            "s1": {
                "gamma_op": float(res["s1"]["gam_hat"]),
                "adequacy_floor": 0.35,
            },
            "s2": {
                "ext_intercept": round(res["s2"]["p_ext"][0], 4),
                "ext_rate_chg": round(res["s2"]["p_ext"][1], 4),
                "ext_log_units": round(res["s2"]["p_ext"][2], 4),
                "int_b0": round(res["s2"]["c_int"][0], 4),
                "int_b1": round(res["s2"]["c_int"][1], 4),
                "int_b2": round(res["s2"]["c_int"][2], 4),
                "int_sd": round(res["s2"]["sd_int"], 4),
                "large_fleet_min_units": 5,
            },
            "s3": {
                "pooled_payout_ratio": float(res["s3"]["pay_pool"]),
                "books": {
                    b: {k: float(v) for k, v in res["s3"]["params"][b].items()}
                    for b in books
                },
            },
        },
        "books": book_detail,
        "falsification": {
            "f1_mae_pln_evy": {k: round(v, 2) for k, v in fal["f1"].items()},
            "f2_mae_evy_ratio": {k: round(v, 4) for k, v in fal["f2"].items()},
            "f3_mae_rec_prob": {k: round(v, 4) for k, v in fal["f3"].items()},
            "composite_ratio": {k: round(v, 2) for k, v in fal["composite"].items()},
        },
        "n_variants": len(res["named_variants"]),
        "cartesian": {
            "total": res["cartesian"]["total"],
            "flips": res["cartesian"]["flips"],
            "min_rank3_rank4_gap_pp": round(res["cartesian"]["min_rank3_rank4_gap_pp"], 2),
        },
        "perturbations_5pct": {
            "n_tests": 6,
            "n_flips": res["perturbations"]["flips"],
            "cases": res["perturbations"]["cases"],
        },
        "variants": {
            k: {
                "admitted": v["admitted"],
                "matches_golden": v["matches_golden"],
                "roac": {b: round(v["roac"][b], 2) for b in books},
            }
            for k, v in res["named_variants"].items()
        },
        "routes": {
            k: {
                "admitted": v["admitted"],
                "matches_golden": v["matches_golden"],
                "roac": {b: round(v["roac"][b], 2) for b in books},
            }
            for k, v in res["routes"].items()
        },
        "graded_items": [
            {"id": "S1_SLAS_lc", "step": "Step1", "golden": round(s1_g["SLAS-HAUL"], 2), "band": s1_bands["SLAS-HAUL"]},
            {"id": "S1_MAZO_lc", "step": "Step1", "golden": round(s1_g["MAZO-DIST"], 2), "band": s1_bands["MAZO-DIST"]},
            {"id": "S2_WIEL_evy", "step": "Step2", "golden": round(s2_g["WIEL-AGRI"], 2), "band": s2_bands["WIEL-AGRI"]},
            {"id": "S2_DOLN_evy", "step": "Step2", "golden": round(s2_g["DOLN-CONS"], 2), "band": s2_bands["DOLN-CONS"]},
            {"id": "S3_LODZ_subrog", "step": "Step3", "golden": round(s3_g["LODZ-TRAN"], 2), "band": s3_bands["LODZ-TRAN"]},
            {"id": "S3_MALO_subrog", "step": "Step3", "golden": round(s3_g["MALO-COLD"], 2), "band": s3_bands["MALO-COLD"]},
        ],
    }

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures_payload, f, indent=2)
        f.write("\n")

    pert_rows = [
        {"input": pname, "answer": _slate_str_list(pinfo["admitted"])}
        for pname, pinfo in res["perturbations"]["cases"].items()
    ]

    effort_payload = {
        "rubric": "v6",
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {
                "title": "Projected 2027 ultimate gross indemnity loss cost per vehicle-year via Berquist-Sherman operational-time disposal development",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "Projected 2027 retained earned vehicle-years under filed tariff revisions via two-part extensive plus mid-term intensive fleet response",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "Projected 2027 ultimate third-party subrogation recovery offset per vehicle-year via competing-risks cumulative incidence",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2019-2026 Wisla raw actuarial archive (deduplicated claim & endorsement feeds, legacy WTI-R1..R7 mapped, 3 DRAFT_2026 filings & 3 Polish distractors dropped)",
                "graded_as": "Step-by-Step",
                "figure": "r1_clean_claim_rows",
                "depends": [],
                "golden": res["controls"]["clean_claim_rows"],
                "exact": True,
                "passes": {
                    "quick": res["controls"]["raw_claim_rows"],
                    "careful": res["controls"]["clean_claim_rows"],
                    "thorough": res["controls"]["clean_claim_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Projected 2027 ultimate gross indemnity loss cost per earned vehicle-year via Berquist-Sherman operational-time development (Step 1)",
                "graded_as": "Step 1 (Ask 1)",
                "step": "Step1",
                "figure": "r2_step1_ult_lc",
                "depends": ["R1"],
                "precedent": ["L12", "L22", "L61"],
                "golden": r2_step1,
                "bands": {b: s1_bands[b] for b in r2_step1},
                "passes": {
                    "quick": {b: round(res["s1"]["direct"][b], 2) for b in r2_step1},
                    "careful": {b: round(res["s1"]["rigorous"][b], 2) for b in r2_step1},
                    "thorough": r2_step1,
                },
            },
            {
                "id": "R3",
                "name": "Projected 2027 retained earned vehicle-years under filed tariff revisions via extensive renewal plus mid-term fleet endorsement elasticity (Step 2)",
                "graded_as": "Step 2 (Ask 2)",
                "step": "Step2",
                "figure": "r3_step2_evy_2027",
                "depends": ["R1"],
                "precedent": ["N01", "L17", "L67"],
                "golden": r3_step2,
                "bands": {b: s2_bands[b] for b in r3_step2},
                "passes": {
                    "quick": {b: round(res["s2"]["direct"][b], 2) for b in r3_step2},
                    "careful": {b: round(res["s2"]["rigorous"][b], 2) for b in r3_step2},
                    "thorough": r3_step2,
                },
            },
            {
                "id": "R4",
                "name": "Projected 2027 ultimate third-party subrogation recovery offset per vehicle-year via competing-risks cumulative incidence (Step 3)",
                "graded_as": "Step 3 (Ask 3)",
                "step": "Step3",
                "figure": "r4_step3_subrog_offset",
                "depends": ["R1"],
                "precedent": ["L21", "L14", "L62"],
                "golden": r4_step3,
                "bands": {b: s3_bands[b] for b in r4_step3},
                "passes": {
                    "quick": {b: round(res["s3"]["direct"][b], 2) for b in r4_step3},
                    "careful": {b: round(res["s3"]["rigorous"][b], 2) for b in r4_step3},
                    "thorough": r4_step3,
                },
            },
            {
                "id": "R5",
                "name": "Native-unit 2025-2026 stratified falsification composite error ratio (F1 incremental paid, F2 multi-unit rate-quartile EVY, F3 open-case subrogation recovery)",
                "graded_as": "Step-by-Step",
                "figure": "r5_fal_composite",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L46"],
                "golden": round(fal["composite"]["golden"], 2),
                "band": [0.0, 1.80],
                "partly": [1.80, 2.50],
                "passes": {
                    "quick": round(fal["composite"]["direct"], 2),
                    "careful": round(fal["composite"]["rigorous"], 2),
                    "thorough": round(fal["composite"]["golden"], 2),
                },
            },
            {
                "id": "R6",
                "name": "Priority-ranked 2027 commercial fleet growth capacity admission slate under the PLN 60.0 million economic capital cap",
                "graded_as": "Recommendation",
                "figure": "r6_admitted_slate",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L60"],
                "golden": g_slate,
                "exact": True,
                "passes": {
                    "quick": _slate_str_list(r_dir["admitted"]),
                    "careful": _slate_str_list(r_rig["admitted"]),
                    "thorough": g_slate,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Regional claim disposal speed and case-reserve adequacy shifted in opposite directions in 2024-2026 so immature accident years must be developed on operational closure fraction rather than calendar lag",
                "rescues": ["R2"],
            },
            {
                "sentence": "Multi-unit commercial fleets respond to filed tariff revisions along the intensive margin by adding or shedding vehicles mid-term beyond policy-level renewal elasticity",
                "rescues": ["R3"],
            },
            {
                "sentence": "Fast counterparty-insolvency abandonments and the 36-month statutory bar act as competing exits against third-party subrogation recoveries so 2027 recovery requires competing-risks cumulative incidence",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": g_slate, "golden": True},
            {"name": "direct", "answer": _slate_str_list(r_dir["admitted"])},
            {"name": "rigorous", "answer": _slate_str_list(r_rig["admitted"])},
            {"name": "inc_cl_only", "answer": _slate_str_list(r_inc["admitted"])},
            {"name": "ofs_all", "answer": _slate_str_list(ofs_all_ad)},
            {"name": "cutoff", "answer": _slate_str_list(r_cut["admitted"])},
            {"name": "generous", "answer": _slate_str_list(r_gen["admitted"])},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": k, "answer": _slate_str_list(v["admitted"])}
                for k, v in res["named_variants"].items()
            ],
            "shortcuts": [
                {"name": "direct", "answer": _slate_str_list(r_dir["admitted"])},
                {"name": "rigorous", "answer": _slate_str_list(r_rig["admitted"])},
                {"name": "inc_cl_only", "answer": _slate_str_list(r_inc["admitted"])},
                {"name": "ofs_all", "answer": _slate_str_list(ofs_all_ad)},
                {"name": "cutoff", "answer": _slate_str_list(r_cut["admitted"])},
                {"name": "generous", "answer": _slate_str_list(r_gen["admitted"])},
                {"name": "hedge20", "answer": _slate_str_list(r_h20["admitted"])},
            ],
            "perturbations": pert_rows,
        },
        "factorial": {
            "golden_answer": g_slate,
            "reflex_route": {"answer": _slate_str_list(r_rig["admitted"])},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Berquist-Sherman operational-time disposal-rate claim development",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L12", "L22", "L61"],
                    "dropped": {
                        "answer": _slate_str_list(r_d1["admitted"]),
                        "results_moved": ["R2", "R6"],
                    },
                    "alone": {
                        "answer": _slate_str_list(r_d23["admitted"]),
                        "results_rescued": ["R2"],
                    },
                },
                {
                    "id": "S2",
                    "name": "Two-part extensive renewal plus mid-term fleet endorsement intensive elasticity",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["N01", "L17", "L67"],
                    "dropped": {
                        "answer": _slate_str_list(r_d2["admitted"]),
                        "results_moved": ["R3", "R6"],
                    },
                    "alone": {
                        "answer": _slate_str_list(r_d13["admitted"]),
                        "results_rescued": ["R3"],
                    },
                },
                {
                    "id": "S3",
                    "name": "Competing-risks cumulative incidence third-party subrogation recovery",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L21", "L14", "L62"],
                    "dropped": {
                        "answer": _slate_str_list(r_d3["admitted"]),
                        "results_moved": ["R4", "R6"],
                    },
                    "alone": {
                        "answer": _slate_str_list(r_d12["admitted"]),
                        "results_rescued": ["R4"],
                    },
                },
            ],
        },
    }

    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort_payload, f, indent=2)
        f.write("\n")

    print(
        f"Wrote {FIGURES_PATH} and {EFFORT_PATH} "
        f"(admitted={admitted_g}, deployed={res['capital_deployed_m']:.1f}M, "
        f"variants={len(res['named_variants'])}, cartesian={res['cartesian']['total']} flips={res['cartesian']['flips']})."
    )
    return figures_payload, effort_payload


if __name__ == "__main__":
    compute_all()
