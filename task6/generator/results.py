#!/usr/bin/env python3
"""task6/generator/results.py -- Architecture 19 end-to-end estimation engine.
Reads strictly from task6/target/ (never importing DGP ground truth), normalizes optical
pixels and PLC minutes from metrology_register.sqlite, runs the exact Bach (1967),
Cox & Smith (1954), and Matheron-Hall (1988) estimators + 13+ variant batteries + shortcuts
+ Corundum-Ref-2025 cross-regime invariance checks, and emits:
  - task6/generator/results_cache.json
  - task6/generator/figures.json
  - task6/generator/effort.json
"""
import csv
import json
import math
import os
import sqlite3
import sys

import numpy as np
from scipy import optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as CORE  # noqa: E402 -- imports ONLY estimator math helpers, never DGP samplers
import world as WD   # noqa: E402


def _load_target_archive(target_dir=TARGET_DIR):
    """Read and normalize every operational table strictly from target/."""
    # 1. Ratified 2027 qualification specification
    with open(os.path.join(target_dir, WD.FILES["spec_json"]), encoding="utf-8") as f:
        spec_doc = json.load(f)
    ratified = [s for s in spec_doc["specifications"] if s["status"] == "RATIFIED_2026-12-15"]
    if len(ratified) != 1:
        raise RuntimeError(f"Expected 1 ratified spec, found {len(ratified)}")
    spec = ratified[0]
    draft = [s for s in spec_doc["specifications"] if s["status"] != "RATIFIED_2026-12-15"][0]

    # 2. SQLite metrology register
    conn = sqlite3.connect(os.path.join(target_dir, WD.FILES["sqlite_db"]))
    cur = conn.cursor()
    obj_scale = dict(cur.execute("SELECT microscope_id, um_per_pixel FROM microscope_objectives").fetchall())
    prep_info = {
        row[0]: {"formulation": row[1], "role": row[2], "thickness_um": float(row[3])}
        for row in cur.execute("SELECT prep_id, formulation, campaign_role, section_thickness_um FROM specimen_preparations").fetchall()
    }
    ctrl_div = dict(cur.execute("SELECT controller_model, unit_to_hours_divisor FROM rack_controllers").fetchall())
    bench_info = {
        row[0]: {"formulation": row[1], "role": row[2], "bank_size_m": int(row[3]), "controller": row[4]}
        for row in cur.execute("SELECT bench_id, formulation, campaign_role, bank_size_m, controller_model FROM test_bench_registry").fetchall()
    }
    conn.close()

    # 3. Thin-section microscopy CSV -> normalized microns
    s1_by_prep = {pid: [] for pid in prep_info}
    n_micro_rows = 0
    obj_counts = {k: 0 for k in obj_scale}
    with open(os.path.join(target_dir, WD.FILES["microscopy_csv"]), encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            n_micro_rows += 1
            pid = row["prep_id"]
            oid = row["microscope_id"]
            obj_counts[oid] += 1
            d_um = float(row["apparent_diameter_px"]) * float(obj_scale[oid])
            s1_by_prep[pid].append(d_um)
    s1_arrays = {pid: np.asarray(vals, dtype=float) for pid, vals in s1_by_prep.items()}

    # 4. Busbar rack trip log CSV -> normalized hours, gaps, and fixed-window counts
    bench_times = {bid: [] for bid in bench_info}
    n_trip_rows = 0
    ctrl_rows = {k: 0 for k in ctrl_div}
    with open(os.path.join(target_dir, WD.FILES["busbar_csv"]), encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            n_trip_rows += 1
            bid = row["bench_id"]
            cm = row["controller_model"]
            ctrl_rows[cm] += 1
            t_h = float(row["elapsed_reading"]) / float(ctrl_div[cm])
            bench_times[bid].append((int(row["trip_seq"]), t_h))

    # Group busbar records by (formulation, bank_size_m)
    s2_groups = {}
    w_fano = 4000.0
    for bid, info in bench_info.items():
        seq_t = sorted(bench_times[bid], key=lambda x: x[0])
        times = np.asarray([t for _, t in seq_t], dtype=float)
        gaps = np.diff(times)
        # Count steady-state trips inside (0, W_FANO] on each bench (starting at first equilibrium trip t=0)
        cnt_w = float(np.sum((times > 0.0) & (times <= w_fano)))
        key = (info["formulation"], info["bank_size_m"])
        s2_groups.setdefault(key, {"gaps": [], "counts_w": [], "n_benches": 0, "min_span": float("inf")})
        s2_groups[key]["gaps"].append(gaps)
        s2_groups[key]["counts_w"].append(cnt_w)
        s2_groups[key]["n_benches"] += 1
        s2_groups[key]["min_span"] = min(s2_groups[key]["min_span"], float(times[-1]))

    for key, grp in s2_groups.items():
        grp["gaps"] = np.concatenate(grp["gaps"])
        grp["counts_w"] = np.asarray(grp["counts_w"], dtype=float)

    # 5. Seam extrusion strips log + continuous 1D optical scan zones TSV
    strip_meta = {}
    with open(os.path.join(target_dir, WD.FILES["seam_strips_csv"]), encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            strip_meta[row["strip_id"]] = {
                "formulation": row["formulation"],
                "campaign": row["scan_campaign"],
                "length_mm": float(row["strip_length_mm"]),
            }

    strip_zones = {sid: ([], []) for sid in strip_meta}
    n_zone_rows = 0
    with open(os.path.join(target_dir, WD.FILES["seam_tsv"]), encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            n_zone_rows += 1
            sid = row["strip_id"]
            strip_zones[sid][0].append(float(row["zone_start_mm"]))
            strip_zones[sid][1].append(float(row["zone_end_mm"]))

    # Group strips by (formulation, campaign)
    s3_groups = {}
    for sid, sm in strip_meta.items():
        key = (sm["formulation"], sm["campaign"])
        vs = np.asarray(strip_zones[sid][0], dtype=float)
        ve = np.asarray(strip_zones[sid][1], dtype=float)
        L_mm = sm["length_mm"]
        grp = s3_groups.setdefault(key, {"strips": [], "clumps": [], "gaps": [], "L_mm": L_mm, "n_zones": 0})
        grp["strips"].append((vs, ve))
        grp["n_zones"] += len(vs)
        keep_c = (vs > 0.001) & (ve < L_mm - 0.001)
        if np.any(keep_c):
            grp["clumps"].append(ve[keep_c] - vs[keep_c])
        if len(vs) >= 2:
            grp["gaps"].append(vs[1:] - ve[:-1])

    for key, grp in s3_groups.items():
        grp["clumps"] = np.concatenate(grp["clumps"]) if grp["clumps"] else np.empty(0)
        grp["gaps"] = np.concatenate(grp["gaps"]) if grp["gaps"] else np.empty(0)
        tg, qt, pc = CORE.compute_clean_q(grp["strips"], grp["L_mm"], dx=0.25, max_lag_mm=105.0)
        grp["t_grid"] = tg
        grp["q_t"] = qt
        grp["p_clean"] = pc

    return {
        "spec": spec,
        "draft_spec": draft,
        "counts": {
            "microscopy_rows": n_micro_rows,
            "busbar_rows": n_trip_rows,
            "seam_zone_rows": n_zone_rows,
            "seam_strip_rows": len(strip_meta),
            "microscope_objectives": len(obj_scale),
            "specimen_preps": len(prep_info),
            "benches": len(bench_info),
            "obj_row_counts": obj_counts,
            "ctrl_row_counts": ctrl_rows,
        },
        "prep_info": prep_info,
        "s1_arrays": s1_arrays,
        "s2_groups": s2_groups,
        "s3_groups": s3_groups,
    }


def _band_from_family(golden, fam, floor=0.03):
    lo_f, hi_f = min(fam), max(fam)
    w = hi_f - lo_f
    lo = min(lo_f - 0.25 * w, golden * (1.0 - floor))
    hi = max(hi_f + 0.25 * w, golden * (1.0 + floor))
    return [float(max(0.0, lo)), float(hi)]


def compute_all(target_dir=TARGET_DIR):
    data = _load_target_archive(target_dir)
    spec = data["spec"]
    cands = list(spec["candidate_formulations"])
    ref_lot = spec["calibration_reference_material"]
    r_min = float(spec["survival_floor_r_min"])
    l_collar = float(spec["collar_exposure_length_m"])
    c_pore = float(spec["pore_limit_um"])
    tau_early = float(spec["bushing_early_horizon_hours"])
    c_seam = float(spec["seam_delamination_limit_mm"])

    # Map candidate prep_ids
    cand_prep = {
        info["formulation"]: (pid, info["thickness_um"])
        for pid, info in data["prep_info"].items()
        if info["role"] == "CANDIDATE_2027"
    }

    s1_res, s2_res, s3_res = {}, {}, {}
    for m in cands:
        pid, t_um = cand_prep[m]
        d_um = data["s1_arrays"][pid]
        r1 = CORE.solve_s1_all(d_um, t_um=t_um)
        r1["n_obs"] = int(len(d_um))
        r1["mean_d_2d"] = float(np.mean(d_um))
        r1["sd_d_2d"] = float(np.std(d_um, ddof=1))
        r1["cv_d_2d"] = r1["sd_d_2d"] / r1["mean_d_2d"]
        r1["t_um"] = float(t_um)
        r1["band"] = _band_from_family(r1["golden"], r1["family"])
        s1_res[m] = r1

        grp2 = data["s2_groups"][(m, 4)]
        r2 = CORE.solve_s2_all(grp2, m=4)
        _, _, k_hat, lam_hat = CORE.cs_weibull_mle(grp2["gaps"], 4, tau=tau_early)
        cv2_model = float(special.gamma(1.0 + 2.0 / k_hat) / (special.gamma(1.0 + 1.0 / k_hat) ** 2) - 1.0)
        r2["k_hat"] = float(k_hat)
        r2["lam_hat"] = float(lam_hat)
        r2["mu_indiv_hat"] = float(4.0 * np.mean(grp2["gaps"]))
        r2["mean_u"] = float(np.mean(grp2["gaps"]))
        r2["cv_u"] = float(np.std(grp2["gaps"], ddof=1) / np.mean(grp2["gaps"]))
        r2["cv2_model"] = cv2_model
        r2["n_gaps"] = int(len(grp2["gaps"]))
        r2["n_benches"] = int(grp2["n_benches"])
        r2["band"] = _band_from_family(r2["golden"], r2["family"])
        s2_res[m] = r2

        grp3 = data["s3_groups"][(m, "CANDIDATE_2026")]
        r3 = CORE.solve_s3_all(grp3)
        r3["n_strips"] = int(len(grp3["strips"]))
        r3["n_zones"] = int(grp3["n_zones"])
        r3["n_interior_clumps"] = int(len(grp3["clumps"]))
        r3["n_gaps"] = int(len(grp3["gaps"]))
        r3["mean_clump_mm"] = float(np.mean(grp3["clumps"]))
        r3["mean_gap_mm"] = float(np.mean(grp3["gaps"]))
        r3["p_cov"] = float(1.0 - r3["p_clean"])
        r3["raw_clump_gt45_share"] = float(np.mean(grp3["clumps"] > c_seam))
        r3["band"] = _band_from_family(r3["golden"], r3["family"])
        s3_res[m] = r3

    # Corundum-Ref-2025 cross-regime calibration checks
    d15 = data["s1_arrays"]["PREP-2025-R15"]
    d60 = data["s1_arrays"]["PREP-2025-R60"]
    ref1 = {
        "n_t15": int(len(d15)), "n_t60": int(len(d60)),
        "bach_t15": CORE.bach_em_unfold(d15, 15.0, bin_w=2.0, n_iter=90)[0],
        "bach_t60": CORE.bach_em_unfold(d60, 60.0, bin_w=2.0, n_iter=90)[0],
        "raw_t15": float(np.mean(d15 > c_pore)),
        "raw_t60": float(np.mean(d60 > c_pore)),
        "astm_t15": float(np.mean(d15 * 4.0 / math.pi > c_pore)),
        "astm_t60": float(np.mean(d60 * 4.0 / math.pi > c_pore)),
        "wick_t15": CORE.bach_em_unfold(d15, 0.0, bin_w=2.0, n_iter=90)[0],
        "wick_t60": CORE.bach_em_unfold(d60, 0.0, bin_w=2.0, n_iter=90)[0],
    }
    ref1["gap_bach"] = abs(ref1["bach_t15"] - ref1["bach_t60"])
    ref1["gap_raw"] = abs(ref1["raw_t15"] - ref1["raw_t60"])
    ref1["gap_astm"] = abs(ref1["astm_t15"] - ref1["astm_t60"])
    ref1["gap_wick"] = abs(ref1["wick_t15"] - ref1["wick_t60"])

    g_m2 = data["s2_groups"][(ref_lot, 2)]
    g_m6 = data["s2_groups"][(ref_lot, 6)]
    p2_m2, _, k_m2, lam_m2 = CORE.cs_weibull_mle(g_m2["gaps"], 2, tau=tau_early)
    p2_m6, _, k_m6, lam_m6 = CORE.cs_weibull_mle(g_m6["gaps"], 6, tau=tau_early)
    ref2 = {
        "n_gaps_m2": int(len(g_m2["gaps"])), "n_gaps_m6": int(len(g_m6["gaps"])),
        "cs_wb_m2": float(p2_m2), "cs_wb_m6": float(p2_m6),
        "cs_np_m2": CORE.cs_nonparam(g_m2["gaps"], 2, tau=tau_early),
        "cs_np_m6": CORE.cs_nonparam(g_m6["gaps"], 6, tau=tau_early),
        "exp_m2": float(1.0 - math.exp(-tau_early / (2.0 * float(np.mean(g_m2["gaps"]))))),
        "exp_m6": float(1.0 - math.exp(-tau_early / (6.0 * float(np.mean(g_m6["gaps"]))))),
        "scale_m2": float(np.mean(2.0 * g_m2["gaps"] <= tau_early)),
        "scale_m6": float(np.mean(6.0 * g_m6["gaps"] <= tau_early)),
        "fmin_m2": float(1.0 - float(np.mean(g_m2["gaps"] > tau_early)) ** 0.5),
        "fmin_m6": float(1.0 - float(np.mean(g_m6["gaps"] > tau_early)) ** (1.0 / 6.0)),
        "fano_m2": float(np.var(g_m2["counts_w"], ddof=1) / np.mean(g_m2["counts_w"])),
        "fano_m6": float(np.var(g_m6["counts_w"], ddof=1) / np.mean(g_m6["counts_w"])),
        "k_m2": float(k_m2), "k_m6": float(k_m6),
    }
    ref2["gap_cs"] = abs(ref2["cs_wb_m2"] - ref2["cs_wb_m6"])
    ref2["gap_scale"] = abs(ref2["scale_m2"] - ref2["scale_m6"])
    ref2["gap_fmin"] = abs(ref2["fmin_m2"] - ref2["fmin_m6"])

    g3_lo = data["s3_groups"][(ref_lot, "REF_LOW_RATE_2025")]
    g3_hi = data["s3_groups"][(ref_lot, "REF_HIGH_RATE_2025")]
    r3_lo = CORE.solve_s3_all(g3_lo)
    r3_hi = CORE.solve_s3_all(g3_hi)
    ref3 = {
        "n_zones_lo": int(g3_lo["n_zones"]), "n_zones_hi": int(g3_hi["n_zones"]),
        "lam_lo_per_m": r3_lo["lam_per_m"], "lam_hi_per_m": r3_hi["lam_per_m"],
        "pcov_lo": float(1.0 - r3_lo["p_clean"]), "pcov_hi": float(1.0 - r3_hi["p_clean"]),
        "hall_sx_lo": r3_lo["sx_golden"], "hall_sx_hi": r3_hi["sx_golden"],
        "raw_clump_lo": float(np.mean(g3_lo["clumps"] > c_seam)),
        "raw_clump_hi": float(np.mean(g3_hi["clumps"] > c_seam)),
        "resc_sx_lo": float(np.mean(g3_lo["clumps"] * (r3_lo["EX_hat"] / float(np.mean(g3_lo["clumps"]))) > c_seam)),
        "resc_sx_hi": float(np.mean(g3_hi["clumps"] * (r3_hi["EX_hat"] / float(np.mean(g3_hi["clumps"]))) > c_seam)),
    }
    ref3["gap_hall"] = abs(ref3["hall_sx_lo"] - ref3["hall_sx_hi"])
    ref3["gap_raw"] = abs(ref3["raw_clump_lo"] - ref3["raw_clump_hi"])
    ref3["gap_resc"] = abs(ref3["resc_sx_lo"] - ref3["resc_sx_hi"])

    combined_ref_gap = {
        "golden": ref1["gap_bach"] + ref2["gap_cs"] + ref3["gap_hall"],
        "raw_direct": ref1["gap_raw"] + ref2["gap_scale"] + ref3["gap_raw"],
        "rigorous_one_fact": ref1["gap_wick"] + ref2["gap_fmin"] + ref3["gap_resc"],
        "rigorous_textbook": ref1["gap_astm"] + ref2["gap_fmin"] + ref3["gap_resc"],
        "astm_freshmin_raw": ref1["gap_astm"] + ref2["gap_fmin"] + ref3["gap_raw"],
    }

    # Composite series-system survival & qualification verdicts
    def _comb(p1, p2, nu3):
        return (1.0 - p1) * (1.0 - p2) * math.exp(-l_collar * nu3)

    summary = {}
    for m in cands:
        p1 = s1_res[m]["golden"]
        p2 = s2_res[m]["golden"]
        nu3 = s3_res[m]["golden"]
        s_pore = 1.0 - p1
        s_bush = 1.0 - p2
        s_seam = math.exp(-l_collar * nu3)
        r_sys = s_pore * s_bush * s_seam
        # Full synchronized + corner composite family
        n_fam = min(len(s1_res[m]["family"]), len(s2_res[m]["family"]), len(s3_res[m]["family"]))
        c_fam = [_comb(s1_res[m]["family"][i], s2_res[m]["family"][i], s3_res[m]["family"][i]) for i in range(n_fam)]
        c_fam.extend([
            _comb(min(s1_res[m]["family"]), p2, nu3),
            _comb(max(s1_res[m]["family"]), p2, nu3),
            _comb(p1, min(s2_res[m]["family"]), nu3),
            _comb(p1, max(s2_res[m]["family"]), nu3),
            _comb(p1, p2, min(s3_res[m]["family"])),
            _comb(p1, p2, max(s3_res[m]["family"])),
        ])
        summary[m] = {
            "p_pore": p1,
            "p_early": p2,
            "nu_seam": nu3,
            "pore_survival": s_pore,
            "bushing_survival": s_bush,
            "seam_survival": s_seam,
            "r_sys": r_sys,
            "margin_pp": (r_sys - r_min) * 100.0,
            "qualifies": bool(r_sys >= r_min),
            "status": "QUALIFIES" if r_sys >= r_min else "FAIL",
            "family_lo": float(min(c_fam)),
            "family_hi": float(max(c_fam)),
            "family_spread_pp": (max(c_fam) - min(c_fam)) * 100.0,
        }

    qualifying_set = [m for m in cands if summary[m]["qualifies"]]
    failing_set = [m for m in cands if not summary[m]["qualifies"]]

    # Alternative routes (6 valid routes + key wrong routes)
    valid_routes = [
        ("Route 1 (Golden: Bach EM 2.0um + Cox-Smith renewal Weibull MLE + Hall RSS-best)",
         {m: _comb(s1_res[m]["family"][0], s2_res[m]["family"][0], s3_res[m]["family"][0]) for m in cands}),
        ("Route 2 (Nonparametric: Bach Tikhonov NNLS + Cox-Smith renewal S_U/G^(3/4) + Hall local-linear H'(45))",
         {m: _comb(s1_res[m]["family"][7], s2_res[m]["family"][2], s3_res[m]["family"][4]) for m in cands}),
        ("Route 3 (Monotone/Parametric: Bach BIC Weibull/Mix + Cox-Smith renewal PAVA + Hall PAVA)",
         {m: _comb(s1_res[m]["family"][10], s2_res[m]["family"][6], s3_res[m]["family"][8]) for m in cands}),
        ("Route 4 (Finer Grid/Kernel: Bach EM 1.5um + Cox-Smith renewal kernel bw=15h + Hall quadratic H'(45))",
         {m: _comb(s1_res[m]["family"][2], s2_res[m]["family"][4], s3_res[m]["family"][6]) for m in cands}),
        ("Route 5 (WLS/Parametric: Bach Gamma/Mix BIC + Cox-Smith renewal CDF WLS + Hall [1,100]mm fit)",
         {m: _comb(s1_res[m]["family"][11], s2_res[m]["family"][11], s3_res[m]["family"][2]) for m in cands}),
        ("Route 6 (Fano-Joint/Coarse: Bach EM 140 iters + Cox-Smith renewal Fano-joint MLE + Hall dx=0.50mm)",
         {m: _comb(s1_res[m]["family"][1], s2_res[m]["family"][12], s3_res[m]["family"][10]) for m in cands}),
    ]

    wrong_routes = {
        "raw_direct": {m: _comb(s1_res[m]["raw2d"], s2_res[m]["exp_haz"], s3_res[m]["nu_raw"]) for m in cands},
        "rigorous_textbook": {m: _comb(s1_res[m]["astm_4pi"], s2_res[m]["fresh_min"], s3_res[m]["nu_resc"]) for m in cands},
        "wicksell_t0_only": {m: _comb(s1_res[m]["wicksell_t0"], s2_res[m]["golden"], s3_res[m]["golden"]) for m in cands},
        "fresh_min_only": {m: _comb(s1_res[m]["golden"], s2_res[m]["fresh_min"], s3_res[m]["golden"]) for m in cands},
        "rescaled_clumps_only": {m: _comb(s1_res[m]["golden"], s2_res[m]["golden"], s3_res[m]["nu_resc"]) for m in cands},
        "s1_raw_only": {m: _comb(s1_res[m]["raw2d"], s2_res[m]["golden"], s3_res[m]["golden"]) for m in cands},
        "s2_exp_only": {m: _comb(s1_res[m]["golden"], s2_res[m]["exp_haz"], s3_res[m]["golden"]) for m in cands},
        "s3_raw_only": {m: _comb(s1_res[m]["golden"], s2_res[m]["golden"], s3_res[m]["nu_raw"]) for m in cands},
        "s2_over_only": {m: _comb(s1_res[m]["golden"], s2_res[m]["over_corr"], s3_res[m]["golden"]) for m in cands},
        "s3_over_only": {m: _comb(s1_res[m]["golden"], s2_res[m]["golden"], s3_res[m]["nu_over"]) for m in cands},
        "provisional_draft_spec": {
            m: (1.0 - s1_res[m]["golden"]) * (1.0 - s2_res[m]["golden"]) * math.exp(-float(data["draft_spec"]["collar_exposure_length_m"]) * s3_res[m]["golden"])
            for m in cands
        },
    }

    res = {
        "spec": spec,
        "draft_spec": data["draft_spec"],
        "counts": data["counts"],
        "candidates": cands,
        "ref_lot": ref_lot,
        "qualifying_count": len(qualifying_set),
        "qualifying_set": qualifying_set,
        "failing_set": failing_set,
        "summary": summary,
        "step1": s1_res,
        "step2": s2_res,
        "step3": s3_res,
        "ref1": ref1,
        "ref2": ref2,
        "ref3": ref3,
        "combined_ref_gap": combined_ref_gap,
        "valid_routes": [{"name": nm, "r_sys": vals, "qualifying": [m for m in cands if vals[m] >= r_min]} for nm, vals in valid_routes],
        "wrong_routes": {
            k: {"r_sys": vals, "qualifying": [m for m in cands if vals[m] >= r_min]}
            for k, vals in wrong_routes.items()
        },
    }
    return res


def _emit_figures_json(res, out_path):
    """Emit every number appearing in submission.md (raw and percentage representations)."""
    cands = res["candidates"]
    r_min = float(res["spec"]["survival_floor_r_min"])
    l_col = float(res["spec"]["collar_exposure_length_m"])
    min_qual_margin_pp = min(res["summary"][m]["margin_pp"] for m in cands if res["summary"][m]["qualifies"])
    min_fail_shortfall_pp = min(abs(res["summary"][m]["margin_pp"]) for m in cands if not res["summary"][m]["qualifies"])

    figs = {
        "qualifying_count": res["qualifying_count"],
        "candidate_count": len(cands),
        "qualifying_set": res["qualifying_set"],
        "failing_set": res["failing_set"],
        "r_min_dec": r_min,
        "r_min_pct": r_min * 100.0,
        "c_pore_um": float(res["spec"]["pore_limit_um"]),
        "tau_early_h": float(res["spec"]["bushing_early_horizon_hours"]),
        "c_seam_mm": float(res["spec"]["seam_delamination_limit_mm"]),
        "l_collar_m": l_col,
        "neg_l_collar_m": -l_col,
        "l_collar_mm": l_col * 1000.0,
        "t_cand_um": CORE.T_CAND_UM,
        "t_ref_lo_um": CORE.T_REF_LO_UM,
        "t_ref_hi_um": CORE.T_REF_HI_UM,
        "m_cand": CORE.M_CAND,
        "m_ref_lo": CORE.M_REF_LO,
        "m_ref_hi": CORE.M_REF_HI,
        "l_strip_mm": CORE.L_STRIP_MM,
        "l_strip_m": CORE.L_STRIP_MM / 1000.0,
        "mm_per_m": 1000,
        "em_iters": 90,
        "hall_dx_mm": 0.25,
        "hall_max_lag_mm": 105,
        "hall_fit_hi_mm": 85,
        "cand_microscopy_rows": 5 * 14000,
        "ref_microscopy_rows": 2 * 12000,
        "min_qualifying_margin_pp": min_qual_margin_pp,
        "min_failing_shortfall_pp": min_fail_shortfall_pp,
        "counts": res["counts"],
        "objectives_um_per_px": [0.650, 0.325, 0.640, 0.320],
        "plc_divisors": [1.0, 60.0],
        "seed": CORE.SEED,
        "n_valid_variants_step1": len(res["step1"][cands[0]]["family"]),
        "n_valid_variants_step2": len(res["step2"][cands[0]]["family"]),
        "n_valid_variants_step3": len(res["step3"][cands[0]]["family"]),
        "n_benches_cand": 210,
        "n_benches_ref": 150,
        "k_trips_per_bench": 65,
        "timestamps_per_bench": 66,
        "w_fano_h": 4000.0,
        "n_strips_cand": 220,
        "n_strips_ref": 160,
        "step1_p_pore_dec": {m: res["step1"][m]["golden"] for m in cands},
        "step1_p_pore_pct": {m: res["step1"][m]["golden"] * 100.0 for m in cands},
        "step1_bands_pct": {m: [x * 100.0 for x in res["step1"][m]["band"]] for m in cands},
        "step1_raw2d_pct": {m: res["step1"][m]["raw2d"] * 100.0 for m in cands},
        "step1_astm4pi_pct": {m: res["step1"][m]["astm_4pi"] * 100.0 for m in cands},
        "step1_wicksell_t0_pct": {m: res["step1"][m]["wicksell_t0"] * 100.0 for m in cands},
        "step1_stats": {
            m: {"n": res["step1"][m]["n_obs"], "mean_2d": res["step1"][m]["mean_d_2d"], "sd_2d": res["step1"][m]["sd_d_2d"], "cv_2d": res["step1"][m]["cv_d_2d"]}
            for m in cands
        },
        "step2_p_early_dec": {m: res["step2"][m]["golden"] for m in cands},
        "step2_p_early_pct": {m: res["step2"][m]["golden"] * 100.0 for m in cands},
        "step2_bands_pct": {m: [x * 100.0 for x in res["step2"][m]["band"]] for m in cands},
        "step2_exp_pct": {m: res["step2"][m]["exp_haz"] * 100.0 for m in cands},
        "step2_4u_pct": {m: res["step2"][m]["scale_mU"] * 100.0 for m in cands},
        "step2_freshmin_pct": {m: res["step2"][m]["fresh_min"] * 100.0 for m in cands},
        "step2_stats": {
            m: {
                "n_gaps": res["step2"][m]["n_gaps"],
                "mean_u": res["step2"][m]["mean_u"],
                "mu_indiv": res["step2"][m]["mu_indiv_hat"],
                "cv_u": res["step2"][m]["cv_u"],
                "k_hat": res["step2"][m]["k_hat"],
                "lam_hat": res["step2"][m]["lam_hat"],
                "fano": res["step2"][m]["fano"],
                "cv2_model": res["step2"][m]["cv2_model"],
            }
            for m in cands
        },
        "step3_nu_seam": {m: res["step3"][m]["golden"] for m in cands},
        "step3_bands": {m: res["step3"][m]["band"] for m in cands},
        "step3_raw": {m: res["step3"][m]["nu_raw"] for m in cands},
        "step3_clump_gam": {m: res["step3"][m]["nu_clump_gam"] for m in cands},
        "step3_exp_mean": {m: res["step3"][m]["nu_exp_mean"] for m in cands},
        "step3_resc": {m: res["step3"][m]["nu_resc"] for m in cands},
        "step3_stats": {
            m: {
                "n_zones": res["step3"][m]["n_zones"],
                "n_clumps": res["step3"][m]["n_interior_clumps"],
                "n_gaps": res["step3"][m]["n_gaps"],
                "lam_per_m": res["step3"][m]["lam_per_m"],
                "sx_pct": res["step3"][m]["sx_golden"] * 100.0,
                "ex_mm": res["step3"][m]["EX_hat"],
                "mean_clump_mm": res["step3"][m]["mean_clump_mm"],
                "pcov_pct": res["step3"][m]["p_cov"] * 100.0,
            }
            for m in cands
        },
        "composite": {
            m: {
                "pore_surv_pct": res["summary"][m]["pore_survival"] * 100.0,
                "bush_surv_pct": res["summary"][m]["bushing_survival"] * 100.0,
                "seam_surv_pct": res["summary"][m]["seam_survival"] * 100.0,
                "r_sys_dec": res["summary"][m]["r_sys"],
                "r_sys_pct": res["summary"][m]["r_sys"] * 100.0,
                "margin_pp": res["summary"][m]["margin_pp"],
                "fam_lo_pct": res["summary"][m]["family_lo"] * 100.0,
                "fam_hi_pct": res["summary"][m]["family_hi"] * 100.0,
                "spread_pp": res["summary"][m]["family_spread_pp"],
            }
            for m in cands
        },
        "ref1": {k: (v * 100.0 if not k.startswith("n_") else v) for k, v in res["ref1"].items()},
        "ref1_dec": res["ref1"],
        "ref2": {k: (v * 100.0 if (not k.startswith("n_") and not k.startswith("fano") and not k.startswith("k_")) else v) for k, v in res["ref2"].items()},
        "ref2_dec": res["ref2"],
        "ref3": {k: (v * 100.0 if (not k.startswith("n_") and not k.startswith("lam_")) else v) for k, v in res["ref3"].items()},
        "ref3_dec": res["ref3"],
        "combined_ref_gap": res["combined_ref_gap"],
        "combined_ref_gap_pp": {k: v * 100.0 for k, v in res["combined_ref_gap"].items()},
        "valid_routes_pct": [
            {"name": r["name"], "r_sys_pct": {m: v * 100.0 for m, v in r["r_sys"].items()}}
            for r in res["valid_routes"]
        ],
        "wrong_routes_pct": {
            k: {m: v * 100.0 for m, v in d["r_sys"].items()}
            for k, d in res["wrong_routes"].items()
        },
        # effort.py exact-key bridges
        "r1_total_records": res["counts"]["microscopy_rows"] + res["counts"]["busbar_rows"] + res["counts"]["seam_zone_rows"],
        "r2_p_pore_table": {m: res["step1"][m]["golden"] for m in cands},
        "r3_p_early_table": {m: res["step2"][m]["golden"] for m in cands},
        "r4_nu_seam_table": {m: res["step3"][m]["golden"] for m in cands},
        "r5_combined_ref_gap": res["combined_ref_gap"]["golden"],
        "r6_qualifying_set": res["qualifying_set"],
    }
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(figs, f, indent=2)
        f.write("\n")


def _emit_effort_json(res, out_path):
    """Emit effort.json matching DESIGN_NOTE.md Results chain + Effort test exactly."""
    cands = res["candidates"]
    r_min = float(res["spec"]["survival_floor_r_min"])
    l_col = float(res["spec"]["collar_exposure_length_m"])
    tot_rec = res["counts"]["microscopy_rows"] + res["counts"]["busbar_rows"] + res["counts"]["seam_zone_rows"]

    b1 = {m: res["step1"][m]["band"] for m in cands}
    b2 = {m: res["step2"][m]["band"] for m in cands}
    b3 = {m: res["step3"][m]["band"] for m in cands}

    g1 = {m: res["step1"][m]["golden"] for m in cands}
    g2 = {m: res["step2"][m]["golden"] for m in cands}
    g3 = {m: res["step3"][m]["golden"] for m in cands}

    effort = {
        "rubric": "v6",
        "steps": {
            "ST1": {"title": "3D spherical pore tail unfolding (Bach finite-slab stereology)", "hard": True, "share": 25.0},
            "ST2": {"title": "Individual bushing early-life failure (Cox-Smith superposed renewal)", "hard": True, "share": 25.0},
            "ST3": {"title": "Individual severe seam delamination intensity (Matheron-Hall Boolean inversion)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Metrology normalization",
                "graded_as": "Instruction following",
                "figure": "r1_total_records",
                "depends": [],
                "golden": tot_rec,
                "band": [tot_rec, tot_rec],
                "passes": {"quick": tot_rec, "careful": tot_rec, "thorough": tot_rec},
            },
            {
                "id": "R2",
                "name": "3D spherical pore tail p_pore,g",
                "graded_as": "Ask 1 (Step 1 result)",
                "step": "ST1",
                "figure": "r2_p_pore_table",
                "depends": ["R1"],
                "golden": g1,
                "bands": b1,
                "precedent": ["L08"],
                "passes": {
                    "quick": {m: res["step1"][m]["raw2d"] for m in cands},
                    "careful": {m: res["step1"][m]["astm_4pi"] for m in cands},
                    "thorough": g1,
                },
            },
            {
                "id": "R3",
                "name": "Individual bushing early failure p_early,g",
                "graded_as": "Ask 2 (Step 2 result)",
                "step": "ST2",
                "figure": "r3_p_early_table",
                "depends": ["R1"],
                "golden": g2,
                "bands": b2,
                "precedent": ["L28"],
                "passes": {
                    "quick": {m: res["step2"][m]["exp_haz"] for m in cands},
                    "careful": {m: res["step2"][m]["fresh_min"] for m in cands},
                    "thorough": g2,
                },
            },
            {
                "id": "R4",
                "name": "Individual severe seam intensity nu_seam,g",
                "graded_as": "Ask 3 (Step 3 result)",
                "step": "ST3",
                "figure": "r4_nu_seam_table",
                "depends": ["R1"],
                "golden": g3,
                "bands": b3,
                "precedent": ["L11"],
                "passes": {
                    "quick": {m: res["step3"][m]["nu_raw"] for m in cands},
                    "careful": {m: res["step3"][m]["nu_resc"] for m in cands},
                    "thorough": g3,
                },
            },
            {
                "id": "R5",
                "name": "Corundum-Ref-2025 invariance checks",
                "graded_as": "Instruction following",
                "figure": "r5_combined_ref_gap",
                "depends": ["R2", "R3", "R4"],
                "golden": res["combined_ref_gap"]["golden"],
                "band": [0.0, 0.05],
                "precedent": ["L01"],
                "passes": {
                    "quick": res["combined_ref_gap"]["raw_direct"],
                    "careful": res["combined_ref_gap"]["rigorous_one_fact"],
                    "thorough": res["combined_ref_gap"]["golden"],
                },
            },
            {
                "id": "R6",
                "name": "Qualification call (3 of 5)",
                "graded_as": "Recommendation",
                "figure": "r6_qualifying_set",
                "depends": ["R2", "R3", "R4"],
                "golden": res["qualifying_set"],
                "precedent": ["L26"],
                "passes": {
                    "quick": res["wrong_routes"]["raw_direct"]["qualifying"],
                    "careful": res["wrong_routes"]["rigorous_textbook"]["qualifying"],
                    "thorough": res["qualifying_set"],
                },
            },
        ],
        "factorial": {
            "golden_answer": res["qualifying_set"],
            "reflex_route": {"answer": res["wrong_routes"]["raw_direct"]["qualifying"]},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Bach finite-thickness slab stereological Volterra 2nd-kind unfolding",
                    "kind": "stump",
                    "step": "ST1",
                    "precedent": ["L08"],
                    "dropped": {
                        "answer": res["wrong_routes"]["s1_raw_only"]["qualifying"],
                        "results_moved": ["R2"],
                    },
                    "alone": {
                        "answer": [m for m in cands if (1.0 - g1[m]) * (1.0 - res["step2"][m]["exp_haz"]) * math.exp(-l_col * res["step3"][m]["nu_raw"]) >= r_min],
                        "results_rescued": ["R2"],
                    },
                },
                {
                    "id": "S2",
                    "name": "Cox-Smith superposed equilibrium renewal deconvolution",
                    "kind": "stump",
                    "step": "ST2",
                    "precedent": ["L28"],
                    "dropped": {
                        "answer": res["wrong_routes"]["s2_exp_only"]["qualifying"],
                        "results_moved": ["R3"],
                    },
                    "alone": {
                        "answer": [m for m in cands if (1.0 - res["step1"][m]["raw2d"]) * (1.0 - g2[m]) * math.exp(-l_col * res["step3"][m]["nu_raw"]) >= r_min],
                        "results_rescued": ["R3"],
                    },
                },
                {
                    "id": "S3",
                    "name": "Matheron-Hall 1D Boolean coalescing-clump vacancy covariance inversion",
                    "kind": "stump",
                    "step": "ST3",
                    "precedent": ["L11"],
                    "dropped": {
                        "answer": res["wrong_routes"]["s3_raw_only"]["qualifying"],
                        "results_moved": ["R4"],
                    },
                    "alone": {
                        "answer": [m for m in cands if (1.0 - res["step1"][m]["raw2d"]) * (1.0 - res["step2"][m]["exp_haz"]) * math.exp(-l_col * g3[m]) >= r_min],
                        "results_rescued": ["R4"],
                    },
                },
            ],
        },
        "hints": [
            {"sentence": "Thin-section micrographs measure projected silhouettes across a 35 um wafer slab, not true 3D spheres.", "rescues": ["R2"]},
            {"sentence": "Each busbar rack log pools unlabelled steady-state trips across four parallel bushings.", "rescues": ["R3"]},
            {"sentence": "Contiguous seam dark bands merge overlapping individual Poisson micro-delaminations.", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "Golden (Bach EM + Cox-Smith renewal MLE + Hall vacancy)", "answer": res["qualifying_set"], "golden": True},
            {"name": "Raw direct (2D silhouettes + Exp + merged zones)", "answer": res["wrong_routes"]["raw_direct"]["qualifying"]},
            {"name": "Rigorous textbook (ASTM 4/pi + fresh-min + mean-rescaled clumps)", "answer": res["wrong_routes"]["rigorous_textbook"]["qualifying"]},
            {"name": "S1 raw alone (2D silhouettes)", "answer": res["wrong_routes"]["s1_raw_only"]["qualifying"]},
            {"name": "S1 Wicksell t=0 alone", "answer": res["wrong_routes"]["wicksell_t0_only"]["qualifying"]},
            {"name": "S2 Exp alone", "answer": res["wrong_routes"]["s2_exp_only"]["qualifying"]},
            {"name": "S2 fresh-min alone", "answer": res["wrong_routes"]["fresh_min_only"]["qualifying"]},
            {"name": "S3 raw merged zones alone", "answer": res["wrong_routes"]["s3_raw_only"]["qualifying"]},
            {"name": "S3 mean-rescaled clumps alone", "answer": res["wrong_routes"]["rescaled_clumps_only"]["qualifying"]},
            {"name": "S3 over-shrunk clumps alone", "answer": res["wrong_routes"]["s3_over_only"]["qualifying"]},
        ],
        "weights": {"recommendation": 15, "components": 0, "asks": 75, "instruction": 10},
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": vr["name"], "answer": vr["qualifying"]}
                for vr in res["valid_routes"]
            ],
            "shortcuts": [
                {"name": "raw_direct", "answer": res["wrong_routes"]["raw_direct"]["qualifying"]},
                {"name": "rigorous_textbook", "answer": res["wrong_routes"]["rigorous_textbook"]["qualifying"]},
                {"name": "wicksell_t0_only", "answer": res["wrong_routes"]["wicksell_t0_only"]["qualifying"]},
                {"name": "fresh_min_only", "answer": res["wrong_routes"]["fresh_min_only"]["qualifying"]},
                {"name": "rescaled_clumps_only", "answer": res["wrong_routes"]["rescaled_clumps_only"]["qualifying"]},
            ],
            "perturbations": [
                {
                    "input": "Step 1 p_pore at upper family edge",
                    "answer": [m for m in cands if (1.0 - max(res["step1"][m]["family"])) * (1.0 - g2[m]) * math.exp(-l_col * g3[m]) >= r_min],
                },
                {
                    "input": "Step 1 p_pore at lower family edge",
                    "answer": [m for m in cands if (1.0 - min(res["step1"][m]["family"])) * (1.0 - g2[m]) * math.exp(-l_col * g3[m]) >= r_min],
                },
                {
                    "input": "Step 2 p_early at upper family edge",
                    "answer": [m for m in cands if (1.0 - g1[m]) * (1.0 - max(res["step2"][m]["family"])) * math.exp(-l_col * g3[m]) >= r_min],
                },
                {
                    "input": "Step 2 p_early at lower family edge",
                    "answer": [m for m in cands if (1.0 - g1[m]) * (1.0 - min(res["step2"][m]["family"])) * math.exp(-l_col * g3[m]) >= r_min],
                },
                {
                    "input": "Step 3 nu_seam at upper family edge",
                    "answer": [m for m in cands if (1.0 - g1[m]) * (1.0 - g2[m]) * math.exp(-l_col * max(res["step3"][m]["family"])) >= r_min],
                },
                {
                    "input": "Step 3 nu_seam at lower family edge",
                    "answer": [m for m in cands if (1.0 - g1[m]) * (1.0 - g2[m]) * math.exp(-l_col * min(res["step3"][m]["family"])) >= r_min],
                },
            ],
        },
    }
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")


def main():
    res = compute_all(TARGET_DIR)
    cache_path = os.path.join(HERE, "results_cache.json")
    figs_path = os.path.join(HERE, "figures.json")
    effort_path = os.path.join(HERE, "effort.json")

    with open(cache_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=2)
        f.write("\n")
    _emit_figures_json(res, figs_path)
    _emit_effort_json(res, effort_path)

    print(f"Qualification Call: {res['qualifying_count']} of {len(res['candidates'])} qualify -> {res['qualifying_set']}")
    for m in res["candidates"]:
        s = res["summary"][m]
        print(
            f"  {m:16s} | p_pore={s['p_pore']*100:6.2f}% | p_early={s['p_early']*100:6.2f}% | "
            f"nu_seam={s['nu_seam']:6.3f}/m | R_sys={s['r_sys']*100:6.2f}% ({s['margin_pp']:+6.2f} pp) -> {s['status']}"
        )
    print(f"Corundum-Ref-2025 combined invariance gap: golden={res['combined_ref_gap']['golden']:.4f} "
          f"vs raw={res['combined_ref_gap']['raw_direct']:.4f} vs rigorous={res['combined_ref_gap']['rigorous_one_fact']:.4f}")


if __name__ == "__main__":
    main()
