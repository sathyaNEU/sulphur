#!/usr/bin/env python3
"""ag_task15/generator/verify.py -- Zero-Shared-Code Independent Bundle Verifier (Pass 2).

Reads ONLY ag_task15/target.zip, ag_task15/golden.zip, and ag_task15/submission.md (imports ZERO
generator modules). Independently parses the licensing PDF, memos, TSVs, and raw CSVs from target.zip,
recomputes all 3 independent analytical steps (exact 65/35 expected-value Step 1, identifiable Pure Cascade
& 9-param DBN Step 2 with historical promo boosts, exact 72-month burn-in periodic steady-state FIFO Step 3)
and all 5 FY2027 option P&Ls from scratch, and verifies every deliverable in golden.zip and submission.md.
"""
import csv
import io
import os
import zipfile
import numpy as np
import openpyxl
from pypdf import PdfReader
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
GROUPS = ("Major_Frontlist", "Major_Backlist", "Indie_Audio", "Original_Studio")
G_IDX = {g: i for i, g in enumerate(GROUPS)}


def _read_csv_zip(zf, name, delimiter=","):
    with zf.open(name) as fh:
        return list(csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8"), delimiter=delimiter))


def _fifo_periodic_rates(demand_mat, cap_months, burn_cycles=3):
    d_ext = np.tile(demand_mat, (1, burn_cycles + 1))
    burn_in = burn_cycles * demand_mat.shape[1]
    n_u, t_tot = d_ext.shape
    buckets = np.zeros((n_u, cap_months), dtype=np.int32)
    grants = 0
    redeemed = 0
    expired = 0
    for t in range(t_tot):
        exp_t = buckets[:, cap_months - 1].copy()
        buckets[:, 1:] = buckets[:, :-1]
        buckets[:, 0] = 1
        rem = d_ext[:, t].copy()
        red_t = np.zeros(n_u, dtype=np.int32)
        for age in range(cap_months - 1, -1, -1):
            take = np.minimum(rem, buckets[:, age])
            buckets[:, age] -= take
            rem -= take
            red_t += take
        if t >= burn_in:
            grants += n_u
            redeemed += int(red_t.sum())
            expired += int(exp_t.sum())
    return expired / float(grants), redeemed / float(grants)


def main():
    tzip = os.path.join(TASK_DIR, "target.zip")
    gzip = os.path.join(TASK_DIR, "golden.zip")
    sub_p = os.path.join(TASK_DIR, "submission.md")

    with zipfile.ZipFile(tzip) as zt:
        pdf_bytes = zt.read("publisher_licensing_agreement.pdf")
        pdf_txt = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf_bytes)).pages)
        assert "EUR 0.52" in pdf_txt and "EUR 0.36" in pdf_txt and "EUR 6.45" in pdf_txt and "62.0%" in pdf_txt
        email_txt = zt.read("fy2027_product_proposals_email.txt").decode("utf-8")
        assert "EUR 240,000" in email_txt and "42.0%" in email_txt and "900,000" in email_txt
        assert "incremental contribution-pool basis" in email_txt
        add_txt = zt.read("wallet_rollover_addendum.txt").decode("utf-8")
        assert "First-In, First-Out" in add_txt and "9 months" in add_txt

        # STEP 1: Exact 65/35 Expected-Value User-Centric + Greater-Of Settlement
        subs = _read_csv_zip(zt, "subscribers_2025_2026.csv")
        n_users = len(subs)
        uid_map = {r["user_id"]: i for i, r in enumerate(subs)}
        fee_ex_vat = np.array([float(r["monthly_gross_eur"]) / 1.10 for r in subs], dtype=np.float64)

        xfers = _read_csv_zip(zt, "imprint_transfers_2026.tsv", delimiter="\t")
        xfer_set = {r["imprint_code"] for r in xfers}

        cats = _read_csv_zip(zt, "catalog_titles.csv")
        title_pub_post = {}
        for r in cats:
            g = "Major_Frontlist" if r["imprint_code"] in xfer_set else r["publisher_group_orig"]
            title_pub_post[r["title_id"]] = G_IDX[g]

        seen = set()
        h_post = np.zeros((6, n_users, 4), dtype=np.float64)
        m_map = {f"2026-{m:02d}": m - 4 for m in range(4, 10)}
        with zt.open("listening_sessions_2025_2026.csv") as fh:
            for r in csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8")):
                sid = r["session_id"]
                if sid in seen:
                    continue
                seen.add(sid)
                dsec = int(r["duration_sec"])
                if dsec < 30:
                    continue
                ym = r["billing_month"]
                if ym in m_map:
                    h_post[m_map[ym], uid_map[r["user_id"]], title_pub_post[r["title_id"]]] += dsec / 3600.0

        def settle_uc(H_mat, fee_arr):
            tot = np.maximum(H_mat.sum(axis=1), 1e-9)
            uc = np.sum((0.62 * fee_arr / tot)[:, None] * H_mat, axis=0)
            fl = H_mat.sum(axis=0) * np.array([0.52, 0.36, 0.0, 0.0])
            return np.array([max(uc[0], fl[0]), max(uc[1], fl[1]), uc[2], 0.0])

        stmts = _read_csv_zip(zt, "publisher_royalty_statements_2025_2026.csv")
        stmt_map = {(r["statement_month"], r["publisher_group"]): float(r["remitted_royalty_eur"]) for r in stmts}
        errs = []
        for ym, mi in m_map.items():
            pred = settle_uc(h_post[mi], fee_ex_vat)
            for gi in range(3):
                errs.append(pred[gi] - stmt_map[(ym, GROUPS[gi])])
        stmt_rmse_k = float(np.sqrt(np.mean(np.array(errs) ** 2))) * 1e-3
        assert stmt_rmse_k < 0.60, f"Statement RMSE too high: {stmt_rmse_k}"

        H_bar = h_post.mean(axis=0)
        pay0 = settle_uc(H_bar, fee_ex_vat)
        elig = H_bar.sum(axis=1) >= 12.0
        w_opt = np.where(elig, 0.65, 0.0)
        w_base = 1.0 - w_opt
        H_opt = H_bar.copy()
        H_opt[:, 0] *= 1.06
        H_opt[:, 1] *= 3.05
        H_opt[:, 2] *= 3.05
        fee_opt = fee_ex_vat + 4.50
        uc_b = (0.62 * fee_ex_vat / np.maximum(H_bar.sum(axis=1), 1e-9))[:, None] * H_bar
        uc_o = (0.62 * fee_opt / np.maximum(H_opt.sum(axis=1), 1e-9))[:, None] * H_opt
        uc_new = np.sum(w_base[:, None] * uc_b + w_opt[:, None] * uc_o, axis=0)
        hrs_new = np.sum(w_base[:, None] * H_bar + w_opt[:, None] * H_opt, axis=0)
        pay1 = np.array([max(uc_new[0], hrs_new[0] * 0.52), max(uc_new[1], hrs_new[1] * 0.36), uc_new[2], 0.0])

        f1a = 12.0 * float(pay0[0]) * 1e-3
        f1b = 12.0 * float(np.sum(pay1 - pay0)) * 1e-3
        bl_rev = 12.0 * float(np.sum(elig)) * 0.65 * 4.50 + 670_000.0
        f1c = 100.0 * (bl_rev - f1b * 1e3) / bl_rev
        bl_net_k = (bl_rev - f1b * 1e3 - 150_000.0) * 1e-3

        # STEP 2: Globally Identifiable Pure Cascade MLE (reading recorded historical boosts!)
        layouts = _read_csv_zip(zt, "home_shelf_layouts_2026.tsv", delimiter="\t")
        hist_l = [r for r in layouts if r["layout_category"].startswith("HISTORICAL_FY26")]
        l_idx = {r["layout_id"]: i for i, r in enumerate(hist_l)}
        tpl_arr = np.array([[G_IDX[r[f"slot_{k}"]] for k in range(1, 7)] for r in hist_l], dtype=int)
        bst_arr = np.array([[float(r[f"slot_{k}_boost"]) for k in range(1, 7)] for r in hist_l], dtype=float)
        impr = np.zeros((len(hist_l), 6), dtype=np.float64)
        st = np.zeros((len(hist_l), 6), dtype=np.float64)
        with zt.open("home_shelf_slot_metrics_2026.csv") as fh:
            for r in csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8")):
                li = l_idx[r["layout_id"]]
                k = int(r["slot_pos"]) - 1
                impr[li, k] += float(r["impressions"])
                st[li, k] += float(r["starts"])

        def nll_pure(theta):
            a, q = theta[:4], theta[4]
            p = np.zeros_like(impr)
            ex = np.ones(len(hist_l))
            for k in range(6):
                gk = tpl_arr[:, k]
                ae = np.clip(a[gk] * bst_arr[:, k], 1e-6, 0.95)
                p[:, k] = np.clip(ex * ae, 1e-6, 1.0 - 1e-6)
                ex = ex * q * (1.0 - ae)
            return -float(np.sum(st * np.log(p) + (impr - st) * np.log(1.0 - p)))

        a0 = [float(st[tpl_arr[:, 0] == g, 0].sum() / max((impr[tpl_arr[:, 0] == g, 0] * bst_arr[tpl_arr[:, 0] == g, 0]).sum(), 1.0)) for g in range(4)]
        res = minimize(nll_pure, np.array(a0 + [0.77]), method="L-BFGS-B",
                       bounds=[(0.02, 0.70)] * 4 + [(0.40, 0.98)], options={"ftol": 1e-14, "gtol": 1e-10})
        a_h, q_h = res.x[:4], res.x[4]

        l_by_id = {r["layout_id"]: r for r in layouts}
        def eval_l(lid):
            row = l_by_id[lid]
            out = np.zeros(4)
            ex = 1.0
            for k in range(1, 7):
                g = G_IDX[row[f"slot_{k}"]]
                b = float(row[f"slot_{k}_boost"])
                ak = min(0.95, a_h[g] * b)
                out[g] += ex * ak
                ex *= q_h * (1.0 - ak)
            return out

        st_base = eval_l("BASELINE_FY26")
        st_comp = eval_l("PROPOSED_COMPANION")
        st_spot = eval_l("PROPOSED_SPOTLIGHT")
        f2a = 100.0 * float(st_comp.sum() - st_base.sum())
        f2b = 100.0 * float(st_spot.sum() - st_base.sum())
        f2c = 100.0 * float(st_spot[0] / st_spot.sum())

        slot2_ratio = (st[1, 1] / impr[1, 1]) / (st[7, 1] / impr[7, 1])
        assert 0.72 < slot2_ratio < 0.88, f"Slot-2 ratio unexpected: {slot2_ratio}"

        # STEP 3: Exact Periodic Steady-State Bursty FIFO Wallet Replay (72m burn-in)
        std_uids = [r["user_id"] for r in subs if r["plan_code"] == "STANDARD_AT"]
        std_map = {u: i for i, u in enumerate(std_uids)}
        n_std = len(std_uids)
        ym_list = [f"{y:04d}-{m:02d}" for y, m in (
            [(2024, 10), (2024, 11), (2024, 12)] + [(2025, m) for m in range(1, 13)] + [(2026, m) for m in range(1, 10)]
        )]
        ym_map = {ym: i for i, ym in enumerate(ym_list)}
        d_mat = np.zeros((n_std, 24), dtype=np.int32)
        with zt.open("credit_wallet_monthly_2024_2026.csv") as fh:
            for r in csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8")):
                d_mat[std_map[r["user_id"]], ym_map[r["year_month"]]] += int(r["credits_redeemed"])
        with zt.open("catalog_entitlement_log_2024_2026.csv") as fh:
            for r in csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8")):
                if r["entitlement_outcome"] == "DENIED_ZERO_BALANCE":
                    d_mat[std_map[r["user_id"]], ym_map[r["year_month"]]] += int(r["request_count"])

        e3, r3 = _fifo_periodic_rates(d_mat, cap_months=3, burn_cycles=3)
        e9, r9 = _fifo_periodic_rates(d_mat, cap_months=9, burn_cycles=3)
        assert abs((e3 + r3) - 1.0) < 1e-4 and abs((e9 + r9) - 1.0) < 1e-4
        ann_grants = n_std * 12.0
        f3a = 100.0 * e9
        f3b = ann_grants * (r9 - r3) * 1e-3
        f3c = f3b * 6.45

        comp_rev = (900_000.0 * (f2a / 100.0) * 3.40) + (37_800.0 * (11.99 / 1.10))
        comp_roy = (
            max(0.0, 900_000.0 * (st_comp[0] - st_base[0])) * 0.90
            + max(0.0, 900_000.0 * (st_comp[1:].sum() - st_base[1:].sum())) * 0.20
            + 37_800.0 * r3 * 6.45
        )
        comp_net_k = (comp_rev - comp_roy - 165_000.0) * 1e-3
        spot_rev = 900_000.0 * (f2b / 100.0) * 3.40
        spot_roy = (
            max(0.0, 900_000.0 * (st_spot[0] - st_base[0])) * 0.90
            + max(0.0, 900_000.0 * (st_spot[1:].sum() - st_base[1:].sum())) * 0.20
        )
        spot_net_k = (spot_rev - spot_roy - 145_000.0) * 1e-3
        roll_net_k = (680_000.0 - f3c * 1e3 - 135_000.0) * 1e-3
        pod_net_k = (540_000.0 * 0.76 - 120_000.0) * 1e-3

        assert f1c < 42.0, f"Backlist must fail 42% margin floor: {f1c}"
        assert comp_net_k > max(pod_net_k, roll_net_k, spot_net_k) + 45.0

    with zipfile.ZipFile(gzip) as zg:
        csv_rows = _read_csv_zip(zg, "klangwerk_fy2027_unit_economics.csv")
        m_csv = {r["metric_name"] if r["section"] != "OPTION_SIZING" else r["entity"]: float(r["value"]) for r in csv_rows}
        checks_tol = [
            ("fy26_post_transfer_annualized_royalty", f1a, 0.35),
            ("backlist_pass_incremental_royalty", f1b, 0.35),
            ("backlist_pass_gross_margin_pct", f1c, 0.05),
            ("companion_incremental_starts_lift_pp", f2a, 0.02),
            ("spotlight_incremental_starts_lift_pp", f2b, 0.02),
            ("spotlight_major_frontlist_share_pct", f2c, 0.02),
            ("cap9_steady_state_expiry_rate_pct", f3a, 0.02),
            ("rollover_unlocked_credits_per_year_k", f3b, 0.02),
            ("rollover_incremental_royalty", f3c, 0.15),
            ("Commuter_Audio_Companion", comp_net_k, 0.20),
            ("Podcast_AdFree_Club", pod_net_k, 0.10),
            ("Rollover_Credit_Plus", roll_net_k, 0.20),
            ("Frontlist_Spotlight_Shelf", spot_net_k, 0.20),
            ("Unlimited_Backlist_Pass", bl_net_k, 0.35),
        ]
        for key, exp_v, tol in checks_tol:
            assert key in m_csv, f"Missing {key} in golden CSV"
            assert abs(m_csv[key] - exp_v) <= tol, f"CSV mismatch {key}: csv={m_csv[key]} indep={exp_v:.3f}"

        wb = openpyxl.load_workbook(io.BytesIO(zg.read("klangwerk_fy2027_option_sizing.xlsx")), data_only=True)
        ws1 = wb["Roadmap Decision"]
        assert ws1["I6"].value == "FUND", f"Workbook winner cell I6={ws1['I6'].value}"
        assert ws1["I10"].value == "DISQUALIFIED", f"Workbook backlist I10={ws1['I10'].value}"
        assert abs(ws1["G6"].value * 1e-3 - comp_net_k) <= 0.20
        assert abs(ws1["G7"].value * 1e-3 - pod_net_k) <= 0.10
        assert abs(ws1["G8"].value * 1e-3 - roll_net_k) <= 0.20
        assert abs(ws1["G9"].value * 1e-3 - spot_net_k) <= 0.20
        assert abs(ws1["E10"].value * 100.0 - f1c) <= 0.05

        html_txt = zg.read("klangwerk_fy2027_roadmap_brief.html").decode("utf-8")
        assert "Commuter_Audio_Companion" in html_txt
        assert f"{f1c:.2f}%" in html_txt
        assert f"+{f2b:.2f} pp" in html_txt
        assert f"{f3b:.2f}k" in html_txt
        assert "(&lt;42% margin)" in html_txt  # strict SVG XML escaping verified!

    sub_txt = open(sub_p, encoding="utf-8").read()
    assert "Fund Commuter_Audio_Companion" in sub_txt
    assert f"{m_csv['backlist_pass_gross_margin_pct']:.2f}%" in sub_txt
    assert f"+{m_csv['spotlight_incremental_starts_lift_pp']:.2f} pp" in sub_txt
    assert f"{m_csv['cap9_steady_state_expiry_rate_pct']:.2f}%" in sub_txt

    print(
        f"PASS  verify.py (ag_task15): independent recomputation verified "
        f"(F1={f1a:.1f}k/{f1b:.1f}k/{f1c:.2f}%, F2=+{f2a:.2f}/+{f2b:.2f}pp/{f2c:.2f}%, "
        f"F3={f3a:.2f}%/{f3b:.2f}k/{f3c:.1f}k; winner Commuter_Audio_Companion +EUR {comp_net_k:.1f}k)"
    )


if __name__ == "__main__":
    main()
