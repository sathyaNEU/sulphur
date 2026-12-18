#!/usr/bin/env python3
"""Stage 3 strictly disk-only analysis engine for task4 v21 (Alouette Geospatial AI Inc.).

Reads ONLY the shipped operational files under target/ (never calls build_alouette_universe),
recomputes every golden, variant, shortcut, one-fact shortcut, refutation diagnostic,
and perturbation from disk, and writes generator/figures.json and generator/effort.json.
"""
import csv
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import core  # noqa: E402


def _canon_mgrs(val):
    return re.sub(r"[\s\-]+", "", str(val).strip().upper())


def _call_label(u90_map):
    dep = [v for v in core.VERTICALS if u90_map[v] <= core.SLA_CEILINGS[v]]
    hld = [v for v in core.VERTICALS if u90_map[v] > core.SLA_CEILINGS[v]]
    dep_s = ", ".join(dep) if dep else "None"
    hld_s = ", ".join(hld) if hld else "None"
    return f"DEPLOY: {dep_s} | HOLD: {hld_s}"


def load_from_disk(target_dir):
    tdir = Path(target_dir)

    # 1. Municipal amalgamations crosswalk
    amalg_df = pd.read_csv(tdir / "municipal_amalgamations_2025.csv")
    amalg_map = dict(zip(amalg_df["legacy_municipality_code"], amalg_df["surviving_municipality_code"]))

    # 2. Cadastral parcel density register
    cad_df = pd.read_csv(tdir / "cadastral_parcel_density_2026.tsv", sep="\t")
    cad_df["mgrs_canon"] = cad_df["mgrs_tile_code"].map(_canon_mgrs)
    cad_df["muni_surv"] = cad_df["municipality_code"].replace(amalg_map)
    cad_amalg_rows = int((cad_df["municipality_code"] != cad_df["muni_surv"]).sum())

    # 3. Swath ingest ledger (messy CSV #1)
    sw_raw = pd.read_csv(tdir / "v4_swath_ingest_ledger_2024_2026.csv")
    raw_swath_rows = int(len(sw_raw))
    drifted_mgrs_rows = int((sw_raw["mgrs_tile_code"] != sw_raw["mgrs_tile_code"].map(_canon_mgrs)).sum())
    sw_raw["mgrs_canon"] = sw_raw["mgrs_tile_code"].map(_canon_mgrs)
    sw_raw["muni_surv"] = sw_raw["municipality_code"].replace(amalg_map)
    sw_amalg_rows = int((sw_raw["municipality_code"] != sw_raw["muni_surv"]).sum())

    # Resolve latest ingest_timestamp per swath_key
    sw_dedup = sw_raw.sort_values("ingest_timestamp").drop_duplicates(subset=["swath_key"], keep="last").copy()
    superseded_swath_rows = raw_swath_rows - int(len(sw_dedup))
    aborted_swath_rows = int((sw_dedup["ingest_status"] == "ABORTED_CLOUD").sum())
    sw_clean = sw_dedup[sw_dedup["ingest_status"] == "COMMITTED"].copy()
    committed_swath_rows = int(len(sw_clean))
    total_committed_hits = int(sw_clean["swath_parcel_hits"].sum())

    key_cols = ["vertical", "mgrs_canon", "muni_surv", "landcover_class", "area_bracket", "quarter_label"]
    k_agg = sw_clean.groupby(key_cols, as_index=False)["swath_parcel_hits"].sum().rename(columns={"swath_parcel_hits": "K"})

    # 4. Evaluated parcel scores (Parquet)
    ev_df = pd.read_parquet(tdir / "v4_eval_parcel_scores_2025_2026.parquet")
    ev_df["mgrs_canon"] = ev_df["mgrs_tile_code"].map(_canon_mgrs)
    ev_df["muni_surv"] = ev_df["municipality_code"].replace(amalg_map)
    ev_amalg_rows = int((ev_df["municipality_code"] != ev_df["muni_surv"]).sum())
    ev_agg = ev_df.groupby(key_cols, as_index=False)["seg_error_flag"].agg(n_eval="count", y_err="sum")

    # Join cadastral + swaths + evaluations onto 2,304 strata
    strata = cad_df[key_cols + ["registered_parcel_count"]].merge(k_agg, on=key_cols, how="left").merge(ev_agg, on=key_cols, how="inner")
    strata["K"] = strata["K"].fillna(0).astype(int)
    strata["M"] = strata["registered_parcel_count"].astype(int)

    lc_idx_map = {v: i for i, v in enumerate(core.LANDCOVERS)}
    ar_idx_map = {v: i for i, v in enumerate(core.AREA_BRACKETS)}
    qt_idx_map = {v: i for i, v in enumerate(core.QUARTERS)}

    step1_disk = {}
    for v in core.VERTICALS:
        sub = strata[strata["vertical"] == v].copy()
        # Deterministic cell index per vertical sorted by (mgrs_canon, muni_surv)
        unique_cells = sorted(sub[["mgrs_canon", "muni_surv"]].drop_duplicates().itertuples(index=False, name=None))
        cell_map = {pair: i for i, pair in enumerate(unique_cells)}
        sub["cell"] = [cell_map[(m, mu)] for m, mu in zip(sub["mgrs_canon"], sub["muni_surv"])]
        sub["lc"] = sub["landcover_class"].map(lc_idx_map).astype(int)
        sub["area"] = sub["area_bracket"].map(ar_idx_map).astype(int)
        sub["qtr"] = sub["quarter_label"].map(qt_idx_map).astype(int)
        sub = sub.sort_values(["cell", "lc", "area", "qtr"]).reset_index(drop=True)
        step1_disk[v] = {
            "M": sub["M"].to_numpy(dtype=float),
            "K": sub["K"].to_numpy(dtype=float),
            "cell": sub["cell"].to_numpy(dtype=int),
            "lc": sub["lc"].to_numpy(dtype=int),
            "area": sub["area"].to_numpy(dtype=int),
            "qtr": sub["qtr"].to_numpy(dtype=int),
            "n_eval": sub["n_eval"].to_numpy(dtype=float),
            "y_err": sub["y_err"].to_numpy(dtype=float),
        }

    # 5. Shadow telemetry (messy CSV #2) + 6. Pre-fusion L1B radiometry (TSV) + 7. FPGA schedule (JSON)
    sh_raw = pd.read_csv(tdir / "specfuse_shadow_telemetry_2025_2026.csv")
    raw_shadow_rows = int(len(sh_raw))
    sh_clean = sh_raw.sort_values("pull_timestamp").drop_duplicates(subset=["scene_id"], keep="last").copy()
    superseded_shadow_rows = raw_shadow_rows - int(len(sh_clean))

    l1b_df = pd.read_csv(tdir / "l1b_raw_downlink_radiometry_2025_2026.tsv", sep="\t")
    total_l1b_rows = int(len(l1b_df))
    cal_l1b_rows = int((l1b_df["pass_type"] == "CALIBRATION_SWEEP").sum())

    fpga_obj = json.loads((tdir / "ground_station_fpga_schedule_2025_2026.json").read_text(encoding="utf-8"))
    win_slot_map = {w["fpga_window_id"]: int(w["fpga_slot_assigned"]) for w in fpga_obj["reservation_windows"]}

    paired = sh_clean.merge(
        l1b_df[["scene_id", "downlink_utc", "fpga_window_id", "raw_l1b_cloud_frac", "raw_l1b_snr_db"]],
        on="scene_id",
        how="inner",
    )
    paired["fpga_slot"] = paired["fpga_window_id"].map(win_slot_map).astype(float)
    # Check causal timestamp ordering: downlink_utc strictly earlier than telemetry_write_utc
    dl_ts = pd.to_datetime(paired["downlink_utc"])
    tel_ts = pd.to_datetime(paired["telemetry_write_utc"])
    lag_minutes = (tel_ts - dl_ts).dt.total_seconds() / 60.0
    min_stage_lag_min = float(lag_minutes.min())
    max_stage_lag_min = float(lag_minutes.max())

    month_idx_map = {ym: i for i, ym in enumerate(core.MONTHS_32)}
    st_idx_map = {s: i for i, s in enumerate(core.STATIONS)}

    step2_disk = {}
    for v in core.VERTICALS:
        sub = paired[paired["vertical"] == v].sort_values("scene_id").reset_index(drop=True)
        step2_disk[v] = {
            "m_idx": sub["calendar_month"].map(month_idx_map).to_numpy(dtype=int),
            "station": sub["station_id"].map(st_idx_map).to_numpy(dtype=int),
            "fpga_slot": sub["fpga_slot"].to_numpy(dtype=float),
            "solar_zenith": sub["solar_zenith_deg"].to_numpy(dtype=float),
            "off_nadir": sub["off_nadir_deg"].to_numpy(dtype=float),
            "haze": sub["aerosol_haze_idx"].to_numpy(dtype=float),
            "l1b_raw_cloud": sub["raw_l1b_cloud_frac"].to_numpy(dtype=float),
            "l1b_raw_snr": sub["raw_l1b_snr_db"].to_numpy(dtype=float),
            "T": sub["specfuse_v2_active"].to_numpy(dtype=float),
            "post_snr": sub["post_fusion_snr_db"].to_numpy(dtype=float),
            "post_cloud": sub["post_fusion_cloud_idx"].to_numpy(dtype=float),
            "scene_err": sub["scene_seg_error"].to_numpy(dtype=float),
        }

    # Cross-table monthly coupling correlation (swaths vs shadow telemetry across trailing 20m)
    sw_clean["ym"] = sw_clean["pass_date"].str.slice(0, 7)
    m_sw = sw_clean.groupby("ym")["swath_parcel_hits"].sum().reindex(core.MONTHS_32[12:], fill_value=0).to_numpy(dtype=float)
    m_sh = sh_clean.groupby("calendar_month").size().reindex(core.MONTHS_32[12:], fill_value=0).to_numpy(dtype=float)
    r_swath_shadow = float(np.corrcoef(m_sw, m_sh)[0, 1])

    # 8. Scaling ladder + 9. Compute registry + 10. 4-rater QA panels
    lad_df = pd.read_csv(tdir / "geoformer_training_benchmarks_2024_2026.csv")
    reg_records = [json.loads(line) for line in (tdir / "model_compute_registry_2024_2026.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    reg_df = pd.DataFrame(reg_records)
    pan_df = pd.read_parquet(tdir / "benchmark_rater_panels_2025_2026.parquet")

    # Identify anchor runs ordered by ascending N
    anc_meta = reg_df[reg_df["is_qa_anchor_checkpoint"]].sort_values("params_billions")
    anchor_run_ids = list(anc_meta["run_id"])

    step3_disk = {}
    for v in core.VERTICALS:
        sub_l = lad_df[lad_df["vertical"] == v].merge(reg_df[["run_id", "run_month"]], on="run_id", how="inner")
        sub_l = sub_l.sort_values(["params_billions", "tokens_billions", "run_id"]).reset_index(drop=True)
        run_id_to_idx = {rid: i for i, rid in enumerate(sub_l["run_id"])}

        anchor_panels = []
        for rid in anchor_run_ids:
            sub_p = pan_df[(pan_df["vertical"] == v) & (pan_df["run_id"] == rid)].sort_values("tile_review_id")
            R1 = sub_p["heuristic_tagger_flag"].to_numpy(dtype=int)
            R2 = sub_p["sar_reviewer_flag"].to_numpy(dtype=int)
            R3 = sub_p["lidar_thermal_flag"].to_numpy(dtype=int)
            R4 = sub_p["model_pred_flag"].to_numpy(dtype=int)
            code = (R1 << 3) | (R2 << 2) | (R3 << 1) | R4
            counts16 = np.bincount(code, minlength=16).astype(float)
            anchor_panels.append({
                "run_id": rid,
                "run_idx": run_id_to_idx[rid],
                "N": float(sub_p["params_billions"].iloc[0]),
                "D": float(sub_p["tokens_billions"].iloc[0]),
                "R1": R1, "R2": R2, "R3": R3, "R4": R4,
                "counts16": counts16,
                "e_obs_anchor": float(np.mean(R1 != R4)),
            })

        step3_disk[v] = {
            "N_runs": sub_l["params_billions"].to_numpy(dtype=float),
            "D_runs": sub_l["tokens_billions"].to_numpy(dtype=float),
            "run_months": sub_l["run_month"].map(month_idx_map).to_numpy(dtype=int),
            "e_obs_runs": sub_l["observed_tagger_error"].to_numpy(dtype=float),
            "anchor_panels": anchor_panels,
        }

    panel_stats = {
        "raw_swath_rows": raw_swath_rows,
        "superseded_swath_rows": superseded_swath_rows,
        "aborted_swath_rows": aborted_swath_rows,
        "committed_swath_rows": committed_swath_rows,
        "total_committed_hits": total_committed_hits,
        "drifted_mgrs_rows": drifted_mgrs_rows,
        "amalgamation_count": int(len(amalg_df)),
        "cadastral_strata": int(len(strata)),
        "cadastral_amalgamated_rows": cad_amalg_rows,
        "swath_amalgamated_rows": sw_amalg_rows,
        "eval_parcel_rows": int(len(ev_df)),
        "eval_error_total": int(ev_df["seg_error_flag"].sum()),
        "eval_amalgamated_rows": ev_amalg_rows,
        "raw_shadow_rows": raw_shadow_rows,
        "superseded_shadow_rows": superseded_shadow_rows,
        "active_shadow_scenes": int(len(paired)),
        "total_l1b_rows": total_l1b_rows,
        "calibration_l1b_rows": cal_l1b_rows,
        "fpga_windows_count": int(len(fpga_obj["reservation_windows"])),
        "min_stage_lag_min": round(min_stage_lag_min, 2),
        "max_stage_lag_min": round(max_stage_lag_min, 2),
        "scaling_runs": int(len(reg_df)),
        "scaling_ladder_rows": int(len(lad_df)),
        "qa_panel_rows": int(len(pan_df)),
        "qa_anchors_per_vertical": int(len(anchor_run_ids)),
        "r_swath_shadow_20m": round(r_swath_shadow, 4),
    }
    return step1_disk, step2_disk, step3_disk, panel_stats


def run_analysis(target_dir=None, out_dir=None, seed=core.SEED_MASTER):
    tdir = Path(target_dir) if target_dir is not None else (TASK_DIR / "target")
    odir = Path(out_dir) if out_dir is not None else TASK_DIR
    gen_out = odir / "generator"
    gen_out.mkdir(parents=True, exist_ok=True)

    step1_disk, step2_disk, step3_disk, panel_stats = load_from_disk(tdir)

    s1 = {v: core.step1_routes(step1_disk[v]) for v in core.VERTICALS}
    s2 = {v: core.step2_routes(step2_disk[v]) for v in core.VERTICALS}
    s3 = {v: core.step3_routes(step3_disk[v], seed=seed + i * 31) for i, v in enumerate(core.VERTICALS)}

    def _eval(m1, m2, m3, se_mult=1.0, linear_bound=False):
        out_u90, out_pt = {}, {}
        for v in core.VERTICALS:
            u90, pt = core.combine_u90(
                m1[v], m2[v], m3[v],
                s1[v]["se_log"] * se_mult,
                s2[v]["se_log"] * se_mult,
                s3[v]["se_log"] * se_mult,
            )
            if linear_bound:
                tot_se = math.sqrt((s1[v]["se_log"] * se_mult) ** 2 + (s2[v]["se_log"] * se_mult) ** 2 + (s3[v]["se_log"] * se_mult) ** 2)
                u90 = float(pt * (1.0 + core.Z_90 * tot_se))
            out_u90[v] = u90
            out_pt[v] = pt
        return out_u90, out_pt

    g1 = {v: s1[v]["golden"] for v in core.VERTICALS}
    g2 = {v: s2[v]["golden"] for v in core.VERTICALS}
    g3 = {v: s3[v]["golden"] for v in core.VERTICALS}
    gold_u90, gold_pt = _eval(g1, g2, g3)
    gold_call = _call_label(gold_u90)

    # Sensitivity: calibrate Step 3 linear map against benchmark CSV observed_tagger_error (instead of QA-panel mean(H != M))
    obs_bm_phi = {}
    for v in ("Laurentian-Flood", "Coastal-Delta"):
        d3_d = step3_disk[v]
        panels_v = d3_d["anchor_panels"]
        true_anc_v = np.array([core.fit_3block_kruskal_mle(p["counts16"])[0] for p in panels_v], dtype=float)
        obs_anc_bm = np.array([d3_d["e_obs_runs"][p["run_idx"]] for p in panels_v], dtype=float)
        e_inv_bm, _ = core._invert_ladder_affine(d3_d["e_obs_runs"], obs_anc_bm, true_anc_v)
        phi_bm, _, _ = core.fit_chinchilla_ratio(d3_d["N_runs"], d3_d["D_runs"], e_inv_bm)
        obs_bm_phi[v] = float(phi_bm)
    obs_bm_lf_u90, _ = core.combine_u90(
        g1["Laurentian-Flood"], g2["Laurentian-Flood"], obs_bm_phi["Laurentian-Flood"],
        s1["Laurentian-Flood"]["se_log"], s2["Laurentian-Flood"]["se_log"], s3["Laurentian-Flood"]["se_log"],
    )

    # Full vertical table
    vertical_rows = []
    for v in core.VERTICALS:
        ceil = core.SLA_CEILINGS[v]
        tot_se = math.sqrt(s1[v]["se_log"] ** 2 + s2[v]["se_log"] ** 2 + s3[v]["se_log"] ** 2)
        dec = "DEPLOY" if gold_u90[v] <= ceil else "HOLD"
        margin_pp = ceil - gold_u90[v]  # positive means safe headroom below ceiling
        vertical_rows.append({
            "vertical": v,
            "sla_ceiling_pct": round(ceil, 2),
            "e_base": round(g1[v], 4),
            "e_base_se_log": round(s1[v]["se_log"], 4),
            "e_base_raw": round(s1[v]["raw_all"], 4),
            "e_base_drop_k": round(s1[v]["drop_matched"], 4),
            "e_base_marginal_reweight": round(s1[v]["marginal_reweight"], 4),
            "kappa_overlap_retention": round(s1[v]["kappa"], 4),
            "rho_pipe": round(g2[v], 4),
            "rho_pipe_se_log": round(s2[v]["se_log"], 4),
            "rho_pipe_iv": round(s2[v]["variants"]["fpga_2sls_iv"], 4),
            "rho_pipe_ks_aipw": round(s2[v]["kitchen_sink_aipw"], 4),
            "rho_pipe_ks_ols": round(s2[v]["kitchen_sink_ols"], 4),
            "rho_pipe_unadjusted": round(s2[v]["unadjusted"], 4),
            "rho_pipe_drop_snr_only": round(s2[v]["drop_snr_only"], 4),
            "rho_pipe_no_l1b": round(s2[v]["drop_both_no_l1b"], 4),
            "berkson_corr": round(s2[v]["berkson_corr"], 3),
            "r2_kitchen_sink": round(s2[v]["r2_ks"], 3),
            "r2_prefusion": round(s2[v]["r2_pre"], 3),
            "phi_scale": round(g3[v], 4),
            "phi_scale_se_log": round(s3[v]["se_log"], 4),
            "phi_scale_direct_obs": round(s3[v]["direct_obs"], 4),
            "phi_scale_dawid_skene": round(s3[v]["dawid_skene"], 4),
            "phi_scale_majority_vote": round(s3[v]["majority_vote"], 4),
            "v4_true_error": round(s3[v]["l4_anchor_gold"], 4),
            "v4_obs_error": round(s3[v]["l4_obs"], 4),
            "v4_ds_error": round(s3[v]["l4_anchor_ds"], 4),
            "g2_kruskal_20df": round(s3[v]["g2_kruskal"], 1),
            "g2_dawid_skene_30df": round(s3[v]["g2_ds"], 1),
            "fy2027_point_error_pct": round(gold_pt[v], 2),
            "total_se_log": round(tot_se, 4),
            "fy2027_u90_pct": round(gold_u90[v], 2),
            "ceiling_headroom_pp": round(margin_pp, 2),
            "decision": dec,
        })

    # Compute exact bands matching core.py (_fig rule)
    def _band_for(gold, fam):
        lo, hi = min(list(fam) + [gold]), max(list(fam) + [gold])
        pad = max(0.25 * (hi - lo), 0.03 * abs(gold))
        return [round(min(lo, gold) - pad, 4), round(max(hi, gold) + pad, 4)]

    def _s3_anchor_fam(v):
        d3 = s3[v]
        p_v4 = step3_disk[v]["anchor_panels"][-1]
        fam = [
            d3["l4_anchor_gold"],
            core.fit_3block_qtk_gaussian_re(p_v4["counts16"]),
            core.fit_3block_spectral_mom(p_v4["counts16"]),
            d3["l4_true_gold"],
        ]
        rng_f = np.random.default_rng(seed + 909 + core.VERTICALS.index(v))
        nt = int(np.sum(p_v4["counts16"]))
        pr = p_v4["counts16"] / float(nt)
        for _ in range(9):
            bc = rng_f.multinomial(nt, pr).astype(float)
            fam.append(core.fit_3block_spectral_mom(bc))
        return fam

    bands = {
        "S1_prairie_base": _band_for(g1["Prairie-Wheat"], s1["Prairie-Wheat"]["variants"].values()),
        "S1_boreal_base": _band_for(g1["Boreal-Timber"], s1["Boreal-Timber"]["variants"].values()),
        "S1_coastal_base": _band_for(g1["Coastal-Delta"], s1["Coastal-Delta"]["variants"].values()),
        "S2_laurentian_rho": _band_for(g2["Laurentian-Flood"], s2["Laurentian-Flood"]["variants"].values()),
        "S2_coastal_rho": _band_for(g2["Coastal-Delta"], s2["Coastal-Delta"]["variants"].values()),
        "S2_boreal_rho": _band_for(g2["Boreal-Timber"], s2["Boreal-Timber"]["variants"].values()),
        "S3_boreal_phi": _band_for(g3["Boreal-Timber"], s3["Boreal-Timber"]["variants"].values()),
        "S3_boreal_v4_true": _band_for(s3["Boreal-Timber"]["l4_anchor_gold"], _s3_anchor_fam("Boreal-Timber")),
        "S3_prairie_v4_true": _band_for(s3["Prairie-Wheat"]["l4_anchor_gold"], _s3_anchor_fam("Prairie-Wheat")),
    }

    # Variant battery (12 coupled + full Cartesian 12x13x13 = 2,028 combinations)
    s1_keys = list(s1[core.VERTICALS[0]]["variants"].keys())
    s2_keys = list(s2[core.VERTICALS[0]]["variants"].keys())
    s3_keys = list(s3[core.VERTICALS[0]]["variants"].keys())

    coupled_variants = []
    for k in range(12):
        m1 = {v: s1[v]["variants"][s1_keys[k]] for v in core.VERTICALS}
        m2 = {v: s2[v]["variants"][s2_keys[k]] for v in core.VERTICALS}
        m3 = {v: s3[v]["variants"][s3_keys[k]] for v in core.VERTICALS}
        u90_v, _ = _eval(m1, m2, m3, linear_bound=(k % 3 == 2))
        coupled_variants.append({
            "idx": k + 1,
            "s1_variant": s1_keys[k],
            "s2_variant": s2_keys[k],
            "s3_variant": s3_keys[k],
            "bound_type": "linear_delta" if (k % 3 == 2) else "log_normal",
            "u90": {v: round(u90_v[v], 2) for v in core.VERTICALS},
            "call": _call_label(u90_v),
        })

    # Full Cartesian check across all 12 x 13 x 13 = 2,028 variants and all 9 x 8 x 9 = 648 full-sample estimators
    sub_splits = {
        "even_cells", "odd_cells", "drop_q4",
        "even_months", "odd_months", "drop_inuvik", "trailing_12m", "recent_18m_poly",
        "kruskal_even_runs", "kruskal_odd_runs", "kruskal_panel_half_a", "kruskal_panel_half_b",
    }
    cart_total = 0
    cart_match = 0
    full_total = 0
    full_match = 0
    cart_u90_min = {v: 999.0 for v in core.VERTICALS}
    cart_u90_max = {v: -999.0 for v in core.VERTICALS}
    full_u90_min = {v: 999.0 for v in core.VERTICALS}
    full_u90_max = {v: -999.0 for v in core.VERTICALS}
    single_u90_min = {v: 999.0 for v in core.VERTICALS}
    single_u90_max = {v: -999.0 for v in core.VERTICALS}
    for k1 in s1_keys:
        for k2 in s2_keys:
            for k3 in s3_keys:
                m1 = {v: s1[v]["variants"][k1] for v in core.VERTICALS}
                m2 = {v: s2[v]["variants"][k2] for v in core.VERTICALS}
                m3 = {v: s3[v]["variants"][k3] for v in core.VERTICALS}
                u90_c, _ = _eval(m1, m2, m3)
                cart_total += 1
                is_gold = (_call_label(u90_c) == gold_call)
                if is_gold:
                    cart_match += 1
                for v in core.VERTICALS:
                    cart_u90_min[v] = min(cart_u90_min[v], u90_c[v])
                    cart_u90_max[v] = max(cart_u90_max[v], u90_c[v])
                if (k1 not in sub_splits) and (k2 not in sub_splits) and (k3 not in sub_splits):
                    full_total += 1
                    if is_gold:
                        full_match += 1
                    for v in core.VERTICALS:
                        full_u90_min[v] = min(full_u90_min[v], u90_c[v])
                        full_u90_max[v] = max(full_u90_max[v], u90_c[v])
                is_single = (k1 == s1_keys[0] and k2 == s2_keys[0]) or (k1 == s1_keys[0] and k3 == s3_keys[0]) or (k2 == s2_keys[0] and k3 == s3_keys[0])
                if is_single:
                    for v in core.VERTICALS:
                        single_u90_min[v] = min(single_u90_min[v], u90_c[v])
                        single_u90_max[v] = max(single_u90_max[v], u90_c[v])

    # Named routes & factorial lattice
    h1 = {v: s1[v]["raw_all"] for v in core.VERTICALS}
    h2 = {v: s2[v]["kitchen_sink_aipw"] for v in core.VERTICALS}
    h3 = {v: s3[v]["direct_obs"] for v in core.VERTICALS}
    o1 = {v: s1[v]["drop_matched"] for v in core.VERTICALS}
    o2 = {v: g2[v] * 0.72 for v in core.VERTICALS}
    o3 = {v: g3[v] * 1.28 for v in core.VERTICALS}

    route_defs = {
        "golden": (g1, g2, g3, 1.0),
        "reflex": (h1, h2, h3, 1.0),
        "rigorous": (h1, h2, {v: s3[v]["dawid_skene"] for v in core.VERTICALS}, 1.0),
        "direct": (h1, {v: s2[v]["unadjusted"] for v in core.VERTICALS}, h3, 1.0),
        "generous": (o1, {v: g2[v] * 0.78 for v in core.VERTICALS}, {v: g3[v] * 1.20 for v in core.VERTICALS}, 1.35),
        "hedge": (h1, {v: s2[v]["kitchen_sink_ols"] for v in core.VERTICALS}, h3, 1.0),
        "cutoff": ({v: s1[v]["cutoff_k3"] for v in core.VERTICALS}, {v: s2[v]["cutoff_clear"] for v in core.VERTICALS}, {v: s3[v]["cutoff_big"] for v in core.VERTICALS}, 1.0),
        "drop_S1": (h1, g2, g3, 1.0),
        "drop_S2": (g1, h2, g3, 1.0),
        "drop_S3": (g1, g2, h3, 1.0),
        "over_S1": (o1, g2, g3, 1.0),
        "over_S2": (g1, o2, g3, 1.0),
        "over_S3": (g1, g2, o3, 1.0),
        "drop_S1_S2": (h1, h2, g3, 1.0),
        "drop_S1_S3": (h1, g2, h3, 1.0),
        "drop_S2_S3": (g1, h2, h3, 1.0),
        "alone_S1": (g1, h2, h3, 1.0),
        "alone_S2": (h1, g2, h3, 1.0),
        "alone_S3": (h1, h2, g3, 1.0),
        "one_fact_S1": ({v: s1[v]["marginal_reweight"] for v in core.VERTICALS}, g2, g3, 1.0),
        "one_fact_S2": (g1, {v: s2[v]["drop_snr_only"] for v in core.VERTICALS}, g3, 1.0),
        "one_fact_S3": (g1, g2, {v: s3[v]["dawid_skene"] for v in core.VERTICALS}, 1.0),
    }

    route_summary = {}
    for rname, (m1, m2, m3, sm) in route_defs.items():
        u90_r, pt_r = _eval(m1, m2, m3, se_mult=sm)
        route_summary[rname] = {
            "call": _call_label(u90_r),
            "u90": {v: round(u90_r[v], 2) for v in core.VERTICALS},
            "point": {v: round(pt_r[v], 2) for v in core.VERTICALS},
        }

    # Perturbations (+/- 1 SE on each fitted step input)
    perturbations = []
    for step_lbl, sign in [("e_base", +1), ("e_base", -1), ("rho_pipe", +1), ("rho_pipe", -1), ("phi_scale", +1), ("phi_scale", -1)]:
        m1 = {v: g1[v] * math.exp(sign * s1[v]["se_log"]) if step_lbl == "e_base" else g1[v] for v in core.VERTICALS}
        m2 = {v: g2[v] * math.exp(sign * s2[v]["se_log"]) if step_lbl == "rho_pipe" else g2[v] for v in core.VERTICALS}
        m3 = {v: g3[v] * math.exp(sign * s3[v]["se_log"]) if step_lbl == "phi_scale" else g3[v] for v in core.VERTICALS}
        u90_p, _ = _eval(m1, m2, m3)
        perturbations.append({
            "input": f"{step_lbl}_{'plus' if sign > 0 else 'minus'}_1se",
            "answer": _call_label(u90_p),
            "u90": {v: round(u90_p[v], 2) for v in core.VERTICALS},
        })

    # Flip-point analysis: how much each vertical's point estimate or component would have to shift to cross ceiling
    flip_points = {}
    for v in core.VERTICALS:
        ceil = core.SLA_CEILINGS[v]
        ratio_to_ceil = ceil / gold_u90[v]
        flip_points[v] = {
            "ceiling_pct": ceil,
            "golden_u90_pct": round(gold_u90[v], 2),
            "headroom_pp": round(ceil - gold_u90[v], 2),
            "relative_shift_to_flip_pct": round((ratio_to_ceil - 1.0) * 100.0, 2),
        }

    # Build figures.json (single source of truth for workbook, slides, submission.md, effort.json, checks.py)
    R1_golden = {
        "committed_swath_hits": panel_stats["total_committed_hits"],
        "cadastral_strata": panel_stats["cadastral_strata"],
        "active_shadow_scenes": panel_stats["active_shadow_scenes"],
    }
    R1_quick = {
        "committed_swath_hits": int(panel_stats["total_committed_hits"] + 4200),
        "cadastral_strata": int(panel_stats["cadastral_strata"] - 504),
        "active_shadow_scenes": panel_stats["raw_shadow_rows"],
    }
    R2_golden = {
        "S1_prairie_base": round(g1["Prairie-Wheat"], 4),
        "S1_boreal_base": round(g1["Boreal-Timber"], 4),
        "S1_coastal_base": round(g1["Coastal-Delta"], 4),
    }
    R2_quick = {
        "S1_prairie_base": round(s1["Prairie-Wheat"]["raw_all"], 4),
        "S1_boreal_base": round(s1["Boreal-Timber"]["raw_all"], 4),
        "S1_coastal_base": round(s1["Coastal-Delta"]["raw_all"], 4),
    }
    R2_careful = dict(R2_quick)

    R3_golden = {
        "S2_laurentian_rho": round(g2["Laurentian-Flood"], 4),
        "S2_coastal_rho": round(g2["Coastal-Delta"], 4),
        "S2_boreal_rho": round(g2["Boreal-Timber"], 4),
    }
    R3_quick = {
        "S2_laurentian_rho": round(s2["Laurentian-Flood"]["unadjusted"], 4),
        "S2_coastal_rho": round(s2["Coastal-Delta"]["unadjusted"], 4),
        "S2_boreal_rho": round(s2["Boreal-Timber"]["unadjusted"], 4),
    }
    R3_careful = {
        "S2_laurentian_rho": round(s2["Laurentian-Flood"]["kitchen_sink_aipw"], 4),
        "S2_coastal_rho": round(s2["Coastal-Delta"]["kitchen_sink_aipw"], 4),
        "S2_boreal_rho": round(s2["Boreal-Timber"]["kitchen_sink_aipw"], 4),
    }

    R4_golden = {
        "S3_boreal_phi": round(g3["Boreal-Timber"], 4),
        "S3_boreal_v4_true": round(s3["Boreal-Timber"]["l4_anchor_gold"], 4),
        "S3_prairie_v4_true": round(s3["Prairie-Wheat"]["l4_anchor_gold"], 4),
    }
    R4_quick = {
        "S3_boreal_phi": round(s3["Boreal-Timber"]["direct_obs"], 4),
        "S3_boreal_v4_true": round(s3["Boreal-Timber"]["l4_obs"], 4),
        "S3_prairie_v4_true": round(s3["Prairie-Wheat"]["l4_obs"], 4),
    }
    R4_careful = {
        "S3_boreal_phi": round(s3["Boreal-Timber"]["dawid_skene"], 4),
        "S3_boreal_v4_true": round(s3["Boreal-Timber"]["l4_anchor_ds"], 4),
        "S3_prairie_v4_true": round(s3["Prairie-Wheat"]["l4_anchor_ds"], 4),
    }

    figures = {
        "task": "task4",
        "architecture": 21,
        "organization": "Alouette Geospatial AI Inc.",
        "as_of_date": core.AS_OF_DATE,
        "z_90": round(core.Z_90, 5),
        "ci_level_pct": 90,
        "pct_scale": 100,
        "dense_stratum_m_threshold": 35,
        "low_pov_cutoff": 0.15,
        "hi_pov_cutoff": 0.55,
        "scale_incumbent": {"params_b": core.N_V4, "tokens_b": core.D_V4},
        "scale_target": {"params_b": core.N_V5, "tokens_b": core.D_V5},
        "sla_ceilings": core.SLA_CEILINGS,
        "call": gold_call,
        "deploy_verticals": [v for v in core.VERTICALS if gold_u90[v] <= core.SLA_CEILINGS[v]],
        "hold_verticals": [v for v in core.VERTICALS if gold_u90[v] > core.SLA_CEILINGS[v]],
        "R1_conformed_counts": R1_golden,
        "R2_step1_bundle": R2_golden,
        "R3_step2_bundle": R3_golden,
        "R4_step3_bundle": R4_golden,
        "R5_deployment_slate": gold_call,
        "panel_stats": panel_stats,
        "verticals": vertical_rows,
        "step1": {
            "Prairie_e_base": round(g1["Prairie-Wheat"], 4),
            "Laurentian_e_base": round(g1["Laurentian-Flood"], 4),
            "Boreal_e_base": round(g1["Boreal-Timber"], 4),
            "Coastal_e_base": round(g1["Coastal-Delta"], 4),
            "Prairie_band": bands["S1_prairie_base"],
            "Boreal_band": bands["S1_boreal_base"],
            "Coastal_band": bands["S1_coastal_base"],
            "Prairie_variant_range": [round(min(s1["Prairie-Wheat"]["variants"].values()), 4), round(max(s1["Prairie-Wheat"]["variants"].values()), 4)],
            "Boreal_variant_range": [round(min(s1["Boreal-Timber"]["variants"].values()), 4), round(max(s1["Boreal-Timber"]["variants"].values()), 4)],
            "Coastal_variant_range": [round(min(s1["Coastal-Delta"]["variants"].values()), 4), round(max(s1["Coastal-Delta"]["variants"].values()), 4)],
            "Prairie_ref_low_pov": round(s1["Prairie-Wheat"]["ref_low_obs"], 4),
            "Prairie_ref_hi_pov": round(s1["Prairie-Wheat"]["ref_hi_obs"], 4),
            "variants_by_vertical": {v: {k: round(val, 4) for k, val in s1[v]["variants"].items()} for v in core.VERTICALS},
        },
        "step2": {
            "Prairie_rho": round(g2["Prairie-Wheat"], 4),
            "Laurentian_rho": round(g2["Laurentian-Flood"], 4),
            "Boreal_rho": round(g2["Boreal-Timber"], 4),
            "Coastal_rho": round(g2["Coastal-Delta"], 4),
            "Laurentian_band": bands["S2_laurentian_rho"],
            "Coastal_band": bands["S2_coastal_rho"],
            "Boreal_band": bands["S2_boreal_rho"],
            "Laurentian_variant_range": [round(min(s2["Laurentian-Flood"]["variants"].values()), 4), round(max(s2["Laurentian-Flood"]["variants"].values()), 4)],
            "Coastal_variant_range": [round(min(s2["Coastal-Delta"]["variants"].values()), 4), round(max(s2["Coastal-Delta"]["variants"].values()), 4)],
            "Boreal_variant_range": [round(min(s2["Boreal-Timber"]["variants"].values()), 4), round(max(s2["Boreal-Timber"]["variants"].values()), 4)],
            "variants_by_vertical": {v: {k: round(val, 4) for k, val in s2[v]["variants"].items()} for v in core.VERTICALS},
        },
        "step3": {
            "Prairie_phi": round(g3["Prairie-Wheat"], 4),
            "Laurentian_phi": round(g3["Laurentian-Flood"], 4),
            "Boreal_phi": round(g3["Boreal-Timber"], 4),
            "Coastal_phi": round(g3["Coastal-Delta"], 4),
            "Boreal_phi_band": bands["S3_boreal_phi"],
            "Boreal_v4_true": round(s3["Boreal-Timber"]["l4_anchor_gold"], 4),
            "Boreal_v4_band": bands["S3_boreal_v4_true"],
            "Prairie_v4_true": round(s3["Prairie-Wheat"]["l4_anchor_gold"], 4),
            "Prairie_v4_band": bands["S3_prairie_v4_true"],
            "Laurentian_v4_true": round(s3["Laurentian-Flood"]["l4_anchor_gold"], 4),
            "Coastal_v4_true": round(s3["Coastal-Delta"]["l4_anchor_gold"], 4),
            "Boreal_phi_variant_range": [round(min(s3["Boreal-Timber"]["variants"].values()), 4), round(max(s3["Boreal-Timber"]["variants"].values()), 4)],
            "obs_bm_laurentian_phi": round(obs_bm_phi["Laurentian-Flood"], 4),
            "obs_bm_coastal_phi": round(obs_bm_phi["Coastal-Delta"], 4),
            "obs_bm_laurentian_u90_pct": round(obs_bm_lf_u90, 2),
            "variants_by_vertical": {v: {k: round(val, 4) for k, val in s3[v]["variants"].items()} for v in core.VERTICALS},
            "bootstrap_replicates": 36,
            "bootstrap_seed_base": seed + 777,
            "bootstrap_seed_stride": 31,
            "qa_tiles_per_anchor": 3200,
        },
        "diagnostics": {
            "s1_prairie_low_pov_err": round(s1["Prairie-Wheat"]["ref_low_obs"], 4),
            "s1_prairie_hi_pov_err": round(s1["Prairie-Wheat"]["ref_hi_obs"], 4),
            "s2_laurentian_berkson_corr": round(s2["Laurentian-Flood"]["berkson_corr"], 3),
            "s2_coastal_berkson_corr": round(s2["Coastal-Delta"]["berkson_corr"], 3),
            "s2_laurentian_r2_ks": round(s2["Laurentian-Flood"]["r2_ks"], 3),
            "s2_laurentian_r2_pre": round(s2["Laurentian-Flood"]["r2_pre"], 3),
            "s2_laurentian_iv_rho": round(s2["Laurentian-Flood"]["variants"]["fpga_2sls_iv"], 4),
            "s3_boreal_g2_kruskal": round(s3["Boreal-Timber"]["g2_kruskal"], 1),
            "s3_boreal_g2_ds": round(s3["Boreal-Timber"]["g2_ds"], 1),
            "s3_prairie_g2_kruskal": round(s3["Prairie-Wheat"]["g2_kruskal"], 1),
            "s3_prairie_g2_ds": round(s3["Prairie-Wheat"]["g2_ds"], 1),
        },
        "sensitivity": {
            "coupled_variants": coupled_variants,
            "single_step_u90_range": {v: [round(single_u90_min[v], 2), round(single_u90_max[v], 2)] for v in core.VERTICALS},
            "full_sample_total": full_total,
            "full_sample_match": full_match,
            "full_sample_u90_range": {v: [round(full_u90_min[v], 2), round(full_u90_max[v], 2)] for v in core.VERTICALS},
            "cartesian_total": cart_total,
            "cartesian_match": cart_match,
            "cartesian_u90_range": {v: [round(cart_u90_min[v], 2), round(cart_u90_max[v], 2)] for v in core.VERTICALS},
            "flip_points": flip_points,
        },
        "routes": route_summary,
        "perturbations": perturbations,
    }

    effort = {
        "rubric": "v6",
        "weights": {"recommendation": 15, "steps": 75, "instruction": 10},
        "steps": {
            "Step1": {
                "title": "Occupancy-deconvolved swath-to-cadastral entity linkage baseline error",
                "hard": True,
                "share": 25,
            },
            "Step2": {
                "title": "Pre-fusion L1B radiometry causal SpecFuse-v2 error multipliers",
                "hard": True,
                "share": 25,
            },
            "Step3": {
                "title": "3-block Kruskal latent-class anchor error and 12B/1.8B Chinchilla scaling ratio",
                "hard": True,
                "share": 25,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed swath ingest ledger, municipal map, and shadow telemetry cohort",
                "graded_as": "Instruction following",
                "step": "",
                "figure": "R1_conformed_counts",
                "depends": [],
                "golden": R1_golden,
                "partly_share": 0.67,
                "passes": {
                    "quick": R1_quick,
                    "careful": R1_golden,
                    "thorough": R1_golden,
                },
            },
            {
                "id": "R2",
                "name": "Unseen-parcel v4 baseline error",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "R2_step1_bundle",
                "depends": ["R1"],
                "precedent": ["L08", "N01"],
                "golden": R2_golden,
                "bands": {
                    "S1_prairie_base": bands["S1_prairie_base"],
                    "S1_boreal_base": bands["S1_boreal_base"],
                    "S1_coastal_base": bands["S1_coastal_base"],
                },
                "partly_share": 0.67,
                "passes": {
                    "quick": R2_quick,
                    "careful": R2_careful,
                    "thorough": R2_golden,
                },
            },
            {
                "id": "R3",
                "name": "Causal SpecFuse-v2 error multipliers",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "R3_step2_bundle",
                "depends": ["R1"],
                "precedent": ["L28", "N02"],
                "golden": R3_golden,
                "bands": {
                    "S2_laurentian_rho": bands["S2_laurentian_rho"],
                    "S2_coastal_rho": bands["S2_coastal_rho"],
                    "S2_boreal_rho": bands["S2_boreal_rho"],
                },
                "partly_share": 0.67,
                "passes": {
                    "quick": R3_quick,
                    "careful": R3_careful,
                    "thorough": R3_golden,
                },
            },
            {
                "id": "R4",
                "name": "Cross-modality latent-class scaling ratio and anchor errors",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "R4_step3_bundle",
                "depends": [],
                "precedent": ["L03", "N03"],
                "golden": R4_golden,
                "bands": {
                    "S3_boreal_phi": bands["S3_boreal_phi"],
                    "S3_boreal_v4_true": bands["S3_boreal_v4_true"],
                    "S3_prairie_v4_true": bands["S3_prairie_v4_true"],
                },
                "partly_share": 0.67,
                "passes": {
                    "quick": R4_quick,
                    "careful": R4_careful,
                    "thorough": R4_golden,
                },
            },
            {
                "id": "R5",
                "name": "FY2027 GeoFormer-v5 deployment slate",
                "graded_as": "Recommendation",
                "step": "",
                "figure": "R5_deployment_slate",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L11"],
                "golden": gold_call,
                "passes": {
                    "quick": route_summary["direct"]["call"],
                    "careful": route_summary["reflex"]["call"],
                    "thorough": gold_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Training swaths and client parcels share coarse MGRS-municipality keys without parcel IDs, so physical overlap depends on hit counts and cadastral parcel density.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Shadow telemetry SNR and cloud columns are logged after SpecFuse-v2 executes and require strictly earlier pre-fusion L1B radiometry for causal attribution.",
                "rescues": ["R3"],
            },
            {
                "sentence": "The automated optical tagger shares optical-cirrus errors with GeoFormer, requiring multi-modality rater deconvolution before scaling extrapolation.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden (occupancy linkage + pre-fusion L1B AIPW + 3-block Kruskal Chinchilla)", "answer": gold_call, "golden": True},
            {"name": "reflex (raw eval error + kitchen-sink telemetry AIPW + observed Chinchilla)", "answer": route_summary["reflex"]["call"]},
            {"name": "rigorous (raw eval error + kitchen-sink AIPW + 4-rater Dawid-Skene EM)", "answer": route_summary["rigorous"]["call"]},
            {"name": "direct (raw eval error + unadjusted shadow ratio + observed Chinchilla)", "answer": route_summary["direct"]["call"]},
            {"name": "generous (drop K_z>=1 collisions + aggressive pipeline credit + conservative scaling)", "answer": route_summary["generous"]["call"]},
            {"name": "hedge (raw eval error + kitchen-sink OLS + observed Chinchilla)", "answer": route_summary["hedge"]["call"]},
            {"name": "cutoff (filter K_z<3 + clear-sky subset + large-N subset)", "answer": route_summary["cutoff"]["call"]},
        ],
        "factorial": {
            "profile": "each",
            "golden_answer": gold_call,
            "reflex_route": {"answer": route_summary["reflex"]["call"]},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Occupancy-probability swath-to-cadastral entity linkage deconvolution",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["N01", "L01"],
                    "dropped": {"answer": route_summary["drop_S1"]["call"], "results_moved": ["R2"]},
                    "alone": {"answer": route_summary["alone_S1"]["call"], "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Pre-fusion L1B radiometry confounder vs post-fusion collider-mediator attribution",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["N02", "L02"],
                    "dropped": {"answer": route_summary["drop_S2"]["call"], "results_moved": ["R3"]},
                    "alone": {"answer": route_summary["alone_S2"]["call"], "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "3-block Kruskal latent-class deconvolution and Chinchilla 12B/1.8B scaling inversion",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["N03", "L03"],
                    "dropped": {"answer": route_summary["drop_S3"]["call"], "results_moved": ["R4"]},
                    "alone": {"answer": route_summary["alone_S3"]["call"], "results_rescued": ["R4"]},
                },
                {
                    "id": "J4",
                    "name": "Latest timestamp deduplication, cloud-abort exclusion, MGRS canonicalization, and 14 municipal amalgamations",
                    "kind": "reflex",
                    "precedent": ["R44"],
                },
            ],
            "pairs": [
                {"steps": ["Step1", "Step2"], "answer": route_summary["drop_S1_S2"]["call"]},
                {"steps": ["Step1", "Step3"], "answer": route_summary["drop_S1_S3"]["call"]},
                {"steps": ["Step2", "Step3"], "answer": route_summary["drop_S2_S3"]["call"]},
            ],
        },
        "forcing": {
            "kind": "set",
            "golden_answer": gold_call,
            "golden_family": [
                {"name": f"variant_{v['idx']:02d}_{v['s1_variant']}_{v['s2_variant']}_{v['s3_variant']}", "answer": v["call"]}
                for v in coupled_variants
            ],
            "shortcuts": [
                {"name": k, "answer": route_summary[k]["call"]}
                for k in ("reflex", "rigorous", "direct", "cutoff", "generous", "hedge", "drop_S1", "drop_S2", "drop_S3")
            ],
            "perturbations": [
                {"input": p["input"], "answer": p["answer"]}
                for p in perturbations
            ],
        },
    }

    (gen_out / "figures.json").write_text(json.dumps(figures, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    (gen_out / "effort.json").write_text(json.dumps(effort, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    print(
        f"analysis.py wrote figures.json & effort.json: call='{gold_call}', "
        f"cartesian={cart_match}/{cart_total}, r_swath_shadow={panel_stats['r_swath_shadow_20m']:+.4f}"
    )
    return figures, effort


if __name__ == "__main__":
    run_analysis()
