#!/usr/bin/env python3
"""task39/generator/verify.py: Independent end-to-end verifier reading ONLY task39/target.zip
and task39/golden.zip on its own code path (never importing core.py or results.py), recomputing
every graded Channel 1, Channel 2, Channel 3 outflow and discrete standby tranche count, and
verifying exact agreement with the shipped golden workbook and slide deck.
"""
import csv
import io
import math
import os
import re
import sys
import zipfile
from collections import defaultdict

import numpy as np
import openpyxl
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")

BOOKS = ["EHV-BRAB", "ARN-GELD", "GRO-NOOR", "UTR-MIDD", "MST-LIMB", "RTM-RIJN", "ZWO-OVER"]
DESKS = ["WD_MARITIME", "WD_HIGHTECH", "WD_AGRO", "WD_ENERGY", "WD_MUNICIPAL", "WD_CROSSBORDER"]
PODS = ["IND_SME", "MUNI_CORP", "AFFLUENT"]


def _norm_date(s):
    s = s.strip()
    if len(s) == 10 and s[2] == "-":
        d, m, y = s.split("-")
        return f"{y}-{m}-{d}"
    return s


def _ols(X, y, ridge=0.0):
    A = X.T @ X
    if ridge > 0:
        reg = np.eye(X.shape[1]) * ridge
        reg[0, 0] = 0.0
        A = A + reg
    return np.linalg.solve(A, X.T @ y)


def _sig(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def _logit(X, y, n, l2=1e-4):
    b = np.zeros(X.shape[1])
    p0 = np.clip(np.sum(y) / max(np.sum(n), 1.0), 1e-4, 1.0 - 1e-4)
    b[0] = math.log(p0 / (1.0 - p0))
    R = np.eye(X.shape[1]) * l2
    R[0, 0] = 0.0
    for _ in range(25):
        p = _sig(X @ b)
        w = np.maximum(n * p * (1.0 - p), 1e-9)
        step = np.linalg.solve((X * w[:, None]).T @ X + R, X.T @ (y - n * p) - R @ b)
        b += step
        if np.max(np.abs(step)) < 1e-8:
            break
    return b


def main():
    with zipfile.ZipFile(TARGET_ZIP, "r") as zt:
        # 1. Read policy workbook (APPROVED_2027, REGIONAL_CROSSWALK, STRESS_HORIZON_2027)
        wb_pol = openpyxl.load_workbook(io.BytesIO(zt.read("alco_liquidity_policy_2027.xlsx")), data_only=True)
        reserves, max_tr = {}, {}
        tranche_m = 25.0
        ws = wb_pol["APPROVED_2027"]
        hdr = [c.value for c in ws[1]]
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row and row[0] == "APPROVED_2027":
                rec = dict(zip(hdr, row))
                reserves[rec["book_id"]] = float(rec["baseline_hqla_reserve_eur_m"])
                max_tr[rec["book_id"]] = int(rec["max_standby_tranches"])
                tranche_m = float(rec["tranche_block_eur_m"])

        xwalk = {}
        ws3 = wb_pol["REGIONAL_CROSSWALK"]
        h3 = [c.value for c in ws3[1]]
        for row in ws3.iter_rows(min_row=2, values_only=True):
            if row and row[0]:
                rec = dict(zip(h3, row))
                c = rec["canonical_book_id"]
                xwalk[c] = xwalk[rec["legacy_region_code"]] = xwalk[rec["core22_branch_alias"]] = c

        s2_27, s3_27 = [], None
        ws4 = wb_pol["STRESS_HORIZON_2027"]
        h4 = [c.value for c in ws4[1]]
        for row in ws4.iter_rows(min_row=2, values_only=True):
            if row and row[0]:
                rec = dict(zip(h4, row))
                if rec["channel_code"] == "CH2_CORP_OP_RCF":
                    s2_27.append(float(rec["stress_index"]))
                elif rec["channel_code"] == "CH3_RETAIL_TERM":
                    s3_27 = float(rec["stress_index"])
        s2_27 = np.array(s2_27)

        # 2. Step 1 independent recomputation
        cds27, ois27, cal27, W27 = [], [], [], []
        for r in csv.DictReader(io.StringIO(zt.read("alco_stress_scenario_2027.csv").decode())):
            cds27.append(float(r["cds_5y_idx"]))
            ois27.append(float(r["euribor_ois_idx"]))
            cal27.append(float(r["month_turn_ind"]))
            W27.append([float(r[f"{d}_eur_m"]) for d in DESKS])
        cds27, ois27, cal27, W27 = map(np.array, (cds27, ois27, cal27, W27))

        sight_map, macro = {}, {}
        for r in csv.DictReader(io.StringIO(zt.read("regional_sight_deposit_daily_2022_2026.csv").decode())):
            d = _norm_date(r["business_date"])
            b = xwalk[r["book_code"]]
            pod = r["pod_segment"]
            sight_map[(d, b, pod)] = float(r["net_outflow_eur_k"]) / 1000.0
            macro[d] = (float(r["cds_5y_idx"]), float(r["euribor_ois_idx"]), float(r["month_turn_ind"]))
        dates = sorted(macro.keys())
        di = {d: i for i, d in enumerate(dates)}
        T = len(dates)
        cds = np.array([macro[d][0] for d in dates])
        ois = np.array([macro[d][1] for d in dates])
        cal = np.array([macro[d][2] for d in dates])
        Y = np.zeros((T, 21))
        for (d, b, p), v in sight_map.items():
            Y[di[d], BOOKS.index(b) * 3 + PODS.index(p)] = v

        ws_map = {}
        for r in csv.DictReader(io.StringIO(zt.read("wholesale_anchor_sweeps_daily_2022_2026.csv").decode())):
            ws_map[(_norm_date(r["business_date"]), r["desk_code"])] = float(r["sweep_outflow_eur_m"])
        W = np.zeros((T, 6))
        for (d, dk), v in ws_map.items():
            W[di[d], DESKS.index(dk)] = v

        W_full = np.vstack([W[-6:], W27])
        idx_t = np.arange(6, T)
        W_lags = np.hstack([W[idx_t - k, :] for k in range(1, 7)])
        base_X = np.column_stack([np.ones(len(idx_t)), cds[idx_t], ois[idx_t], cal[idx_t]])
        ch1 = {b: 0.0 for b in BOOKS}
        for p_i in range(21):
            b = BOOKS[p_i // 3]
            yv = Y[:, p_i]
            X = np.hstack([base_X, yv[idx_t - 1][:, None], W_lags])
            beta = _ols(X, yv[idx_t], ridge=0.5)
            yp = float(yv[-1])
            s_tot = 0.0
            for d in range(len(cds27)):
                xr = [1.0, cds27[d], ois27[d], cal27[d], yp]
                for k in range(1, 7):
                    xr.extend(W_full[6 + d - k].tolist())
                yp = float(np.dot(beta, np.array(xr)))
                s_tot += yp
            ch1[b] += s_tot

        # 3. Step 2 independent recomputation
        op_sec = {}
        wmeta = {}
        for r in csv.DictReader(io.StringIO(zt.read("corp_operational_accounts_legacy_2022_2024.csv").decode())):
            wd = _norm_date(r["week_end_dt"])
            b = xwalk[r["region_legacy_cd"]]
            op_sec[(wd, b, r["sector_pool"])] = float(r["op_dep_bal_eur_k"]) / 1000.0
            wmeta[wd] = (float(r["quarter_end_ind"]), float(r["payroll_cycle_idx"]))
        for r in csv.DictReader(io.StringIO(zt.read("corp_operational_accounts_sap_2025_2026.csv").decode())):
            wd = _norm_date(r["reporting_week_date"])
            b = xwalk[r["book_id"]]
            op_sec[(wd, b, r["client_sector"])] = float(r["operational_balance_eur_m"])
            wmeta[wd] = (float(r["quarter_end_ind"]), float(r["payroll_cycle_idx"]))
        D_wb = defaultdict(float)
        for (wd, b, _), v in op_sec.items():
            D_wb[(wd, b)] += v
        wdates = sorted(wmeta.keys())
        qend = np.array([wmeta[d][0] for d in wdates])
        pwave = np.array([wmeta[d][1] for d in wdates])

        rcf_m, s_by_w = {}, {}
        for r in csv.DictReader(io.StringIO(zt.read("corp_rcf_utilisation_weekly_2022_2026.csv").decode())):
            wd = _norm_date(r["week_end_date"])
            b = xwalk[r["book_id"]]
            rcf_m[(wd, b)] = (float(r["gross_drawdown_eur_m"]), float(r["undrawn_headroom_eur_m"]))
            s_by_w[wd] = float(r["corp_stress_idx"])
        S = np.array([s_by_w[d] for d in wdates])

        bs26 = {}
        for r in csv.DictReader(io.StringIO(zt.read("corp_balance_sheet_dec2026.csv").decode())):
            bs26[xwalk[r["book_id"]]] = (float(r["operational_deposit_eur_m"]), float(r["rcf_undrawn_headroom_eur_m"]))

        ch2 = {}
        wi = np.arange(2, len(wdates))
        for b in BOOKS:
            D_obs = np.array([D_wb[(d, b)] for d in wdates])
            R = np.array([rcf_m[(d, b)][0] for d in wdates])
            H = np.array([rcf_m[(d, b)][1] for d in wdates])
            dD = D_obs[wi] - D_obs[wi - 1]
            gamma = max(0.001, float(_ols(np.column_stack([np.ones(len(wi)), S[wi] * H[wi - 1]]), R[wi])[1]))
            best = (float("inf"), None)
            for delta in np.linspace(0.10, 0.48, 39):
                Z = np.zeros(len(wdates))
                for w in range(1, len(wdates)):
                    Z[w] = (1.0 - delta) * Z[w - 1] + R[w]
                dZ = R[wi] - delta * Z[wi - 1]
                X1 = np.column_stack([np.ones(len(wi)), D_obs[wi - 1], qend[wi], pwave[wi], -S[wi] * D_obs[wi - 1], dZ])
                bd = _ols(X1, dD)
                phi_t = float(np.clip(bd[5], 0.0, 1.0))
                Dc = D_obs - phi_t * Z
                X2 = np.column_stack([np.ones(len(wi)), Dc[wi - 1], qend[wi], pwave[wi], -S[wi] * Dc[wi - 1], dZ])
                bd = _ols(X2, dD)
                loss = float(np.mean((dD - X2 @ bd) ** 2))
                if loss < best[0]:
                    best = (loss, (max(0.0, float(bd[4])), float(np.clip(bd[5], 0.0, 1.0)), float(delta), Z))
            beta_h, phi_h, delta_h, Z_h = best[1]
            d0, h0 = bs26[b]
            p0 = phi_h * float(Z_h[-1])
            dc, ps, hs, u_cum = d0 - p0, p0, h0, 0.0
            for w in range(len(s2_27)):
                rf = min(hs, gamma * s2_27[w] * hs)
                u_cum += rf
                hs -= rf
                dc -= beta_h * s2_27[w] * dc
                ps = (1.0 - delta_h) * ps + phi_h * rf
            ch2[b] = float(u_cum - ((dc + ps) - d0))

        # 4. Step 3 independent recomputation
        yms = [f"{y:04d}-{m:02d}" for y in range(2022, 2027) for m in range(1, 13)]
        ymi = {ym: i for i, ym in enumerate(yms)}
        S_m = np.zeros(60)
        sbm = {}
        for r in csv.DictReader(io.StringIO(zt.read("retail_term_monthly_book_summary_2022_2026.csv").decode())):
            m = ymi[r["report_month"]]
            S_m[m] = float(r["retail_stress_idx"])
            sbm[(xwalk[r["book_id"]], m)] = (
                float(r["active_book_eur_m"]), float(r["maturing_principal_eur_m"]),
                float(r["maturity_withdrawal_eur_m"]), float(r["early_redemption_eur_m"]),
            )
        mat27, unmat27 = defaultdict(float), defaultdict(float)
        for r in csv.DictReader(io.StringIO(zt.read("retail_term_active_book_dec2026.csv").decode())):
            b = xwalk[r["book_id"]]
            pm = float(r["principal_eur"]) / 1e6
            if r["maturity_month"] == "2027-01":
                mat27[b] += pm
            else:
                unmat27[b] += pm

        seen_ev = set()
        ex_m = {}
        rets_bm = defaultdict(list)
        for r in csv.DictReader(io.StringIO(zt.read("retail_term_lifecycle_events_2022_2026.csv").decode())):
            b = xwalk[r["book_code"]]
            cid = r["customer_id"]
            m = ymi[r["event_month"]]
            et = r["event_type"]
            pe = round(float(r["principal_eur"]), 2)
            k = (cid, b, m, et, pe)
            if k in seen_ev:
                continue
            seen_ev.add(k)
            if et in ("MATURITY_WITHDRAWAL", "EARLY_REDEMPTION"):
                ex_m[(b, cid)] = m
            elif et == "EXISTING_CLIENT_PLACEMENT":
                rets_bm[(b, m)].append((cid, pe / 1e6))

        ch3 = {}
        taus = np.arange(1, 49, dtype=float)
        for b in BOOKS:
            ex_by_m = defaultdict(list)
            for (bk, cid), em in ex_m.items():
                if bk == b:
                    ex_by_m[em].append(cid)
            live = {}
            Ns, Nr = np.zeros((60, 48)), np.zeros((60, 48))
            for m in range(60):
                for em, sset in live.items():
                    tau = m - em
                    if 1 <= tau <= 48:
                        Ns[m, tau - 1] = len(sset)
                for cid, _ in rets_bm[(b, m)]:
                    if (b, cid) in ex_m:
                        em = ex_m[(b, cid)]
                        tau = m - em
                        if 1 <= tau <= 48 and em in live and cid in live[em]:
                            Nr[m, tau - 1] += 1.0
                            live[em].remove(cid)
                live[m] = set(ex_by_m[m])
            stop27 = np.array([len(live.get(60 - t, set())) for t in range(1, 49)], dtype=float)
            tkt = float(np.mean([p for m in range(60) for (_, p) in rets_bm[(b, m)]]))
            act = np.array([sbm[(b, m)][0] for m in range(60)])
            mat = np.array([sbm[(b, m)][1] for m in range(60)])
            nr = np.array([sbm[(b, m)][2] for m in range(60)])
            eb = np.array([sbm[(b, m)][3] for m in range(60)])
            Xg = np.column_stack([np.ones(60), S_m])
            bnr = _logit(Xg, nr / tkt, mat / tkt)
            beb = _logit(Xg, eb / tkt, (act - mat) / tkt)
            gross = mat27[b] * _sig(bnr[0] + bnr[1] * s3_27) + unmat27[b] * _sig(beb[0] + beb[1] * s3_27)
            Mg, Tg = np.meshgrid(np.arange(60), taus, indexing="ij")
            mk = Ns > 0.5
            bh = _logit(np.column_stack([np.ones(mk.sum()), np.log(Tg[mk]), S_m[Mg[mk]]]), Nr[mk], Ns[mk])
            h27 = _sig(bh[0] + bh[1] * np.log(taus) + bh[2] * s3_27)
            ch3[b] = float(gross - np.sum(stop27 * h27) * tkt)

    # 5. Reconcile against golden.zip deliverables
    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zg:
        wb_g = openpyxl.load_workbook(io.BytesIO(zg.read("rijnveld_lcr_stress_workbook_2027.xlsx")), data_only=False)
        for sheet_name, ch_map in [("Ch1_Sight_Deposits", ch1), ("Ch2_Corp_Op_RCF", ch2), ("Ch3_Retail_Term", ch3)]:
            ws = wb_g[sheet_name]
            for idx, b in enumerate(BOOKS):
                val_g = float(ws.cell(5 + idx, 3).value)
                assert abs(val_g - ch_map[b]) <= 0.015, f"{sheet_name} {b}: golden={val_g} vs verified={ch_map[b]:.4f}"

        tr_tot = 0
        for b in BOOKS:
            tot_b = ch1[b] + ch2[b] + ch3[b]
            sf = max(0.0, tot_b - reserves[b])
            tr_b = 0 if sf <= 1e-12 else min(max_tr[b], int(math.ceil(sf / tranche_m)))
            tr_tot += tr_b
            print(f"  {b}: Ch1={ch1[b]:6.2f}  Ch2={ch2[b]:6.2f}  Ch3={ch3[b]:6.2f}  Tot={tot_b:6.2f}  Res={reserves[b]:4.0f}  Tr={tr_b}")
        assert tr_tot == 8, f"Expected 8 tranches, got {tr_tot}"

        prs = Presentation(io.BytesIO(zg.read("rijnveld_alco_liquidity_briefing_2027.pptx")))
        all_txt = " ".join(sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame)
        assert "EUR 200" in all_txt and "8" in all_txt, "PPTX missing EUR 200M / 8-tranche call"

    print("INDEPENDENT VERIFIER PASS: 21/21 channel outflows and 8-tranche / EUR 200M call verified from zips.")


if __name__ == "__main__":
    main()
