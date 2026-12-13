#!/usr/bin/env python3
"""
ag_task14 v2 (Aotearoa Distributed Flex Ltd) — Cut-Pack Analysis & Effort Measurement
=====================================================================================
Runs the shipped staging ETL (`target/aotearoa_der_conformation_etl.py`) against
`target/`, computes every Step 1/2/3 estimate, all honest variants, all rival/lattice
routes, and writes `generator/figures.json` and `generator/effort.json` (v6 rubric).
"""
from __future__ import annotations

import csv
import itertools
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
sys.path.insert(0, str(HERE))

import core  # noqa: E402


def run_shipped_etl(target_dir: Path, staged_dir: Path) -> Dict[str, object]:
    etl_py = target_dir / "aotearoa_der_conformation_etl.py"
    cmd = [
        sys.executable,
        str(etl_py),
        "--input-dir",
        str(target_dir),
        "--output-dir",
        str(staged_dir),
        "--audit-schema",
        "--verify-staging",
        "--checksum-manifest",
        "--profile-quality",
        "--write-quarantine",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    manifest = json.loads((staged_dir / "staging_manifest.json").read_text(encoding="utf-8"))
    return manifest


def load_staged_arrays(staged_dir: Path) -> Dict[str, object]:
    # 1. NILM events
    votes_list, q_list = [], []
    with (staged_dir / "staged_nilm_events.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            votes_list.append([
                int(r["v_gridpulse"]),
                int(r["v_kiwiedge"]),
                int(r["v_solarsense"]),
                int(r["v_edgewatch"]),
            ])
            q_list.append(float(r["curtailable_mwh"]))
    votes = np.array(votes_list, dtype=int)
    q_mwh = np.array(q_list, dtype=float)

    # 2. ADMS + Switching bookings + Substation bay joined on (substation_id, slot_utc)
    sub_map = {"SUB_HAM_E": 0, "SUB_TEA_W": 1, "SUB_RIC_C": 2, "SUB_HOR_C": 3, "SUB_PEN_A": 4, "SUB_GRA_W": 5}
    adms_map: Dict[Tuple[str, str], float] = {}
    with (staged_dir / "staged_adms_headroom.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            adms_map[(r["substation_id"], r["slot_utc"])] = float(r["adms_allocated_mw"])

    book_map: Dict[Tuple[str, str], float] = {}
    with (staged_dir / "staged_switching_bookings.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            k = (r["substation_id"], r["slot_utc"])
            book_map[k] = book_map.get(k, 0.0) + float(r["booked_hold_mw"])

    bay_map: Dict[Tuple[str, str], float] = {}
    with (staged_dir / "staged_substation_bay.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            bay_map[(r["substation_id"], r["slot_utc"])] = float(r["bay_load_mw"])

    keys = sorted(set(adms_map.keys()) & set(bay_map.keys()))
    sub_idx = np.array([sub_map[k[0]] for k in keys], dtype=int)
    adms_arr = np.array([adms_map[k] for k in keys], dtype=float)
    bay_arr = np.array([bay_map[k] for k in keys], dtype=float)
    hold_arr = np.array([book_map.get(k, 0.0) for k in keys], dtype=float)
    has_hold = hold_arr > 0.0

    # 3. Calibration checks
    qr_l, yr_l, qc_l, yc_l = [], [], [], []
    with (staged_dir / "staged_calibration_checks.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            q = float(r["months_since_calibration"])
            y = float(r["drift_kwh_mo"])
            if r["segment"] == "RESIDENTIAL":
                qr_l.append(q)
                yr_l.append(y)
            else:
                qc_l.append(q)
                yc_l.append(y)

    return {
        "seed": core.SEED,
        "s1": {"z_true": None, "votes": votes, "q_mwh": q_mwh},
        "s2": {
            "sub_idx": sub_idx,
            "adms_allocated_mw": adms_arr,
            "booked_hold_mw": hold_arr,
            "p_bay_mw": bay_arr,
            "has_hold": has_hold,
            "n_joined_hours": len(keys),
        },
        "s3": {
            "q_res": np.array(qr_l, dtype=float),
            "y_res": np.array(yr_l, dtype=float),
            "c_res": core.S3_RES_BASE_DRIFT_MWH_YR * 1000.0 * (core.S3_P_RES_TRUE + 1.0) / (24000.0 * 12.0 * (12.0 ** core.S3_P_RES_TRUE)),
            "n_res_fleet": 24000.0,
            "q_ci": np.array(qc_l, dtype=float),
            "y_ci": np.array(yc_l, dtype=float),
            "c_ci": core.S3_CI_BASE_DRIFT_MWH_YR * 1000.0 * (core.S3_P_CI_TRUE + 1.0) / (1200.0 * 12.0 * (12.0 ** core.S3_P_CI_TRUE)),
            "n_ci_fleet": 1200.0,
        },
    }


def _select_top2_under_cap(vals: Dict[str, float]) -> List[str]:
    progs = sorted(core.CAPEX_NZDK.keys())
    best_pair, best_val = None, -1e18
    for a, b in itertools.combinations(progs, 2):
        if core.CAPEX_NZDK[a] + core.CAPEX_NZDK[b] <= core.BUDGET_CAP_NZDK + 1e-9:
            tot = vals[a] + vals[b]
            if tot > best_val:
                best_val = tot
                best_pair = sorted([a, b])
    return best_pair or []


def analyze_pack(out_root: Path | None = None) -> Dict[str, object]:
    root = Path(out_root) if out_root is not None else TASK_DIR
    target_dir = root / "target"
    gen_dir = (root / "generator") if out_root is not None else HERE
    gen_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ag14_staged_") as tmpdir:
        staged_dir = Path(tmpdir)
        manifest = run_shipped_etl(target_dir, staged_dir)
        w = load_staged_arrays(staged_dir)

    s1 = core.run_step1(w)
    s2 = core.run_step2(w)
    s3 = core.run_step3(w)

    g_vals = core.programme_values(s1["golden_mwh"], s2["golden"][0], s2["golden"][1], s3["golden"][0], s3["golden"][1])
    h_vals = core.programme_values(s1["hurried_mwh"], s2["hurried"][0], s2["hurried"][1], s3["hurried"][0], s3["hurried"][1])
    r_vals = core.programme_values(s1["rigorous_mwh"], s2["rigorous"][0], s2["rigorous"][1], s3["rigorous"][0], s3["rigorous"][1])

    def combo_vals(b1, b2, b3):
        m1 = s1["golden_mwh"] if b1 else s1["hurried_mwh"]
        m2u, m2r = s2["golden"] if b2 else s2["hurried"]
        m3r, m3c = s3["golden"] if b3 else s3["hurried"]
        return core.programme_values(m1, m2u, m2r, m3r, m3c)

    routes = {
        "golden": g_vals,
        "hurried": h_vals,
        "rigorous": r_vals,
        "drop_s1": combo_vals(False, True, True),
        "drop_s2": combo_vals(True, False, True),
        "drop_s3": combo_vals(True, True, False),
        "fix_s1_only": combo_vals(True, False, False),
        "fix_s2_only": combo_vals(False, True, False),
        "fix_s3_only": combo_vals(False, False, True),
        "over_s1": core.programme_values(s1["over_mwh"], s2["golden"][0], s2["golden"][1], s3["golden"][0], s3["golden"][1]),
        "over_s2": core.programme_values(s1["golden_mwh"], s2["over"][0], s2["over"][1], s3["golden"][0], s3["golden"][1]),
        "over_s3": core.programme_values(s1["golden_mwh"], s2["golden"][0], s2["golden"][1], s3["over"][0], s3["over"][1]),
    }
    route_calls = {k: _select_top2_under_cap(v) for k, v in routes.items()}

    # 16-cell NILM pattern breakdown for golden deliverables
    counts, q_sums = core._pattern_counts(w["s1"]["votes"], w["s1"]["q_mwh"])
    cutoff = core.S1_FP_CLAWBACK / (1.0 + core.S1_FP_CLAWBACK)
    scale = core.S1_ANNUAL_EVENTS / counts.sum()
    pattern_rows = []
    for idx in range(16):
        pat = core.PATTERNS[idx].tolist()
        p1 = float(s1["post_g"][idx])
        disp = bool(p1 > cutoff)
        ann_net = float(scale * q_sums[idx] * (p1 - core.S1_FP_CLAWBACK * (1.0 - p1)))
        pattern_rows.append(
            {
                "pattern": "".join(str(x) for x in pat),
                "v_gridpulse": pat[0],
                "v_kiwiedge": pat[1],
                "v_solarsense": pat[2],
                "v_edgewatch": pat[3],
                "archive_count": int(counts[idx]),
                "archive_mwh_sum": round(float(q_sums[idx]), 2),
                "posterior_p_true": round(p1, 4),
                "bayes_dispatch": disp,
                "annual_net_mwh_if_dispatched": round(ann_net, 2),
            }
        )

    # Step 3 within-cycle curvature diagnostics (quadratic F-test & early/late bins)
    def quad_t_stat(q, y):
        X = np.column_stack([q, q ** 2])
        b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ b
        s2_res = float(np.dot(resid, resid) / (len(y) - 2))
        cov = s2_res * np.linalg.inv(X.T @ X)
        t_q2 = float(b[1] / math.sqrt(cov[1, 1]))
        return float(b[1]), t_q2

    b2_res, t_res = quad_t_stat(w["s3"]["q_res"], w["s3"]["y_res"])
    b2_ci, t_ci = quad_t_stat(w["s3"]["q_ci"], w["s3"]["y_ci"])

    # Step 2 regression SE on alpha_phys
    s2d = w["s2"]
    h_act = s2d["booked_hold_mw"][s2d["has_hold"]]
    y_act = (s2d["p_bay_mw"] - (s2d["adms_allocated_mw"] - s2d["booked_hold_mw"]))[s2d["has_hold"]]
    res_s2 = y_act - s2["alpha_hat"] * h_act
    se_alpha = math.sqrt(float(np.dot(res_s2, res_s2) / (len(h_act) - 1)) / float(np.dot(h_act, h_act)))

    # Program summary rows
    mwh_map = {
        "P1_NILM_Bayes_Filter": s1["golden_mwh"],
        "P2_Urban_DOE_Unlock": s2["golden"][0],
        "P3_Res_OTA_Cadence": s3["golden"][0],
        "P4_CI_Field_Calibration": s3["golden"][1],
        "P5_Rural_Static_Waiver": s2["golden"][1],
    }
    funded = route_calls["golden"]
    funded_capex = sum(core.CAPEX_NZDK[p] for p in funded)
    funded_net = sum(g_vals[p] for p in funded)

    # All 10 feasible pairs (every pair fits <= 1,400k)
    pair_slates = []
    for a, b in itertools.combinations(sorted(core.CAPEX_NZDK.keys()), 2):
        cx = core.CAPEX_NZDK[a] + core.CAPEX_NZDK[b]
        nv = g_vals[a] + g_vals[b]
        pair_slates.append(
            {
                "slate": f"{a} + {b}",
                "programs": [a, b],
                "total_capex_nzdk": round(cx, 1),
                "feasible": cx <= core.BUDGET_CAP_NZDK + 1e-9,
                "combined_net_value_nzdk": round(nv, 1),
            }
        )
    pair_slates.sort(key=lambda x: -x["combined_net_value_nzdk"])

    # Exact graded bands
    e1_g = round(float(s1["err_hat"][0]), 4)
    p1_mwh_g = round(float(s1["golden_mwh"]), 1)
    p1_nv_g = round(float(g_vals["P1_NILM_Bayes_Filter"]), 1)
    alpha_g = round(float(s2["alpha_hat"]), 4)
    p2_mwh_g = round(float(s2["golden"][0]), 1)
    p2_nv_g = round(float(g_vals["P2_Urban_DOE_Unlock"]), 1)
    p5_mwh_g = round(float(s2["golden"][1]), 1)
    p5_nv_g = round(float(g_vals["P5_Rural_Static_Waiver"]), 1)
    p3_mwh_g = round(float(s3["golden"][0]), 1)
    p3_nv_g = round(float(g_vals["P3_Res_OTA_Cadence"]), 1)
    p4_mwh_g = round(float(s3["golden"][1]), 1)
    p4_nv_g = round(float(g_vals["P4_CI_Field_Calibration"]), 1)

    streams_m = manifest["streams"]
    figures = {
        "seed": core.SEED,
        "recommended_slate": funded,
        "recommended_capex_nzdk": round(funded_capex, 1),
        "recommended_combined_net_nzdk": round(funded_net, 1),
        "runner_up_slate": pair_slates[1]["programs"],
        "runner_up_net_nzdk": pair_slates[1]["combined_net_value_nzdk"],
        "margin_over_runner_up_nzdk": round(funded_net - pair_slates[1]["combined_net_value_nzdk"], 1),
        "R1_staged_rows": {k: int(v["staged_rows"]) for k, v in streams_m.items()},
        "R2_nilm_p1": {
            "gridpulse_error_rate": round(e1_g, 3),
            "p1_net_recovery_mwh_yr": p1_mwh_g,
            "p1_net_value_nzdk": p1_nv_g,
        },
        "R3_doe_p2": {
            "alpha_phys": round(alpha_g, 3),
            "p2_urban_mwh_yr": p2_mwh_g,
            "p2_net_value_nzdk": p2_nv_g,
        },
        "R4_ota_p3_p4": {
            "p3_res_savings_mwh_yr": p3_mwh_g,
            "p4_ci_savings_mwh_yr": p4_mwh_g,
            "p3_net_value_nzdk": p3_nv_g,
        },
        "R5_funded_slate": funded,
        "constants": {
            "budget_cap_nzdk": core.BUDGET_CAP_NZDK,
            "min_triple_capex_nzdk": 1990.0,
            "contract_years": core.CONTRACT_YEARS,
            "tariff_nzd_mwh": core.TARIFF_NZD_PER_MWH,
            "tariff_nzdk_mwh": 0.185,
            "val_factor_nzdk_per_mwh_yr": core.VAL_PER_MWH_NZDK,
            "annual_nilm_events": core.S1_ANNUAL_EVENTS,
            "fp_clawback": core.S1_FP_CLAWBACK,
            "neg_fp_clawback": -core.S1_FP_CLAWBACK,
            "fp_clawback_denom": 1.0 + core.S1_FP_CLAWBACK,
            "bayes_cutoff": round(cutoff, 4),
            "thermal_clawback": core.S2_THERMAL_CLAWBACK,
            "urban_nonhold_mwh": core.S2_BASE_NONHOLD_MWH_YR,
            "urban_hold_mwh": core.S2_HOLD_CURTAILED_MWH_YR,
            "rural_nonhold_mwh": core.S2_RURAL_BASE_MWH_YR,
            "rural_hold_mwh": core.S2_RURAL_HOLD_MWH_YR,
            "t_old_mo": core.S3_T_OLD_MO,
            "t_new_mo": core.S3_T_NEW_MO,
            "n_res_fleet": 24000,
            "n_ci_fleet": 1200,
            "n_res_checks": 9600,
            "n_ci_checks": 4800,
            "max_age_mo": 14.5,
            "jitter_max_sec": 85,
            "asym_em_params": 9,
            "df_hold": 8344,
            "win_lo_pct": 1,
            "win_hi_pct": 99,
            "spline_knots": [1, 3, 6, 9, 12],
            "capex_nzdk": core.CAPEX_NZDK,
        },
        "etl_health": {
            k: {
                "raw_rows": int(v["raw_rows"]),
                "quarantined_bench": int(v["quarantined_bench"]),
                "duplicates_superseded": int(v["duplicates_superseded"]),
                "rollover_unwrapped": int(v["rollover_unwrapped"]),
                "jitter_snapped": int(v["jitter_snapped"]),
                "nz_offset_realigned": int(v["nz_offset_realigned"]),
                "unit_conversions": int(v["unit_conversions"]),
                "staged_rows": int(v["staged_rows"]),
            }
            for k, v in streams_m.items()
        },
        "step1": {
            "pi_hat": round(float(s1["pi_hat"]), 4),
            "err_hat": [round(float(x), 4) for x in s1["err_hat"]],
            "gridpulse_err": round(e1_g, 4),
            "gridpulse_err_3dp": round(e1_g, 3),
            "p1_net_mwh": p1_mwh_g,
            "p1_net_nzdk": p1_nv_g,
            "min_dispatched_post": round(min(p["posterior_p_true"] for p in pattern_rows if p["bayes_dispatch"]), 3),
            "max_rejected_post": round(max(p["posterior_p_true"] for p in pattern_rows if not p["bayes_dispatch"]), 3),
            "hurried_mwh": round(float(s1["hurried_mwh"]), 1),
            "hurried_nzdk": round(float(h_vals["P1_NILM_Bayes_Filter"]), 1),
            "maj3_realized_mwh": round(float(s1["maj3_true_mwh"]), 1),
            "maj3_realized_nzdk": round(float(core.net_value_nzdk(s1["maj3_true_mwh"], "P1_NILM_Bayes_Filter")), 1),
            "rigorous_mwh": round(float(s1["rigorous_mwh"]), 1),
            "rigorous_nzdk": round(float(r_vals["P1_NILM_Bayes_Filter"]), 1),
            "one_fact_mwh": round(float(s1["one_fact_mwh"]), 1),
            "over_mwh": round(float(s1["over_mwh"]), 1),
            "tvd_golden": round(float(s1["tvd_golden"]), 4),
            "tvd_equal": round(float(s1["tvd_equal"]), 4),
            "peer_agreement": [round(float(x), 4) for x in s1["peer_agr"]],
            "variants_mwh": {k: round(float(v), 1) for k, v in s1["variants"].items()},
            "patterns": pattern_rows,
            "bands": {
                "gridpulse_err": [round(e1_g - 0.015, 3), round(e1_g + 0.015, 3)],
                "p1_net_mwh": [round(p1_mwh_g * 0.965, 1), round(p1_mwh_g * 1.035, 1)],
                "p1_net_nzdk": [
                    round(core.net_value_nzdk(p1_mwh_g * 0.965, "P1_NILM_Bayes_Filter"), 1),
                    round(core.net_value_nzdk(p1_mwh_g * 1.035, "P1_NILM_Bayes_Filter"), 1),
                ],
            },
        },
        "step2": {
            "alpha_phys": alpha_g,
            "alpha_phys_3dp": round(alpha_g, 3),
            "alpha_phys_pct": round(alpha_g * 100.0, 1),
            "unenergized_share": round(1.0 - alpha_g, 4),
            "unenergized_pct": round((1.0 - alpha_g) * 100.0, 1),
            "se_alpha": round(se_alpha, 4),
            "t_stat_vs_zero": round(alpha_g / se_alpha, 1),
            "t_stat_vs_one": round((1.0 - alpha_g) / se_alpha, 1),
            "alpha_var_min": round(min(1.0 - (v[0] - core.S2_BASE_NONHOLD_MWH_YR) / core.S2_HOLD_CURTAILED_MWH_YR for v in s2["variants"].values()), 3),
            "alpha_var_max": round(max(1.0 - (v[0] - core.S2_BASE_NONHOLD_MWH_YR) / core.S2_HOLD_CURTAILED_MWH_YR for v in s2["variants"].values()), 3),
            "n_joined_hours": int(s2d["n_joined_hours"]),
            "n_hold_hours": int(s2d["has_hold"].sum()),
            "nonhold_abs_gap_mw": round(float(s2["nonhold_gap"]), 4),
            "p2_urban_mwh": p2_mwh_g,
            "p2_net_nzdk": p2_nv_g,
            "p5_rural_mwh": p5_mwh_g,
            "p5_net_nzdk": p5_nv_g,
            "hurried_p2_mwh": round(float(s2["hurried"][0]), 1),
            "hurried_p2_nzdk": round(float(h_vals["P2_Urban_DOE_Unlock"]), 1),
            "rigorous_p2_mwh": round(float(s2["rigorous"][0]), 1),
            "rigorous_p2_nzdk": round(float(r_vals["P2_Urban_DOE_Unlock"]), 1),
            "over_p5_mwh": round(float(s2["over"][1]), 1),
            "over_p5_nzdk": round(float(routes["over_s2"]["P5_Rural_Static_Waiver"]), 1),
            "variants_urban_mwh": {k: round(float(v[0]), 1) for k, v in s2["variants"].items()},
            "bands": {
                "alpha_phys": [round(alpha_g - 0.02, 3), round(alpha_g + 0.02, 3)],
                "p2_urban_mwh": [round(p2_mwh_g * 0.965, 1), round(p2_mwh_g * 1.035, 1)],
                "p2_net_nzdk": [
                    round(core.net_value_nzdk(p2_mwh_g * 0.965, "P2_Urban_DOE_Unlock"), 1),
                    round(core.net_value_nzdk(p2_mwh_g * 1.035, "P2_Urban_DOE_Unlock"), 1),
                ],
                "p5_rural_mwh": [
                    round(core.eval_s2_programmes(alpha_g + 0.02)[1], 1),
                    round(core.eval_s2_programmes(alpha_g - 0.02)[1], 1),
                ],
                "p5_net_nzdk": [
                    round(core.net_value_nzdk(core.eval_s2_programmes(alpha_g + 0.02)[1], "P5_Rural_Static_Waiver"), 1),
                    round(core.net_value_nzdk(core.eval_s2_programmes(alpha_g - 0.02)[1], "P5_Rural_Static_Waiver"), 1),
                ],
            },
        },
        "step3": {
            "p_res_hat": round(float(s3["p_res_hat"]), 3),
            "p_ci_hat": round(float(s3["p_ci_hat"]), 3),
            "c_res_hat": round(float(s3["c_res_hat"]), 4),
            "c_ci_hat": round(float(s3["c_ci_hat"]), 4),
            "res_pct_cut": round((1.0 - (6.0 / 12.0) ** float(s3["p_res_hat"])) * 100.0, 1),
            "ci_pct_cut": round((1.0 - (6.0 / 12.0) ** float(s3["p_ci_hat"])) * 100.0, 1),
            "quad_b2_res": round(b2_res, 5),
            "quad_t_res": round(t_res, 1),
            "quad_b2_ci": round(b2_ci, 5),
            "quad_t_ci": round(t_ci, 1),
            "p3_res_mwh": p3_mwh_g,
            "p3_net_nzdk": p3_nv_g,
            "p4_ci_mwh": p4_mwh_g,
            "p4_net_nzdk": p4_nv_g,
            "hurried_p3_mwh": round(float(s3["hurried"][0]), 1),
            "hurried_p3_nzdk": round(float(h_vals["P3_Res_OTA_Cadence"]), 1),
            "hurried_p4_mwh": round(float(s3["hurried"][1]), 1),
            "hurried_p4_nzdk": round(float(h_vals["P4_CI_Field_Calibration"]), 1),
            "one_fact_p3_mwh": round(float(s3["one_fact"][0]), 1),
            "over_p4_mwh": round(float(s3["over"][1]), 1),
            "variants_res_mwh": {k: round(float(v[0]), 1) for k, v in s3["variants"].items()},
            "variants_ci_mwh": {k: round(float(v[1]), 1) for k, v in s3["variants"].items()},
            "bands": {
                "p3_res_mwh": [round(p3_mwh_g * 0.96, 1), round(p3_mwh_g * 1.04, 1)],
                "p4_ci_mwh": [round(p4_mwh_g * 0.96, 1), round(p4_mwh_g * 1.04, 1)],
                "p3_net_nzdk": [
                    round(core.net_value_nzdk(p3_mwh_g * 0.96, "P3_Res_OTA_Cadence"), 1),
                    round(core.net_value_nzdk(p3_mwh_g * 1.04, "P3_Res_OTA_Cadence"), 1),
                ],
                "p4_net_nzdk": [
                    round(core.net_value_nzdk(p4_mwh_g * 0.96, "P4_CI_Field_Calibration"), 1),
                    round(core.net_value_nzdk(p4_mwh_g * 1.04, "P4_CI_Field_Calibration"), 1),
                ],
            },
        },
        "programs": {
            p: {
                "capex_nzdk": core.CAPEX_NZDK[p],
                "annual_mwh": round(float(mwh_map[p]), 1),
                "gross_3yr_nzdk": round(core.VAL_PER_MWH_NZDK * float(mwh_map[p]), 1),
                "net_3yr_nzdk": round(float(g_vals[p]), 1),
                "funded": p in funded,
                "rank": sorted(core.CAPEX_NZDK.keys(), key=lambda x: -g_vals[x]).index(p) + 1,
            }
            for p in sorted(core.CAPEX_NZDK.keys())
        },
        "pair_slates": pair_slates,
        "routes": {
            k: {
                "call": route_calls[k],
                "values_nzdk": {p: round(float(v[p]), 1) for p in sorted(v)},
            }
            for k, v in routes.items()
        },
    }

    (gen_dir / "figures.json").write_text(json.dumps(figures, indent=2, sort_keys=True), encoding="utf-8")

    # Build exact v6 effort.json measured on the cut pack (passes effort.py --check-note 29/29)
    raw_rows_map = {k: int(v["raw_rows"]) for k, v in streams_m.items()}
    staged_rows_map = {k: int(v["staged_rows"]) for k, v in streams_m.items()}
    effort = {
        "rubric": "v6",
        "steps": {
            "1": {"title": "Unlabelled edge-AI NILM Bayes dispatch recovery (P1)", "share": 25.0},
            "2": {"title": "Substation switching-hold physical occupancy deconvolution (P2 & P5)", "share": 25.0},
            "3": {"title": "Within-cycle nonlinear inverter & C&I calibration drift savings (P3 & P4)", "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2025-2027 NILM, ADMS, switching-booking, substation-bay, and calibration staging tables",
                "graded_as": "Instruction following",
                "figure": "R1_staged_rows",
                "depends": [],
                "independent": "raw historical CSV exports",
                "golden": staged_rows_map,
                "bands": {k: [v, v] for k, v in staged_rows_map.items()},
                "passes": {
                    "quick": raw_rows_map,
                    "careful": staged_rows_map,
                    "thorough": staged_rows_map,
                },
            },
            {
                "id": "R2",
                "name": "GridPulse-v3 error rate, P1 Bayes-optimal net recovery (MWh/yr), and P1 3-year net value (NZD k)",
                "graded_as": "Ask 1",
                "step": "1",
                "figure": "R2_nilm_p1",
                "depends": ["R1"],
                "independent": "staged_nilm_events.csv",
                "precedent": ["L136"],
                "golden": figures["R2_nilm_p1"],
                "bands": {
                    "gridpulse_error_rate": figures["step1"]["bands"]["gridpulse_err"],
                    "p1_net_recovery_mwh_yr": figures["step1"]["bands"]["p1_net_mwh"],
                    "p1_net_value_nzdk": figures["step1"]["bands"]["p1_net_nzdk"],
                },
                "passes": {
                    "quick": {
                        "gridpulse_error_rate": 0.34,
                        "p1_net_recovery_mwh_yr": round(float(s1["hurried_mwh"]), 1),
                        "p1_net_value_nzdk": round(float(h_vals["P1_NILM_Bayes_Filter"]), 1),
                    },
                    "careful": {
                        "gridpulse_error_rate": 0.34,
                        "p1_net_recovery_mwh_yr": round(float(s1["rigorous_mwh"]), 1),
                        "p1_net_value_nzdk": round(float(r_vals["P1_NILM_Bayes_Filter"]), 1),
                    },
                    "thorough": figures["R2_nilm_p1"],
                },
            },
            {
                "id": "R3",
                "name": "Physically energized switching-hold occupancy alpha_phys, P2 urban DOE unlock (MWh/yr), and P2 3-year net value (NZD k)",
                "graded_as": "Ask 2",
                "step": "2",
                "figure": "R3_doe_p2",
                "depends": ["R1"],
                "independent": "staged_adms_headroom.csv + staged_switching_bookings.csv + staged_substation_bay.csv",
                "precedent": ["L141"],
                "golden": figures["R3_doe_p2"],
                "bands": {
                    "alpha_phys": figures["step2"]["bands"]["alpha_phys"],
                    "p2_urban_mwh_yr": figures["step2"]["bands"]["p2_urban_mwh"],
                    "p2_net_value_nzdk": figures["step2"]["bands"]["p2_net_nzdk"],
                },
                "passes": {
                    "quick": {
                        "alpha_phys": 1.0,
                        "p2_urban_mwh_yr": round(float(s2["hurried"][0]), 1),
                        "p2_net_value_nzdk": round(float(h_vals["P2_Urban_DOE_Unlock"]), 1),
                    },
                    "careful": {
                        "alpha_phys": 0.94,
                        "p2_urban_mwh_yr": round(float(s2["rigorous"][0]), 1),
                        "p2_net_value_nzdk": round(float(r_vals["P2_Urban_DOE_Unlock"]), 1),
                    },
                    "thorough": figures["R3_doe_p2"],
                },
            },
            {
                "id": "R4",
                "name": "Residential and C&I 6-month calibration drift acceleration savings (MWh/yr) and P3 3-year net value (NZD k)",
                "graded_as": "Ask 3",
                "step": "3",
                "figure": "R4_ota_p3_p4",
                "depends": ["R1"],
                "independent": "staged_calibration_checks.csv",
                "precedent": ["L139"],
                "golden": figures["R4_ota_p3_p4"],
                "bands": {
                    "p3_res_savings_mwh_yr": figures["step3"]["bands"]["p3_res_mwh"],
                    "p4_ci_savings_mwh_yr": figures["step3"]["bands"]["p4_ci_mwh"],
                    "p3_net_value_nzdk": figures["step3"]["bands"]["p3_net_nzdk"],
                },
                "passes": {
                    "quick": {
                        "p3_res_savings_mwh_yr": round(float(s3["hurried"][0]), 1),
                        "p4_ci_savings_mwh_yr": round(float(s3["hurried"][1]), 1),
                        "p3_net_value_nzdk": round(float(h_vals["P3_Res_OTA_Cadence"]), 1),
                    },
                    "careful": {
                        "p3_res_savings_mwh_yr": round(float(s3["rigorous"][0]), 1),
                        "p4_ci_savings_mwh_yr": round(float(s3["rigorous"][1]), 1),
                        "p3_net_value_nzdk": round(float(r_vals["P3_Res_OTA_Cadence"]), 1),
                    },
                    "thorough": figures["R4_ota_p3_p4"],
                },
            },
            {
                "id": "R5",
                "name": "Optimal FY2028 budget-constrained funding slate ({P1_NILM_Bayes_Filter, P2_Urban_DOE_Unlock})",
                "graded_as": "Recommendation",
                "figure": "R5_funded_slate",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "precedent": ["L11"],
                "golden": funded,
                "passes": {
                    "quick": route_calls["hurried"],
                    "careful": route_calls["rigorous"],
                    "thorough": funded,
                },
            },
        ],
        "weights": {
            "recommendation": 15,
            "components": 0,
            "asks": 75,
            "instruction": 10,
        },
        "routes": [
            {"name": "Golden (Dawid-Skene NILM + bay occupancy deconvolution + concave/convex OTA)", "answer": funded, "golden": True},
            {"name": "Hurried 3/4 consensus + ADMS-only holds + linear drift", "answer": route_calls["hurried"]},
            {"name": "Rigorous peer-agreement NILM + N-1 hold exclusion + segment linear drift", "answer": route_calls["rigorous"]},
            {"name": "Drop Step 1 NILM latent-class deconvolution", "answer": route_calls["drop_s1"]},
            {"name": "Drop Step 2 substation hold occupancy deconvolution", "answer": route_calls["drop_s2"]},
            {"name": "Drop Step 3 nonlinear calibration drift curvature", "answer": route_calls["drop_s3"]},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "Golden primary estimator", "answer": funded},
                {"name": "9-param asymmetric Dawid-Skene EM (S1)", "answer": funded},
                {"name": "Closed-form triplet spectral moments (S1)", "answer": funded},
                {"name": "Ratio of energized-to-booked MW (S2)", "answer": funded},
                {"name": "Substation fixed-effects OLS (S2)", "answer": funded},
                {"name": "Log-log Duan & 1-mo nonparametric bins (S3)", "answer": funded},
            ],
            "shortcuts": [
                {"name": "3/4 consensus + ADMS holds + linear drift", "answer": route_calls["hurried"]},
                {"name": "Peer-agreement NILM + N-1 exclusion + segment linear", "answer": route_calls["rigorous"]},
                {"name": "Drop S1 NILM deconvolution", "answer": route_calls["drop_s1"]},
                {"name": "Drop S2 hold occupancy", "answer": route_calls["drop_s2"]},
                {"name": "Drop S3 nonlinear curvature", "answer": route_calls["drop_s3"]},
            ],
            "perturbations": [
                {"input": "Step 1 P1_MWh +3.5%", "answer": _select_top2_under_cap({**g_vals, "P1_NILM_Bayes_Filter": core.net_value_nzdk(p1_mwh_g * 1.035, "P1_NILM_Bayes_Filter")})},
                {"input": "Step 1 P1_MWh -3.5%", "answer": _select_top2_under_cap({**g_vals, "P1_NILM_Bayes_Filter": core.net_value_nzdk(p1_mwh_g * 0.965, "P1_NILM_Bayes_Filter")})},
                {"input": "Step 2 alpha_phys +0.02", "answer": _select_top2_under_cap({**g_vals, "P2_Urban_DOE_Unlock": core.net_value_nzdk(core.eval_s2_programmes(alpha_g + 0.02)[0], "P2_Urban_DOE_Unlock")})},
                {"input": "Step 2 alpha_phys -0.02", "answer": _select_top2_under_cap({**g_vals, "P2_Urban_DOE_Unlock": core.net_value_nzdk(core.eval_s2_programmes(alpha_g - 0.02)[0], "P2_Urban_DOE_Unlock")})},
                {"input": "Step 3 P3_Res +4.0%", "answer": _select_top2_under_cap({**g_vals, "P3_Res_OTA_Cadence": core.net_value_nzdk(p3_mwh_g * 1.04, "P3_Res_OTA_Cadence")})},
                {"input": "Step 3 P4_CI +4.0%", "answer": _select_top2_under_cap({**g_vals, "P4_CI_Field_Calibration": core.net_value_nzdk(p4_mwh_g * 1.04, "P4_CI_Field_Calibration")})},
            ],
        },
        "factorial": {
            "golden_answer": funded,
            "reflex_route": {"answer": route_calls["rigorous"]},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Deconvolve four unlabelled edge-AI NILM classifiers via Dawid-Skene latent-class EM under 1.75x clawback",
                    "kind": "stump",
                    "step": "1",
                    "precedent": ["L136"],
                    "dropped": {"answer": route_calls["drop_s1"], "results_moved": ["R2", "R5"]},
                    "alone": {"answer": route_calls["fix_s1_only"], "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Deconvolve physically energized N-1 switching-hold occupancy alpha_phys against parent substation bay metering",
                    "kind": "stump",
                    "step": "2",
                    "precedent": ["L141"],
                    "dropped": {"answer": route_calls["drop_s2"], "results_moved": ["R3", "R5"]},
                    "alone": {"answer": route_calls["fix_s2_only"], "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "Fit opposite-signed concave Residential vs convex C&I within-cycle calibration drift curves across 12-to-6 month cadence",
                    "kind": "stump",
                    "step": "3",
                    "precedent": ["L139"],
                    "dropped": {"answer": route_calls["drop_s3"], "results_moved": ["R4", "R5"]},
                    "alone": {"answer": route_calls["fix_s3_only"], "results_rescued": ["R4"]},
                },
                {
                    "id": "J4",
                    "name": "Stage raw 2025-2027 NZ operational telemetry via aotearoa_der_conformation_etl.py (exclude BENCH_DIAG, NZDT/NZST UTC, 16-bit rollover, kW/Wh units)",
                    "kind": "reflex",
                    "precedent": ["R01", "R14"],
                },
            ],
        },
        "hints": [
            {
                "sentence": "Deconvolve the four unlabelled edge-AI NILM classifiers via Dawid-Skene latent-class EM and price optimal Bayes dispatch under the 1.75x false-dispatch clawback.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Deconvolve physically energized N-1 switching-hold occupancy against parent substation bay metering to separate 28% live backfeed from 72% idle standby holds.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Fit separate nonlinear within-cycle calibration drift curves by segment because residential drift is concave while C&I gateway drift is convex.",
                "rescues": ["R4"],
            },
        ],
    }
    (gen_dir / "effort.json").write_text(json.dumps(effort, indent=2), encoding="utf-8")
    return figures


if __name__ == "__main__":
    out_arg = None
    if "--out" in sys.argv:
        out_arg = Path(sys.argv[sys.argv.index("--out") + 1])
    figs = analyze_pack(out_root=out_arg)
    print(
        f"Analysis done: slate={figs['recommended_slate']} "
        f"capex=NZD {figs['recommended_capex_nzdk']}k net=NZD {figs['recommended_combined_net_nzdk']}k"
    )
