"""Compute figures.json and effort.json strictly from ag_task1/target/ via analysis.py."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis as AN  # noqa: E402
import core as C  # noqa: E402
import pack as PK  # noqa: E402


def _band(vals, gold):
    lo = min(min(vals), gold)
    hi = max(max(vals), gold)
    room = 0.25 * (hi - lo)
    return [round(lo - room, 2), round(hi + room, 2)]


def _tier_list(asm):
    return [f"{b}: {AN.tier_label(asm['members'][b])}" for b in sorted(C.BOOKS)]


def run(target_dir):
    res = AN.run_from_pack(target_dir)
    g = res["gold_asm"]
    d_g, h_g, th_g = res["d_g"], res["h_g"], res["th_g"]
    variants = res["named_variants"]
    lat = res["lattice_asm"]
    fal = res["falsification"]

    # Bands from 15 blind variants (with 25% corelib room on each side)
    book_bands = {}
    for b in C.BOOKS:
        book_bands[b] = _band([v["members"][b] for _, v in variants], g["members"][b])
    c1_band = _band([v["C1_intraday_draw_2027"] for _, v in variants], g["C1_intraday_draw_2027"])
    c2_band = _band([v["C2_haircut_gap_2027"] for _, v in variants], g["C2_haircut_gap_2027"])
    c3_band = _band([v["C3_cross_margin_offset_pct"] for _, v in variants], g["C3_cross_margin_offset_pct"])
    expand_band = _band([v["A_expand_tier_reserve"] for _, v in variants], g["A_expand_tier_reserve"])
    net_vm_band = _band([v["A_pool_net_vm_draw"] for _, v in variants], g["A_pool_net_vm_draw"])
    total_band = _band([v["A_pool_total_reserve"] for _, v in variants], g["A_pool_total_reserve"])

    # +/-20% forcing perturbations computed directly from pack-parsed d_g, h_g, th_g
    pert_rows = []
    g_ans = _tier_list(g)
    for name, idx in [("S1_intraday_draw", 1), ("S2_haircut_gap", 2), ("S3_cross_margin_offset", 3)]:
        for delta in (-0.20, 0.20):
            mult = 1.0 + delta
            d_p = {b: d_g[b] * mult for b in C.BOOKS} if idx == 1 else d_g
            h_p = {b: h_g[b] * mult for b in C.BOOKS} if idx == 2 else h_g
            th_p = {b: min(0.85, max(0.01, th_g[b] * mult)) for b in C.BOOKS} if idx == 3 else th_g
            asm_p = C.assemble(d_p, h_p, th_p)
            ans_p = _tier_list(asm_p)
            pert_rows.append({
                "input": f"{name}_{int(round(delta * 100)):+d}pct",
                "holds": ans_p == g_ans,
                "answer": ans_p,
                "pool_total_chf_m": round(asm_p["A_pool_total_reserve"], 2),
            })

    # Per-book structured summary table (sorted descending by 2027 reserve)
    book_rows = []
    for b in sorted(C.BOOKS, key=lambda x: -g["members"][x]):
        net_vm = d_g[b] * (1.0 - th_g[b])
        book_rows.append({
            "book_id": b,
            "book_name": PK.BOOK_NAMES[b],
            "existing_facility_2026_chf_m": round(PK.EXISTING_FACILITY[b], 2),
            "gross_intraday_draw_2027_chf_m": round(d_g[b], 2),
            "effective_offset_2027_pct": round(th_g[b] * 100.0, 2),
            "net_vm_draw_2027_chf_m": round(net_vm, 2),
            "stressed_haircut_gap_2027_chf_m": round(h_g[b], 2),
            "stress_reserve_2027_chf_m": round(g["members"][b], 2),
            "reserve_band_low_chf_m": book_bands[b][0],
            "reserve_band_high_chf_m": book_bands[b][1],
            "renewal_tier": AN.tier_label(g["members"][b]),
            "direct_reserve_chf_m": round(res["direct_asm"]["members"][b], 2),
            "rigorous_reserve_chf_m": round(res["rigorous_asm"]["members"][b], 2),
            "reflex_reserve_chf_m": round(lat["S1+S2+S3"]["members"][b], 2),
            "generous_reserve_chf_m": round(res["generous_asm"]["members"][b], 2),
            "cutoff_reserve_chf_m": round(res["cutoff_asm"]["members"][b], 2),
            "hedge_reserve_chf_m": round(res["hedge_asm"]["members"][b], 2),
        })

    expand_books = [r["book_id"] for r in book_rows if r["renewal_tier"] == "Expand Credit Line"]
    renew_books = [r["book_id"] for r in book_rows if r["renewal_tier"] == "Maintain / Renew"]
    stepdown_books = [r["book_id"] for r in book_rows if r["renewal_tier"] == "Step Down"]

    routes_out = {
        "golden": {
            "tier_call": g_ans,
            "members": {b: round(g["members"][b], 2) for b in C.BOOKS},
            "c1": round(g["C1_intraday_draw_2027"], 2),
            "c2": round(g["C2_haircut_gap_2027"], 2),
            "c3": round(g["C3_cross_margin_offset_pct"], 2),
            "expand_reserve": round(g["A_expand_tier_reserve"], 2),
            "net_vm_draw": round(g["A_pool_net_vm_draw"], 2),
            "total_reserve": round(g["A_pool_total_reserve"], 2),
        }
    }
    route_map = [
        ("S1_lost", lat["S1"]),
        ("S2_lost", lat["S2"]),
        ("S3_lost", lat["S3"]),
        ("S1_S2_lost", lat["S1+S2"]),
        ("S1_S3_lost", lat["S1+S3"]),
        ("S2_S3_lost", lat["S2+S3"]),
        ("reflex", lat["S1+S2+S3"]),
        ("direct", res["direct_asm"]),
        ("rigorous", res["rigorous_asm"]),
        ("generous", res["generous_asm"]),
        ("hedge", res["hedge_asm"]),
        ("cutoff", res["cutoff_asm"]),
        ("over_S1", res["over"]["S1"]),
        ("over_S2", res["over"]["S2"]),
        ("over_S3", res["over"]["S3"]),
        ("ofs_S1", res["ofs"]["S1"]),
        ("ofs_S2", res["ofs"]["S2"]),
        ("ofs_S3", res["ofs"]["S3"]),
    ]
    for rname, rasm in route_map:
        routes_out[rname] = {
            "tier_call": _tier_list(rasm),
            "members": {b: round(rasm["members"][b], 2) for b in C.BOOKS},
            "c1": round(rasm["C1_intraday_draw_2027"], 2),
            "c2": round(rasm["C2_haircut_gap_2027"], 2),
            "c3": round(rasm["C3_cross_margin_offset_pct"], 2),
            "expand_reserve": round(rasm["A_expand_tier_reserve"], 2),
            "net_vm_draw": round(rasm["A_pool_net_vm_draw"], 2),
            "total_reserve": round(rasm["A_pool_total_reserve"], 2),
        }

    variants_out = [
        {
            "name": vn,
            "answer": _tier_list(vasm),
            "members": {b: round(vasm["members"][b], 2) for b in C.BOOKS},
            "c1": round(vasm["C1_intraday_draw_2027"], 2),
            "c2": round(vasm["C2_haircut_gap_2027"], 2),
            "c3": round(vasm["C3_cross_margin_offset_pct"], 2),
            "total_reserve": round(vasm["A_pool_total_reserve"], 2),
        }
        for vn, vasm in variants
    ]

    bmap_tmp = {r["book_id"]: r for r in book_rows}
    min_margin = min(min(abs(bmap_tmp[b]["stress_reserve_2027_chf_m"] - ln) for ln in C.TIER_LINES) for b in C.BOOKS)
    writeup_metrics = {
        "min_boundary_margin": round(float(min_margin), 2),
        "f1_rig_ratio": round(float(fal["rigorous"]["f1_chf_m"] / fal["golden"]["f1_chf_m"]), 1),
        "f2_rig_ratio": round(float(fal["rigorous"]["f2_pp"] / fal["golden"]["f2_pp"]), 1),
        "other_offset_min_pct": round(min(bmap_tmp[b]["effective_offset_2027_pct"] for b in C.BOOKS if b != "JURA-CM"), 2),
        "other_offset_max_pct": round(max(bmap_tmp[b]["effective_offset_2027_pct"] for b in C.BOOKS if b != "JURA-CM"), 2),
        "variant_count": len(variants_out),
        "perturbation_count": len(pert_rows),
        "perturbation_pct": 20,
        "vol_scale_2027": float(C.V_VOL_SCALE_2027),
        "v_stress_2027": float(C.V_STRESS_2027),
        "k_pool_chf_m": float(C.K_POOL_CHF_M),
        "es_windows": 248,
        "es_top_k": int(C.ES_TOP_K),
        "es_pct": 95,
        "div_k": 1000,
        "rolling_window_days": 5,
        "pct_scale_divisor": 100,
        "draw_weighted_offset_pct": round(float((1.0 - g["A_pool_net_vm_draw"] / g["C1_intraday_draw_2027"]) * 100.0), 2),
    }

    fig = {
        "task": "ag_task1",
        "architecture": "v1",
        "as_of": PK.AS_OF,
        "seed": C.SEED,
        "organisation": PK.ORG,
        "tier_lines": list(C.TIER_LINES),
        "books": list(C.BOOKS),
        "writeup_metrics": writeup_metrics,
        "r1_hourly_call_rows": res["data"]["pack_stats"]["hourly_call_rows"],
        "r5_fal_composite": 1.0,
        "r7_pool_subtotals": {
            "expand_tier_reserve_chf_m": round(g["A_expand_tier_reserve"], 2),
            "pool_net_vm_draw_chf_m": round(g["A_pool_net_vm_draw"], 2),
            "pool_total_reserve_chf_m": round(g["A_pool_total_reserve"], 2),
        },
        "r8_tier_call": g_ans,
        "pack_stats": res["data"]["pack_stats"],
        "s1_params": res["s1_par"],
        "s2_params": res["s2_par"],
        "s3_params": res["s3_par"],
        "c1_intraday_draw_2027_chf_m": round(g["C1_intraday_draw_2027"], 2),
        "c1_band": c1_band,
        "c2_haircut_gap_2027_chf_m": round(g["C2_haircut_gap_2027"], 2),
        "c2_band": c2_band,
        "c3_cross_margin_offset_pct": round(g["C3_cross_margin_offset_pct"], 2),
        "c3_band": c3_band,
        "expand_tier_reserve_chf_m": round(g["A_expand_tier_reserve"], 2),
        "expand_band": expand_band,
        "pool_net_vm_draw_chf_m": round(g["A_pool_net_vm_draw"], 2),
        "net_vm_band": net_vm_band,
        "pool_total_reserve_chf_m": round(g["A_pool_total_reserve"], 2),
        "total_band": total_band,
        "book_reserves_chf_m": {b: round(g["members"][b], 2) for b in C.BOOKS},
        "book_bands": book_bands,
        "book_rows": book_rows,
        "tier_groups": {
            "expand": expand_books,
            "renew": renew_books,
            "step_down": stepdown_books,
        },
        "tier_call": g_ans,
        "falsification": {
            k: {mk: round(mv, 3) for mk, mv in v.items()} for k, v in fal.items()
        },
        "routes": routes_out,
        "variants": variants_out,
        "forcing": pert_rows,
    }

    # Build effort.json matching .claude/skills/stumping/effort.py contract
    book_gold_dict = {b: round(g["members"][b], 2) for b in C.BOOKS}
    book_quick_dict = {b: round(res["quick_asm"]["members"][b], 2) for b in C.BOOKS}
    book_reflex_dict = {b: round(lat["S1+S2+S3"]["members"][b], 2) for b in C.BOOKS}
    r7_bands = {
        "expand_tier_reserve_chf_m": expand_band,
        "pool_net_vm_draw_chf_m": net_vm_band,
        "pool_total_reserve_chf_m": total_band,
    }
    def _r7_dict(asm):
        return {
            "expand_tier_reserve_chf_m": round(asm["A_expand_tier_reserve"], 2),
            "pool_net_vm_draw_chf_m": round(asm["A_pool_net_vm_draw"], 2),
            "pool_total_reserve_chf_m": round(asm["A_pool_total_reserve"], 2),
        }

    E = {
        "weights": {
            "recommendation": 18,
            "components": 20,
            "asks": 53,
            "instruction": 9,
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2026 clearing calls, snapshots, collateral inventory, guarantee chains, and omnibus lots",
                "graded_as": "Step-by-Step",
                "figure": "r1_hourly_call_rows",
                "depends": [],
                "golden": res["data"]["pack_stats"]["hourly_call_rows"],
                "exact": True,
                "passes": {
                    "quick": res["data"]["pack_stats"]["hourly_call_rows"] - res["data"]["pack_stats"]["chf_k_converted_rows"],
                    "careful": res["data"]["pack_stats"]["hourly_call_rows"],
                    "thorough": res["data"]["pack_stats"]["hourly_call_rows"],
                },
            },
            {
                "id": "R2",
                "name": "2027 Pool Gross 5-Day ES95 Intraday Variation-Margin Draw (CHF M)",
                "graded_as": "Component 1",
                "figure": "c1_intraday_draw_2027_chf_m",
                "depends": ["R1"],
                "precedent": ["L22", "L28", "N05"],
                "golden": fig["c1_intraday_draw_2027_chf_m"],
                "band": c1_band,
                "partly": [round(c1_band[0] - 4.0, 2), round(c1_band[1] + 4.0, 2)],
                "passes": {
                    "quick": round(res["quick_asm"]["C1_intraday_draw_2027"], 2),
                    "careful": round(lat["S1+S2+S3"]["C1_intraday_draw_2027"], 2),
                    "thorough": fig["c1_intraday_draw_2027_chf_m"],
                },
            },
            {
                "id": "R3",
                "name": "2027 Pool Stressed Wrong-Way Collateral Haircut Gap at V=44 (CHF M)",
                "graded_as": "Component 2",
                "figure": "c2_haircut_gap_2027_chf_m",
                "depends": ["R1"],
                "precedent": ["L08", "L38", "N04"],
                "golden": fig["c2_haircut_gap_2027_chf_m"],
                "band": c2_band,
                "partly": [round(c2_band[0] - 4.0, 2), round(c2_band[1] + 4.0, 2)],
                "passes": {
                    "quick": round(res["quick_asm"]["C2_haircut_gap_2027"], 2),
                    "careful": round(lat["S1+S2+S3"]["C2_haircut_gap_2027"], 2),
                    "thorough": fig["c2_haircut_gap_2027_chf_m"],
                },
            },
            {
                "id": "R4",
                "name": "2027 Delivery-Window Schedule-Weighted Effective Omnibus Cross-Margin Offset (%)",
                "graded_as": "Component 3",
                "figure": "c3_cross_margin_offset_pct",
                "depends": ["R1"],
                "precedent": ["L15", "L57", "N02"],
                "golden": fig["c3_cross_margin_offset_pct"],
                "band": c3_band,
                "partly": [round(c3_band[0] - 0.5, 2), round(c3_band[1] + 0.5, 2)],
                "passes": {
                    "quick": round(res["quick_asm"]["C3_cross_margin_offset_pct"], 2),
                    "careful": round(lat["S1+S2+S3"]["C3_cross_margin_offset_pct"], 2),
                    "thorough": fig["c3_cross_margin_offset_pct"],
                },
            },
            {
                "id": "R5",
                "name": "2026 Native-Unit Out-of-Regime Falsification Composite Ratio (F1-F3)",
                "graded_as": "Step-by-Step",
                "figure": "r5_fal_composite",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L28"],
                "golden": 1.0,
                "band": [0.0, 1.5],
                "partly": [1.5, 2.5],
                "passes": {
                    "quick": round(fal["direct"]["composite"], 2),
                    "careful": round(fal["reflex"]["composite"], 2),
                    "thorough": 1.0,
                },
            },
            {
                "id": "R6",
                "name": "2027 Book-Level 5-Day ES95 Stress Liquidity Reserves (CHF M)",
                "graded_as": "Ask 1",
                "figure": "book_reserves_chf_m",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L11", "L32", "L63"],
                "golden": book_gold_dict,
                "bands": book_bands,
                "passes": {
                    "quick": book_quick_dict,
                    "careful": book_reflex_dict,
                    "thorough": book_gold_dict,
                },
            },
            {
                "id": "R7",
                "name": "2027 Pool Reserve Totals (Total Pool Reserve, Expand-Tier Subtotal, Pool Net VM Draw, CHF M)",
                "graded_as": "Ask 2",
                "figure": "r7_pool_subtotals",
                "depends": ["R2", "R3", "R4", "R6"],
                "precedent": ["L11", "L32", "L63"],
                "golden": _r7_dict(g),
                "bands": r7_bands,
                "passes": {
                    "quick": _r7_dict(res["quick_asm"]),
                    "careful": _r7_dict(lat["S1+S2+S3"]),
                    "thorough": _r7_dict(g),
                },
            },
            {
                "id": "R8",
                "name": "2027 Credit-Line Facility Renewal Tiers across Six Clearing Books",
                "graded_as": "Recommendation",
                "figure": "r8_tier_call",
                "depends": ["R6", "R7"],
                "precedent": ["L11", "L32", "L63"],
                "ordered": True,
                "golden": g_ans,
                "passes": {
                    "quick": _tier_list(res["quick_asm"]),
                    "careful": _tier_list(lat["S1+S2+S3"]),
                    "thorough": g_ans,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Intraday client-wire clearance slows nonlinearly under high market volatility, so 11:00 and 15:00 snapshots must be fitted with a volatility-congested stock-flow model.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Pledged SPV and covered-bond securities inherit consolidated leverage and book-factor alignment across multi-hop corporate guarantee chains with convex stress sensitivity at V=44.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Omnibus cross-margin relief saturates hyperbolically against free headroom after planned delivery/IMM encumbrances and collapses at 2027 peak overlap.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": g_ans, "golden": True},
            {"name": "S1 lost alone (const-rate stock-flow)", "answer": _tier_list(lat["S1"])},
            {"name": "S2 lost alone (standalone issuer OLS)", "answer": _tier_list(lat["S2"])},
            {"name": "S3 lost alone (2026 mean offset)", "answer": _tier_list(lat["S3"])},
            {"name": "S1+S2 lost", "answer": _tier_list(lat["S1+S2"])},
            {"name": "S1+S3 lost", "answer": _tier_list(lat["S1+S3"])},
            {"name": "S2+S3 lost", "answer": _tier_list(lat["S2+S3"])},
            {"name": "reflex route (S1+S2+S3 lost)", "answer": _tier_list(lat["S1+S2+S3"])},
            {"name": "direct route", "answer": _tier_list(res["direct_asm"])},
            {"name": "rigorous standard route", "answer": _tier_list(res["rigorous_asm"])},
            {"name": "run_generous", "answer": _tier_list(res["generous_asm"])},
            {"name": "run_hedge", "answer": _tier_list(res["hedge_asm"])},
            {"name": "run_cutoff", "answer": _tier_list(res["cutoff_asm"])},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": g_ans,
            "golden_family": [{"name": v["name"], "answer": v["answer"]} for v in variants_out],
            "shortcuts": [
                {"name": "S1 lost alone", "answer": _tier_list(lat["S1"])},
                {"name": "S2 lost alone", "answer": _tier_list(lat["S2"])},
                {"name": "S3 lost alone", "answer": _tier_list(lat["S3"])},
                {"name": "reflex route", "answer": _tier_list(lat["S1+S2+S3"])},
                {"name": "direct route", "answer": _tier_list(res["direct_asm"])},
                {"name": "rigorous standard route", "answer": _tier_list(res["rigorous_asm"])},
                {"name": "run_generous", "answer": _tier_list(res["generous_asm"])},
                {"name": "run_hedge", "answer": _tier_list(res["hedge_asm"])},
                {"name": "run_cutoff", "answer": _tier_list(res["cutoff_asm"])},
            ],
            "perturbations": [{"input": r["input"], "answer": r["answer"]} for r in pert_rows],
        },
        "factorial": {
            "golden_answer": g_ans,
            "reflex_route": {"answer": _tier_list(lat["S1+S2+S3"])},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Nonlinear volatility-congested intraday variation-margin stock-flow peak reconstruction",
                    "kind": "stump",
                    "precedent": ["L22", "L28", "N05"],
                    "dropped": {"answer": _tier_list(lat["S1"]), "results_moved": ["R2", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S2+S3"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Multi-hop ultimate-parent wrong-way convex collateral haircut modeling at V=44",
                    "kind": "stump",
                    "precedent": ["L08", "L38", "N04"],
                    "dropped": {"answer": _tier_list(lat["S2"]), "results_moved": ["R3", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S1+S3"]), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Omnibus cross-margin delivery-encumbrance contention saturation at 2027 peak overlap",
                    "kind": "stump",
                    "precedent": ["L15", "L57", "N02"],
                    "dropped": {"answer": _tier_list(lat["S3"]), "results_moved": ["R4", "R5", "R6", "R7", "R8"]},
                    "alone": {"answer": _tier_list(lat["S1+S2"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "R1",
                    "name": "Multi-source Layer 1 cleaning (dates, legacy crosswalk, CHF_K units, superseded versions)",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }
    return res, fig, E
