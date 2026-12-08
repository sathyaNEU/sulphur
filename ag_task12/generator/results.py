#!/usr/bin/env python3
"""Compute ag_task12 v3 figures.json and v6-compliant effort.json directly from blind analysis.py."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")


def _slate_list(calls_dict, books):
    return [f"{b}: {calls_dict[b]}" for b in sorted(books)]


def _band_with_floor(gold_val, vmin, vmax, floor_frac=0.03):
    fl = abs(gold_val) * floor_frac
    lo = min(vmin, gold_val - fl)
    hi = max(vmax, gold_val + fl)
    return [math.floor(float(lo) * 100.0) / 100.0, math.ceil(float(hi) * 100.0) / 100.0]


def compute_all(target_dir=None):
    res = analysis.solve_all(target_dir)
    data = res["data"]
    books = data["books"]
    hurdles = data["hurdles"]
    bids = data["bids"]

    s1_g, s2_g, s3_g = res["s1_gold"], res["s2_gold"], res["s3_gold"]
    net_g, calls_g = res["gold_net"], res["gold_calls"]
    g_slate = _slate_list(calls_g, books)

    # Bands covering all 21 blind variants AND obeying the 3% Holistic Audit v6 floor
    s1_bands, s2_bands, s3_bands, net_bands = {}, {}, {}, {}
    for b in books:
        v1 = [v["s1"][b] for v in res["variants"].values()] + [s1_g[b]]
        v2 = [v["s2"][b] for v in res["variants"].values()] + [s2_g[b]]
        v3 = [v["s3"][b] for v in res["variants"].values()] + [s3_g[b]]
        vn = [v["net"][b] for v in res["variants"].values()] + [net_g[b]]
        s1_bands[b] = _band_with_floor(s1_g[b], min(v1), max(v1))
        s2_bands[b] = _band_with_floor(s2_g[b], min(v2), max(v2))
        s3_bands[b] = _band_with_floor(s3_g[b], min(v3), max(v3))
        net_bands[b] = _band_with_floor(net_g[b], min(vn), max(vn))

    # 6 +/-10% component perturbations (verify call stability)
    perturbations = {}
    pert_rows = []
    for pname, mult in [
        ("S1_cash_-10pct", 0.90), ("S1_cash_+10pct", 1.10),
        ("S2_cost_-10pct", 0.90), ("S2_cost_+10pct", 1.10),
        ("S3_guar_-10pct", 0.90), ("S3_guar_+10pct", 1.10),
    ]:
        p1 = {b: s1_g[b] * (mult if pname.startswith("S1") else 1.0) for b in books}
        p2 = {b: s2_g[b] * (mult if pname.startswith("S2") else 1.0) for b in books}
        p3 = {b: s3_g[b] * (mult if pname.startswith("S3") else 1.0) for b in books}
        pnet = analysis.combine_books(books, p1, p2, p3)
        pcall = analysis.call_of(books, pnet, hurdles)
        flips = [b for b in books if pcall[b] != calls_g[b]]
        perturbations[pname] = dict(flips=flips, n_flips=len(flips), net=pnet, calls=pcall)
        pert_rows.append({"input": pname, "answer": _slate_list(pcall, books)})

    # Portfolio detail (ordered by descending projected Net Economic Recovery)
    desc_order = sorted(books, key=lambda b: net_g[b], reverse=True)
    s1_by_b = {a["book"]: a for a in data["s1_accounts"]}
    book_detail = {}
    for rank_i, b in enumerate(desc_order, 1):
        a = s1_by_b[b]
        bm = data["s2_book_monthly"][b]
        sb = data["s3_books"][b]
        fin = data["finance_alloc_2026"][b]
        stale_act = sb["stale_dec26"][sb["is_act"]]
        d26 = a["d_dec26"]
        book_detail[b] = dict(
            rank=rank_i,
            book_name=data["book_names"][b],
            cost_center=data["book_to_cc"][b],
            active_accounts=a["n"],
            face_balance_eur=round(a["face_tot"], 2),
            salaried_share_pct=round(100.0 * float(a["is_sal"].mean()), 2),
            dormant_share_dec26_pct=round(100.0 * float((d26 >= 6).mean()), 2),
            fresh_dormant_6_15_pct=round(100.0 * float(((d26 >= 6) & (d26 <= 15)).mean()), 2),
            trailing_2026_cash_pct=round(a["cash_2026_pct"], 2),
            s1_cash_pct=round(s1_g[b], 2),
            s1_cash_exact=float(s1_g[b]),
            s1_band=s1_bands[b],
            s1_eur=round(a["face_tot"] * s1_g[b] / 100.0, 2),
            s2_cost_pct=round(s2_g[b], 2),
            s2_cost_exact=float(s2_g[b]),
            s2_band=s2_bands[b],
            s2_eur=round(a["face_tot"] * s2_g[b] / 100.0, 2),
            s2_stock_2027=int(bm["stock_2027"]),
            s2_legal_2027=int(bm["legal_2027"]),
            s2_break_2027=int(bm["break_2027"]),
            s2_xfer_2027=int(bm["xfer_2027"]),
            finance_alloc_2026_eur=round(fin["alloc_eur"], 2),
            s3_guar_pct=round(s3_g[b], 2),
            s3_guar_exact=float(s3_g[b]),
            s3_band=s3_bands[b],
            s3_eur=round(a["face_tot"] * s3_g[b] / 100.0, 2),
            s3_active_share_pct=round(100.0 * float(sb["is_act"].mean()), 2),
            s3_mean_staleness_mo=round(float(stale_act.mean()), 2) if len(stale_act) else 0.0,
            s3_nom_cap_pct=round(100.0 * float(sb["cap_eur"][sb["is_act"]].sum()) / a["face_tot"], 2),
            net_recovery_pct=round(net_g[b], 2),
            net_recovery_exact=float(net_g[b]),
            net_band=net_bands[b],
            net_eur=round(a["face_tot"] * net_g[b] / 100.0, 2),
            external_bid_pct=round(bids[b], 2),
            retain_hurdle_pct=round(hurdles[b], 2),
            margin_vs_hurdle_pp=round(net_g[b] - hurdles[b], 2),
            disposition=calls_g[b],
            direct_net_pct=round(res["routes"]["direct"]["net"][b], 2),
            rigorous_net_pct=round(res["routes"]["rigorous"]["net"][b], 2),
            direct_s1_pct=round(res["routes"]["direct"]["s1"][b], 2),
            rigorous_s1_pct=round(res["routes"]["rigorous"]["s1"][b], 2),
            direct_s2_pct=round(res["routes"]["direct"]["s2"][b], 2),
            rigorous_s2_pct=round(res["routes"]["rigorous"]["s2"][b], 2),
            direct_s3_pct=round(res["routes"]["direct"]["s3"][b], 2),
            rigorous_s3_pct=round(res["routes"]["rigorous"]["s3"][b], 2),
        )

    r2_step1 = {b: round(s1_g[b], 2) for b in ("LUIK-MAAS", "CHAR-SAMB", "ANTW-NOORD")}
    r3_step2 = {b: round(s2_g[b], 2) for b in ("LEUV-BRAB", "GENT-LEIE")}
    r4_step3 = {b: round(s3_g[b], 2) for b in ("BRUG-KUST", "NAMU-ARDE")}

    # All 7 books per step (for Supplementary Questions & workbook)
    step1_all = {b: round(s1_g[b], 2) for b in books}
    step2_all = {b: round(s2_g[b], 2) for b in books}
    step3_all = {b: round(s3_g[b], 2) for b in books}

    retain_books = [b for b in desc_order if calls_g[b] == "Retain"]
    sell_books = [b for b in desc_order if calls_g[b] == "Sell"]
    min_margin_book = min(books, key=lambda b: abs(net_g[b] - hurdles[b]))
    min_margin_pp = round(abs(net_g[min_margin_book] - hurdles[min_margin_book]), 2)

    fal = res["fal"]
    figures_payload = {
        "task": "ag_task12",
        "architecture": "v3",
        "organization": "Brabant-Schelde Kredietbank NV",
        "as_of": "2026-12-31",
        "r1_tape_clean_rows": data["controls"]["tape_clean_rows"],
        "r2_step1_cash_pct": r2_step1,
        "r3_step2_cost_pct": r3_step2,
        "r4_step3_guar_pct": r4_step3,
        "r5_fal_composite": round(fal["composite"]["golden"], 2),
        "r6_retain_sell_call": g_slate,
        "desc_order": desc_order,
        "retain_books": retain_books,
        "sell_books": sell_books,
        "min_margin_book": min_margin_book,
        "min_margin_pp": min_margin_pp,
        "hurdle_buffer_pp": analysis.HURDLE_BUFFER_PP,
        "days_per_month": analysis.DAYS_PER_MO,
        "controls": data["controls"],
        "fitted_params": {
            "s1": dict(
                res["s1_meta"],
                act_mu_pct=round(100.0 * res["s1_meta"]["act_mu"], 2),
                react_mu_pct=round(100.0 * res["s1_meta"]["react_mu"], 2),
            ),
            "s2_eur_per_unit": {
                "open_account_month": round(res["s2_coef"][0], 2),
                "legal_notice": round(res["s2_coef"][1], 2),
                "broken_promise": round(res["s2_coef"][2], 2),
                "handler_handoff": round(res["s2_coef"][3], 2),
            },
            "s3": {
                "lam_pre": {k: round(v, 4) for k, v in res["s3_meta"]["lam_pre"].items()},
                "lam_post": {k: round(v, 4) for k, v in res["s3_meta"]["lam_post"].items()},
                "bm_sel": {k: int(round(v)) for k, v in res["s3_meta"]["bm_sel"].items()},
                "payout_severity_pct": round(100.0 * res["s3_meta"]["sev"], 2),
                "mean_filing_lag_mo": round(res["s3_meta"]["mean_lag"], 2),
            },
        },
        "n_variants": len(res["variants"]),
        "step1_all_pct": step1_all,
        "step2_all_pct": step2_all,
        "step3_all_pct": step3_all,
        "s1_bands": s1_bands,
        "s2_bands": s2_bands,
        "s3_bands": s3_bands,
        "net_bands": net_bands,
        "books": book_detail,
        "falsification": {
            "f1_mae_pp": {k: round(v, 2) for k, v in fal["f1"].items()},
            "f2_mape_pct": {k: round(v, 2) for k, v in fal["f2"].items()},
            "f3_rmse_pp": {k: round(v, 2) for k, v in fal["f3"].items()},
            "composite_ratio": {k: round(v, 2) for k, v in fal["composite"].items()},
        },
        "routes": {
            k: dict(
                s1={b: round(v["s1"][b], 2) for b in books},
                s2={b: round(v["s2"][b], 2) for b in books},
                s3={b: round(v["s3"][b], 2) for b in books},
                net={b: round(v["net"][b], 2) for b in books},
                calls=v["calls"],
                slate=_slate_list(v["calls"], books),
            )
            for k, v in res["routes"].items()
        },
        "lattice": {
            lk: dict(
                s1={b: round(v["s1"][b], 2) for b in books},
                s2={b: round(v["s2"][b], 2) for b in books},
                s3={b: round(v["s3"][b], 2) for b in books},
                net={b: round(v["net"][b], 2) for b in books},
                calls=v["calls"],
                slate=_slate_list(v["calls"], books),
            )
            for lk, v in res["lattice"].items()
        },
        "variants": {
            k: dict(
                s1={b: round(v["s1"][b], 2) for b in books},
                s2={b: round(v["s2"][b], 2) for b in books},
                s3={b: round(v["s3"][b], 2) for b in books},
                net={b: round(v["net"][b], 2) for b in books},
                calls=v["calls"],
                slate=_slate_list(v["calls"], books),
            )
            for k, v in res["variants"].items()
        },
        "cartesian": dict(n_combos=res["cart_n"], n_flips=res["cart_flips"]),
        "perturbations": {
            k: dict(n_flips=v["n_flips"], flips=v["flips"], calls=v["calls"])
            for k, v in perturbations.items()
        },
        "figures": [
            {"id": "S1_LUIK_cash_pct", "step": "Step1", "golden": round(s1_g["LUIK-MAAS"], 2), "band": s1_bands["LUIK-MAAS"]},
            {"id": "S1_CHAR_cash_pct", "step": "Step1", "golden": round(s1_g["CHAR-SAMB"], 2), "band": s1_bands["CHAR-SAMB"]},
            {"id": "S1_ANTW_cash_pct", "step": "Step1", "golden": round(s1_g["ANTW-NOORD"], 2), "band": s1_bands["ANTW-NOORD"]},
            {"id": "S2_LEUV_cost_pct", "step": "Step2", "golden": round(s2_g["LEUV-BRAB"], 2), "band": s2_bands["LEUV-BRAB"]},
            {"id": "S2_GENT_cost_pct", "step": "Step2", "golden": round(s2_g["GENT-LEIE"], 2), "band": s2_bands["GENT-LEIE"]},
            {"id": "S3_BRUG_guar_pct", "step": "Step3", "golden": round(s3_g["BRUG-KUST"], 2), "band": s3_bands["BRUG-KUST"]},
            {"id": "S3_NAMU_guar_pct", "step": "Step3", "golden": round(s3_g["NAMU-ARDE"], 2), "band": s3_bands["NAMU-ARDE"]},
        ],
    }

    with open(FIGURES_PATH, "w", encoding="utf-8") as f:
        json.dump(figures_payload, f, indent=2)

    # v6-compliant effort.json (2026-12-07 spec: Recommendation 15, Step1/Step2/Step3 25/25/25, Instruction 10)
    r_dir = res["routes"]["direct"]
    r_rig = res["routes"]["rigorous"]
    lat = res["lattice"]

    effort_payload = {
        "rubric": "v6",
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {
                "title": "Projected 2027 external unsecured borrower cash recovery (% face) via silence-duration reactivation",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "Projected 2027 direct servicing and legal handling cost (% face) via shared-center workflow turnover",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "Projected 2027 third-party credit-guarantee recovery (% face) via interval-censored staleness survival",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2024-2026 BSK raw banking archive (deduplicated payment tape & workflow log, legacy codes mapped, draft bids & distractors dropped)",
                "graded_as": "Step-by-Step",
                "figure": "r1_tape_clean_rows",
                "depends": [],
                "golden": data["controls"]["tape_clean_rows"],
                "exact": True,
                "passes": {
                    "quick": data["controls"]["tape_raw_rows"],
                    "careful": data["controls"]["tape_clean_rows"],
                    "thorough": data["controls"]["tape_clean_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Projected 2027 external unsecured borrower cash recovery (% face) via silence-duration x seasonal reactivation (Step 1)",
                "graded_as": "Step 1 (Ask 1)",
                "step": "Step1",
                "figure": "r2_step1_cash_pct",
                "depends": ["R1"],
                "precedent": ["N33", "L60", "L48"],
                "golden": r2_step1,
                "bands": {b: s1_bands[b] for b in r2_step1},
                "passes": {
                    "quick": {b: round(r_dir["s1"][b], 2) for b in r2_step1},
                    "careful": {b: round(r_rig["s1"][b], 2) for b in r2_step1},
                    "thorough": r2_step1,
                },
            },
            {
                "id": "R3",
                "name": "Projected 2027 direct servicing & legal handling cost (% face) via shared-center workflow turnover (Step 2)",
                "graded_as": "Step 2 (Ask 2)",
                "step": "Step2",
                "figure": "r3_step2_cost_pct",
                "depends": ["R1"],
                "precedent": ["L22", "N03", "L49"],
                "golden": r3_step2,
                "bands": {b: s2_bands[b] for b in r3_step2},
                "passes": {
                    "quick": {b: round(r_dir["s2"][b], 2) for b in r3_step2},
                    "careful": {b: round(r_rig["s2"][b], 2) for b in r3_step2},
                    "thorough": r3_step2,
                },
            },
            {
                "id": "R4",
                "name": "Projected 2027 third-party credit-guarantee recovery (% face) via interval-censored staleness survival (Step 3)",
                "graded_as": "Step 3 (Ask 3)",
                "step": "Step3",
                "figure": "r4_step3_guar_pct",
                "depends": ["R1"],
                "precedent": ["N11", "N13", "L46"],
                "golden": r4_step3,
                "bands": {b: s3_bands[b] for b in r4_step3},
                "passes": {
                    "quick": {b: round(r_dir["s3"][b], 2) for b in r4_step3},
                    "careful": {b: round(r_rig["s3"][b], 2) for b in r4_step3},
                    "thorough": r4_step3,
                },
            },
            {
                "id": "R5",
                "name": "Native-unit 2026 falsification diagnostics composite error ratio (F1 cash backtest, F2 center GL holdout, F3 staleness claims)",
                "graded_as": "Step-by-Step",
                "figure": "r5_fal_composite",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L48"],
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
                "name": "Seven-portfolio 2027 Retain-vs-Sell recommendation against binding external bid + 2.50 pp hurdle",
                "graded_as": "Recommendation",
                "figure": "r6_retain_sell_call",
                "depends": ["R2", "R3", "R4", "R5"],
                "precedent": ["L49"],
                "golden": g_slate,
                "exact": True,
                "passes": {
                    "quick": _slate_list(r_dir["calls"], books),
                    "careful": _slate_list(r_rig["calls"], books),
                    "thorough": g_slate,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Accounts labeled WRITTEN_OFF_INACTIVE reactivate on a non-monotonic silence-duration and Belgian seasonal sweep curve",
                "rescues": ["R2"],
            },
            {
                "sentence": "Shared regional cost-center GL expense is driven by legal notices, broken promises, and handler handoffs rather than open stock",
                "rescues": ["R3"],
            },
            {
                "sentence": "Cached ACTIVE guarantee flags decay silently between periodic credit reviews under post-July-2025 regional scheme tightening",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": g_slate, "golden": True},
            {"name": "direct", "answer": _slate_list(r_dir["calls"], books)},
            {"name": "rigorous", "answer": _slate_list(r_rig["calls"], books)},
            {"name": "ofs_all", "answer": _slate_list(res["routes"]["ofs_all"]["calls"], books)},
            {"name": "cutoff", "answer": _slate_list(res["routes"]["cutoff"]["calls"], books)},
            {"name": "generous", "answer": _slate_list(res["routes"]["generous"]["calls"], books)},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": k, "answer": _slate_list(v["calls"], books)}
                for k, v in res["variants"].items()
            ],
            "shortcuts": [
                {"name": "direct", "answer": _slate_list(r_dir["calls"], books)},
                {"name": "rigorous", "answer": _slate_list(r_rig["calls"], books)},
                {"name": "ofs_all", "answer": _slate_list(res["routes"]["ofs_all"]["calls"], books)},
                {"name": "cutoff", "answer": _slate_list(res["routes"]["cutoff"]["calls"], books)},
                {"name": "generous", "answer": _slate_list(res["routes"]["generous"]["calls"], books)},
                {"name": "hedge", "answer": _slate_list(res["routes"]["hedge"]["calls"], books)},
            ],
            "perturbations": pert_rows,
        },
        "factorial": {
            "golden_answer": g_slate,
            "reflex_route": {"answer": _slate_list(r_rig["calls"], books)},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Non-monotonic silence-duration x seasonal reactivation rollout",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["N33", "L60", "L48"],
                    "dropped": {
                        "answer": _slate_list(lat["S1"]["calls"], books),
                        "results_moved": ["R2", "R6"],
                    },
                    "alone": {
                        "answer": _slate_list(lat["S2+S3"]["calls"], books),
                        "results_rescued": ["R2"],
                    },
                },
                {
                    "id": "S2",
                    "name": "Shared-center workflow turnover & handler-handoff cost regression",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L22", "N03", "L49"],
                    "dropped": {
                        "answer": _slate_list(lat["S2"]["calls"], books),
                        "results_moved": ["R3", "R6"],
                    },
                    "alone": {
                        "answer": _slate_list(lat["S1+S3"]["calls"], books),
                        "results_rescued": ["R3"],
                    },
                },
                {
                    "id": "S3",
                    "name": "Continuous two-regime interval-censored stale guarantee survival",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["N11", "N13", "L46"],
                    "dropped": {
                        "answer": _slate_list(lat["S3"]["calls"], books),
                        "results_moved": ["R4", "R6"],
                    },
                    "alone": {
                        "answer": _slate_list(lat["S1+S2"]["calls"], books),
                        "results_rescued": ["R4"],
                    },
                },
                {
                    "id": "R1_clean",
                    "name": "Raw archive deduplication, legacy code crosswalk, and draft bid exclusion",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    with open(EFFORT_PATH, "w", encoding="utf-8") as f:
        json.dump(effort_payload, f, indent=2)

    print(
        f"Wrote {FIGURES_PATH} and {EFFORT_PATH} "
        f"(RETAIN={retain_books}, SELL={sell_books}, min_margin={min_margin_book} {min_margin_pp:.2f} pp, "
        f"cart_flips={res['cart_flips']}/{res['cart_n']})."
    )
    return figures_payload, effort_payload


if __name__ == "__main__":
    compute_all()
