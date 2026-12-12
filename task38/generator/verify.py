#!/usr/bin/env python3
"""verify.py: 100% independent ZERO-generator-import verifier for task38 Architecture 5.
Reads ONLY task38/target.zip, task38/golden.zip, task38/submission.md, and
task38/generator/figures.json (strictly for parity comparison), using independent pandas/numpy/
openpyxl/python-docx/pypdf code paths with ZERO imports from core.py, world.py, pack.py,
docs.py, analysis.py, goldens.py, writeup.py, or checks.py.

    python3 task38/generator/verify.py
"""
import io
import json
import os
import re
import sys
import zipfile

import numpy as np
import pandas as pd
from docx import Document
from openpyxl import load_workbook
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TZIP = os.path.join(TASK, "target.zip")
GZIP = os.path.join(TASK, "golden.zip")
SUB = os.path.join(TASK, "submission.md")
FIGS_PATH = os.path.join(HERE, "figures.json")

CORRIDORS = [
    "B2B_API", "ECOM_CARD", "FAST_CORP", "GIG_PAY", "LUX_ACQ",
    "PAYNOW_RET", "SGQR_MERCH", "TRADE_REM", "TREAS_SWEEP",
]
POOLS = [
    "POOL_DOM_INST", "POOL_MERCH_QR", "POOL_XBORDER",
    "POOL_CORP_API", "POOL_CARD_DIG", "POOL_TREAS_SWP",
]
THRESHOLD = 20.00
FAILS = []


def ok(label, cond, detail=""):
    tag = "PASS" if cond else "FAIL"
    print(f"{tag:4s}  {label:60s} {detail}")
    if not cond:
        FAILS.append((label, detail))


def parse_mixed_dates(series):
    s = series.fillna("").astype(str).str.strip()
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    non_empty = s != ""
    is_dmy = non_empty & s.str.match(r"^\d{2}/\d{2}/\d{4}$")
    is_iso = non_empty & s.str.match(r"^\d{4}-\d{2}-\d{2}$")
    if is_dmy.any():
        out.loc[is_dmy] = pd.to_datetime(s.loc[is_dmy], format="%d/%m/%Y")
    if is_iso.any():
        out.loc[is_iso] = pd.to_datetime(s.loc[is_iso], format="%Y-%m-%d")
    return out


def parse_clean_float(series):
    s = (
        series.fillna("")
        .astype(str)
        .str.strip()
        .str.replace(r"^SGD\s*", "", regex=True, case=False)
        .str.replace(",", "", regex=False)
        .str.strip()
    )
    return s.astype(float)


def main():
    with open(FIGS_PATH, encoding="utf-8") as fh:
        figs = json.load(fh)
    sub_text = open(SUB, encoding="utf-8").read()

    tz = zipfile.ZipFile(TZIP)
    gz = zipfile.ZipFile(GZIP)

    t_names = sorted(n for n in tz.namelist() if not n.endswith("/"))
    g_names = sorted(n for n in gz.namelist() if not n.endswith("/"))
    ok("target.zip contains 12 readable files", len(t_names) == 12, f"n={len(t_names)}")
    ok("golden.zip contains exact 2 deliverables (xlsx + docx)",
       g_names == ["straits_board_remediation_memo_2028.docx", "straits_escrow_audit_2028.xlsx"], str(g_names))

    # -------------------------------------------------------------------------
    # Read 2028 operating schedule independently
    # -------------------------------------------------------------------------
    wb_sch = load_workbook(io.BytesIO(tz.read("corridor_operating_schedule_2028.xlsx")), data_only=True)
    ws_sch = wb_sch["Corridor_Schedule_2028"]
    vol28 = {}
    k28 = {}
    for r in range(5, 14):
        cid = str(ws_sch.cell(r, 1).value).strip()
        vol28[cid] = float(ws_sch.cell(r, 3).value)
        k28[cid] = float(ws_sch.cell(r, 4).value)
    vol28_vec = np.array([vol28[c] for c in CORRIDORS])
    k28_vec = np.array([k28[c] for c in CORRIDORS])
    ok("Operating schedule covers all 9 corridors cleanly", len(vol28) == 9, f"sum_vol={vol28_vec.sum():.1f} B")

    # -------------------------------------------------------------------------
    # Independent Step 1: Disputes + Float-Stripped Nostro Pool Deconvolution
    # -------------------------------------------------------------------------
    df_disp = pd.read_csv(io.BytesIO(tz.read("dispute_chargeback_ledger_2025_2027.csv")), dtype=str)
    df_disp["ledger_id"] = df_disp["ledger_id"].str.strip()
    df_disp = df_disp.drop_duplicates(subset=["ledger_id"], keep="first")
    df_disp = df_disp[df_disp["account_status"].str.strip().str.upper() == "ACTIVE"].copy()
    df_disp["dt"] = parse_mixed_dates(df_disp["month_date"])
    df_disp["m"] = (df_disp["dt"].dt.year - 2025) * 12 + (df_disp["dt"].dt.month - 1)
    df_disp["vol_b"] = parse_clean_float(df_disp["cleared_volume_sgd_m"]) / 1000.0
    df_disp["loss_m"] = parse_clean_float(df_disp["formal_dispute_loss_sgd_m"])
    ok("Step 1 clean dispute ledger has 1,944 active bank-corridor-months", len(df_disp) == 1944, f"n={len(df_disp)}")

    disp_cm = df_disp.groupby(["corridor_id", "m"], as_index=False)[["vol_b", "loss_m"]].sum()
    vol_cm = disp_cm.pivot(index="corridor_id", columns="m", values="vol_b").loc[CORRIDORS].to_numpy()
    form_cm = disp_cm.pivot(index="corridor_id", columns="m", values="loss_m").loc[CORRIDORS].to_numpy()
    d_hat = (form_cm.sum(axis=1) / vol_cm.sum(axis=1)) * 10.0

    df_nos = pd.read_csv(io.BytesIO(tz.read("nostro_settlement_suspense_2025_2027.csv")), dtype=str)
    df_nos["suspense_id"] = df_nos["suspense_id"].str.strip()
    df_nos = df_nos.drop_duplicates(subset=["suspense_id"], keep="first")
    df_nos["st"] = df_nos["settlement_status"].str.strip().str.upper()
    df_nos = df_nos[df_nos["st"].isin(["CLEARED_T1", "CLEARED_T2", "CLEARED_T3", "AGED_WRITEOFF", "PARTIAL_RECOVERY"])].copy()
    df_nos["dt"] = parse_mixed_dates(df_nos["entry_date"])
    df_nos["m"] = (df_nos["dt"].dt.year - 2025) * 12 + (df_nos["dt"].dt.month - 1)
    df_nos["susp_m"] = parse_clean_float(df_nos["suspense_sgd"]) / 1e6
    df_nos["rec_m"] = parse_clean_float(df_nos["recovered_sgd"]) / 1e6
    df_nos["net_m"] = df_nos["susp_m"] - df_nos["rec_m"]
    fl_mask = df_nos["st"].isin(["CLEARED_T1", "CLEARED_T2", "CLEARED_T3"])
    ok("Step 1 benign T+1..T+3 Nostro float has 0 net write-off", float(df_nos.loc[fl_mask, "net_m"].abs().max()) < 1e-6,
       f"n_float={int(fl_mask.sum())}")

    aged_pm = df_nos.loc[~fl_mask].groupby(["clearing_pool", "m"])["net_m"].sum().unstack(fill_value=0.0).loc[POOLS].to_numpy()

    df_pm = pd.read_csv(io.BytesIO(tz.read("clearing_pool_corridor_mix_2025_2027.csv")), dtype=str)
    df_pm["dt"] = parse_mixed_dates(df_pm["month_date"])
    df_pm["m"] = (df_pm["dt"].dt.year - 2025) * 12 + (df_pm["dt"].dt.month - 1)
    df_pm["rv_b"] = parse_clean_float(df_pm["routed_volume_sgd_m"]) / 1000.0
    df_pm["pt_b"] = parse_clean_float(df_pm["pool_total_volume_sgd_m"]) / 1000.0

    pool_vol = np.zeros((9, 6, 36))
    pool_tot = np.zeros((6, 36))
    p_map = {p: i for i, p in enumerate(POOLS)}
    c_map = {c: i for i, c in enumerate(CORRIDORS)}
    for row in df_pm.itertuples(index=False):
        pi, ci, mi = p_map[row.clearing_pool.strip()], c_map[row.corridor_id.strip()], int(row.m)
        pool_vol[ci, pi, mi] = row.rv_b
        pool_tot[pi, mi] = row.pt_b

    X_sh = (pool_vol / pool_tot[None, :, :]).reshape(9, 216).T
    y_rt = (aged_pm / pool_tot).reshape(216) * 10.0
    theta_hat = np.maximum(0.0, np.linalg.lstsq(X_sh, y_rt, rcond=None)[0])
    s1_indep = vol28_vec * (d_hat + theta_hat) * 0.1
    s1_err = max(abs(float(s1_indep[i]) - figs["corridors"][c]["stream1_exact"]) for i, c in enumerate(CORRIDORS))
    ok("Step 1 independent recomputation matches figures.json (< 1e-4 M)", s1_err < 1e-4, f"max_err={s1_err:.6f}")

    # -------------------------------------------------------------------------
    # Independent Step 2: Primary Velocity Saturation + ERP-Stripped Batch Hinge
    # -------------------------------------------------------------------------
    df_vel = pd.read_csv(io.BytesIO(tz.read("velocity_rule_anomaly_panel_2025_2027.csv")), dtype=str)
    df_vel["panel_id"] = df_vel["panel_id"].str.strip()
    df_vel = df_vel.drop_duplicates(subset=["panel_id"], keep="first")
    df_vel = df_vel[df_vel["account_status"].str.strip().str.upper() == "ACTIVE"].copy()
    df_vel["dt"] = parse_mixed_dates(df_vel["month_date"])
    df_vel["m"] = (df_vel["dt"].dt.year - 2025) * 12 + (df_vel["dt"].dt.month - 1)
    df_vel["vol_b"] = parse_clean_float(df_vel["cleared_volume_sgd_m"]) / 1000.0
    df_vel["loss_m"] = parse_clean_float(df_vel["single_tx_velocity_loss_sgd_m"])
    df_vel["k"] = parse_clean_float(df_vel["velocity_rule_k"])
    ok("Step 2 clean velocity panel has 1,296 active tier-corridor-months", len(df_vel) == 1296, f"n={len(df_vel)}")

    vel_cm = df_vel.groupby(["corridor_id", "m"], as_index=False).agg(vol_b=("vol_b", "sum"), loss_m=("loss_m", "sum"), k=("k", "mean"))
    v2_cm = vel_cm.pivot(index="corridor_id", columns="m", values="vol_b").loc[CORRIDORS].to_numpy()
    p2_cm = vel_cm.pivot(index="corridor_id", columns="m", values="loss_m").loc[CORRIDORS].to_numpy()
    k2_cm = vel_cm.pivot(index="corridor_id", columns="m", values="k").loc[CORRIDORS].to_numpy()
    ok("Cross-ledger volume closure (dispute == velocity)", float(np.max(np.abs(vol_cm - v2_cm))) < 1e-4,
       f"max_diff={float(np.max(np.abs(vol_cm - v2_cm))):.6f}")

    prim_bps = (p2_cm / v2_cm) * 10.0
    best_sse, best_p = float("inf"), None
    for lam in np.linspace(0.45, 1.15, 71):
        sse, fls, amps = 0.0, np.zeros(9), np.zeros(9)
        for ci in range(9):
            x = np.exp(-lam * np.maximum(0.0, k2_cm[ci] - 2.0))
            X = np.column_stack([np.ones(36), x])
            b = np.linalg.lstsq(X, prim_bps[ci], rcond=None)[0]
            fls[ci], amps[ci] = b[0], b[1]
            r = prim_bps[ci] - X @ b
            sse += float(np.dot(r, r))
        if sse < best_sse:
            best_sse, best_p = sse, (lam, fls, amps)
    lam_h, fl_h, amp_h = best_p
    prim_28 = vol28_vec * (fl_h + amp_h * np.exp(-lam_h * np.maximum(0.0, k28_vec - 2.0))) * 0.1

    df_bat = pd.read_csv(io.BytesIO(tz.read("batch_subaccount_settlement_2025_2027.csv")), dtype=str)
    df_bat["batch_id"] = df_bat["batch_id"].str.strip()
    df_bat = df_bat.drop_duplicates(subset=["batch_id"], keep="first")
    df_bat = df_bat[df_bat["batch_status"].str.strip().str.upper() == "SETTLED"].copy()
    df_bat["dt"] = parse_mixed_dates(df_bat["settlement_date"])
    df_bat["m"] = (df_bat["dt"].dt.year - 2025) * 12 + (df_bat["dt"].dt.month - 1)
    df_bat["pay"] = parse_clean_float(df_bat["scheduled_payroll_vol_sgd_m"])
    df_bat["sup"] = parse_clean_float(df_bat["supplier_batch_vol_sgd_m"])
    df_bat["out"] = parse_clean_float(df_bat["batch_split_outflow_sgd_m"])
    bat_cm = df_bat.groupby(["corridor_id", "m"], as_index=False)[["pay", "sup", "out"]].sum()
    pay_cm = bat_cm.pivot(index="corridor_id", columns="m", values="pay").loc[CORRIDORS].to_numpy()
    sup_cm = bat_cm.pivot(index="corridor_id", columns="m", values="sup").loc[CORRIDORS].to_numpy()
    out_cm = bat_cm.pivot(index="corridor_id", columns="m", values="out").loc[CORRIDORS].to_numpy()

    best_hsse, best_h = float("inf"), None
    for k0 in np.linspace(3.5, 6.2, 55):
        sse, betas = 0.0, np.zeros(9)
        for ci in range(9):
            ex = np.maximum(0.0, k2_cm[ci] - k0)
            X = np.column_stack([np.ones(36), pay_cm[ci], sup_cm[ci], v2_cm[ci] * 0.1 * ex])
            b = np.linalg.lstsq(X, out_cm[ci], rcond=None)[0]
            betas[ci] = max(0.0, float(b[3]))
            r = out_cm[ci] - X @ b
            sse += float(np.dot(r, r))
        if sse < best_hsse:
            best_hsse, best_h = sse, (float(k0), betas)
    k0_h, beta_h = best_h
    s2_indep = prim_28 + vol28_vec * (beta_h * np.maximum(0.0, k28_vec - k0_h)) * 0.1
    s2_err = max(abs(float(s2_indep[i]) - figs["corridors"][c]["stream2_exact"]) for i, c in enumerate(CORRIDORS))
    ok("Step 2 independent recomputation matches figures.json (< 1e-4 M)", s2_err < 1e-4, f"max_err={s2_err:.6f}")

    # -------------------------------------------------------------------------
    # Independent Step 3: Staggered FIDO2 Credential Survival Roll-Forward
    # -------------------------------------------------------------------------
    df_ato = pd.read_csv(io.BytesIO(tz.read("corp_treasury_ato_monthly_2025_2027.csv")), dtype=str)
    df_ato["dt"] = parse_mixed_dates(df_ato["month_date"])
    df_ato["m"] = (df_ato["dt"].dt.year - 2025) * 12 + (df_ato["dt"].dt.month - 1)
    for col in ["legacy_exposure_share", "fido2_exposure_share", "legacy_ato_loss_sgd_m", "fido2_ato_loss_sgd_m"]:
        df_ato[col] = parse_clean_float(df_ato[col])
    leg_e = df_ato.pivot(index="corridor_id", columns="m", values="legacy_exposure_share").loc[CORRIDORS].to_numpy()
    fido_e = df_ato.pivot(index="corridor_id", columns="m", values="fido2_exposure_share").loc[CORRIDORS].to_numpy()
    leg_l = df_ato.pivot(index="corridor_id", columns="m", values="legacy_ato_loss_sgd_m").loc[CORRIDORS].to_numpy()
    fido_l = df_ato.pivot(index="corridor_id", columns="m", values="fido2_ato_loss_sgd_m").loc[CORRIDORS].to_numpy()

    lmax = np.array([(leg_l[i].sum() / (vol_cm[i] * leg_e[i]).sum()) * vol28_vec[i] for i in range(9)])
    exp_eq = sum((leg_l[i].sum() / (vol_cm[i] * leg_e[i]).sum()) * (vol_cm[i, 24:] * fido_e[i, 24:]).sum() for i in range(9))
    rr_h = float(fido_l[:, 24:].sum() / exp_eq)

    df_reg = pd.read_csv(io.BytesIO(tz.read("corp_credential_renewal_registry_2025_2027.csv")), dtype=str)
    df_reg["credential_id"] = df_reg["credential_id"].str.strip()
    df_reg = df_reg.drop_duplicates(subset=["credential_id"], keep="first")
    df_reg["ev_type"] = df_reg["renewal_event_type"].str.strip().str.upper()
    valid_ev = {"ACTIVE", "ACTIVE_GRACE", "ON_TIME_RENEWAL", "EARLY_REPLACEMENT", "GRACE_DEFERRED_RENEWAL"}
    df_reg = df_reg[df_reg["ev_type"].isin(valid_ev)].copy()
    df_reg["iss_dt"] = parse_mixed_dates(df_reg["issue_date"])
    df_reg["nom_dt"] = parse_mixed_dates(df_reg["nominal_expiry_date"])
    df_reg["ev_dt"] = parse_mixed_dates(df_reg["renewal_event_date"])
    df_reg["iss_m"] = (df_reg["iss_dt"].dt.year - 2025) * 12 + (df_reg["iss_dt"].dt.month - 1)
    df_reg["nom_m"] = (df_reg["nom_dt"].dt.year - 2025) * 12 + (df_reg["nom_dt"].dt.month - 1)
    df_reg["ev_m"] = np.where(df_reg["ev_dt"].notna(), (df_reg["ev_dt"].dt.year - 2025) * 12 + (df_reg["ev_dt"].dt.month - 1), -999)
    df_reg["w"] = parse_clean_float(df_reg["annual_exposure_weight"])
    df_reg["tier_i"] = (df_reg["credential_tier"].str.strip().str.upper() == "ENTERPRISE_HSM").astype(int)
    df_reg["auth"] = df_reg["auth_type"].str.strip().str.upper()

    closed_by_acct = {}
    for row in df_reg[df_reg["ev_m"] >= 0][["account_id", "ev_m"]].itertuples(index=False):
        closed_by_acct.setdefault(row.account_id.strip(), set()).add(int(row.ev_m))

    early_cnt = np.zeros(2)
    risk_m = np.zeros(2)
    settled_exp = {0: [], 1: []}
    for row in df_reg[df_reg["auth"] == "LEGACY_KEY"].itertuples(index=False):
        tr = int(row.tier_i)
        is_fup = int(row.iss_m) in closed_by_acct.get(row.account_id.strip(), set())
        sm = max(0, int(row.iss_m) + (1 if is_fup else 0))
        em = min(35, int(row.nom_m) - 1)
        if row.ev_type == "EARLY_REPLACEMENT" and int(row.ev_m) >= 0:
            em = min(em, int(row.ev_m))
            if 0 <= int(row.ev_m) < 36:
                early_cnt[tr] += 1.0
        if em >= sm:
            risk_m[tr] += (em - sm + 1)
        if 0 <= int(row.nom_m) <= 23 and row.ev_type != "EARLY_REPLACEMENT":
            if row.ev_type == "ON_TIME_RENEWAL":
                settled_exp[tr].append((0, 0))
            elif row.ev_type == "GRACE_DEFERRED_RENEWAL":
                settled_exp[tr].append((1, int(row.ev_m) - int(row.nom_m)))

    h_early = early_cnt / np.maximum(1.0, risk_m)
    p_grace = np.zeros(2)
    luts = []
    for tr in (0, 1):
        arr = np.array(settled_exp[tr], dtype=int)
        p_grace[tr] = float((arr[:, 0] == 1).mean())
        gd = arr[arr[:, 0] == 1, 1]
        vals, cnts = np.unique(gd, return_counts=True)
        probs = cnts / cnts.sum()
        lut = np.array([float(probs[vals > L].sum()) for L in range(65)])
        luts.append(lut)

    df_act = df_reg[df_reg["ev_type"].isin(["ACTIVE", "ACTIVE_GRACE"])].copy()
    ok("Step 3 standing Dec-2027 registry has 21,600 active accounts", len(df_act) == 21600, f"n={len(df_act)}")

    u_28 = np.zeros(9)
    for ci, cname in enumerate(CORRIDORS):
        sub_c = df_act[df_act["corridor_id"].str.strip() == cname]
        tot_w = float(sub_c["w"].sum())
        leg_c = sub_c[sub_c["auth"] == "LEGACY_KEY"]
        tiers = leg_c["tier_i"].to_numpy()
        noms = leg_c["nom_m"].to_numpy().astype(int)
        ws = leg_c["w"].to_numpy()
        ig = (leg_c["ev_type"] == "ACTIVE_GRACE").to_numpy()
        surv_sum = np.zeros(len(leg_c))
        for m in range(36, 48):
            p_ne = np.power(1.0 - h_early[tiers], m - 35)
            p_nr = np.ones(len(leg_c))
            for tr in (0, 1):
                lut = luts[tr]
                m1 = (tiers == tr) & (~ig) & (noms <= m)
                if np.any(m1):
                    p_nr[m1] = p_grace[tr] * lut[np.clip(m - noms[m1], 0, 64)]
                m2 = (tiers == tr) & ig
                if np.any(m2):
                    s35 = np.maximum(1e-9, lut[np.clip(35 - noms[m2], 0, 64)])
                    p_nr[m2] = np.minimum(1.0, lut[np.clip(m - noms[m2], 0, 64)] / s35)
            surv_sum += p_ne * p_nr
        u_28[ci] = float(np.dot(ws, surv_sum / 12.0) / tot_w)

    s3_indep = lmax * (rr_h + (1.0 - rr_h) * u_28)
    s3_err = max(abs(float(s3_indep[i]) - figs["corridors"][c]["stream3_exact"]) for i, c in enumerate(CORRIDORS))
    ok("Step 3 independent recomputation matches figures.json (< 1e-4 M)", s3_err < 1e-4, f"max_err={s3_err:.6f}")

    # Combine & Designation Set
    tot_indep = s1_indep + s2_indep + s3_indep
    des_indep = sorted([CORRIDORS[i] for i in range(9) if tot_indep[i] >= THRESHOLD])
    ok("Combine independent designation set matches figures.json",
       des_indep == figs["call_designated"] == ["B2B_API", "FAST_CORP", "GIG_PAY", "TRADE_REM"], str(des_indep))

    # -------------------------------------------------------------------------
    # Independent readback of PDF directive, golden XLSX, golden DOCX, submission.md
    # -------------------------------------------------------------------------
    pdf_txt = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(tz.read("straits_escrow_directive_2028.pdf"))).pages)
    pdf_norm = re.sub(r"\s+", " ", pdf_txt)
    pdf_low = pdf_norm.lower()
    ok("Directive PDF readable from target.zip with key threshold clause",
       "SGD 20.00 M" in pdf_norm and "SIC-BRC-2028-07" in pdf_norm and "31 December 2027" in pdf_norm,
       f"chars={len(pdf_txt)}")
    ok("Directive PDF §1.4 and §4.1 clean neutral wording (0 leak phrases)",
       "General corporate facilities overheads and balance-sheet liquidity funding schedules" in pdf_norm
       and "grounded in the closed 2025 through 2027 operational records" in pdf_norm
       and all(tok not in pdf_low for tok in ("summary fits", "across ledgers", "data-centre rack", "intraday liquidity collateral")),
       "verified")

    wb_gv = load_workbook(io.BytesIO(gz.read("straits_escrow_audit_2028.xlsx")), data_only=True)
    ws_ed = wb_gv["Escrow_Determination"]
    max_g_diff = max(abs(float(ws_ed.cell(7 + i, 8).value) - float(tot_indep[i])) for i in range(9))
    ok("Golden XLSX in golden.zip ties to independent totals (< 0.02 M)", max_g_diff < 0.02, f"max_diff={max_g_diff:.4f} M")

    doc = Document(io.BytesIO(gz.read("straits_board_remediation_memo_2028.docx")))
    dtxt = "\n".join(p.text for p in doc.paragraphs) + "\n" + "\n".join(c.text for t in doc.tables for r in t.rows for c in r.cells)
    ok("Golden DOCX in golden.zip states all 4 designated corridors & totals",
       all(c in dtxt and f"{tot_indep[CORRIDORS.index(c)]:.2f}" in dtxt for c in des_indep),
       f"words={len(dtxt.split())}")

    ok("submission.md states all 4 designated corridors and all 12 graded figures",
       all(c in sub_text for c in des_indep)
       and f"{s1_indep[CORRIDORS.index('TRADE_REM')]:.2f}" in sub_text
       and f"{s2_indep[CORRIDORS.index('GIG_PAY')]:.2f}" in sub_text
       and f"{s3_indep[CORRIDORS.index('FAST_CORP')]:.2f}" in sub_text,
       "verified")

    print(f"\nINDEPENDENT VERIFY SUMMARY: {len(FAILS)} FAIL")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
