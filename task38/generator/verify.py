#!/usr/bin/env python3
"""verify.py: 100% independent zero-generator-import verifier for task38.
Reads ONLY task38/target.zip, task38/golden.zip, task38/submission.md, and
task38/generator/figures.json (for parity assertion) using pandas, scipy, numpy,
openpyxl, and pypdf on a completely independent code path (ZERO imports from
core.py, world.py, pack.py, docs.py, analysis.py, goldens.py, or writeup.py).

    python3 task38/generator/verify.py
"""
import io
import json
import math
import os
import re
import sys
import zipfile
import numpy as np
import pandas as pd
from openpyxl import load_workbook
from pypdf import PdfReader
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TZIP = os.path.join(TASK, "target.zip")
GZIP = os.path.join(TASK, "golden.zip")
SUB = os.path.join(TASK, "submission.md")
FIGS_PATH = os.path.join(HERE, "figures.json")

FAILS = []


def ok(label, cond, detail=""):
    tag = "PASS" if cond else "FAIL"
    print(f"{tag:4s}  {label:60s} {detail}")
    if not cond:
        FAILS.append((label, detail))


def parse_mixed_date(series):
    s = series.astype(str).str.strip()
    is_sw = s.str.contains(r"^\d{2}\.\d{2}\.\d{4}$", regex=True)
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    out.loc[is_sw] = pd.to_datetime(s.loc[is_sw], format="%d.%m.%Y")
    out.loc[~is_sw] = pd.to_datetime(s.loc[~is_sw], format="%Y-%m-%d")
    return out


def parse_mixed_ts(series):
    s = series.astype(str).str.strip()
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    non_empty = s != ""
    sw = non_empty & s.str.contains(r"^\d{2}\.\d{2}\.\d{4} ", regex=True)
    iso_t = non_empty & s.str.contains("T", regex=False)
    iso_sp = non_empty & (~sw) & (~iso_t)
    if sw.any():
        out.loc[sw] = pd.to_datetime(s.loc[sw], format="%d.%m.%Y %H:%M:%S")
    if iso_t.any():
        out.loc[iso_t] = pd.to_datetime(s.loc[iso_t], format="%Y-%m-%dT%H:%M:%S")
    if iso_sp.any():
        out.loc[iso_sp] = pd.to_datetime(s.loc[iso_sp], format="%Y-%m-%d %H:%M:%S")
    return out


def verify_step1(tz, suites_doc, figs):
    df_cnp = pd.read_csv(io.BytesIO(tz.read("cnp_merchant_monthly_2025_2027.csv")), dtype=str)
    df_cnp["record_id"] = df_cnp["record_id"].str.strip()
    df_cnp = df_cnp.drop_duplicates(subset=["record_id"], keep="first")
    df_cnp["account_status"] = df_cnp["account_status"].str.strip().str.upper()
    df_cnp = df_cnp[df_cnp["account_status"] == "ACTIVE_25_27"].copy()
    df_cnp["merchant_id"] = df_cnp["merchant_id"].str.strip()
    df_cnp["vertical_tier"] = df_cnp["vertical_tier"].str.strip().str.lower()
    df_cnp["dt"] = parse_mixed_date(df_cnp["month_date"])
    df_cnp["month_idx"] = (df_cnp["dt"].dt.year - 2025) * 12 + (df_cnp["dt"].dt.month - 1)
    df_cnp["quarter"] = df_cnp["dt"].dt.year.astype(str) + "Q" + (((df_cnp["dt"].dt.month - 1) // 3) + 1).astype(str)
    df_cnp["vol"] = df_cnp["gross_cnp_volume_chf"].astype(float)
    df_cnp["x"] = df_cnp["challenge_rate_pct"].astype(float)
    df_cnp["y"] = 1e4 * df_cnp["cnp_fraud_loss_chf"].astype(float) / df_cnp["vol"]

    ok("Step 1 clean CNP panel has 25,920 active merchant-months", len(df_cnp) == 25920, f"n={len(df_cnp)}")

    df_sch = pd.read_csv(io.BytesIO(tz.read("swiss_scheme_quarterly_telemetry.csv")), dtype=str)
    df_sch["vertical_tier"] = df_sch["vertical_tier"].str.strip().str.lower()
    df_sch["quarter"] = df_sch["quarter"].str.strip()
    df_sch["R"] = df_sch["market_3ds_challenge_rate_pct"].astype(float)

    df = df_cnp.merge(df_sch[["vertical_tier", "quarter", "R"]], on=["vertical_tier", "quarter"], how="left")
    ok("Step 1 benchmark join has 0 missing R values", df["R"].notna().all(), f"na={int(df['R'].isna().sum())}")

    df["u"] = df["x"] - df["R"]
    df["u_pos"] = np.maximum(0.0, df["u"])
    df["cross"] = (df["u"] >= 0.0).astype(float)

    wb_o = load_workbook(io.BytesIO(tz.read("limmat_commercial_outlook_2028.xlsx")), data_only=False)
    ws_cnp = wb_o["CNP_Volume_2028"]
    verts, vol28 = [], []
    for r_i in range(5, 17):
        verts.append(str(ws_cnp.cell(r_i, 1).value).strip().lower())
        vol28.append(float(ws_cnp.cell(r_i, 3).value))
    vol28 = np.array(vol28)
    r28_map = dict(zip(df_sch[df_sch["quarter"] == "2028_OUTLOOK"]["vertical_tier"],
                       df_sch[df_sch["quarter"] == "2028_OUTLOOK"]["R"]))
    r28 = np.array([r28_map[v] for v in verts])
    x_base = np.array([float(suites_doc["dec_2027_baseline"]["cnp_3ds2_challenge_rate_pct"][v]) for v in verts])

    # Independent within-merchant + month demeaning via pandas groupby
    def demean(col):
        g_m = df.groupby("merchant_id")[col].transform("mean")
        g_t = df.groupby("month_idx")[col].transform("mean")
        return (df[col] - g_m - g_t + df[col].mean()).to_numpy()

    y_d = demean("y")
    cols = [demean("x"), demean("u_pos")]
    for v in verts:
        col_nm = f"_c_{v}"
        df[col_nm] = ((df["vertical_tier"] == v).astype(float) * df["cross"])
        cols.append(demean(col_nm))
    X = np.column_stack(cols)
    coef, _, _, _ = np.linalg.lstsq(X, y_d, rcond=None)
    b_bel, b_abv, dv = float(coef[0]), float(coef[0] + coef[1]), -coef[2:]

    s1_out = {}
    for s in suites_doc["suites"]:
        sid = s["suite_id"]
        xn = np.array([float(s["cnp_target_3ds2_challenge_rate_pct"][v]) for v in verts])
        u0, u1 = x_base - r28, xn - r28
        y0 = b_bel * x_base + (b_abv - b_bel) * np.maximum(0.0, u0) - dv * (u0 >= 0.0)
        y1 = b_bel * xn + (b_abv - b_bel) * np.maximum(0.0, u1) - dv * (u1 >= 0.0)
        s1_out[sid] = float(np.sum(vol28 * 1e-4 * (y0 - y1)))

    max_err = max(abs(s1_out[m] - figs["suites"][m]["stream1_exact"]) for m in s1_out)
    ok("Step 1 independent TWFE matches figures.json (< 0.001 M)", max_err < 0.001, f"max_err={max_err:.6f}")

    # Independent F1 archive check
    df = df.sort_values(["merchant_id", "month_idx"])
    df["dx"] = df.groupby("merchant_id")["x"].diff()
    df["dy"] = df.groupby("merchant_id")["y"].diff()
    df["u_prev"] = df.groupby("merchant_id")["u"].shift(1)
    band = (df["dx"] >= 0.5) & (df["dx"] <= 1.5)
    c_m = band & (df["u_prev"] < 0.0) & (df["u"] >= 0.0)
    nc_m = band & ((df["u"] < 0.0) | (df["u_prev"] >= 0.0))
    f1_obs = float(df.loc[c_m, "dy"].mean() - df.loc[nc_m, "dy"].mean())
    ok("Step 1 independent F1 observed matches figures.json",
       abs(f1_obs - figs["falsification"]["f1_obs_bps"]) < 0.02,
       f"obs={f1_obs:.2f} vs {figs['falsification']['f1_obs_bps']:.2f}")
    return s1_out


def verify_step2(tz, suites_doc, figs):
    df_w = pd.read_csv(io.BytesIO(tz.read("instant_wire_alerts_2025_2027.csv")), dtype=str)
    df_w["alert_id"] = df_w["alert_id"].str.strip()
    df_w = df_w.drop_duplicates(subset=["alert_id"], keep="first").copy()
    df_w["ts_dt"] = parse_mixed_ts(df_w["tx_ts"])
    df_w["cor"] = df_w["corridor"].str.strip().str.lower()
    df_w["mod"] = df_w["trigger_module"].str.strip().str.upper()
    df_w["sc"] = df_w["trigger_score"].astype(float)
    df_w["amt"] = df_w["wire_amount_chf"].astype(float)
    df_w["frd"] = df_w["is_confirmed_fraud"].astype(int)
    df_w = df_w.sort_values(["ts_dt", "alert_id"]).reset_index(drop=True)

    df_r = pd.read_csv(io.BytesIO(tz.read("recall_settlement_log_2025_2027.csv")), dtype=str)
    df_r["case_id"] = df_r["case_id"].str.strip()
    df_r = df_r.drop_duplicates(subset=["case_id"], keep="first").copy()
    df_r["tx_dt"] = parse_mixed_ts(df_r["tx_ts"])
    df_r["st_dt"] = parse_mixed_ts(df_r["review_start_ts"])
    df_r["en_dt"] = parse_mixed_ts(df_r["review_end_ts"])
    df_r["cor"] = df_r["corridor"].str.strip().str.lower()
    df_r["amt"] = df_r["wire_amount_chf"].astype(float)
    df_r["frd"] = df_r["is_confirmed_fraud"].astype(int)
    df_r["rec"] = df_r["recovered_chf"].astype(float)
    df_r = df_r.sort_values(["tx_dt", "st_dt", "case_id"]).reset_index(drop=True)

    fifo_v = int((df_r["st_dt"].diff().dt.total_seconds().dropna() < -1e-6).sum())
    ok("Step 2 independent FIFO check = 0 violations", fifo_v == 0, f"n={len(df_r)}, viol={fifo_v}")

    df_r["svc_min"] = (df_r["en_dt"] - df_r["st_dt"]).dt.total_seconds() / 60.0
    df_r["del_min"] = (df_r["en_dt"] - df_r["tx_dt"]).dt.total_seconds() / 60.0

    # Fit 3-parameter logistic curve via scipy.optimize.least_squares (completely independent of grid search!)
    fr = df_r[df_r["frd"] == 1]
    d_arr = fr["del_min"].to_numpy()
    y_arr = (fr["rec"] / fr["amt"]).to_numpy()
    res = least_squares(
        lambda prm: prm[0] / (1.0 + np.exp(np.clip(prm[2] * (d_arr - prm[1]), -40.0, 40.0))) - y_arr,
        x0=[0.88, 22.0, 0.28],
        bounds=([0.5, 5.0, 0.05], [1.0, 60.0, 1.5]),
    )
    rmax, d50, kap = [float(z) for z in res.x]
    ok("Step 2 independent scipy logistic fit agrees with figures.json",
       abs(rmax - figs["step2"]["params"]["rmax_hat"]) < 0.005
       and abs(d50 - figs["step2"]["params"]["d50_hat_min"]) < 0.15
       and abs(kap - figs["step2"]["params"]["kappa_hat"]) < 0.01,
       f"scipy=({rmax:.3f}, {d50:.2f}, {kap:.3f})")

    # Read shift roster and build independent calendar FIFO replay
    df_ro = pd.read_csv(io.BytesIO(tz.read("desk_shift_roster_2028.csv")))
    ok("Step 2 shift roster has 168 hourly rows", len(df_ro) == 168, f"n={len(df_ro)}")

    epoch = pd.Timestamp("2025-01-01 00:00:00")
    t_all = (df_w["ts_dt"] - epoch).dt.total_seconds().to_numpy() / 60.0
    cor_order = ["api_crypto_bridge", "crossborder_trade", "domestic_treasury", "sme_supplier_fast"]
    pools = {c: df_r.loc[df_r["cor"] == c, "svc_min"].to_numpy() for c in cor_order}

    def next_on_duty(t_m, slot):
        if slot < 4:
            return t_m
        day = int(t_m // 1440.0)
        dow = (day + 2) % 7
        hod = (t_m - day * 1440.0) / 60.0
        if dow < 5:
            if 8.0 <= hod < 18.0:
                return t_m
            if hod < 8.0:
                return day * 1440.0 + 480.0
            nd = day + 1
            while ((nd + 2) % 7) >= 5:
                nd += 1
            return nd * 1440.0 + 480.0
        return (day + (7 - dow)) * 1440.0 + 480.0

    def fifo_replay(ts_v, sv_v):
        free = [0.0] * 8
        dels = np.empty(len(ts_v))
        for i in range(len(ts_v)):
            ta = float(ts_v[i])
            best_s, best_k = 1e18, 0
            for k in range(8):
                cand = ta if ta >= free[k] else free[k]
                st = next_on_duty(cand, k)
                if st < best_s:
                    best_s, best_k = st, k
            fin = best_s + float(sv_v[i])
            free[best_k] = fin
            dels[i] = fin - ta
        return dels

    rng = np.random.default_rng(int(figs["meta"]["mc_seed"]))
    s2_out = {}
    cor_arr = df_w["cor"].to_numpy()
    mod_arr = df_w["mod"].to_numpy()
    sc_arr = df_w["sc"].to_numpy()
    amt_arr = df_w["amt"].to_numpy()
    frd_arr = df_w["frd"].to_numpy()

    for s in suites_doc["suites"]:
        sid = s["suite_id"]
        cuts = s["instant_wire_trigger_cutoffs"]
        c_vec = np.array([float(cuts[m]) for m in mod_arr])
        mk = sc_arr >= c_vec
        ts_s, co_s, am_s, fr_s = t_all[mk], cor_arr[mk], amt_arr[mk], frd_arr[mk]
        draws = []
        for _ in range(3):
            sv = np.empty(len(ts_s))
            for cname in cor_order:
                cm = co_s == cname
                if cm.any():
                    sv[cm] = rng.choice(pools[cname], size=int(cm.sum()), replace=True)
            dl = fifo_replay(ts_s, sv)
            rec_f = rmax / (1.0 + np.exp(np.clip(kap * (dl - d50), -40.0, 40.0)))
            draws.append(float(np.sum(am_s[fr_s == 1] * rec_f[fr_s == 1])) / 3e6)
        s2_out[sid] = float(np.mean(draws))

    max_err = max(abs(s2_out[m] - figs["suites"][m]["stream2_exact"]) for m in s2_out)
    ok("Step 2 independent scipy+FIFO matches figures.json (< 0.05 M)", max_err < 0.05, f"max_err={max_err:.5f}")

    # Independent F2 observed baseline share
    f2_obs_pct = 100.0 * float(fr["rec"].sum() / fr["amt"].sum())
    ok("Step 2 independent F2 observed matches figures.json",
       abs(f2_obs_pct - figs["falsification"]["f2_obs_pct"]) < 0.02,
       f"obs={f2_obs_pct:.2f}% vs {figs['falsification']['f2_obs_pct']:.2f}%")
    return s2_out


def verify_step3(tz, suites_doc, figs):
    df_b = pd.read_csv(io.BytesIO(tz.read("portfolio_bustout_monthly_2025_2027.csv")), dtype=str)
    df_b["monthly_id"] = df_b["monthly_id"].str.strip()
    df_b = df_b.drop_duplicates(subset=["monthly_id"], keep="first").copy()
    df_b["sub_portfolio_id"] = df_b["sub_portfolio_id"].str.strip().str.lower()
    df_b["segment"] = df_b["segment"].str.strip().str.lower()
    df_b["dt"] = parse_mixed_date(df_b["month_date"])
    df_b["m_idx"] = (df_b["dt"].dt.year - 2025) * 12 + (df_b["dt"].dt.month - 1)
    df_b["stock"] = df_b["active_merchants"].astype(float)
    df_b["loss_k"] = df_b["bustout_loss_chf"].astype(float) / 1000.0

    df_l = pd.read_csv(io.BytesIO(tz.read("merchant_lifecycle_events_2025_2027.csv")), dtype=str, keep_default_na=False)
    df_l["lifecycle_id"] = df_l["lifecycle_id"].str.strip()
    df_l = df_l.drop_duplicates(subset=["lifecycle_id"], keep="first").copy()
    df_l["registry_status"] = df_l["registry_status"].str.strip().str.upper()
    df_l = df_l[df_l["registry_status"].isin(["ACTIVE_25_27", "CLOSED_25_27"])].copy()
    df_l["sub_portfolio_id"] = df_l["sub_portfolio_id"].str.strip().str.lower()
    df_l["o_dt"] = parse_mixed_ts(df_l["opened_ts"])
    df_l["c_dt"] = parse_mixed_ts(df_l["closed_ts"])

    cut0 = pd.Timestamp("2025-01-01")
    df_l["o_m"] = (df_l["o_dt"].dt.year - 2025) * 12 + (df_l["o_dt"].dt.month - 1)
    df_l["c_m"] = np.where(df_l["c_dt"].notna(), (df_l["c_dt"].dt.year - 2025) * 12 + (df_l["c_dt"].dt.month - 1), -999)

    opens = df_l[df_l["o_dt"] >= cut0].groupby(["sub_portfolio_id", "o_m"]).size().rename("opens").reset_index().rename(columns={"o_m": "m_idx"})
    closes = df_l[(df_l["c_dt"].notna()) & (df_l["c_dt"] >= cut0)].groupby(["sub_portfolio_id", "c_m"]).size().rename("closes").reset_index().rename(columns={"c_m": "m_idx"})

    df = df_b.merge(opens, on=["sub_portfolio_id", "m_idx"], how="left").merge(closes, on=["sub_portfolio_id", "m_idx"], how="left")
    df["opens"] = df["opens"].fillna(0.0)
    df["closes"] = df["closes"].fillna(0.0)

    # Verify exact stock closure independently
    s0 = df_l[(df_l["o_dt"] < cut0) & ((df_l["c_dt"].isna()) | (df_l["c_dt"] >= cut0))].groupby("sub_portfolio_id").size()
    max_cl_err = 0.0
    for sp, grp in df.sort_values("m_idx").groupby("sub_portfolio_id"):
        cur = float(s0.get(sp, 0))
        for _, row in grp.iterrows():
            mid = cur + 0.5 * (row["opens"] - row["closes"])
            max_cl_err = max(max_cl_err, abs(mid - row["stock"]))
            cur = cur + row["opens"] - row["closes"]
    ok("Step 3 independent lifecycle stock closure error = 0.0000", max_cl_err < 1e-9, f"err={max_cl_err:.6f}")

    wb_o = load_workbook(io.BytesIO(tz.read("limmat_commercial_outlook_2028.xlsx")), data_only=False)
    ws_bo = wb_o["BustOut_Outlook_2028"]
    seg_out = {}
    for r_i in range(5, 9):
        sg = str(ws_bo.cell(r_i, 1).value).strip().lower()
        seg_out[sg] = (
            float(ws_bo.cell(r_i, 3).value),
            float(ws_bo.cell(r_i, 4).value),
            float(ws_bo.cell(r_i, 5).value),
        )

    seg_loss = {}
    for sg, (s28, o28, c28) in seg_out.items():
        sub = df[df["segment"] == sg]
        X = sub[["stock", "opens", "closes"]].to_numpy()
        y = sub["loss_k"].to_numpy()
        b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        seg_loss[sg] = float((b[0] * s28 + b[1] * o28 + b[2] * c28) / 1000.0)

    s3_out = {}
    for s in suites_doc["suites"]:
        sid = s["suite_id"]
        cov = s["bustout_control_effectiveness"]
        s3_out[sid] = float(sum(float(cov[sg]) * seg_loss[sg] for sg in seg_out))

    max_err = max(abs(s3_out[m] - figs["suites"][m]["stream3_exact"]) for m in s3_out)
    ok("Step 3 independent OLS matches figures.json (< 0.001 M)", max_err < 0.001, f"max_err={max_err:.6f}")

    # Independent F3 observed churn gap
    df["net_f"] = (df["opens"] - df["closes"]).abs() / df["stock"]
    df["gr"] = (df["opens"] + df["closes"]) / df["stock"]
    df["l100"] = 100.0 * df["loss_k"] / df["stock"]
    fl = df[df["net_f"] <= 0.03]
    q75, q25 = fl["gr"].quantile(0.75), fl["gr"].quantile(0.25)
    f3_obs = float(fl.loc[fl["gr"] >= q75, "l100"].mean() - fl.loc[fl["gr"] <= q25, "l100"].mean())
    ok("Step 3 independent F3 observed matches figures.json",
       abs(f3_obs - figs["falsification"]["f3_obs_chf_k_per_100"]) < 0.02,
       f"obs={f3_obs:.2f} vs {figs['falsification']['f3_obs_chf_k_per_100']:.2f}")
    return s3_out


def verify_deliverables_and_pdf(tz, gz, figs):
    # Verify PDF mandate via pypdf directly from target.zip
    pdf_bytes = tz.read("limmat_board_risk_mandate_2028.pdf")
    txt_pdf = re.sub(r"\s+", " ", " ".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(pdf_bytes)).pages))
    ok("PDF positive control (org + mandate ID present)",
       "Limmat Merchant Clearing AG" in txt_pdf and "LMC-BRM-2028-03" in txt_pdf,
       f"chars={len(txt_pdf)}")
    ok("PDF pins as-of 31 December 2027, 2028 window, and CHF 8.5 million",
       "31 December 2027" in txt_pdf and "calendar year 2028" in txt_pdf and "CHF 8.5 million" in txt_pdf,
       "all 3 pinned")

    # Verify golden.zip CSV and XLSX
    g_names = sorted(gz.namelist())
    ok("golden.zip holds exact 2 deliverables",
       g_names == ["limmat_suite_backup_2028.xlsx", "limmat_suite_ranking_2028.csv"],
       str(g_names))

    df_g = pd.read_csv(io.BytesIO(gz.read("limmat_suite_ranking_2028.csv")))
    ok("Golden CSV ranks Suite F #1 and Suite J #2",
       len(df_g) == 10
       and df_g.iloc[0]["suite_id"] == "Suite F"
       and df_g.iloc[0]["recommendation"] == "Adopt"
       and df_g.iloc[1]["suite_id"] == "Suite J"
       and abs(float(df_g.iloc[0]["total_prevented_chf_m"]) - figs["suites"]["Suite F"]["total_chf_m"]) < 1e-6,
       f"#1={df_g.iloc[0]['suite_id']} ({df_g.iloc[0]['total_prevented_chf_m']:.2f} M)")

    wb_g = load_workbook(io.BytesIO(gz.read("limmat_suite_backup_2028.xlsx")), data_only=False)
    a1 = str(wb_g.active["A1"].value or "")
    ok("Golden XLSX opens on recommended Suite F call sentence",
       wb_g.sheetnames[0] == "Suite Recommendation" and a1.startswith("Adopt Suite F"),
       a1[:70])

    # Verify submission.md agrees with figures.json call & step figures
    sub = open(SUB, encoding="utf-8").read()
    ok("submission.md states Suite F call and exact step figures",
       "Adopt Suite F" in sub
       and f"{figs['suites']['Suite F']['stream1_cnp_chf_m']:.2f}" in sub
       and f"{figs['suites']['Suite F']['stream2_wire_chf_m']:.2f}" in sub
       and f"{figs['suites']['Suite F']['stream3_bustout_chf_m']:.2f}" in sub
       and "\u2014" not in sub,
       f"len={len(sub)}")


def main():
    figs = json.load(open(FIGS_PATH, encoding="utf-8"))
    with zipfile.ZipFile(TZIP) as tz, zipfile.ZipFile(GZIP) as gz:
        suites_doc = json.loads(tz.read("candidate_fraud_suites_2028.json").decode("utf-8"))
        s1 = verify_step1(tz, suites_doc, figs)
        s2 = verify_step2(tz, suites_doc, figs)
        s3 = verify_step3(tz, suites_doc, figs)
        tot = {m: s1[m] + s2[m] + s3[m] for m in s1}
        ranked = sorted(tot, key=lambda m: -tot[m])
        margin = tot[ranked[0]] - tot[ranked[1]]
        ok("Independent Combine selects Suite F ahead of Suite J",
           ranked[0] == "Suite F" and ranked[1] == "Suite J" and margin > 6.5,
           f"#1={ranked[0]} ({tot[ranked[0]]:.2f} M) vs #2={ranked[1]} ({tot[ranked[1]]:.2f} M), margin=+{margin:.2f} M")
        verify_deliverables_and_pdf(tz, gz, figs)

    print(f"\nINDEPENDENT VERIFIER: {0 if not FAILS else len(FAILS)} FAIL(s)")
    if FAILS:
        for lbl, dt_s in FAILS:
            print(f"  FAILED: {lbl} -> {dt_s}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
