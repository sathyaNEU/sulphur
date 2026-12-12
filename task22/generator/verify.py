#!/usr/bin/env python3
"""
task22/generator/verify.py
==========================
100% independent verifier with ZERO generator imports (never imports core, world, analysis,
pack, docs, or goldens). Reads ONLY task22/target.zip, task22/golden.zip, task22/submission.md,
and task22/prompt.txt, recomputes every graded figure from raw CSVs on its own independent
code path, verifies PDF text pins via pypdf and pdftotext with positive controls, verifies
golden CSV + Excel workbook parity, and verifies submission.md consistency.
"""
import io
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
import numpy as np
import openpyxl
import pandas as pd
import pypdf
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)

AREAS = ["Bergamo", "Brescia", "Modena", "Novara", "Verona"]
A2I = {a: i for i, a in enumerate(AREAS)}
CLS = ["ALPINE_BARE", "RURAL_WOOD", "PERI_URBAN", "IND_SPUR"]
C2I = {c: i for i, c in enumerate(CLS)}


def _parse_dates(s):
    s = s.astype(str).str.strip()
    d = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce").fillna(
        pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")
    )
    assert not d.isna().any(), "Unparseable dates in independent verifier"
    return d


def _read_clean_csv(zf, name, pk, status_col=None):
    raw = pd.read_csv(io.BytesIO(zf.read(name)), dtype=str, keep_default_na=False)
    if "area" in raw.columns:
        raw["area"] = raw["area"].str.strip().str.title()
    raw[pk] = raw[pk].str.strip().str.upper()
    df = raw.drop_duplicates(subset=[pk], keep="first").copy()
    if status_col and status_col in df.columns:
        df = df[~df[status_col].str.strip().str.upper().isin(["CANCELLED", "TEST"])].copy()
    return df.reset_index(drop=True)


def _sig(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))


def main():
    tzip = os.path.join(TASK_DIR, "target.zip")
    gzip = os.path.join(TASK_DIR, "golden.zip")
    sub_path = os.path.join(TASK_DIR, "submission.md")
    prompt_path = os.path.join(TASK_DIR, "prompt.txt")

    assert os.path.isfile(tzip), "Missing target.zip"
    assert os.path.isfile(gzip), "Missing golden.zip"
    assert os.path.isfile(sub_path), "Missing submission.md"
    assert os.path.isfile(prompt_path), "Missing prompt.txt"

    with zipfile.ZipFile(tzip) as zf:
        names = set(zf.namelist())
        plan = pd.read_csv(io.BytesIO(zf.read("operating_plan_2028.csv")))
        plan["area"] = plan["area"].str.strip().str.title()
        plan = plan.set_index("area").loc[AREAS].reset_index()
        n_cust = plan["served_customers_2028"].to_numpy(dtype=float)
        ov_sc = plan["overhead_exposure_scale_2028"].to_numpy(dtype=float)
        cb_sc = plan["cable_exposure_scale_2028"].to_numpy(dtype=float)
        t_lo = float(plan["tiqe_defer_ceiling_min"].iloc[0])
        t_hi = float(plan["tiqe_activate_floor_min"].iloc[0])
        assert t_lo == 36.0 and t_hi == 48.0

        # ------------------------------------------------------------------
        # Independent PDF positive-control & pin check (pypdf + pdftotext)
        # ------------------------------------------------------------------
        pdf_bytes = zf.read("rete_padana_2028_reliability_circular.pdf")
        rpdf = pypdf.PdfReader(io.BytesIO(pdf_bytes))
        pdf_txt = "\n".join(p.extract_text() or "" for p in rpdf.pages)
        tmp = tempfile.mkdtemp(prefix="v22-")
        try:
            p_tmp = os.path.join(tmp, "circ.pdf")
            open(p_tmp, "wb").write(pdf_bytes)
            layout_txt = subprocess.run(["pdftotext", "-layout", p_tmp, "-"], check=True, capture_output=True, text=True).stdout
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        for needle in (
            "Circular Ref. REP-TIQE-2028-04",
            "SAIDI_2028(a) = E1(a) + E2(a) + E3(a)",
            "Strictly below 36.0 min/cust/yr",
            "At 48.0 min/cust/yr or above",
            "FLISR checks telemetry freshness at each scheduled polling tick",
            "provisional OMS duration is pre-populated on screen",
        ):
            assert needle in pdf_txt, f"Missing pin in pypdf: {needle}"
            assert needle in layout_txt, f"Missing pin in pdftotext: {needle}"

        # ------------------------------------------------------------------
        # Independent Step 1 (E1) recomputation
        # ------------------------------------------------------------------
        call = _read_clean_csv(zf, "call_center_tickets_2023_2026.csv", "ticket_id", "record_status")
        crew = _read_clean_csv(zf, "crew_dispatch_tickets_2023_2026.csv", "order_id", "record_status")
        link = _read_clean_csv(zf, "legacy_overhead_linkage_2023_2026.csv", "link_id")
        fpi = _read_clean_csv(zf, "substation_fpi_phase_log_2023_2026.csv", "fpi_log_id", "record_status")

        assert len(call) == 25836 and len(crew) == 25911 and len(link) == 18270 and len(fpi) == 6723
        call["dt"] = _parse_dates(call["event_date"]).dt.strftime("%Y-%m-%d")
        crew["dt"] = _parse_dates(crew["event_date"]).dt.strftime("%Y-%m-%d")
        link["dt"] = _parse_dates(link["event_date"]).dt.strftime("%Y-%m-%d")
        call["ticket_cmi"] = call["ticket_cmi"].astype(float)
        crew["crew_cmi"] = crew["crew_cmi"].astype(float)
        link["ticket_id"] = link["ticket_id"].str.strip().str.upper()
        link["order_id"] = link["order_id"].str.strip().str.upper()
        fpi["ticket_id"] = fpi["ticket_id"].str.strip().str.upper()

        linked_ords = set(link["order_id"])
        unlinked_b = crew[~crew["order_id"].isin(linked_ords)]
        base_cmi = np.array([
            float(call.loc[call["area"] == a, "ticket_cmi"].sum() + unlinked_b.loc[unlinked_b["area"] == a, "crew_cmi"].sum())
            for a in AREAS
        ])

        dt_cnt = call.groupby(["area", "dt"]).size().add(crew.groupby(["area", "dt"]).size(), fill_value=0)
        kcols = ["area", "dt", "substation_sector", "feeder_class", "cause_code"]
        cs_cnt = call.groupby(kcols).size().add(crew.groupby(kcols).size(), fill_value=0)

        m = link.merge(crew[["order_id", "crew_cmi", "repaired_phase"]], on="order_id", how="left")
        m = m.merge(fpi[["ticket_id", "fpi_phase"]], on="ticket_id", how="left")
        m["day_tot"] = m.set_index(["area", "dt"]).index.map(dt_cnt).to_numpy(dtype=int)
        m["cell_size"] = m.set_index(kcols).index.map(cs_cnt).to_numpy(dtype=int)
        m["has_fpi"] = m["fpi_phase"].notna().astype(int)
        m["conflict"] = np.where(m["has_fpi"] == 1, (m["fpi_phase"] != m["repaired_phase"]).astype(int), -1)

        pa = m["area"].map(A2I).to_numpy(dtype=int)
        pc = m["feeder_class"].map(C2I).to_numpy(dtype=int)
        pcs = m["cell_size"].to_numpy(dtype=float)
        pdt = m["day_tot"].to_numpy(dtype=float)
        pfpi = m["has_fpi"].to_numpy(dtype=int)
        pconf = m["conflict"].to_numpy(dtype=int)
        pcmi = m["crew_cmi"].to_numpy(dtype=float)

        iso = (pfpi == 1) & (pdt <= 4) & (pcs == 2)
        e0 = float(np.mean(pconf[iso]))
        q_ph = np.array([1.0 - float(np.sum(crew.loc[crew["area"] == a, "repaired_phase"].value_counts(normalize=True).to_numpy() ** 2)) for a in AREAS])
        q_eff = (1.0 - e0) * q_ph + e0 * (1.0 - 0.5 * q_ph)

        def build_X(a_v, c_v, cs_v, dt_v):
            cols = [np.ones(len(a_v))]
            for a_i in range(1, 5):
                cols.append((a_v == a_i).astype(float))
            for c_i in range(1, 4):
                cols.append((c_v == c_i).astype(float))
            cols.append(np.log(np.maximum(cs_v, 1.0)))
            cols.append(np.log(np.maximum(dt_v, 1.0)))
            return np.column_stack(cols)

        sub = pfpi == 1
        X_sub = build_X(pa[sub], pc[sub], pcs[sub], pdt[sub])
        y_sub = pconf[sub].astype(float)
        qe_sub = q_eff[pa[sub]]

        def nll_s1(b):
            p = np.clip(e0 + (qe_sub - e0) * _sig(X_sub @ b), 1e-6, 1.0 - 1e-6)
            return -float(np.sum(y_sub * np.log(p) + (1.0 - y_sub) * np.log(1.0 - p))) + 0.05 * float(np.sum(b[1:] ** 2))

        b_hat = minimize(nll_s1, np.zeros(X_sub.shape[1]), method="BFGS").x
        f_hat = _sig(build_X(pa, pc, pcs, pdt) @ b_hat)
        e1 = np.array([((base_cmi[i] + float(np.sum(f_hat[pa == i] * pcmi[pa == i]))) / 4.0) * ov_sc[i] / n_cust[i] for i in range(5)])

        # ------------------------------------------------------------------
        # Independent Step 2 (E2) recomputation
        # ------------------------------------------------------------------
        reg = _read_clean_csv(zf, "feeder_automation_register.csv", "feeder_id")
        rtu = _read_clean_csv(zf, "rtu_heartbeat_log_2025_2026.csv", "poll_id", "rtu_status")
        flisr = _read_clean_csv(zf, "flisr_fault_history_2025_2026.csv", "fault_id", "record_status")
        assert len(reg) == 120 and len(rtu) == 129600 and len(flisr) == 4325

        reg["a_idx"] = reg["area"].map(A2I)
        reg = reg.sort_values(["a_idx", "feeder_id"], kind="mergesort").reset_index(drop=True)
        fid2i = {f: i for i, f in enumerate(reg["feeder_id"])}
        rtu["fi"] = rtu["feeder_id"].map(fid2i)
        rtu["ts"] = pd.to_datetime(rtu["poll_ts_utc"], format="%Y-%m-%d %H:%M:%S")
        rtu = rtu.sort_values(["fi", "ts"], kind="mergesort").reset_index(drop=True)
        polls = (rtu["rtu_status"].to_numpy() == "FAIL").astype(np.int8).reshape(120, 1080)

        prev, curr = polls[:, :-1], polls[:, 1:]
        n00 = np.sum((prev == 0) & (curr == 0), axis=1).astype(float)
        n01 = np.sum((prev == 0) & (curr == 1), axis=1).astype(float)
        n10 = np.sum((prev == 1) & (curr == 0), axis=1).astype(float)
        n11 = np.sum((prev == 1) & (curr == 1), axis=1).astype(float)
        fa = reg["a_idx"].to_numpy(dtype=int)
        p01_a = np.array([np.sum(n01[fa == a]) / np.sum(n00[fa == a] + n01[fa == a]) for a in range(5)])
        p10_a = np.array([np.sum(n10[fa == a]) / np.sum(n10[fa == a] + n11[fa == a]) for a in range(5)])
        p01_f = (n01 + 1.0 * p01_a[fa]) / (n00 + n01 + 1.0)
        p10_f = (n10 + 1.0 * p10_a[fa]) / (n10 + n11 + 1.0)
        pi_d = p01_f / (p01_f + p10_f)
        lam_sum = -np.log(np.clip(1.0 - p01_f - p10_f, 0.015, 0.995)) / 1.5
        p11_1h = pi_d + (1.0 - pi_d) * np.exp(-lam_sum * 1.0)
        k_28 = np.round(reg["plan_2028_cache_ttl_hr"].astype(float).to_numpy() / 1.0).astype(int)
        stale_28 = pi_d * (p11_1h ** (k_28 - 1))
        ew = (
            reg["expected_faults_2028"].astype(float).to_numpy()
            * reg["customers_2028"].astype(float).to_numpy()
            * reg["manual_excess_min"].astype(float).to_numpy()
        )
        e2 = np.array([float(np.sum(stale_28[fa == a] * ew[fa == a])) / n_cust[a] for a in range(5)])

        # ------------------------------------------------------------------
        # Independent Step 3 (E3) recomputation
        # ------------------------------------------------------------------
        oms = _read_clean_csv(zf, "underground_oms_provisional_2023_2026.csv", "outage_id", "record_status")
        desk = _read_clean_csv(zf, "desk_audit_reconciliations_2023_2026.csv", "audit_id", "record_status")
        ami = _read_clean_csv(zf, "ami_blind_verification_2023_2026.csv", "ami_ver_id", "record_status")
        assert len(oms) == 21000 and len(desk) == 10563 and len(ami) == 1681

        desk["outage_id"] = desk["outage_id"].str.strip().str.upper()
        ami["outage_id"] = ami["outage_id"].str.strip().str.upper()
        u = oms.merge(desk[["outage_id", "desk_reconciled_min"]], on="outage_id", how="left")
        u = u.merge(ami[["outage_id", "ami_verified_min"]], on="outage_id", how="left")
        u["cust"] = u["customers_affected"].astype(float)
        u["oms_m"] = u["oms_provisional_min"].astype(float)
        u["desk_m"] = pd.to_numeric(u["desk_reconciled_min"], errors="coerce")
        u["ami_m"] = pd.to_numeric(u["ami_verified_min"], errors="coerce")
        u["is_pil"] = u["substation_gen"] == "PILOT_2G_AMI"

        e3 = np.zeros(5)
        for i, area in enumerate(AREAS):
            ua = u[u["area"] == area]
            ov = ua[ua["ami_m"].notna() & ua["desk_m"].notna()]
            x = np.log(ov["ami_m"].to_numpy()) - np.log(ov["oms_m"].to_numpy())
            y = np.log(ov["desk_m"].to_numpy()) - np.log(ov["oms_m"].to_numpy())
            xm, ym = float(np.mean(x)), float(np.mean(y))
            k_a = float(np.sum((x - xm) * (y - ym)) / np.sum((x - xm) ** 2))
            sig2 = float(np.var(y - (ym + k_a * (x - xm)), ddof=2))

            leg = ua[~ua["is_pil"]]
            leg_aud = leg[leg["desk_m"].notna()]
            d_leg = np.log(leg_aud["desk_m"].to_numpy()) - np.log(leg_aud["oms_m"].to_numpy())
            mu_t = float(np.mean(d_leg)) / k_a
            var_t = max((float(np.var(d_leg, ddof=1)) - sig2) / (k_a ** 2), 0.0)
            mult_leg = math.exp(mu_t + 0.5 * var_t)

            pil = ua[ua["is_pil"]]
            pil_ami = pil[pil["ami_m"].notna()]
            d_pil = np.log(pil_ami["ami_m"].to_numpy()) - np.log(pil_ami["oms_m"].to_numpy())
            mult_pil = math.exp(float(np.mean(d_pil)) + 0.5 * float(np.var(d_pil, ddof=1)))

            tot_cmi = float(np.sum(leg["cust"] * leg["oms_m"])) * mult_leg + float(np.sum(pil["cust"] * pil["oms_m"])) * mult_pil
            e3[i] = (tot_cmi / 4.0) * cb_sc[i] / n_cust[i]

    tot = e1 + e2 + e3
    tiers = ["Activate" if v >= t_hi else ("Hold" if v >= t_lo else "Defer") for v in tot]
    assert tiers == ["Activate", "Hold", "Hold", "Defer", "Activate"], f"Unexpected tiers: {tiers}"

    # ------------------------------------------------------------------
    # Verify golden.zip (CSV + XLSX) and submission.md against independent figures
    # ------------------------------------------------------------------
    with zipfile.ZipFile(gzip) as gz:
        g_csv = pd.read_csv(io.BytesIO(gz.read("rete_padana_2028_readiness_tiers.csv")))
        for i, area in enumerate(AREAS):
            assert g_csv.at[i, "area"] == area
            assert g_csv.at[i, "readiness_tier"] == tiers[i]
            assert abs(float(g_csv.at[i, "e1_overhead_min"]) - round(float(e1[i]), 2)) < 0.005
            assert abs(float(g_csv.at[i, "e2_flisr_stale_min"]) - round(float(e2[i]), 2)) < 0.005
            assert abs(float(g_csv.at[i, "e3_underground_min"]) - round(float(e3[i]), 2)) < 0.005
            assert abs(float(g_csv.at[i, "saidi_total_2028_min"]) - round(float(tot[i]), 2)) < 0.005

        tmp = tempfile.mkdtemp(prefix="v22-xl-")
        try:
            xp = os.path.join(tmp, "book.xlsx")
            outdir = os.path.join(tmp, "calc_out")
            os.makedirs(outdir, exist_ok=True)
            open(xp, "wb").write(gz.read("rete_padana_2028_reliability_workbook.xlsx"))
            prof = "file://" + os.path.join(tmp, "prof")
            subprocess.run(["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", outdir, xp],
                           check=True, capture_output=True, timeout=180)
            wb = openpyxl.load_workbook(os.path.join(outdir, "book.xlsx"), data_only=True)
            ws0 = wb["00_Readiness_Schedule"]
            for i, area in enumerate(AREAS):
                rr = 7 + i
                assert ws0.cell(rr, 3).value == tiers[i]
                assert abs(float(ws0.cell(rr, 4).value) - float(e1[i])) < 0.01
                assert abs(float(ws0.cell(rr, 7).value) - float(e2[i])) < 0.01
                assert abs(float(ws0.cell(rr, 10).value) - float(e3[i])) < 0.01
                assert abs(float(ws0.cell(rr, 13).value) - float(tot[i])) < 0.01
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    sub = open(sub_path, encoding="utf-8").read()
    for i, area in enumerate(AREAS):
        for v in (e1[i], e2[i], e3[i], tot[i]):
            tok = f"{v:.2f}"
            assert tok in sub, f"Independent figure {tok} ({area}) absent from submission.md"

    print("INDEPENDENT VERIFY PASS")
    for i, area in enumerate(AREAS):
        print(f"  {area:8s}: E1={e1[i]:6.2f}  E2={e2[i]:6.2f}  E3={e3[i]:6.2f}  Total={tot[i]:6.2f}  -> {tiers[i]}")


if __name__ == "__main__":
    main()
