"""The independent verifier: reads only the bundle (target/, golden/, submission.md, figures.json) and recomputes on
its own path. Counts come from the raw CSVs with the csv module; the three rates (the share reversed by kind, the
bench's catch by kind and release stint, what left South) are rebuilt here in pandas from the raw files, with their
own joins and none of the generator's code; the keying course and the 2027 figures come from the pack through
reader.py and core.py's estimators. Every format the pack ships is read back with a positive control on the same
extractor (the standard's filed sentences, both plans, the distractor workbooks, the golden workbook's first sheet
and the deck's first slide). Exit 1 on any mismatch.

    python3 task32/generator/verify.py
"""
import csv as csvmod
import json
import os
import re
import subprocess
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import openpyxl  # noqa: E402
import pandas as pd  # noqa: E402
from pptx import Presentation  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
SUB = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
BAD = []
DESKS = ["Suppliers", "Payroll", "Cross-border", "Tax and statutory", "Same-day", "Treasury"]
KINDS = ["S", "W", "J"]


def ok(label, cond, detail=""):
    print("%s %s%s" % ("PASS" if cond else "FAIL", label, (" (%s)" % (detail,)) if detail != "" else ""))
    if not cond:
        BAD.append(label)


def rows(name):
    with open(os.path.join(TARGET, name), newline="", encoding="utf-8") as f:
        r = csvmod.reader(f)
        head = next(r)
        return head, list(r)


def pdf_text(name):
    r = subprocess.run(["pdftotext", "-layout", os.path.join(TARGET, name), "-"], capture_output=True, text=True)
    return re.sub(r"\s+", " ", r.stdout)


def close(a, b, dp=2):
    return abs(round(float(a), dp) - float(b)) < 0.5 * 10 ** -dp + 1e-9


def main():
    # ---------------------------------------------------------------- counts, csv module
    hb, bl = rows("batch_ledger_2024_2026.csv")
    hr, rj = rows("rejections_2024_2026.csv")
    hv, rv = rows("reversals_2024_2026.csv")
    ib = {h: i for i, h in enumerate(hb)}
    pay = sum(int(r[ib["payments"]]) for r in bl)
    chk = sum(int(r[ib["sent_to_second_check"]]) for r in bl)
    refs = {r[hv.index("payment_ref")] for r in rv}
    c = F["r1_counts"]
    ok("count: batches", len(bl) == c["batches"], len(bl))
    ok("count: payments keyed, millions", close(pay / 1e6, c["payments (millions)"], 1), pay)
    ok("count: the hashed half, per cent", close(100 * chk / pay, c["hashed half (per cent)"], 1), 100 * chk / pay)
    ok("count: rejections", len(rj) == c["rejections"], len(rj))
    ok("count: reversal rows and reversals by payment reference",
       len(rv) == F["reversal_rows"] and len(refs) == c["reversals"], "%d rows, %d references" % (len(rv), len(refs)))

    # ---------------------------------------------------------------- the three rates, rebuilt in pandas
    B = pd.read_csv(os.path.join(TARGET, "batch_ledger_2024_2026.csv"), dtype=str)
    R = pd.read_csv(os.path.join(TARGET, "rejections_2024_2026.csv"), dtype=str)
    V = pd.read_csv(os.path.join(TARGET, "reversals_2024_2026.csv"), dtype=str)
    WR = pd.read_csv(os.path.join(TARGET, "watch_register_2024_2026.csv"), dtype=str)
    CD = pd.read_csv(os.path.join(TARGET, "desk_codes.csv"), dtype=str)
    B["desk"] = B["desk_code"].map(dict(zip(CD["desk_code"], CD["desk"])))
    on = WR.set_index(["staff_id", "watch_date"])["clocked_on"]
    a_on = pd.to_datetime(on.reindex(pd.MultiIndex.from_arrays([B["released_by"], B["watch_date"]])).to_numpy())
    rel = pd.to_datetime(B["released_at"]).to_numpy()
    secs = (rel - a_on) / np.timedelta64(1, "s")
    B["stint"] = np.minimum(4, np.floor(secs / 7200.0)).astype(int)       # two hours from the approver's clock-on,
    #                                                                       read at the release, the fifth open-ended
    B["n"] = B["payments"].astype(int)
    B["nc"] = B["sent_to_second_check"].astype(int)
    B["nu"] = B["n"] - B["nc"]
    V = V.sort_values(["booked_on", "case_id"]).drop_duplicates("payment_ref")
    V["kind"] = V["kind"].str.upper()
    cell = B.set_index("batch_id")[["desk", "stint"]]
    for df in (R, V):
        df["desk"] = df["batch_id"].map(cell["desk"])
        df["stint"] = df["batch_id"].map(cell["stint"])
    pays = B.groupby(["desk", "stint"])[["nc", "nu"]].sum()
    cnt = lambda df: df.groupby(["desk", "stint", "kind"]).size().unstack("kind").reindex(
        pays.index).reindex(columns=KINDS).fillna(0)
    Fc, Pc, Uc = cnt(R), cnt(V[V["second_check"] == "Y"]), cnt(V[V["second_check"] == "N"])
    r_ = (pays["nc"] / pays["nu"]).to_numpy()[:, None]
    fall = (Uc.to_numpy() * r_ - Pc.to_numpy()).sum(0)
    share = fall / Fc.to_numpy().sum(0)
    ok("rate: rejections over the fall in reversals, by kind", all(close(a, b) for a, b in zip(
        Fc.to_numpy().sum(0) / fall, F["rejections_over_fall"])), np.round(Fc.to_numpy().sum(0) / fall, 3).tolist())
    ok("rate: the share of leaving wrong payments ever reversed, by kind",
       all(close(a, b) for a, b in zip(share, F["surfacing_by_kind"])), np.round(share, 3).tolist())
    up = (V.groupby("kind").size().reindex(KINDS)).to_numpy()
    left = 1000 * (up / share).sum() / B["n"].sum()
    ok("rate: wrong payments that left South over 2024 to 2026, per 1,000 keyed (Component 1)",
       close(left, F["left_2026"]), round(left, 4))
    lo, hi = F["left_2026_band"]
    ok("rate: Component 1 inside its band", lo <= round(left, 2) <= hi)
    ok("rate: the reversals alone, per 1,000 keyed", close(1000 * up.sum() / B["n"].sum(), F["hurried"]["left_2026"]))
    by_st = lambda df: df.groupby(["stint", "kind"]).size().unstack("kind").reindex(range(5)).reindex(
        columns=KINDS).fillna(0).to_numpy()
    ps = B.groupby("stint")[["nc", "nu"]].sum().reindex(range(5))
    cc = np.clip(1 - (by_st(V[V["second_check"] == "Y"]) / ps["nc"].to_numpy()[:, None])
                 / (by_st(V[V["second_check"] == "N"]) / ps["nu"].to_numpy()[:, None]), 0.02, 0.98).T
    w = by_st(V[V["second_check"] == "N"]).T
    b = np.ones(5)
    for _ in range(200):
        a = (w * cc * b).sum(1) / (w * b ** 2).sum(1)
        b = (w * cc * a[:, None]).sum(0) / (w * a[:, None] ** 2).sum(0)
        b = b / b[:2].mean()
    cm = a[:, None] * b[None, :]
    ok("rate: the bench's catch by kind and release stint, a level by kind times a factor by stint",
       all(close(cm[i, j], F["catch_by_stint"][k][j]) for i, k in enumerate(["slip", "warning", "judgement"])
           for j in range(5)), np.round(cm, 3).tolist())
    n_d = B.groupby("desk")["n"].sum()
    rev_d = V.groupby("desk").size() / n_d * 1000
    ok("rate: reversals per 1,000 keyed by desk, today",
       all(close(rev_d[m], F["direct_reversals_per_1000"][m]) for m in DESKS),
       {m: round(rev_d[m], 2) for m in DESKS})

    # ---------------------------------------------------------------- the keying course and 2027, core's estimators
    sys.path.insert(0, HERE)
    import core
    import reader
    W = reader.read_all(TARGET)
    C = core.cells(W)
    sk, cmx = core.s_kind(C), core.catch_mult(C)
    ok("estimators: core's share and catch agree with the pandas rebuild",
       np.allclose(sk[0], share, atol=1e-9) and np.allclose(cmx, cm, atol=1e-6))
    u27 = core.u27_of(W, core.curve_joint(W))
    fig = core.figs(W, sk, cmx, u27)
    ok("2027: Tax and statutory's keying slips over their rate to date (Component 2)",
       close(fig["tax_slips_2027_over_2026"], F["tax_slips_2027_over_2026"]), round(fig["tax_slips_2027_over_2026"], 4))
    lo, hi = F["tax_slips_2027_over_2026_band"]
    ok("2027: Component 2 inside its band", lo <= round(fig["tax_slips_2027_over_2026"], 2) <= hi)
    for d, m in enumerate(DESKS):
        for what, key in (("made", "made_2027_d%d"), ("leaving", "leaving_2027_d%d")):
            v = fig[key % d]
            g, (blo, bhi) = F["desks_2027"][m][what], F["desks_2027"][m][what + "_band"]
            ok("2027: %s %s per 1,000 keyed" % (m, what), close(v, g) and blo <= round(v, 2) <= bhi, round(v, 4))
    for d, m in enumerate(DESKS[:4]):
        for k in ("slip", "warning", "judgement"):
            v = fig["leaving_%s_d%d" % (k, d)]
            if k in F["by_kind_2027"][m]:
                g = F["by_kind_2027"][m][k]
                ok("2027: %s leaving by kind, %s" % (m, k), close(v, g["value"]) and g["band"][0] <= round(v, 2)
                   <= g["band"][1], round(v, 4))
            else:
                g = F["by_kind_reported"][m][k]
                ok("2027: %s leaving by kind, %s (reported, not graded)" % (m, k), close(v, g["value"]) and
                   g["rebuilds"][0] <= round(v, 2) <= g["rebuilds"][1], round(v, 4))
    ok("2027: nine by-kind figures graded, three reported",
       sum(len(v) for v in F["by_kind_2027"].values()) == 9 and sum(len(v) for v in F["by_kind_reported"].values()) == 3)
    lv = {m: fig["leaving_2027_d%d" % d] for d, m in enumerate(DESKS)}
    pair = sorted(sorted(DESKS, key=lambda m: -lv[m])[:2])
    ok("2027: the two desks", pair == F["call"], pair)

    # ---------------------------------------------------------------- every format read back
    qs4 = pdf_text("QS-4_payment_quality_standard.pdf")
    for s in ("whether or not it is later reversed or recovered",
              "A desk's errors of a kind are the payments keyed at that desk",
              "unless it is stated as leaving", "Rates are stated per 1,000 payments keyed at the desk.",
              "its stints are two hours, and the fifth holds any time past the tenth hour",
              "reference hashes even, and stays so in 2027", "the approver checks them and then releases the batch",
              "A reversal is booked within 60 days of release."):
        ok("read back: QS-4 carries %r" % s[:48], s in qs4)
    ok("read back (control): QS-4 has no sentence it should not", "fatigue" not in qs4.lower()
       and "releases each batch when it is submitted" not in qs4 and "counted where they are made" not in qs4)
    for name, n_cols in (("roster_plan_2027.xlsx", 6), ("bench_plan_2027.xlsx", 5)):
        ws = openpyxl.load_workbook(os.path.join(TARGET, name)).worksheets[0]
        got = [r for r in ws.iter_rows(values_only=True) if r and r[0] in DESKS]
        ok("read back: %s holds six desks whose stint shares sum to one" % name,
           len(got) == 6 and all(abs(sum(float(x) for x in r[1:6]) - 1) < 1e-9 for r in got))
    for name in ("client_service_report_2024_2026.xlsx", "headcount_and_leave_2024_2026.xlsx"):
        wb = openpyxl.load_workbook(os.path.join(TARGET, name))
        ok("read back: %s opens with data" % name, sum(ws.max_row for ws in wb.worksheets) > 10)
    wb = openpyxl.load_workbook(os.path.join(GOLDEN, "south_desks_2027.xlsx"))
    ws = wb.worksheets[0]
    title = str(ws["A1"].value)
    ok("golden: the workbook's first sheet names the pair", all(m in title for m in F["call"]), title)
    ok("golden: the first sheet carries both components", close(ws["B7"].value, F["left_2026"]) and close(
        ws["B8"].value, F["tax_slips_2027_over_2026"]))
    ws2 = wb["Desks 2027"]
    vals = {r[0]: r for r in ws2.iter_rows(values_only=True) if r and r[0] in DESKS}
    ok("golden: each desk's made and leaving on the Desks 2027 sheet agree with the answer blocks",
       all(close(vals[m][1], F["desks_2027"][m]["made"]) and close(vals[m][4], F["desks_2027"][m]["leaving"])
           for m in DESKS))
    prs = Presentation(os.path.join(GOLDEN, "south_desks_2027.pptx"))
    first = " ".join(sh.text_frame.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    ok("golden: the deck's first slide names the pair", all(m in first for m in F["call"]))
    ok("golden: the deck's first slide carries both components", "%.2f" % F["left_2026"] in first and
       "%.2f" % F["tax_slips_2027_over_2026"] in first)
    ok("blocks: the Final Recommendation names the pair and what it rejects",
       all(m in SUB.split("## Supplementary")[0] for m in F["call"] + ["Suppliers", "Payroll"]))
    print("%s: verify, %d FAIL" % ("PASS" if not BAD else "FAIL", len(BAD)))
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
