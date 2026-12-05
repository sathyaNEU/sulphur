"""Read-only analytical pipeline for ag_task2: parse ag_task2/target/ files from scratch
(crosswalk, active snapshot filtering, date parsing, linkage tables, payroll spells, macro outlook),
run blind estimators, 15 honest variants, shortcut routes, and native-unit 2026 falsification F1-F3.
"""
import csv
import os
import sys

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402
import pack as PK  # noqa: E402

SEC2I = {s: i for i, s in enumerate(C.SECTORS)}
DIST2I = {d: i for i, d in enumerate(C.DISTRICTS)}


def tier_label(val, lines=C.TIER_LINES):
    if val >= lines[1]:
        return "Expansion Grant Tier"
    if val >= lines[0]:
        return "Maintenance Grant Tier"
    return "Consolidation Grant Tier"


def load_pack(target_dir):
    F = PK.FILES

    # 1. Crosswalk
    c2d = {}
    with open(os.path.join(target_dir, F["xwalk"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["status"].strip() == "ACTIVE":
                d = r["district_id"].strip()
                c2d[d] = d
                c2d[r["legacy_district_code"].strip()] = d

    # 2. Macro outlook & 2027 new incorporations + grant tier thresholds
    wb_m = openpyxl.load_workbook(os.path.join(target_dir, F["macro_xlsx"]), data_only=True)
    new_2027 = {}
    macro_2027 = {}
    for row in list(wb_m["District_Outlook_2027"].iter_rows(values_only=True))[1:]:
        d = str(row[0]).strip()
        new_2027[d] = float(row[2])
        macro_2027[d] = float(row[3])
    tier_cfg = {}
    for row in list(wb_m["Grant_Tier_Thresholds"].iter_rows(values_only=True))[1:]:
        tier_cfg[str(row[0]).strip()] = float(row[2])

    # 3. Commercial Court Register (filter ACTIVE year-end snapshot, resolve legacy ST- codes)
    n_reg_age = {d: np.zeros(C.N_AGES, dtype=int) for d in C.DISTRICTS}
    n_reg_raw_all = {d: 0 for d in C.DISTRICTS}
    active_rows = 0
    superseded_rows = 0
    legacy_court_rows = 0
    total_court_rows = 0
    with open(os.path.join(target_dir, F["court"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            total_court_rows += 1
            raw_code = r["district_code"].strip()
            if raw_code.startswith("ST-"):
                legacy_court_rows += 1
            d = c2d[raw_code]
            n_reg_raw_all[d] += 1
            if r["record_status"].strip() != "ACTIVE":
                superseded_rows += 1
                continue
            active_rows += 1
            age = 2026 - int(r["incorporation_year"].strip())
            if 0 <= age < C.N_AGES:
                n_reg_age[d][age] += 1

    def _flag(v):
        return 1 if str(v).strip().upper() in ("1", "Y", "YES", "TRUE") else 0

    # 4. Area-frame physical canvass
    n_canv_samp = {d: np.zeros(C.N_AGES, dtype=int) for d in C.DISTRICTS}
    k_canv_found = {d: np.zeros(C.N_AGES, dtype=int) for d in C.DISTRICTS}
    canvass_rows = 0
    with open(os.path.join(target_dir, F["canvass"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            canvass_rows += 1
            d = c2d[r["district_id"].strip()]
            age = 2026 - int(r["incorporation_year"].strip())
            if 0 <= age < C.N_AGES:
                n_canv_samp[d][age] += 1
                k_canv_found[d][age] += _flag(r["physically_located_flag"])

    s1 = {}
    for d in C.DISTRICTS:
        s1[d] = {
            "n_reg_age": n_reg_age[d],
            "n_canv_samp": n_canv_samp[d],
            "k_canv_found": k_canv_found[d],
            "p_canv_obs": k_canv_found[d] / np.maximum(1, n_canv_samp[d]),
            "new_2027": new_2027[d],
        }

    # 5. Verified FB_NR duplicates (clerical conflict baseline & keyed duplicate count per district)
    n_keyed = {d: 0 for d in C.DISTRICTS}
    n_ver_tot = 0
    k_ver_conf = 0
    with open(os.path.join(target_dir, F["ver_fb"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n_ver_tot += 1
            d = c2d[r["district_id"].strip()]
            n_keyed[d] += 1
            k_ver_conf += _flag(r["bic_birth_conflict_flag"])

    # 6. Linkage candidate pairs + unlinked distinct pairs
    s2 = {}
    for d in C.DISTRICTS:
        s2[d] = {
            "n_keyed_dup": n_keyed[d],
            "strata": {
                "PARK": {"n_cand": 0, "k_cand_conf": 0, "fs_sum": 0.0, "n_unlk": 0, "k_unlk_conf": 0},
                "NON_PARK": {"n_cand": 0, "k_cand_conf": 0, "fs_sum": 0.0, "n_unlk": 0, "k_unlk_conf": 0},
            },
        }
    cand_rows = 0
    with open(os.path.join(target_dir, F["cand"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cand_rows += 1
            d = c2d[r["district_id"].strip()]
            st = r["industrial_park_zone"].strip()
            s = s2[d]["strata"][st]
            s["n_cand"] += 1
            s["k_cand_conf"] += _flag(r["bic_birth_conflict_flag"])
            s["fs_sum"] += float(r["linkage_score"])

    unlk_rows = 0
    with open(os.path.join(target_dir, F["unlk"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            unlk_rows += 1
            d = c2d[r["district_id"].strip()]
            st = r["industrial_park_zone"].strip()
            s = s2[d]["strata"][st]
            s["n_unlk"] += 1
            s["k_unlk_conf"] += _flag(r["bic_birth_conflict_flag"])

    for d in C.DISTRICTS:
        for st in ("PARK", "NON_PARK"):
            s = s2[d]["strata"][st]
            s["fs_indep_pi"] = s["fs_sum"] / max(1, s["n_cand"])

    # 7. Historical payroll spell transitions (2022-2025 -> target years 2023-2026)
    h_sec, h_rep, h_dur, h_mac, h_y, h_dist = [], [], [], [], [], []
    legacy_tr_rows = 0
    with open(os.path.join(target_dir, F["tr_hist"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            raw_d = r["district_code"].strip()
            if raw_d.startswith("ST-"):
                legacy_tr_rows += 1
            d = c2d[raw_d]
            h_dist.append(DIST2I[d])
            h_sec.append(SEC2I[r["sector_code"].strip()])
            h_rep.append(float(r["prior_reactivation_spells"]))
            h_dur.append(float(r["dormancy_quarters"]))
            h_mac.append(float(r["district_macro_demand_idx"]))
            h_y.append(float(_flag(r["reactivated_in_target_year"])))

    s3_hist = {
        "sec": np.array(h_sec, dtype=int),
        "rep": np.array(h_rep, dtype=float),
        "dur": np.array(h_dur, dtype=float),
        "mac": np.array(h_mac, dtype=float),
        "y": np.array(h_y, dtype=float),
        "dist": np.array(h_dist, dtype=int),
    }

    # 8. Year-end 2026 dormant payroll pool
    pool_buf = {d: {"sec": [], "rep": [], "dur": []} for d in C.DISTRICTS}
    dorm_rows = 0
    with open(os.path.join(target_dir, F["dorm26"]), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            dorm_rows += 1
            d = c2d[r["district_id"].strip()]
            pool_buf[d]["sec"].append(SEC2I[r["sector_code"].strip()])
            pool_buf[d]["rep"].append(float(r["prior_reactivation_spells"]))
            pool_buf[d]["dur"].append(float(r["dormancy_quarters"]))

    s3_pool = {}
    for d in C.DISTRICTS:
        n_p = len(pool_buf[d]["sec"])
        s3_pool[d] = {
            "sec": np.array(pool_buf[d]["sec"], dtype=int),
            "rep": np.array(pool_buf[d]["rep"], dtype=float),
            "dur": np.array(pool_buf[d]["dur"], dtype=float),
            "mac": np.full(n_p, macro_2027[d], dtype=float),
        }

    pack_stats = {
        "total_court_rows": total_court_rows,
        "active_court_rows": active_rows,
        "superseded_court_rows": superseded_rows,
        "legacy_court_rows": legacy_court_rows,
        "canvass_rows": canvass_rows,
        "candidate_pair_rows": cand_rows,
        "verified_fbnr_rows": n_ver_tot,
        "verified_fbnr_conflicts": k_ver_conf,
        "verified_typo_rate_pct": round(100.0 * k_ver_conf / max(1, n_ver_tot), 3),
        "unlinked_distinct_rows": unlk_rows,
        "historical_spell_rows": len(h_y),
        "legacy_spell_rows": legacy_tr_rows,
        "dormant_pool_rows": dorm_rows,
        "tier_lines": [tier_cfg["TIER_MAINTENANCE_MIN"], tier_cfg["TIER_EXPANSION_MIN"]],
    }

    return {
        "s1": s1,
        "s2": s2,
        "s2_ver": {"n_ver": n_ver_tot, "k_conf": k_ver_conf},
        "s3_hist": s3_hist,
        "s3_pool": s3_pool,
        "n_reg_raw_all": n_reg_raw_all,
        "new_2027": new_2027,
        "macro_2027": macro_2027,
        "pack_stats": pack_stats,
    }


def run_from_pack(target_dir):
    data = load_pack(target_dir)

    # Golden blind estimators
    n_g, s1_par, f1_g = C.fit_s1_golden(data)
    dup_g, s2_par, f2_g = C.fit_s2_golden(data)
    r_g, s3_par, f3_g = C.fit_s3_golden(data)
    gold_asm = C.assemble(n_g, dup_g, r_g)

    # Shortcuts
    s1_sc = C.fit_s1_shortcuts(data)
    s2_sc = C.fit_s2_shortcuts(data)
    s3_sc = C.fit_s3_shortcuts(data)

    # 20 honest-family blind variants (matching core.py, enclosing all competitive S1 x S2 x S3_GLM families!)
    rng_v = np.random.default_rng(888)
    sub_ages = np.sort(rng_v.choice(C.N_AGES, size=21, replace=False))
    sub_h = np.sort(rng_v.choice(len(data["s3_hist"]["y"]), size=int(0.85 * len(data["s3_hist"]["y"])), replace=False))

    n_huber, _, _ = C.fit_s1_golden(data, loss="soft_l1")
    n_ivw, _, _ = C.fit_s1_golden(data, form="ivw_nls")
    n_mle, _, _ = C.fit_s1_golden(data, form="binom_mle")
    n_pw3, _, _ = C.fit_s1_golden(data, form="pw3_mle")
    n_gomp, _, _ = C.fit_s1_golden(data, form="gompertz_mle")
    n_loglog, _, _ = C.fit_s1_golden(data, form="loglog_mle")
    n_anc0, _, _ = C.fit_s1_golden(data, form="anchor0_weibull")
    n_pava, _, _ = C.fit_s1_golden(data, form="pava_iso")
    n_exp, _, _ = C.fit_s1_golden(data, form="exp_mle")
    n_pgam, _, _ = C.fit_s1_golden(data, form="weibull_pool_gam")
    n_sub, _, _ = C.fit_s1_golden(data, sub_ages=sub_ages)

    dup_bayes, _, _ = C.fit_s2_golden(data, use_bayes=True)
    dup_sh03, _, _ = C.fit_s2_golden(data, shrink=0.03)
    dup_sh06, _, _ = C.fit_s2_golden(data, shrink=0.06)
    eps_emp = data["s2_ver"]["k_conf"] / data["s2_ver"]["n_ver"]
    dup_tlo, _, _ = C.fit_s2_golden(data, typo_override=max(0.01, eps_emp - 0.005))
    dup_thi, _, _ = C.fit_s2_golden(data, typo_override=eps_emp + 0.005)

    r_l2, _, _ = C.fit_s3_golden(data, reg_l2=5.0)
    r_sqrt, _, _ = C.fit_s3_golden(data, dur_form="sqrt")
    r_cll, _, _ = C.fit_s3_golden(data, link="cloglog")
    r_sub, _, _ = C.fit_s3_golden(data, sub_idx=sub_h)

    named_variants = [
        ("S1_soft_l1_weibull", C.assemble(n_huber, dup_g, r_g)),
        ("S1_ivw_nls_weibull", C.assemble(n_ivw, dup_g, r_g)),
        ("S1_binomial_mle_weibull", C.assemble(n_mle, dup_g, r_g)),
        ("S1_piecewise3_hazard_mle", C.assemble(n_pw3, dup_g, r_g)),
        ("S1_gompertz_mle", C.assemble(n_gomp, dup_g, r_g)),
        ("S1_loglogistic_mle", C.assemble(n_loglog, dup_g, r_g)),
        ("S1_age0_anchored_weibull", C.assemble(n_anc0, dup_g, r_g)),
        ("S1_pava_isotonic_survival", C.assemble(n_pava, dup_g, r_g)),
        ("S1_exponential_mle", C.assemble(n_exp, dup_g, r_g)),
        ("S1_weibull_pooled_gamma_mle", C.assemble(n_pgam, dup_g, r_g)),
        ("S1_age_subsample_85pct", C.assemble(n_sub, dup_g, r_g)),
        ("S2_jeffreys_bayes", C.assemble(n_g, dup_bayes, r_g)),
        ("S2_eb_shrink_3pct", C.assemble(n_g, dup_sh03, r_g)),
        ("S2_eb_shrink_6pct", C.assemble(n_g, dup_sh06, r_g)),
        ("S2_typo_minus_50bps", C.assemble(n_g, dup_tlo, r_g)),
        ("S2_typo_plus_50bps", C.assemble(n_g, dup_thi, r_g)),
        ("S3_l2_reg_logit", C.assemble(n_g, dup_g, r_l2)),
        ("S3_sqrt_duration", C.assemble(n_g, dup_g, r_sqrt)),
        ("S3_cloglog_link", C.assemble(n_g, dup_g, r_cll)),
        ("S3_spell_subsample_85pct", C.assemble(n_g, dup_g, r_sub)),
        ("Joint_pw3_typo_lo_l2", C.assemble(n_pw3, dup_tlo, r_l2)),
        ("Joint_loglog_typo_lo_cll", C.assemble(n_loglog, dup_tlo, r_cll)),
    ]

    # Lattice & run routes
    n_hur = s1_sc["pooled_vis"][0]
    dup_hur = s2_sc["fellegi_sunter"][0]
    r_hur = s3_sc["pooled_rate"][0]
    lattice_asm = {
        "S1": C.assemble(n_hur, dup_g, r_g),
        "S2": C.assemble(n_g, dup_hur, r_g),
        "S3": C.assemble(n_g, dup_g, r_hur),
        "S1+S2": C.assemble(n_hur, dup_hur, r_g),
        "S1+S3": C.assemble(n_hur, dup_g, r_hur),
        "S2+S3": C.assemble(n_g, dup_hur, r_hur),
        "S1+S2+S3": C.assemble(n_hur, dup_hur, r_hur),
    }

    direct_asm = C.assemble(s1_sc["canvass_hit"][0], s2_sc["direct"][0], s3_sc["direct"][0])
    raw_reg_asm = C.assemble(s1_sc["direct"][0], s2_sc["direct"][0], s3_sc["direct"][0])
    rigorous_asm = lattice_asm["S1+S2+S3"]
    over_all_asm = C.assemble(s1_sc["over"][0], s2_sc["over"][0], s3_sc["over"][0])

    # Quick pass (uncleaned superseded rows included in raw canvass scaling + deterministic dedup + zero reactivation)
    n_quick = {}
    for d in C.DISTRICTS:
        sd = data["s1"][d]
        hit = float(np.sum(sd["k_canv_found"]) / max(1, np.sum(sd["n_canv_samp"])))
        n_quick[d] = float(data["n_reg_raw_all"][d] * hit + sd["new_2027"])
    quick_asm = C.assemble(n_quick, s2_sc["direct"][0], s3_sc["direct"][0])

    n_gen = {d: 0.45 * n_g[d] + 0.55 * s1_sc["over"][0][d] for d in C.DISTRICTS}
    dup_gen = {d: 0.35 * dup_g[d] + 0.65 * s2_sc["over"][0][d] for d in C.DISTRICTS}
    r_gen = {d: 0.40 * r_g[d] + 0.60 * s3_sc["over"][0][d] for d in C.DISTRICTS}
    generous_asm = C.assemble(n_gen, dup_gen, r_gen)

    hedge_asm = C.assemble(
        {d: 0.35 * n_g[d] + 0.65 * s1_sc["canvass_hit"][0][d] for d in C.DISTRICTS},
        {d: 0.35 * dup_g[d] + 0.65 * s2_sc["direct"][0][d] for d in C.DISTRICTS},
        {d: 0.35 * r_g[d] + 0.65 * s3_sc["direct"][0][d] for d in C.DISTRICTS},
    )
    cutoff_asm = C.assemble(s1_sc["canvass_hit"][0], s2_sc["pooled_conflict"][0], s3_sc["cutoff_2q"][0])

    over = {
        "S1": C.assemble(s1_sc["over"][0], dup_g, r_g),
        "S2": C.assemble(n_g, s2_sc["over"][0], r_g),
        "S3": C.assemble(n_g, dup_g, s3_sc["over"][0]),
    }
    ofs = {
        "S1": C.assemble(s1_sc["pooled_vis"][0], dup_g, r_g),
        "S2": C.assemble(n_g, s2_sc["pooled_conflict"][0], r_g),
        "S3": C.assemble(n_g, dup_g, s3_sc["pooled_rate"][0]),
    }

    def _fal(f1, f2, f3):
        return float((f1 / f1_g + f2 / f2_g + f3 / f3_g) / 3.0)

    falsification = {
        "golden": {"f1_pp": f1_g, "f2_pp": f2_g, "f3_pp": f3_g, "composite": 1.0},
        "direct": {
            "f1_pp": s1_sc["canvass_hit"][1], "f2_pp": s2_sc["direct"][1], "f3_pp": s3_sc["direct"][1],
            "composite": _fal(s1_sc["canvass_hit"][1], s2_sc["direct"][1], s3_sc["direct"][1]),
        },
        "rigorous": {
            "f1_pp": s1_sc["pooled_vis"][1], "f2_pp": s2_sc["fellegi_sunter"][1], "f3_pp": s3_sc["pooled_rate"][1],
            "composite": _fal(s1_sc["pooled_vis"][1], s2_sc["fellegi_sunter"][1], s3_sc["pooled_rate"][1]),
        },
        "reflex": {
            "f1_pp": s1_sc["pooled_vis"][1], "f2_pp": s2_sc["fellegi_sunter"][1], "f3_pp": s3_sc["pooled_rate"][1],
            "composite": _fal(s1_sc["pooled_vis"][1], s2_sc["fellegi_sunter"][1], s3_sc["pooled_rate"][1]),
        },
        "cutoff": {
            "f1_pp": s1_sc["canvass_hit"][1], "f2_pp": s2_sc["pooled_conflict"][1], "f3_pp": s3_sc["cutoff_2q"][1],
            "composite": _fal(s1_sc["canvass_hit"][1], s2_sc["pooled_conflict"][1], s3_sc["cutoff_2q"][1]),
        },
        "over_all": {
            "f1_pp": s1_sc["over"][1], "f2_pp": s2_sc["over"][1], "f3_pp": s3_sc["over"][1],
            "composite": _fal(s1_sc["over"][1], s2_sc["over"][1], s3_sc["over"][1]),
        },
    }

    return {
        "data": data,
        "gold_asm": gold_asm,
        "n_g": n_g, "dup_g": dup_g, "r_g": r_g,
        "s1_par": s1_par, "s2_par": s2_par, "s3_par": s3_par,
        "named_variants": named_variants,
        "lattice_asm": lattice_asm,
        "direct_asm": direct_asm,
        "raw_reg_asm": raw_reg_asm,
        "rigorous_asm": rigorous_asm,
        "over_all_asm": over_all_asm,
        "quick_asm": quick_asm,
        "generous_asm": generous_asm,
        "hedge_asm": hedge_asm,
        "cutoff_asm": cutoff_asm,
        "over": over,
        "ofs": ofs,
        "falsification": falsification,
    }
