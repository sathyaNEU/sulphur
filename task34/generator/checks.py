"""The build's assertions on the cut pack: the input gates, the pack read back to core.py's world, every row of the
semantic fork table (SF1 to SF12), the pins in their homes, the never-filed list with a positive control, the bar block
(R1 to R7), the distractors, the goldens against figures.json, and the realism sweep. Reads target/, golden/,
figures.json and effort.json as results.py wrote them.

    python3 task34/generator/checks.py
"""
import csv
import datetime as dt
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import docs  # noqa: E402
import reader as RD  # noqa: E402
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
GOLD = os.path.join(TASK, "golden")
F = WD.FILES
FIG = json.load(open(os.path.join(HERE, "figures.json")))
EFF = json.load(open(os.path.join(HERE, "effort.json")))
PROMPT = open(os.path.join(TASK, "prompt.txt")).read()
FAILS, DONE = [], []
CRE_KINDS = ("office", "retail", "industrial")


def ok(name, cond, detail=""):
    print("%s  %-70s %s" % ("PASS" if cond else "FAIL", name, detail))
    DONE.append(name)
    if not cond:
        FAILS.append(name)


def rows(name, folder=TGT):
    with open(os.path.join(folder, name), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def pdf_text(name):
    out = subprocess.run(["pdftotext", "-layout", os.path.join(TGT, name), "-"], capture_output=True, text=True).stdout
    return re.sub(r"\s+", " ", out)


def xlsx_text(path):
    wb = load_workbook(path, read_only=True)
    return " ".join(str(c) for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for c in row
                    if c is not None)


def band(k):
    return [float(x) / 100.0 for x in FIG["bands"][k]]


def inside(v, k):
    """Inside the figure's band, or inside its second accepted interval where the blocks grade one (F2)."""
    lo, hi = band(k)
    also = FIG["bands also"].get(k)
    return lo <= v <= hi or bool(also) and float(also["band"][0]) / 100 <= v <= float(also["band"][1]) / 100


def a_pair(V, kinds, start=2006):
    if tuple(kinds) == ("farm",):
        start = max(start, 2012)
    return C.s2_a_pair(V, kinds, start=start)


def golden_light(target, TW=None, L=None, V=None, R=None, reg=None, s1=None, rho=None, lr=None):
    """The golden on the pack by core.py's estimators, any input swapped: (returns, pd27, lgd, office, rho, lr)."""
    TW = TW or RD.panel(target)
    L = L or RD.tape(target)
    V = V or RD.indices(target)
    R = R or RD.record(target)
    reg = reg or RD.register(target)
    pd27 = dict(reg["pd27"])
    for b in C.PANEL:
        pd27[b] = s1[b] if s1 and b in s1 else C.s1_golden(TW[b])
    a_cre, a_farm = a_pair(V, CRE_KINDS), a_pair(V, ("farm",))
    sev = C.s2_routes(V, L, a_cre, a_farm, "desmooth")
    lgd = dict(reg["lgd"])
    lgd.update(sev)
    rho_g = {b: (rho[b] if rho and b in rho else C.mixed_rho(R[b]["n"], R[b]["d"])) for b in C.BOOKS}
    lr_g = {b: (lr[b] if lr and b in lr else float(R[b]["d"].sum() / R[b]["n"].sum())) for b in C.BOOKS}
    ret = {b: C.raroc(reg["margin"][b], pd27[b], lgd[b], C.u_of(lr_g[b], rho_g[b])) for b in C.BOOKS}
    return ret, pd27, lgd, C.office_change(V, a_cre, "desmooth"), rho_g, lr_g


def top(m):
    return WD.BOOK_NAME[max(m, key=lambda b: m[b])]


def main():
    call = FIG["call"]
    names = sorted(os.listdir(TGT))
    # ---------------------------------------------------------------- the input gates
    ok("I1 eleven files, every one the brief names", names == sorted(F.values()), "%d files" % len(names))
    ext = {n.rsplit(".", 1)[1] for n in names}
    ok("I2 three formats (csv, xlsx, pdf) in two categories or more", ext == {"csv", "xlsx", "pdf"}, str(sorted(ext)))
    panel = rows(F["panel"])
    ok("I3 a CSV of 20,000 rows or more", len(panel) >= 20000, "%d rows (%s)" % (len(panel), F["panel"]))
    tape = rows(F["tape"])
    ok("I4 a second large CSV (10 to 20 printed pages or more)", len(tape) >= 1000, "%d rows (%s)" % (len(tape), F["tape"]))
    meta = json.load(open(os.path.join(TASK, "metadata.json")))
    ok("I5 metadata: source, pull date and license for every file",
       sorted(meta["files"]) == names and all({"source", "pulled", "license"} <= set(v) for v in meta["files"].values()))
    ok("I6 two or more distractors, named only in metadata.json",
       len(meta["distractor_files"]) >= 2 and all(d in names for d in meta["distractor_files"]))
    blob = ""
    for n in names:
        p = os.path.join(TGT, n)
        if n.endswith(".csv"):
            blob += open(p, encoding="utf-8").read()
        elif n.endswith(".xlsx"):
            blob += xlsx_text(p)
        else:
            blob += pdf_text(n)
    trace = re.compile(r"synthetic|fictional|generated by|golden|ground truth|rubric|planted|decoy|\btrap\b|seed=|"
                       r"random_state|lorem|example\.com|placeholder|TODO", re.I)
    bad = sorted({m.group(0) for m in trace.finditer(blob)})
    ok("I7 no authoring traces in any file", not bad, ", ".join(bad))
    ok("I8 no em dash in any shipped text", "—" not in blob)
    # ---------------------------------------------------------------- the pack read back
    TWc, Vc, Lc, Rc = WD.world()
    TWp = RD.panel(TGT)
    same = all((TWp[b][i]["cd"] == TWc[b][i]["cd"]).all() and (TWp[b][i]["cn"] == TWc[b][i]["cn"]).all()
               for b in C.PANEL for i in range(len(C.SNAP) - 1))
    same26 = all((TWp[b][-1]["cn"] == TWc[b][-1]["cd"] + TWc[b][-1]["cn"]).all() for b in C.PANEL)
    ok("P1 the panel read back gives core.py's pattern counts exactly", same and same26)
    Rp = RD.record(TGT)
    ok("P2 the record read back is core.py's", all((Rp[b]["n"] == Rc[b]["n"]).all() and (Rp[b]["d"] == Rc[b]["d"]).all()
                                                    for b in C.BOOKS))
    Lp = RD.tape(TGT)

    def by_balance(d):
        """The tape is sorted by loan number and core.py's collateral is in draw order: match loan for loan on the
        balance to the cent (unique on both books, asserted)."""
        i = np.lexsort((d["s"], np.round(d["B"], 2)))
        return {k: v[i] for k, v in d.items()}
    al = [(by_balance(Lp[b]), by_balance(Lc[b])) for b in ("CRE", "AGR")]
    ok("P3 the tape read back is core.py's collateral loan for loan (kind and quarter exact, values within rounding)",
       all(len(p["B"]) == len(c["B"]) == len(np.unique(np.round(p["B"], 2))) and (p["s"] == c["s"]).all() and
           (p["kind"] == c["kind"]).all() and np.allclose(p["A"], c["A"], rtol=0, atol=5000.01) and
           np.allclose(p["B"], c["B"], rtol=0, atol=0.006) for p, c in al),
       "%d and %d loans" % (len(Lp["CRE"]["B"]), len(Lp["AGR"]["B"])))
    Vp = RD.indices(TGT)
    dv = max(float(np.nanmax(np.abs(np.diff(Vp["loc_" + k]["appr"]) - np.diff(Vc["loc_" + k]["appr"]))))
             for k in ("office", "retail", "industrial", "farm"))
    ok("P4 the regional index read back is core.py's (log moves within rounding)", dv < 1e-4, "%.1e" % dv)
    gret, gpd, glgd, goff, grho, glr = golden_light(TGT)
    ok("P5 the golden call from the pack", top(gret) == call, call)
    agree = (abs(100 * gpd["PER"] - float(FIG["F1"])) < 0.006 and abs(100 * gpd["VEH"] - float(FIG["F2"])) < 0.006 and
             abs(100 * glgd["CRE"] - float(FIG["F3"])) < 0.006 and abs(100 * goff - float(FIG["F4"])) < 0.06 and
             abs(100 * grho["AGR"] - float(FIG["F5"])) < 0.006 and abs(100 * grho["CRE"] - float(FIG["F6"])) < 0.006)
    ok("P6 figures.json F1 to F6 recompute from the pack", agree,
       "F1 %.2f F2 %.2f F3 %.2f F4 %.1f F5 %.2f F6 %.2f" % (100 * gpd["PER"], 100 * gpd["VEH"], 100 * glgd["CRE"],
                                                              100 * goff, 100 * grho["AGR"], 100 * grho["CRE"]))
    ok("P7 figures.json returns recompute from the pack",
       all(abs(gret[b] - float(FIG["returns"][WD.BOOK_NAME[b]])) < 0.0006 for b in C.BOOKS))
    # ---------------------------------------------------------------- the fork table
    fw = pdf_text(F["framework"])
    lit = {k: re.sub(r"\s+", " ", v) for k, v in docs.LITERAL.items()}
    ok("SF1 the 2027 rate is the performing book's share (framework 4.3; prompt)",
       lit["pd27"] in fw and "performing loans that default during 2027" in PROMPT)
    ok("SF2 loss given default at market value at the balance date (framework 4.4 to 4.6; prompt)",
       lit["lgd"] in fw and lit["market"] in fw and "today's market value" in PROMPT)
    mean_lr = {b: float(np.mean(Rp[b]["d"] / Rp[b]["n"])) for b in C.BOOKS}
    r3, *_ = golden_light(TGT, lr=mean_lr, s1=gpd, rho=grho)
    ok("SF3 the long-run rate pooled over loan-years (framework 4.8); the mean of annual rates: %s" % top(r3),
       lit["lr"] in fw and top(r3) == call)
    ok("SF4 asset correlation is the one-factor asset correlation from the book's own record (framework 4.10)",
       lit["factor"] in fw)
    ok("SF5 capital at 99.9 per cent, no maturity adjustment (framework 4.9, 4.11)",
       lit["capital"] in fw and lit["formula"] in fw and abs(C.Z999 - 3.090232306167813) < 1e-12)
    ok("SF6 the office move at market value since the end of 2022 (prompt)",
       "moved in market value since the end of 2022" in PROMPT)
    reg = RD.register(TGT)
    ok("SF7 the net margin is the budget's (framework 4.12)", lit["margin"] in fw and
       all(abs(reg["margin"][b] - float(FIG["inputs"][WD.BOOK_NAME[b]]["net margin pct"]) / 100) < 5e-9 for b in C.BOOKS))
    fam_in = all(inside(float(x) / 100, "F1") for x in FIG["family range"]["F1"]) and \
        all(inside(float(x) / 100, "F2") for x in FIG["family range"]["F2"])
    ok("SF8 the history window 2019 or 2021 onward: inside both bands (core.py's family), same call", fam_in and all(
        FIG["route calls"]["family %d" % i] == call for i in range(12)))
    ok("SF9 the estimator the record supports most tightly (framework 6.1; prompt)",
       lit["tight"] in fw and "as tight as the records can honestly support" in PROMPT)
    per_loan = {}
    for b in ("CRE", "AGR"):
        d = Lp[b]
        idx = {k: C.desmooth(Vp["loc_" + k]["appr"], a_pair(Vp, ("farm",) if k == "farm" else CRE_KINDS))
               for k in set(d["kind"])}
        mv = np.array([d["A"][i] * math.exp(idx[d["kind"][i]][C.NQ - 1] - idx[d["kind"][i]][d["s"][i]])
                       for i in range(len(d["A"]))])
        per_loan[b] = float(np.mean(np.maximum(0, d["B"] - (1 - C.SALE[b]) * mv) / d["B"])) + C.WORKOUT
    r10 = {b: C.raroc(reg["margin"][b], gpd[b], per_loan.get(b, glgd[b]), C.u_of(glr[b], grho[b])) for b in C.BOOKS}
    ok("SF10 severity per dollar of balance (framework 4.4); per loan: %s" % top(r10), lit["lgd"] in fw)
    ok("SF11 the freed triggers' alternatives inside F1 and F2",
       all(inside(float(FIG["hint routes"]["moved trigger left out"][b]) / 100, k) for b, k in (("PER", "F1"), ("VEH", "F2"))))
    s5 = FIG["selection at 5 per cent"]
    pl = FIG["selection placebo"]
    r5, *_ = golden_light(TGT, s1={b: float(s5[b]["figure"]) / 100 for b in C.PANEL}, rho=grho)
    ok("SF11b the 5 per cent selection: frees a trigger in history years where nothing moved, the criterion in none; "
       "same call", all(pl[b]["criterion"] == 0 for b in C.PANEL) and sum(pl[b]["five per cent"] for b in C.PANEL) >= 3
       and all(float(FIG["likelihood ratios"][b][0]) > float(FIG["criterion"][b]) > float(pl[b]["largest gain"])
               for b in C.PANEL) and top(r5) == call,
       "placebo at 5.99: PER %d of %d, VEH %d of %d; it files %s (VEH %s)" % (
           pl["PER"]["five per cent"], pl["PER"]["years"], pl["VEH"]["five per cent"], pl["VEH"]["years"], top(r5),
           s5["VEH"]["figure"]))
    sm = FIG["selection more"]
    also = [float(x) / 100 for x in FIG["bands also"]["F2"]["band"]]
    dfr = "payment deferral request"
    ok("SF11c the deferral trigger freed as well after the dishonoured payment: its gain under the criterion and above "
       "every history year's largest second gain; Personal inside its band and Vehicle inside its accepted interval "
       "on every window; same call at both edges",
       all(float(pl[b]["largest second gain"]) < float(sm[b]["second gains"][dfr]) < float(FIG["criterion"][b])
           for b in C.PANEL) and all(inside(float(x) / 100, "F1") for x in sm["PER"]["range"]) and
       all(also[0] <= float(x) / 100 <= also[1] for x in sm["VEH"]["range"]) and
       not (band("F2")[0] <= float(sm["VEH"]["figure"]) / 100 <= band("F2")[1]) and
       all(p["call"] == call for p in FIG["perturbations"] if "accepted interval" in p["input"]),
       "second gains PER %s VEH %s against null %s and %s; PER %s to %s, VEH %s to %s" % (
           sm["PER"]["second gains"][dfr], sm["VEH"]["second gains"][dfr], pl["PER"]["largest second gain"],
           pl["VEH"]["largest second gain"], sm["PER"]["range"][0], sm["PER"]["range"][1], sm["VEH"]["range"][0],
           sm["VEH"]["range"][1]))
    vb = FIG["variational default prior pct"]
    rvb, *_ = golden_light(TGT, s1=gpd, rho={**grho, "AGR": float(vb["AGR"]) / 100, "CRE": float(vb["CRE"]) / 100})
    ok("SF12 a package-default prior refused by the method sentence; it files %s" % top(rvb), top(rvb) == call,
       "AGR %s CRE %s" % (vb["AGR"], vb["CRE"]))
    # the appraisal basis: each appraisal on the appraisal-based index at its date, recomputed here on its own path
    a_g = {"farm": a_pair(Vp, ("farm",)), "cre": a_pair(Vp, CRE_KINDS)}
    apb = {}
    for b in ("CRE", "AGR"):
        d = Lp[b]
        um = {k: C.desmooth(Vp["loc_" + k]["appr"], a_g["farm" if k == "farm" else "cre"]) for k in set(d["kind"])}
        mv = np.array([d["A"][i] * math.exp(um[d["kind"][i]][C.NQ - 1] - Vp["loc_" + d["kind"][i]]["appr"][d["s"][i]])
                       for i in range(len(d["A"]))])
        apb[b] = float(np.maximum(0, d["B"] - (1 - C.SALE[b]) * mv).sum() / d["B"].sum()) + C.WORKOUT
    r13 = {b: C.raroc(reg["margin"][b], gpd[b], apb.get(b, glgd[b]), C.u_of(glr[b], grho[b])) for b in C.BOOKS}
    ab = FIG["appraisal basis"]
    ok("SF13 each appraisal read on the appraisal-based index at its date: inside the commercial loss band at every "
       "share; it files %s" % top(r13), abs(100 * apb["CRE"] - float(ab["figure"])) < 0.006 and
       all(inside(float(x) / 100, "F3") for x in ab["forms"].values()) and top(r13) == call,
       "CRE %.2f (%s to %s), AGR %.2f" % (100 * apb["CRE"], ab["range"][0], ab["range"][1], 100 * apb["AGR"]))
    wi = FIG["smoothing with an intercept"]
    ok("SF14 the smoothing shares fitted with an intercept: inside the commercial loss and office bands",
       inside(float(wi["commercial loss pct"]) / 100, "F3") and inside(float(wi["office move pct"]) / 100, "F4"),
       "shares %s and %s; CRE %s, office %s" % (wi["commercial share"], wi["farmland share"], wi["commercial loss pct"],
                                               wi["office move pct"]))
    # one share for all four national pairs from 2012 against a commercial and a farmland share, on its own path
    def pairs(kinds):
        X, Y = [], []
        for k in kinds:
            v, x = Vp["nat_" + k]["appr"][C.qidx(2012):], Vp["nat_" + k]["txn"][C.qidx(2012):]
            X.append(x[1:] - v[:-1])
            Y.append(np.diff(v))
        return np.concatenate(X), np.concatenate(Y)
    Xc, Yc = pairs(CRE_KINDS)
    Xf, Yf = pairs(("farm",))
    Xa, Ya = np.concatenate([Xc, Xf]), np.concatenate([Yc, Yf])

    def ssr(X, Y):
        a_ = float((X * Y).sum() / (X * X).sum())
        return float(((Y - a_ * X) ** 2).sum()), a_
    s0, a0 = ssr(Xa, Ya)
    (sc, ac), (sf, af) = ssr(Xc, Yc), ssr(Xf, Yf)
    Fst = (s0 - sc - sf) / ((sc + sf) / (len(Ya) - 2))
    fpool = FIG["farmland pooled"]
    ok("SF15 farmland pooled with the commercial pairs: the data refuse one share (F on 1 and n - 2), and pooled it "
       "files %s" % fpool["call"], Fst > 100 and abs(Fst - float(fpool["F"])) < 0.06 and len(Ya) - 2 == fpool["df"][1]
       and abs(a0 - float(FIG["smoothing a"]["four pairs pooled from 2012"])) < 0.0006 and
       fpool["call"] != call and not inside(float(fpool["commercial loss pct"]) / 100, "F3"),
       "shares %.3f pooled, %.3f commercial, %.3f farmland; F %.1f on 1 and %d" % (a0, ac, af, Fst, len(Ya) - 2))
    tmg = FIG["tape margins"]
    ok("SF16 margins rebuilt from the tape's loan rates (it files %s) closed by the budget sentence (framework 4.12)"
       % tmg["commercial alone"]["call"], lit["margin"] in fw and "as filed in the 2027 budget" in lit["margin"],
       "CRE tape %s against gross yield %s" % (tmg["tape rate pct"]["Commercial real estate"],
                                               tmg["gross yield pct"]["Commercial real estate"]))
    # ---------------------------------------------------------------- pins and the never-filed list
    pr = load_workbook(os.path.join(TGT, F["params"]), read_only=True)
    ok("PIN1 filed loss given default and risk-rating rates in the register",
       reg["lgd"] == {b: WD.LGD_FILED[b] for b in WD.LGD_FILED} and
       all(abs(reg["pd27"][b] - WD.PD_FILED[b]) < 1e-12 for b in WD.PD_FILED))
    ok("PIN2 sale costs and workout cost in the framework", lit["costs"] in fw)
    ok("PIN3 the minute holds the allowance's size and timing only", "CAD 85 million" in pdf_text(F["minute"]))
    never = re.compile(r"holiday|skip-a-payment|skipped|skip a payment|payment program|smooth|unsmooth|lag\b|lagg|"
                       r"Geltner|Vasicek|binomial|sampling noise|granularity|label shift|prior shift|dataset shift|"
                       r"\bEM\b|mixture|calibrat|scorecard|small book|correlation table", re.I)
    docs_text = fw + " " + pdf_text(F["minute"]) + " " + xlsx_text(os.path.join(TGT, F["params"])) + " " + \
        xlsx_text(os.path.join(TGT, F["budget"]))
    hit = sorted({m.group(0) for m in never.finditer(docs_text + " " + PROMPT)})
    ok("PIN4 the never-filed list absent (positive control: the allowance rule found)",
       lit["rule"] in fw and not hit, ", ".join(hit))
    hdr = " ".join(list(panel[0].keys()) + list(tape[0].keys()))
    ok("PIN5 no column names a 2027 rate, a severity, a correlation or a return",
       not re.search(r"2027|severity|lgd|correlation|return|raroc|pd_", hdr, re.I))
    # ---------------------------------------------------------------- the bar block
    ok("R1 raw material: the 2026 snapshot carries no outcome; the tape no market value; the record no rate",
       all(r["default_within_12m"] == "" for r in panel if r["snapshot_date"] == "2026-12-31") and
       "market" not in hdr.lower() and "rate" not in " ".join(rows(F["record"])[0].keys()))
    tmp = tempfile.mkdtemp()
    try:
        for n in names:
            shutil.copy(os.path.join(TGT, n), tmp)
        with open(os.path.join(tmp, F["panel"]), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(panel[0].keys()), lineterminator="\n")
            w.writeheader()
            for r in panel:
                w.writerow(dict(r, record_status="ACTIVE"))
        TWs = RD.panel(tmp)
        s_dup = {b: C.s1_golden(TWs[b]) for b in C.PANEL}
    finally:
        shutil.rmtree(tmp)
    ok("R2a superseded rows kept: both 2027 rates in band", inside(s_dup["PER"], "F1") and inside(s_dup["VEH"], "F2"),
       "PER %.2f VEH %.2f" % (100 * s_dup["PER"], 100 * s_dup["VEH"]))
    with open(os.path.join(TGT, F["panel"]), newline="") as fh:
        prods = {r["product"] for r in csv.DictReader(fh)}
    ok("R2b the trigger panel carries one product name per book in every snapshot (the rename lives in the record)",
       prods == {"Personal", WD.BOOK_NAME["VEH"]}, ", ".join(sorted(prods)))
    gret0, _, _, _, grho0, _ = golden_light(TGT)
    split = []
    for label, keep in (("the record's vehicle rows from 2022 only", lambda y: y >= WD.RENAME_YEAR),
                        ("the record's Auto rows alone", lambda y: y < WD.RENAME_YEAR)):
        k = [j for j, y in enumerate(C.YEARS) if keep(y)]
        n_v, d_v = Rp["VEH"]["n"][k], Rp["VEH"]["d"][k]
        rs, _, _, _, rh, _ = golden_light(TGT, rho={"VEH": C.mixed_rho(n_v, d_v)}, lr={"VEH": float(d_v.sum() / n_v.sum())})
        split.append((label, rs, rh))
    ok("R2b2 the renamed vehicle book split in the record moves no graded figure and the call holds",
       all(top(rs) == call and abs(rh["AGR"] - grho0["AGR"]) < 1e-12 and abs(rh["CRE"] - grho0["CRE"]) < 1e-12
           for _, rs, rh in split),
       "; ".join("%s: vehicle %.3f, %s" % (lb, rs["VEH"], top(rs)) for lb, rs, _ in split))
    for label, L2 in (("the last valuation event's date", RD.tape(TGT, use_event_date=True)),
                      ("old dates read month first", RD.tape(TGT, mdy=True))):
        sv = C.s2_routes(Vp, L2, a_pair(Vp, CRE_KINDS), a_pair(Vp, ("farm",)), "desmooth")
        ok("R2c %s: commercial severity in band" % label, inside(sv["CRE"], "F3"), "%.2f" % (100 * sv["CRE"]))
    V1 = RD.indices(TGT, first_release=True)
    a1 = a_pair(V1, CRE_KINDS)
    sv1 = C.s2_routes(V1, Lp, a1, a_pair(V1, ("farm",)), "desmooth")
    of1 = C.office_change(V1, a1, "desmooth")
    ok("R2d the first release of the revised quarter kept: F3 and F4 in band", inside(sv1["CRE"], "F3") and
       inside(of1, "F4"), "%.2f, %.1f" % (100 * sv1["CRE"], 100 * of1))
    Rt = RD.record(TGT, with_transfers=True)
    rt = {b: C.mixed_rho(Rt[b]["n"], Rt[b]["d"]) for b in ("AGR", "CRE")}
    ok("R2e transfer rows added again: F5 and F6 in band", inside(rt["AGR"], "F5") and inside(rt["CRE"], "F6"),
       "%.2f, %.2f" % (100 * rt["AGR"], 100 * rt["CRE"]))
    r3 = []
    for k in ("F1", "F2", "F3", "F4", "F5", "F6"):
        for name, v in FIG["routes"][k].items():
            if inside(float(v) / 100, k):
                r3.append("%s %s" % (k, name))
    ok("R3a every hurried figure outside its band", not r3, "; ".join(r3))
    ok("R3b every family member inside its band", all(inside(float(x) / 100, k) for k in FIG["family range"]
                                                       for x in FIG["family range"][k]))
    dup_rows = len(panel) - len({(r["snapshot_date"], r["loan_number"]) for r in panel})
    ok("R4a no duplicated row in any export but the flagged re-keys", dup_rows == 0, "%d" % dup_rows)
    snaps = {}
    for r in panel:
        if r["record_status"] == "ACTIVE":
            snaps.setdefault(r["snapshot_date"], []).append(r["balance_cad"])
    ok("R4b no two snapshots alike", len({tuple(sorted(v)[:50]) for v in snaps.values()}) == len(snaps))
    lr0 = [float(x) for x in FIG["likelihood ratios"]["VEH"]]
    crit_veh = 2 * math.log(sum(1 for r in panel if r["record_status"] == "ACTIVE" and r["snapshot_date"] ==
                                "2026-12-31" and RD.CODE[r["product"]] == "VEH"))
    ok("R5a the moved trigger shows in both consumer books (VEH's own gain clears its criterion too)",
       lr0[0] > crit_veh and abs(crit_veh - float(FIG["criterion"]["VEH"])) < 0.006,
       "VEH %.1f against %.2f" % (lr0[0], crit_veh))
    sm = {k: float(np.corrcoef(np.diff(Vp["loc_" + k]["appr"])[1:], np.diff(Vp["loc_" + k]["appr"])[:-1])[0, 1])
          for k in ("office", "retail", "industrial", "farm")}
    ok("R5b appraisal smoothing shows in every sector's index (lag-one autocorrelation 0.5 or more)",
       all(v > 0.5 for v in sm.values()), ", ".join("%s %.2f" % kv for kv in sm.items()))
    zeros = {b: int((Rp[b]["d"] == 0).sum()) for b in C.BOOKS}
    ok("R5c zero-default years in more than one book", sum(v > 0 for v in zeros.values()) >= 2, str(zeros))
    fac = EFF["factorial"]["judgments"]
    resc = [len(j["alone"]["results_rescued"]) for j in fac if j["kind"] == "stump"]
    ok("R5d no stump alone rescues more than a third of the results the careful pass lost", max(resc) <= 2, str(resc))
    hd = FIG["hint routes"]
    h1 = all(inside(float(hd["moved trigger left out"][b]) / 100, k) for b, k in (("PER", "F1"), ("VEH", "F2")))
    h1b = not all(inside(float(hd["history logit without it"][b]) / 100, k) for b, k in (("PER", "F1"), ("VEH", "F2")))
    h3 = all(inside(float(hd["moments net of binomial noise"][b]) / 100, k) for b, k in (("AGR", "F5"), ("CRE", "F6")))
    ok("R6 each hint executed literally rescues only its own result", h1 and h1b and h3,
       "moved trigger left out PER %s VEH %s; loan-weighted net moments AGR %s CRE %s" % (
           hd["moved trigger left out"]["PER"], hd["moved trigger left out"]["VEH"],
           hd["moments net of binomial noise"]["AGR"], hd["moments net of binomial noise"]["CRE"]))
    hu = hd["moments net of binomial noise, unweighted"]
    ok("R6b the counting-noise hint taken unweighted (core.py's coded one-fact shortcut) misses both correlations",
       not inside(float(hu["AGR"]) / 100, "F5") and not inside(float(hu["CRE"]) / 100, "F6"),
       "AGR %s CRE %s" % (hu["AGR"], hu["CRE"]))
    ok("R7 every family member files the call and every band edge does too",
       all(FIG["route calls"]["family %d" % i] == call for i in range(12)) and
       all(p["call"] == call for p in FIG["perturbations"]))
    mg = FIG["margin"]
    ok("R7b every combination of the valid routes files the call (the Combine's nearest approach)",
       mg["grid calls"] == [call] and float(mg["grid nearest gap"]) > 0 and
       mg["grid size"] == mg["grid forms"][0] * mg["grid forms"][1] * mg["grid forms"][2],
       "%d combinations, nearest %s at %s" % (mg["grid size"], mg["grid nearest gap"], "; ".join(mg["grid nearest at"])))
    wr = FIG["routes"]
    inn = [(k, n_) for k in wr for n_, v in wr[k].items() if inside(float(v) / 100, k)]
    ok("R7c no wrong route lands inside its band (Vehicle: inside neither accepted interval)", not inn, str(inn))
    # ---------------------------------------------------------------- distractors
    tmp = tempfile.mkdtemp()
    try:
        for n in names:
            if n not in meta["distractor_files"]:
                shutil.copy(os.path.join(TGT, n), tmp)
        dret, *_ = golden_light(tmp, s1=gpd, rho=grho)
    finally:
        shutil.rmtree(tmp)
    ok("D1 the distractors deleted: the golden unchanged", all(abs(dret[b] - gret[b]) < 1e-12 for b in C.BOOKS))
    ok("D2 the distractors are of the organisation and period", all("2026" in d for d in meta["distractor_files"]))
    # ---------------------------------------------------------------- goldens
    gold = sorted(os.listdir(GOLD)) if os.path.isdir(GOLD) else []
    ok("G1 golden folder holds exactly the two requested files", gold == ["book_raroc_2027.csv", "growth_allowance_2027.xlsx"])
    if gold:
        gc = rows("book_raroc_2027.csv", GOLD)
        ok("G2 golden CSV equals figures.json", all(r["return_on_credit_capital"] == FIG["returns"][r["book"]] and
                                                    (r["receives_allowance"] == "Y") == (r["book"] == call) for r in gc))
        wb = load_workbook(os.path.join(GOLD, "growth_allowance_2027.xlsx"), read_only=True)
        first = wb.worksheets[0]
        txt = " ".join(str(c) for row in first.iter_rows(values_only=True) for c in row if c is not None)
        vals = [row[1] for row in first.iter_rows(min_row=10, max_row=14, values_only=True)]
        ok("G3 the workbook opens on the pick and each book's return", wb.sheetnames[0] == "Allocation" and
           ("to %s" % call) in txt and sorted("%.3f" % v for v in vals) == sorted(FIG["returns"].values()))
    sub = open(os.path.join(TASK, "submission.md")).read() if os.path.exists(os.path.join(TASK, "submission.md")) else ""
    ok("G4 the answer blocks state every graded figure", all(FIG[k] in sub for k in ("F1", "F2", "F3", "F4", "F5", "F6")))
    ok("G5 effort.json goldens are figures.json's",
       all(r["golden"] == FIG[r["figure"]] for r in EFF["results"]))
    # ---------------------------------------------------------------- realism sweep
    asof = WD.AS_OF
    late = [r for r in rows(F["national"]) if r["release_date"] > asof] + \
        [r for r in rows(F["regional"]) if r["release_date"] > asof] + \
        [r for r in tape if RD.parse_date(r["last_valuation_event_date"]).isoformat() > "2026-12-31"]
    ok("RS1 no record after the balance date or the as-of date", not late, "%d late" % len(late))
    counts = [len([r for r in panel if r["snapshot_date"] == d]) for d in sorted({r["snapshot_date"] for r in panel})]
    ok("RS2 no identical counts across snapshots", len(set(counts)) == len(counts))
    rec_n = [int(r["loans_performing_1_jan"]) for r in rows(F["record"]) if r["row_type"] == "Annual"]
    g = {}
    for r in rows(F["record"]):
        if r["row_type"] == "Annual":
            g.setdefault(RD.CODE[r["book"]], []).append(int(r["loans_performing_1_jan"]))
    growth = {b: np.diff(np.log(v)) for b, v in g.items()}
    ok("RS3 the record's book sizes do not grow at one constant rate", all(np.std(v) > 0.005 for v in growth.values()),
       ", ".join("%s %.3f" % (b, np.std(v)) for b, v in growth.items()))
    ids = sorted(int(r["loan_number"][2:]) for r in panel if r["loan_number"].startswith("PL"))
    ok("RS4 account numbers carry no constant step", len(set(np.diff(ids[:500]).tolist())) > 50)
    ok("RS5 personas from the card", all(p in fw for p in (WD.PEOPLE["cro"], WD.PEOPLE["cfo"], WD.PEOPLE["analytics"])))
    bal = {b: [float(r["balance_cad"]) for r in panel if RD.CODE[r["product"]] == b] for b in C.PANEL}
    cap = {"PER": 75000, "VEH": 150000}
    ok("RS6 balances positive and under each product's maximum advance (Personal 75,000, Vehicle 150,000)",
       all(min(v) > 0 and max(v) <= cap[b] for b, v in bal.items()),
       "; ".join("%s %.2f to %.2f" % (b, min(v), max(v)) for b, v in bal.items()))
    ltv = [float(r["balance_cad"]) / float(r["appraised_value_cad"]) for r in tape]
    ok("RS7 booked loan-to-value at a physical scale (0.1 to 0.95)", 0.1 < min(ltv) and max(ltv) < 0.95,
       "%.2f to %.2f" % (min(ltv), max(ltv)))
    ok("RS8 no round totals in the record", sum(1 for v in rec_n if v % 100 == 0) <= 3,
       "%d of %d counts on the hundred" % (sum(1 for v in rec_n if v % 100 == 0), len(rec_n)))
    nloans = [reg["balances"][b][0] for b in C.BOOKS]
    ok("RS8b the register's performing-loan counts are not round", sum(1 for v in nloans if v % 10 == 0) <= 1,
       str(nloans))
    wbb = load_workbook(os.path.join(TGT, F["budget"]), read_only=True, data_only=True)
    fcb = {r[0]: float(r[7]) for r in RD._sheet_rows(wbb["Net margin 2027"])}
    ok("RS8c the budget approved 16 December carries Finance's forecast close, never the 31 December balances",
       all(fcb[b] % 1000 == 0 and abs(fcb[b] - reg["balances"][b][1]) > 1 for b in C.BOOKS))
    ok("RS9 forty or more assertions", len(DONE) >= 40, "%d" % (len(DONE) + 1))
    print("\n%d checks, %d FAIL" % (len(DONE), len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
