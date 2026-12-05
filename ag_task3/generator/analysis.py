"""Load and analyze ag_task3/target/ strictly from raw files on disk (zero access to core.simulate_world).

Resolves all Layer 1 surveillance engineering processes:
- Mixed NZ DD/MM/YYYY and ISO YYYY-MM-DD dates
- Legacy District Health Board codes (OT-01..SL-07) via catchment_code_crosswalk.csv
- Superseded INTERIM swab and serology batch amendments (record_status == FINAL)
- Wastewater viral RNA unit drift (copies/L -> copies/mL via /1,000)
"""
import csv
import datetime as dt
import os

import numpy as np
import openpyxl

import core as C
import pack as PK


def _parse_date(s):
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    return dt.date.fromisoformat(s)


def _flag(v):
    return 1 if str(v).strip().upper() in ("Y", "YES", "1", "TRUE") else 0


def load_pack(target_dir):
    F = PK.FILES

    # 1. catchment_code_crosswalk.csv
    code_to_c = {}
    pop_k = {}
    catch_lab = {}
    with open(os.path.join(target_dir, F["xwalk"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["status"].strip() != "ACTIVE":
                continue
            cid = r["catchment_id"].strip()
            code_to_c[cid] = cid
            code_to_c[r["legacy_dhb_code"].strip()] = cid
            pop_k[cid] = float(r["resident_population_k"])
            catch_lab[cid] = C.LABS.index(r["regional_serology_lab"].strip())

    # 2. winter_surveillance_outlook_2027.xlsx
    wb = openpyxl.load_workbook(os.path.join(target_dir, F["outlook_xlsx"]), data_only=True)
    outlook = {}
    for row in list(wb["Catchment_Outlook_2027"].iter_rows(values_only=True))[1:]:
        cid = str(row[0]).strip()
        outlook[cid] = {
            "catchment_name": str(row[1]).strip(),
            "pop_k": float(row[2]),
            "swab_rate_2027": float(row[3]),
            "ww_mult_2027": float(row[4]),
            "sero_scale_2027": float(row[5]),
            "lab_name": str(row[6]).strip(),
        }
    thresh = {}
    for row in list(wb["Surveillance_Thresholds_2027"].iter_rows(values_only=True))[1:]:
        thresh[str(row[0]).strip()] = float(row[2])

    # 3. clinical_swab_register_2026.csv (FINAL only)
    plat_idx = {p: i for i, p in enumerate(C.PLATFORMS)}
    n_plat = {c: np.zeros(3, dtype=int) for c in C.CATCHMENTS}
    k_pos = {c: np.zeros(3, dtype=int) for c in C.CATCHMENTS}
    n_swab_final = 0
    n_swab_interim = 0
    n_swab_legacy = 0
    with open(os.path.join(target_dir, F["swabs"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["record_status"].strip() != "FINAL":
                n_swab_interim += 1
                continue
            n_swab_final += 1
            raw_c = r["catchment_code"].strip()
            c = code_to_c[raw_c]
            if raw_c != c:
                n_swab_legacy += 1
            pi = plat_idx[r["diagnostic_platform"].strip()]
            n_plat[c][pi] += 1
            k_pos[c][pi] += _flag(r["swab_result_positive"])

    s1_catch = {
        c: {
            "n_plat": n_plat[c],
            "k_pos": k_pos[c],
            "swab_rate_2027": outlook[c]["swab_rate_2027"],
        }
        for c in C.CATCHMENTS
    }

    # 4. tripartite_paired_swabs_2026.csv
    strata_map = {"STRATUM_LOW": 0, "STRATUM_MID": 1, "STRATUM_HIGH": 2}
    tri_counts = np.zeros((3, 8), dtype=float)
    n_tri = 0
    with open(os.path.join(target_dir, F["tripartite"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_tri += 1
            si = strata_map[r["prevalence_stratum"].strip()]
            y0 = _flag(r["fast_ag_positive"])
            y1 = _flag(r["multiplex_positive"])
            y2 = _flag(r["sentinel_pcr_positive"])
            tri_counts[si, y0 * 4 + y1 * 2 + y2] += 1.0

    # 5. wastewater_daily_surveillance_2026.csv (normalize copies/L -> copies/mL by /1000)
    ww_by_c = {c: {} for c in C.CATCHMENTS}
    n_ww_rows = 0
    n_ww_converted = 0
    with open(os.path.join(target_dir, F["wastewater"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_ww_rows += 1
            d = _parse_date(r["sample_date"])
            c = code_to_c[r["catchment_code"].strip()]
            conc = float(r["rna_concentration"])
            unit = r["rna_unit"].strip()
            if unit == "copies/L":
                conc /= 1000.0
                n_ww_converted += 1
            q_obs = float(r["inflow_mld"])
            q_dry = float(r["dry_weather_flow_mld"])
            ww_by_c[c][d] = (conc, q_obs, q_dry)

    s2_catch = {}
    for c in C.CATCHMENTS:
        dates_s = sorted(ww_by_c[c].keys())
        c_obs = np.array([ww_by_c[c][d][0] for d in dates_s], dtype=float)
        q_obs = np.array([ww_by_c[c][d][1] for d in dates_s], dtype=float)
        q_dry_arr = np.array([ww_by_c[c][d][2] for d in dates_s], dtype=float)
        s2_catch[c] = {
            "dates": dates_s,
            "c_obs": c_obs,
            "q_obs": q_obs,
            "q_dry": float(np.median(q_dry_arr)),
            "flow_ratio": q_obs / q_dry_arr,
            "ww_mult_2027": outlook[c]["ww_mult_2027"],
        }

    # 6. interlab_transfer_aliquots_2026.csv
    aliq_by_id = {}
    with open(os.path.join(target_dir, F["aliquots"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            aid = r["aliquot_id"].strip()
            l_i = C.LABS.index(r["regional_lab_id"].strip())
            if aid not in aliq_by_id:
                aliq_by_id[aid] = {"ref": float(r["national_ref_iu_ml"]), "obs": [0.0, 0.0, 0.0]}
            aliq_by_id[aid]["obs"][l_i] = float(r["lab_measured_iu_ml"])
    aids = sorted(aliq_by_id.keys())
    aliq_ref = np.array([aliq_by_id[a]["ref"] for a in aids], dtype=float)
    aliq_obs = np.array([[aliq_by_id[a]["obs"][l_i] for a in aids] for l_i in range(3)], dtype=float)

    # 7. serology_dbs_survey_2026.csv (FINAL only)
    sero_vals = {c: [] for c in C.CATCHMENTS}
    n_sero_final = 0
    n_sero_interim = 0
    with open(os.path.join(target_dir, F["serology"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["record_status"].strip() != "FINAL":
                n_sero_interim += 1
                continue
            n_sero_final += 1
            c = code_to_c[r["catchment_code"].strip()]
            sero_vals[c].append(float(r["igg_raw_od_iu_ml"]))

    s3_catch = {
        c: {
            "lab_idx": catch_lab[c],
            "y_lab": np.array(sero_vals[c], dtype=float),
            "sero_scale_2027": outlook[c]["sero_scale_2027"],
        }
        for c in C.CATCHMENTS
    }

    return {
        "tri_counts": tri_counts,
        "s1": s1_catch,
        "s2": s2_catch,
        "aliq_ref": aliq_ref,
        "aliq_obs": aliq_obs,
        "s3": s3_catch,
        "outlook": outlook,
        "thresh": thresh,
        "pack_stats": {
            "final_swab_rows": n_swab_final,
            "interim_swab_rows": n_swab_interim,
            "legacy_swab_rows": n_swab_legacy,
            "tripartite_rows": n_tri,
            "wastewater_rows": n_ww_rows,
            "wastewater_converted_rows": n_ww_converted,
            "aliquot_readings": len(aids) * 3,
            "aliquot_standards": len(aids),
            "final_serology_rows": n_sero_final,
            "interim_serology_rows": n_sero_interim,
            "total_pop_k": round(sum(pop_k.values()), 1),
        },
    }


def tier_label(val, lines=(60.0, 95.0)):
    if val >= lines[1]:
        return "Outbreak Alert"
    if val >= lines[0]:
        return "Elevated Watch"
    return "Baseline"


def run_from_pack(target_dir):
    data = load_pack(target_dir)
    assert abs(data["thresh"]["TIER_ALERT_MIN"] - C.TIER_LINES[1]) < 1e-6
    assert abs(data["thresh"]["TIER_WATCH_MIN"] - C.TIER_LINES[0]) < 1e-6
    assert abs(data["thresh"]["SERO_REF_CUTOFF_IU_ML"] - C.SERO_CUTOFF_REF) < 1e-6

    m_g, s1_par, f1_g = C.fit_s1_golden(data)
    w_g, s2_par, f2_g = C.fit_s2_golden(data)
    u_g, s3_par, f3_g = C.fit_s3_golden(data)
    gold_asm = C.assemble(m_g, w_g, u_g)

    s1_sc = C.fit_s1_shortcuts(data)
    s2_sc = C.fit_s2_shortcuts(data)
    s3_sc = C.fit_s3_shortcuts(data)

    # 20 estimand-faithful blind variants strictly from pack
    rng_v = np.random.default_rng(777)
    sub_al = np.sort(rng_v.choice(len(data["aliq_ref"]), size=30, replace=False))

    m_ps1, _, _ = C.fit_s1_golden(data, pseudo=0.5)
    m_ps2, _, _ = C.fit_s1_golden(data, pseudo=2.0)
    m_rg, _, _ = C.fit_s1_golden(data, use_mle_w=False)
    m_sub1, _, _ = C.fit_s1_golden(data, sub_strata=[0, 2])
    m_sub2, _, _ = C.fit_s1_golden(data, sub_strata=[1, 2])

    w_hub, _, _ = C.fit_s2_golden(data, loss="soft_l1")
    w_cau, _, _ = C.fit_s2_golden(data, loss="cauchy")
    w_r06, _, _ = C.fit_s2_golden(data, lam_reg=0.06)
    w_r45, _, _ = C.fit_s2_golden(data, lam_reg=0.45)
    w_d1, _, _ = C.fit_s2_golden(data, dil_mode="diff1")
    w_gam, _, _ = C.fit_s2_golden(data, kernel_family="gamma")
    w_fixk, _, _ = C.fit_s2_golden(data, smooth_k=False)
    w_pp, _, _ = C.fit_s2_golden(data, per_plant_dil=True)
    w_d1p, _, _ = C.fit_s2_golden(data, lam_reg=2.0, deconv_mode="d1")
    w_rl, _, _ = C.fit_s2_golden(data, deconv_mode="rl20")
    w_d2_d1, _, _ = C.fit_s2_golden(data, dil_mode="diff2", lam_reg=1.0, deconv_mode="d1")

    u_hub, _, _ = C.fit_s3_golden(data, loss="soft_l1")
    u_trm, _, _ = C.fit_s3_golden(data, robust_trim=0.08)
    u_kde, _, _ = C.fit_s3_golden(data, use_kde=True)
    u_sub, _, _ = C.fit_s3_golden(data, sub_aliq=sub_al)
    u_dem, _, _ = C.fit_s3_golden(data, reg_mode="deming")
    u_inv, _, _ = C.fit_s3_golden(data, reg_mode="inverse_ols")

    named_variants = [
        ("V01_S1_Dirichlet_05", C.assemble(m_ps1, w_g, u_g)),
        ("V02_S1_Dirichlet_20", C.assemble(m_ps2, w_g, u_g)),
        ("V03_S1_Weighted_RG", C.assemble(m_rg, w_g, u_g)),
        ("V04_S1_Strata_LowHigh", C.assemble(m_sub1, w_g, u_g)),
        ("V05_S1_Strata_MidHigh", C.assemble(m_sub2, w_g, u_g)),
        ("V06_S2_Huber_Dilution", C.assemble(m_g, w_hub, u_g)),
        ("V07_S2_Cauchy_Dilution", C.assemble(m_g, w_cau, u_g)),
        ("V08_S2_Tikhonov_Low", C.assemble(m_g, w_r06, u_g)),
        ("V09_S2_Tikhonov_High", C.assemble(m_g, w_r45, u_g)),
        ("V10_S2_FirstDiff_Dil", C.assemble(m_g, w_d1, u_g)),
        ("V11_S2_Gamma_Kernel", C.assemble(m_g, w_gam, u_g)),
        ("V12_S2_Fixed_Kernel", C.assemble(m_g, w_fixk, u_g)),
        ("V13_S3_Huber_Affine", C.assemble(m_g, w_g, u_hub)),
        ("V14_S3_Trimmed_Affine", C.assemble(m_g, w_g, u_trm)),
        ("V15_S3_Normal_CDF", C.assemble(m_g, w_g, u_kde)),
        ("V16_S3_Aliquot_Sub30", C.assemble(m_g, w_g, u_sub)),
        ("V17_S3_Deming_Orthog", C.assemble(m_g, w_g, u_dem)),
        ("V18_S3_Inverse_OLS", C.assemble(m_g, w_g, u_inv)),
        ("V19_Joint_RG_Diff1_Dem", C.assemble(m_rg, w_d1, u_dem)),
        ("V20_Joint_Sub_Gam_CDF", C.assemble(m_sub1, w_gam, u_kde)),
        ("V21_S2_PerPlant_Dil", C.assemble(m_g, w_pp, u_g)),
        ("V22_S2_D1_Smoother", C.assemble(m_g, w_d1p, u_g)),
        ("V23_S2_RL20_Deconv", C.assemble(m_g, w_rl, u_g)),
        ("V24_S2_Diff2_D1", C.assemble(m_g, w_d2_d1, u_g)),
        ("V25_Joint_MidH_RL20_Dem", C.assemble(m_sub2, w_rl, u_dem)),
    ]

    m_hur = s1_sc["pooled_plat"][0]
    w_hur = s2_sc["linear_flow"][0]
    u_hur = s3_sc["additive_shift"][0]

    lattice_asm = {
        "S1": C.assemble(m_hur, w_g, u_g),
        "S2": C.assemble(m_g, w_hur, u_g),
        "S3": C.assemble(m_g, w_g, u_hur),
        "S1+S2": C.assemble(m_hur, w_hur, u_g),
        "S1+S3": C.assemble(m_hur, w_g, u_hur),
        "S2+S3": C.assemble(m_g, w_hur, u_hur),
        "S1+S2+S3": C.assemble(m_hur, w_hur, u_hur),
    }

    direct_asm = C.assemble(s1_sc["direct"][0], s2_sc["direct"][0], s3_sc["direct"][0])
    rigorous_asm = lattice_asm["S1+S2+S3"]
    generous_asm = C.assemble(
        {c: 0.45 * m_g[c] + 0.55 * s1_sc["over"][0][c] for c in C.CATCHMENTS},
        {c: 0.45 * w_g[c] + 0.55 * s2_sc["over"][0][c] for c in C.CATCHMENTS},
        {c: 0.45 * u_g[c] + 0.55 * s3_sc["over"][0][c] for c in C.CATCHMENTS},
    )
    hedge_asm = C.assemble(
        {c: 0.35 * m_g[c] + 0.65 * s1_sc["direct"][0][c] for c in C.CATCHMENTS},
        {c: 0.35 * w_g[c] + 0.65 * s2_sc["direct"][0][c] for c in C.CATCHMENTS},
        {c: 0.35 * u_g[c] + 0.65 * s3_sc["direct"][0][c] for c in C.CATCHMENTS},
    )
    cutoff_asm = C.assemble(s1_sc["cutoff"][0], s2_sc["cutoff"][0], s3_sc["cutoff"][0])
    over_all_asm = C.assemble(s1_sc["over"][0], s2_sc["over"][0], s3_sc["over"][0])

    over = {
        "S1": C.assemble(s1_sc["over"][0], w_g, u_g),
        "S2": C.assemble(m_g, s2_sc["over"][0], u_g),
        "S3": C.assemble(m_g, w_g, s3_sc["over"][0]),
    }
    ofs = {
        "S1": lattice_asm["S1"],
        "S2": lattice_asm["S2"],
        "S3": lattice_asm["S3"],
    }

    def _fal(f1, f2, f3):
        return float((f1 / f1_g + f2 / f2_g + f3 / f3_g) / 3.0)

    falsification = {
        "golden": {"composite": 1.0, "f1_pp": f1_g, "f2_pct": f2_g, "f3_iu100": f3_g},
        "direct": {
            "composite": _fal(s1_sc["direct"][1], s2_sc["direct"][1], s3_sc["direct"][1]),
            "f1_pp": s1_sc["direct"][1], "f2_pct": s2_sc["direct"][1], "f3_iu100": s3_sc["direct"][1],
        },
        "rigorous": {
            "composite": _fal(s1_sc["pooled_plat"][1], s2_sc["linear_flow"][1], s3_sc["additive_shift"][1]),
            "f1_pp": s1_sc["pooled_plat"][1], "f2_pct": s2_sc["linear_flow"][1], "f3_iu100": s3_sc["additive_shift"][1],
        },
        "cutoff": {
            "composite": _fal(s1_sc["cutoff"][1], s2_sc["cutoff"][1], s3_sc["cutoff"][1]),
            "f1_pp": s1_sc["cutoff"][1], "f2_pct": s2_sc["cutoff"][1], "f3_iu100": s3_sc["cutoff"][1],
        },
        "over_all": {
            "composite": _fal(s1_sc["over"][1], s2_sc["over"][1], s3_sc["over"][1]),
            "f1_pp": s1_sc["over"][1], "f2_pct": s2_sc["over"][1], "f3_iu100": s3_sc["over"][1],
        },
    }

    m_pool = [m_g, m_ps1, m_ps2, m_rg, m_sub1, m_sub2]
    w_pool = [w_g, w_hub, w_cau, w_r06, w_r45, w_d1, w_gam, w_fixk, w_pp, w_d1p, w_rl, w_d2_d1]
    u_pool = [u_g, u_hub, u_trm, u_kde, u_sub, u_dem, u_inv]
    env_variants = [C.assemble(mm, ww, uu) for mm in m_pool for ww in w_pool for uu in u_pool]

    return {
        "data": data,
        "m_g": m_g, "w_g": w_g, "u_g": u_g,
        "s1_par": s1_par, "s2_par": s2_par, "s3_par": s3_par,
        "gold_asm": gold_asm,
        "direct_asm": direct_asm,
        "rigorous_asm": rigorous_asm,
        "generous_asm": generous_asm,
        "hedge_asm": hedge_asm,
        "cutoff_asm": cutoff_asm,
        "over_all_asm": over_all_asm,
        "lattice_asm": lattice_asm,
        "over": over,
        "ofs": ofs,
        "named_variants": named_variants,
        "env_variants": env_variants,
        "falsification": falsification,
    }
