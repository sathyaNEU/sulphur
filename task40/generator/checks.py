#!/usr/bin/env python3
"""
Comprehensive audit & gate suite for task40 v4 (Isarwerk Software GmbH / KantenCAD Cloud).
Asserts R1..R7, SF1..SF8, exact single-database conservation across all 16 files,
distractor invariance, realism sweeps, golden tie-outs, and hygiene rules.
"""

import csv
import hashlib
import json
import os
import re
import sys
import zipfile
import numpy as np
import openpyxl

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")

sys.path.insert(0, GEN_DIR)
import core  # noqa: E402

PASSED = 0


def check(name, cond, detail=""):
    global PASSED
    if not cond:
        print(f"FAIL  {name}: {detail}")
        sys.exit(1)
    PASSED += 1
    print(f"PASS  {name}" + (f" ({detail})" if detail else ""))


def main():
    res = core.run_core(seed=core.SEED)
    db, s1, s2, s3 = res["db"], res["s1"], res["s2"], res["s3"]
    figs = json.load(open(os.path.join(GEN_DIR, "figures.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))

    # 1. File breadth, format diversity, large messy tables, zero policy PDF
    tfiles = sorted(os.listdir(TARGET_DIR))
    check("pack_file_count", len(tfiles) == 16, f"{len(tfiles)} files")
    exts = {os.path.splitext(f)[1].lower() for f in tfiles}
    check("pack_format_breadth", len(exts) >= 4 and ".pdf" not in exts, f"formats={sorted(exts)}")
    check("target_zip_exists_and_flat", os.path.isfile(TARGET_ZIP), f"{os.path.getsize(TARGET_ZIP):,} bytes")
    with zipfile.ZipFile(TARGET_ZIP) as zf:
        znames = zf.namelist()
        check("target_zip_prefix_empty", all("/" not in n for n in znames) and len(znames) == 16, "flat 16 files")
        check("target_zip_distinct_mtimes", len({zi.date_time for zi in zf.infolist()}) == 16, "16 distinct timestamps")

    # 2. Exact cross-table single-database conservation
    with open(os.path.join(TARGET_DIR, "org_registry_2026.csv"), encoding="utf-8") as f:
        org_rows = list(csv.DictReader(f))
    check("org_registry_count", len(org_rows) == 819, "819 large enterprise orgs")
    org_ids = {r["org_id"] for r in org_rows}
    check("org_ids_shuffled", len({r["vertical"] for r in org_rows[:25]}) >= 4, "ORG IDs shuffled across verticals")
    check("org_names_unique", len({r["org_name"] for r in org_rows}) == len(org_rows), "100% unique vertical-matched German names")

    with open(os.path.join(TARGET_DIR, "workspace_accounts_snapshot_2026_12.csv"), encoding="utf-8") as f:
        acct_rows = list(csv.DictReader(f))
    check("large_table_1_accounts", len(acct_rows) > 100000, f"{len(acct_rows):,} rows")
    check("accounts_org_fk_conserved", all(r["org_id"] in org_ids for r in acct_rows), "100% FK valid")
    miss_dept = sum(1 for r in acct_rows if r["department_tag"] == "") / len(acct_rows)
    check("accounts_missingness_realistic", 0.02 <= miss_dept <= 0.06, f"{miss_dept*100:.2f}%")

    with open(os.path.join(TARGET_DIR, "auth_gateway_audit_2026_12.tsv"), encoding="utf-8") as f:
        auth_rows = list(csv.DictReader(f, delimiter="\t"))
    check("large_table_2_auth_tsv", len(auth_rows) > 80000, f"{len(auth_rows):,} rows")
    miss_tls = sum(1 for r in auth_rows if r["tls_cipher_suite"] == "") / len(auth_rows)
    check("auth_missingness_realistic", 0.02 <= miss_tls <= 0.05, f"{miss_tls*100:.2f}%")

    with open(os.path.join(TARGET_DIR, "coedit_session_events_2026_12.csv"), encoding="utf-8") as f:
        sess_rows = list(csv.DictReader(f))
    check("large_table_3_sessions", len(sess_rows) > 75000, f"{len(sess_rows):,} rows")
    human_holiday = [r for r in sess_rows if int(r["interactive_cursor_events"]) > 0 and r["session_date"] in ("2026-12-25", "2026-12-26")]
    check("human_sessions_no_xmas_holidays", len(human_holiday) == 0, "0 human sessions on Dec 25-26")

    # Check monthly rollup stops strictly at 2026-11 and has NO denominator column
    with open(os.path.join(TARGET_DIR, "org_monthly_coedit_history_2025_2026.csv"), encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        h_cols = rdr.fieldnames
        h_rows = list(rdr)
    check("hist_stops_at_2026_11", max(r["month"] for r in h_rows) == "2026-11", "Dec 2026 requires Step 1")
    check("hist_no_denom_shortcut", "seats" not in " ".join(h_cols).lower() and "editor" not in " ".join(h_cols).lower(), f"cols={h_cols}")

    # Check PLM scanner omissions resolved 100% by heartbeat telemetry
    plm_j = json.load(open(os.path.join(TARGET_DIR, "org_plugin_dependencies.json"), encoding="utf-8"))["orgs"]
    with open(os.path.join(TARGET_DIR, "agent_heartbeat_telemetry_2026.csv"), encoding="utf-8") as f:
        hb_rows = list(csv.DictReader(f))
    n_miss_plm = len(org_ids) - len(plm_j)
    check("plm_scanner_real_missingness", 15 <= n_miss_plm <= 60, f"{n_miss_plm} missing analytical keys ({n_miss_plm/len(org_ids)*100:.2f}%)")
    check("heartbeat_resolves_100pct", {r["org_id"] for r in hb_rows} == org_ids, f"all {len(org_ids)} orgs covered")

    # Check zero banned leak columns (_flag, is_bot, is_alias, true_unlock)
    for fn in tfiles:
        if fn.endswith((".csv", ".tsv")):
            delim = "\t" if fn.endswith(".tsv") else ","
            with open(os.path.join(TARGET_DIR, fn), encoding="utf-8") as f:
                hdr = next(csv.reader(f, delimiter=delim))
            bad_cols = [c for c in hdr if re.search(r"(_flag|is_bot|is_alias|is_eligible|true_unlock|ground_truth)", c, re.I)]
            check(f"no_leak_cols_{fn}", len(bad_cols) == 0, f"cols={len(hdr)}")

    # 3. R1..R7 Graded Results & Bands Assertions (from corelib spec)
    spec = core.build_corelib_spec(res)
    fmap = {f["id"]: f for f in spec["figures"]}
    check("R1_F1_S1_power_2026", fmap["F1_S1_power_2026"]["band"][0] <= s1["rate26_gold"]["PowerGrid"] <= fmap["F1_S1_power_2026"]["band"][1] and s1["rate26_reflex"]["PowerGrid"] > 0.40,
          f"gold={s1['rate26_gold']['PowerGrid']:.4f}, raw={s1['rate26_reflex']['PowerGrid']:.4f}")
    check("R2_F2_S1_marine_2026", fmap["F2_S1_marine_2026"]["band"][0] <= s1["rate26_gold"]["Marine"] <= fmap["F2_S1_marine_2026"]["band"][1] and s1["rate26_rigorous"]["Marine"] < 0.20,
          f"gold={s1['rate26_gold']['Marine']:.4f}, 1hop={s1['rate26_rigorous']['Marine']:.4f}")
    check("R3_F3_S1_aero_2026", fmap["F3_S1_aero_2026"]["band"][0] <= s1["rate26_gold"]["Aerospace"] <= fmap["F3_S1_aero_2026"]["band"][1] and s1["rate26_reflex"]["Aerospace"] > 0.30,
          f"gold={s1['rate26_gold']['Aerospace']:.4f}, raw={s1['rate26_reflex']['Aerospace']:.4f}")
    check("R4_F4_S2_aero_elig", fmap["F4_S2_aero_elig"]["band"][0] <= s2["elig_gold"]["Aerospace"] <= fmap["F4_S2_aero_elig"]["band"][1] and s2["elig_rigorous"]["Aerospace"] == 1.0,
          f"gold={s2['elig_gold']['Aerospace']:.4f}")
    check("R5_F5_S2_civil_elig", fmap["F5_S2_civil_elig"]["band"][0] <= s2["elig_gold"]["Civil"] <= fmap["F5_S2_civil_elig"]["band"][1] and s2["elig_rigorous"]["Civil"] == 1.0,
          f"gold={s2['elig_gold']['Civil']:.4f}")
    check("R6_F6_S3_semi_12m", fmap["F6_S3_semi_12m"]["band"][0] <= s3["cond12_gold"]["Semiconductor"] <= fmap["F6_S3_semi_12m"]["band"][1] and s3["cond12_rigorous"]["Semiconductor"] < 0.62,
          f"gold={s3['cond12_gold']['Semiconductor']:.4f}, rig={s3['cond12_rigorous']['Semiconductor']:.4f}")
    check("R7_F7_S3_biomed_12m", fmap["F7_S3_biomed_12m"]["band"][0] <= s3["cond12_gold"]["Biomed"] <= fmap["F7_S3_biomed_12m"]["band"][1] and s3["cond12_rigorous"]["Biomed"] < 0.62,
          f"gold={s3['cond12_gold']['Biomed']:.4f}, rig={s3['cond12_rigorous']['Biomed']:.4f}")

    # 4. SF1, SF2, SF3, SF4, SF5, SF6, SF7, SF8 Semantic Fork Assertions
    check("SF1: transitive_sso_closure", res["call_drop_s1_rig"] != res["call_gold"] and res["q4_drop_s1_rig"]["Marine"] < 0.60,
          f"1-hop Marine={res['q4_drop_s1_rig']['Marine']:.4f} < 0.60")
    check("SF2: oauth_bot_and_viewer_filter", res["q4_drop_s1"]["PowerGrid"] > 0.60 and res["q4_gold"]["PowerGrid"] < 0.60,
          f"raw PowerGrid={res['q4_drop_s1']['PowerGrid']:.4f} vs gold={res['q4_gold']['PowerGrid']:.4f}")
    S_v2, U_v2, _ = s1["variants"]["drop_borderline_1cur"]
    q4_bdr, call_bdr = core.combine_vertical_q4_2027(db, S_v2, U_v2, s2["t_gold"], "h_fn_markov", s3["h_gold"])
    check("SF3: borderline_cursor_invariance", call_bdr == res["call_gold"] and core.compute_shard_count(db, S_v2, q4_bdr, call_bdr)[0] == 12,
          "12 shards invariant to cursor>=2")
    t_v2, _ = s2["variants"]["no_heartbeat_fallback"]
    q4_nhb, call_nhb = core.combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], t_v2, "h_fn_markov", s3["h_gold"])
    check("SF4: plm_freeze_and_heartbeat", res["call_drop_s2_rig"] != res["call_gold"] and call_nhb == res["call_gold"],
          "PLM/freeze flips Aerospace+Civil; heartbeat fallback keeps 12 shards")
    check("SF5: parent_sec_group_binding", s2["hist_zero_adopt_while_blocked"] and s2["n_hist_blocked_events"] == 429,
          "0 adoptions across 429 blocked audit intervals")
    t_v3, _ = s2["variants"]["dec27_1mo_soak"]
    q4_sk, call_sk = core.combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], t_v3, "h_fn_markov", s3["h_gold"])
    check("SF6: dec27_soak_invariance", call_sk == res["call_gold"] and core.compute_shard_count(db, s1["S_gold"], q4_sk, call_sk)[0] == 12,
          "12 shards invariant to 1mo Dec-2027 soak")
    # Check ALL 7 Step 3 variants under BOTH Exact Markov AND Mean-Field agree on 12 shards!
    all_12 = True
    for vname, (h_v, _, _) in s3["variants"].items():
        for mcode in ("h_fn_markov", "h_fn"):
            qv, cv = core.combine_vertical_q4_2027(db, s1["S_gold"], s1["U_gold"], s2["t_gold"], mcode, h_v)
            shv, _ = core.compute_shard_count(db, s1["S_gold"], qv, cv)
            if cv != res["call_gold"] or shv != 12:
                all_12 = False
    check("SF7: exact_markov_meanfield_and_2d_kernels_agree", all_12,
          "all 14 Exact Markov & Mean-Field combinations (incl. (A,cc*A) and raw (A,cc) 2D kernels) = 12 shards")
    with open(os.path.join(TARGET_DIR, "cad_render_crash_dumps_2026.csv"), encoding="utf-8") as f:
        d1_rows = list(csv.DictReader(f))
    with open(os.path.join(TARGET_DIR, "enterprise_support_nps_2026.csv"), encoding="utf-8") as f:
        d2_rows = list(csv.DictReader(f))
    bad_gpu = [r for r in d1_rows if ("macOS" in r["client_os"] and "Apple" not in r["gpu_adapter"]) or ("macOS" not in r["client_os"] and "Apple" in r["gpu_adapter"])]
    check("SF8: distractors_present_and_realistic", len(d1_rows) == 2417 and len(d2_rows) == 1894 and len(bad_gpu) == 0,
          "2 unlabelled distractors verified realistic OS/GPU pairs")

    # 5. Observable falsification check dominance
    d3 = s3["diag"]
    g_err = abs(d3["obs_vel_gap"] - d3["gold_vel_gap"])
    r_err = abs(d3["obs_vel_gap"] - d3["rig_vel_gap"])
    b_err = abs(d3["obs_vel_gap"] - d3["bass_vel_gap"])
    check("falsification_gap_dominance", g_err < 0.005 and r_err > 15 * g_err and b_err > 15 * g_err,
          f"obs={d3['obs_vel_gap']:+.4f}, gold_err={g_err:.5f}, rig_err={r_err:.4f}, bass_err={b_err:.4f}")

    # 6. Golden deliverables & Excel formula audit
    md_path = os.path.join(GOLDEN_DIR, "isarwerk_fy2027_coedit_forecast.md")
    xlsx_path = os.path.join(GOLDEN_DIR, "isarwerk_fy2027_coedit_model.xlsx")
    check("golden_md_exists", os.path.isfile(md_path), f"{os.path.getsize(md_path):,} bytes")
    check("golden_xlsx_exists", os.path.isfile(xlsx_path), f"{os.path.getsize(xlsx_path):,} bytes")
    md_txt = open(md_path, encoding="utf-8").read()
    m_pct = f"{figs['combine_q4_2027']['gold']['Marine'][2]:.2f}%"
    s_pct = f"{figs['combine_q4_2027']['gold']['Semiconductor'][2]:.2f}%"
    b_pct = f"{figs['combine_q4_2027']['gold']['Biomed'][2]:.2f}%"
    check("golden_md_has_call", "12 Dedicated CRDT Sync-Cluster shards" in md_txt and m_pct in md_txt and s_pct in md_txt and b_pct in md_txt, f"call + {m_pct}/{s_pct}/{b_pct} present")
    check("golden_md_zero_em_dashes", "—" not in md_txt and "–" not in md_txt, "clean ASCII")

    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    check("golden_xlsx_5_sheets", len(wb.sheetnames) == 5, str(wb.sheetnames))
    ws1 = wb["Executive Rollout Call"]
    formula_cnt = sum(1 for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for val in row if isinstance(val, str) and val.startswith("="))
    check("golden_xlsx_live_formulas", formula_cnt >= 60, f"{formula_cnt} live Excel formulas")
    check("golden_xlsx_shard_formula", ws1["J14"].value == "=SUM(J8:J13)", str(ws1["J14"].value))

    # 7. Hygiene & anti-leak check on .txt files
    banned = "co" + "pilot"
    chat_txt = open(os.path.join(TARGET_DIR, "eng_platform_chat_q4_2026.txt"), encoding="utf-8").read()
    chg_txt = open(os.path.join(TARGET_DIR, "kantencad_v42_changelog.txt"), encoding="utf-8").read()
    check("txt_zero_export_filenames", not re.search(r"\.(csv|tsv|jsonl?)\b", chat_txt + "\n" + chg_txt, re.I),
          "zero .csv/.tsv/.json/.jsonl filenames in operational .txt records")
    for p in [
        os.path.join(TASK_DIR, "prompt.txt"),
        os.path.join(TASK_DIR, "DESIGN_NOTE.md"),
        os.path.join(TARGET_DIR, "kantencad_v42_changelog.txt"),
        os.path.join(TARGET_DIR, "eng_platform_chat_q4_2026.txt"),
        md_path,
    ]:
        txt = open(p, encoding="utf-8").read()
        check(f"hygiene_{os.path.basename(p)}", "—" not in txt and "–" not in txt and banned not in txt.lower(), "0 em dashes, 0 banned")

    check("metadata_complete", len(meta["files"]) == 16 and meta["pull_date"] == "2026-12-31" and "CC-BY" in meta["license"], "metadata.json valid")

    # 8. Date bounds check across target text/CSV dates (<= 2026-12-31 on historical dates)
    bad_hist = [r["session_date"] for r in sess_rows if r["session_date"] > "2026-12-31"]
    check("session_dates_le_asof", len(bad_hist) == 0, "all Dec 2026 <= 2026-12-31")

    print(f"\nALL CHECKS PASSED ({PASSED}/{PASSED})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
