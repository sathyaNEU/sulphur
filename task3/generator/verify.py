"""The independent verifier (dataset-generation section 11): every graded figure, the call, and the readings the
Step-by-Step states, re-derived from target/ alone with its own parsing and its own fits (pandas and numpy; nothing
imported from core.py, reader.py or the generator), then compared with figures.json, the golden CSV and workbook and
submission.md. Exits 1 on any disagreement.

    python3 task3/generator/verify.py
"""
import csv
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

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
T = os.path.join(TASK, "target")
GD = os.path.join(TASK, "golden")
F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
SUB = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
KNOTS = np.array([2.0, 4.0, 7.0, 11.0, 16.0, 24.0])
BAND_APC = ["AM", "MID", "PM", "EVE"]
BAND_LOG = ["AM peak", "Midday", "PM peak", "Evening"]
BAD = []


def say(cond, what):
    print("%s  %s" % ("PASS" if cond else "FAIL", what))
    if not cond:
        BAD.append(what)


# ------------------------------------------------------------------------------------------------ the registers
rr = pd.read_csv(os.path.join(T, "route_register.csv"), dtype=str, keep_default_na=False)
rr = rr[rr["corridor"] != ""]
CORR = sorted(rr["corridor"].unique())
num = {}
for _, x in rr.iterrows():
    num[int(x["route"])] = int(x["route"])
    if x["previous_route"]:
        num[int(x["previous_route"])] = int(x["route"])
corr_of = {int(x["route"]): CORR.index(x["corridor"]) for _, x in rr.iterrows()}
NC, NB = len(CORR), 4
fleet = pd.read_csv(os.path.join(T, "fleet_sensor_register.csv"))
doors = fleet.groupby("apc_sensor_type")["doors"].first().to_dict()


def policy_share():
    t = subprocess.run(["pdftotext", os.path.join(T, "revenue_protection_policy.pdf"), "-"], capture_output=True,
                       text=True).stdout
    t = re.sub(r"\s+", " ", t)
    m = re.search(r"when (\d+) per cent of the fare revenue", t)
    return int(m.group(1)) / 100.0


def workbook_table(name, sheet, cols):
    ws = openpyxl.load_workbook(os.path.join(T, name), data_only=True)[sheet]
    out = {}
    for row in ws.iter_rows(values_only=True):
        if row and row[0] in CORR:
            out[row[0]] = [row[c] for c in cols]
    return out


plan = workbook_table("service_plan_2027.xlsx", "2027 factors", [2])
costs = workbook_table("cost_schedule_2027.xlsx", "Program cost 2027", [5])
fares = workbook_table("cost_schedule_2027.xlsx", "Average fare 2026", [1])
growth = np.array([plan[c][0] for c in CORR])
fare = np.array([fares[c][0] for c in CORR])
cost = np.array([costs[c][0] for c in CORR])
line = cost / policy_share()

# ------------------------------------------------------------------------------------------------ the counters
a = pd.read_csv(os.path.join(T, "apc_stop_counts_2026.csv"), dtype={"load_id": str, "sensor_type": str})
a = a[a["in_service"] == "Y"].copy()
a["typ"] = a["sensor_type"].str.upper()
first = a.groupby(["service_month", "route", "direction_id", "time_band", "typ"])["load_id"].transform("min")
a = a[a["load_id"] == first]
a["rt"] = a["route"].map(num)
a["c"] = a["rt"].map(corr_of)
a["b"] = a["time_band"].map(BAND_APC.index)
a["doors"] = a["typ"].map(doors)
cell = ["rt", "direction_id", "b", "typ", "service_month"]
st = a.groupby(cell + ["stop_code"], as_index=False).agg(on=("pass_on", "sum"), off=("pass_off", "sum"),
                                                        trips=("trips", "sum"), c=("c", "first"), doors=("doors", "first"))
grp = ["rt", "direction_id", "b", "typ"]
# trips per group: each cell's trips counted once
ct = st.groupby(cell, as_index=False)["trips"].first()
gtrips = ct.groupby(grp)["trips"].sum().rename("gtrips")
gstop = st.groupby(grp + ["stop_code"], as_index=False).agg(s=("on", "sum"), s2=("off", "sum"))
gstop["pp"] = gstop["s"] + gstop["s2"]
st = st.merge(gstop[grp + ["stop_code", "pp"]], on=grp + ["stop_code"]).merge(gtrips.reset_index(), on=grp)
st["x"] = st["pp"] / st["gtrips"] / st["doors"]


def basis(x):
    return np.column_stack([np.clip((x - KNOTS[k]) / (KNOTS[k + 1] - KNOTS[k]), 0, 1) for k in range(len(KNOTS) - 1)])


Bm = basis(st["x"].to_numpy())
K = Bm.shape[1]
on, off = st["on"].to_numpy(float), st["off"].to_numpy(float)
gkey = st.groupby(grp).ngroup().to_numpy()
coef = {}
for typ in sorted(st["typ"].unique()):
    m = (st["typ"] == typ).to_numpy()
    gk = gkey[m]
    u, inv = np.unique(gk, return_inverse=True)
    A = np.zeros((len(u), K))
    Bf = np.zeros((len(u), K))
    np.add.at(A, inv, Bm[m] * on[m][:, None])
    np.add.at(Bf, inv, Bm[m] * off[m][:, None])
    so = np.bincount(inv, on[m])
    sf = np.bincount(inv, off[m])
    wv = 1 / np.sqrt(so + sf)
    Xm = np.hstack([A, -Bf]) * wv[:, None]
    yv = -(so - sf) * wv
    co = np.linalg.lstsq(Xm, yv, rcond=None)[0]
    coef[typ] = (co[:K], co[K:])
CON = np.array([coef[t][0] for t in st["typ"]])
COFF = np.array([coef[t][1] for t in st["typ"]])
o = on * (1 + (CON * Bm).sum(1))
f = off * (1 + (COFF * Bm).sum(1))
st["o"], st["f"] = o, f
cs = st.groupby(cell, as_index=False).agg(o=("o", "sum"), f=("f", "sum"), on=("on", "sum"), off=("off", "sum"),
                                          c=("c", "first"))
cs["board"] = (cs["o"] + cs["f"]) / 2
cs["mean"] = (cs["on"] + cs["off"]) / 2
cs["larger"] = np.maximum(cs["on"], cs["off"])


def by_cb(col):
    out = np.zeros((NC, NB))
    np.add.at(out, (cs["c"].to_numpy(), cs["b"].to_numpy()), cs[col].to_numpy())
    return out / 1e3


Bg, Braw, Bmean, Bmax = by_cb("board"), by_cb("on"), by_cb("mean"), by_cb("larger")

# ------------------------------------------------------------------------------------------------ the check log
c = pd.read_csv(os.path.join(T, "inspection_checks_2024_2026.csv"), dtype={"ride_stop_seq": str})
ci = c["route"].map(num).map(corr_of).to_numpy()
cb = c["time_band"].map(BAND_LOG.index).to_numpy()
u = (c["team_dress"].str.upper() == "U").to_numpy(float)
k = c["ride_stop_seq"].str.replace("B+", "", regex=False).replace("B", "0").astype(int).to_numpy(float)
h = c["min_since_sweep_start"].to_numpy(float) / 60
n = c["riders_checked"].to_numpy(float)
y = c["riders_no_valid_fare"].to_numpy(float)
lev = ci * NB + cb
L = np.zeros((len(c), NC * NB))
L[np.arange(len(c)), lev] = 1
cond = np.column_stack([u, k, u * k, h])


def poisson(Xm, it=80):
    b = np.zeros(Xm.shape[1])
    b[:NC * NB] = np.log(y.sum() / n.sum())
    for _ in range(it):
        eta = Xm @ b
        mu = n * np.exp(eta)
        z = eta + (y - mu) / mu
        nb = np.linalg.solve(Xm.T @ (Xm * mu[:, None]), Xm.T @ (mu * z))
        done = np.abs(nb - b).max() < 1e-11
        b = nb
        if done:
            break
    return b


beta = poisson(np.hstack([L, cond]))
rate = np.exp(beta[:NC * NB]).reshape(NC, NB)
# the regression read at each corridor's own conditions (the rigorous standard route)
mix = np.array([(cond[ci == i] * n[ci == i, None]).sum(0) / n[ci == i].sum() for i in range(NC)])
rate_obs = np.exp(beta[:NC * NB].reshape(NC, NB) + (mix @ beta[NC * NB:])[:, None])
nn = np.zeros((NC, NB))
yy = np.zeros((NC, NB))
np.add.at(nn, (ci, cb), n)
np.add.at(yy, (ci, cb), y)
strat = yy / nn


def lost(Bcb, r_):
    return (Bcb * r_).sum(1) * growth * fare


def share(Bcb, r_):
    return (Bcb * r_).sum(1) / Bcb.sum(1)


def fund(v):
    return [CORR[i] for i in range(NC) if v[i] >= line[i]]


golden = lost(Bg, rate)
holt, garrow = CORR.index("Holt"), CORR.index("Garrow")
print("verify: %d counter stop rows kept, %d checks; Holt %.1f thousand, Garrow %.3f per cent" % (
    len(st), len(c), Bg[holt].sum(), 100 * share(Bg, rate)[garrow]))
# ------------------------------------------------------------------------------------------------ against figures.json
say(round(Bg[holt].sum()) == F["holt_boardings_2026"], "C1 Holt boardings 2026: %.1f against %s" % (
    Bg[holt].sum(), F["holt_boardings_2026"]))
say(round(100 * share(Bg, rate)[garrow], 2) == F["garrow_no_fare_pct"], "C2 Garrow share: %.3f against %s" % (
    100 * share(Bg, rate)[garrow], F["garrow_no_fare_pct"]))
for i, cn in enumerate(CORR):
    say(round(golden[i], 1) == F["lost_2027"][cn], "lost 2027 %s: %.2f against %s" % (cn, golden[i], F["lost_2027"][cn]))
    b = F["lost_2027_bands"][cn]
    say(b[0] <= golden[i] <= b[1], "lost 2027 %s inside its stated band %s" % (cn, b))
    cc = F["corridors"][cn]
    say(round(Bg[i].sum()) == cc["boardings_2026"] and round(100 * share(Bg, rate)[i], 2) == cc["no_fare_pct"] and
        round(line[i], 1) == cc["line"], "%s boardings, share and line agree" % cn)
say(fund(golden) == F["call"], "the call: %s" % ", ".join(fund(golden)))
S = F["steps"]
pairs = [("Holt recorded", Braw[holt].sum(), S["holt_recorded"], 0), ("Holt to the mean", Bmean[holt].sum(),
                                                                        S["holt_to_mean"], 0),
         ("Holt larger side", Bmax[holt].sum(), S["holt_larger_side"], 0),
         ("Garrow recorded share", 100 * share(Bg, strat)[garrow], S["garrow_recorded_pct"], 2),
         ("network recorded share", 100 * y.sum() / n.sum(), S["recorded_rate_network_pct"], 2)]
for nm, v, want, dp in pairs:
    say(round(v, dp) == want, "%s: %.3f against %s" % (nm, v, want))
for nm, v in (("reflex", lost(Braw, strat)), ("sb_lost", lost(Braw, rate)), ("se_lost", lost(Bg, strat)),
              ("rigorous", lost(Bmean, rate_obs))):
    say(all(round(v[i], 1) == S[nm][cn] for i, cn in enumerate(CORR)), "%s route by corridor agrees" % nm)
direct = lost(Braw, np.repeat((np.bincount(ci, y, NC) / np.bincount(ci, n, NC))[:, None], NB, 1))
say(all(round(direct[i], 1) == S["direct"][cn] for i, cn in enumerate(CORR)), "direct route by corridor agrees")
say(fund(lost(Braw, strat)) == ["Ashby", "Brook"], "the records read as they stand fund Ashby and Brook only")
# ------------------------------------------------------------------------------------------------ the records' own checks
# read at the conditions observed, the joint fit returns the recorded counts in every corridor and band
fitted = n * np.exp(np.hstack([L, cond]) @ beta)
fc = np.zeros((NC, NB))
np.add.at(fc, (ci, cb), fitted)
say(np.allclose(fc, yy, rtol=1e-6), "the joint fit's counts equal the recorded counts in every corridor and band")
say(round(100 * share(Bg, strat)[garrow], 2) == S["garrow_recorded_pct"] and int(nn.min()) == S["smallest_cell_riders"],
    "Garrow's recorded share %.2f; the smallest corridor and band holds %d riders checked" % (
        100 * share(Bg, strat)[garrow], nn.min()))
below = 1 - share(Bg, strat) / share(Bg, rate)
above = share(Bg, rate) / share(Bg, strat) - 1
say([round(100 * below.min(), 1), round(100 * below.max(), 1)] == S["recorded_below_fitted_pct"] and
    [round(100 * above.min(), 1), round(100 * above.max(), 1)] == S["fitted_above_recorded_pct"],
    "recorded shares %.1f to %.1f per cent below the fitted (fitted %.1f to %.1f above)" % (
        100 * below.min(), 100 * below.max(), 100 * above.min(), 100 * above.max()))
nfac = (Bg * rate).sum() / (Bg * strat).sum()
nfl = lost(Bg, strat * nfac)
say(round(nfac, 3) == S["network_factor"] and round(100 * share(Bg, strat * nfac)[garrow], 2) == S["garrow_network_factor_pct"]
    and all(round(nfl[i], 1) == S["network_factor_lost"][cn] for i, cn in enumerate(CORR)),
    "the network factor %.3f: Garrow %.2f, Calder %.1f, Holt %.1f" % (nfac, 100 * share(Bg, strat * nfac)[garrow],
                                                                     nfl[CORR.index("Calder")], nfl[holt]))
# the same fit read at the two other recording conditions (a uniformed team at the first stop at hour zero; plain
# clothes at the first stop one hour in), and what the check rows show at the boarding stop one to two hours in
for key, bump in (("read_uniformed", beta[NC * NB]), ("read_hour_one", beta[NC * NB + 3])):
    rr_ = rate * np.exp(bump)
    lr = lost(Bg, rr_)
    want = S["readings"][key]
    say(round(100 * share(Bg, rr_)[garrow], 2) == want["garrow_pct"] and fund(lr) == want["files"] and
        all(round(lr[i], 1) == want["lost"][cn] for i, cn in enumerate(CORR)),
        "the fit read at %s: Garrow %.2f, funds %s" % (want["label"], 100 * share(Bg, rr_)[garrow], ", ".join(fund(lr))))
say(fund(lost(Bg, rate * np.exp(beta[NC * NB]))) == ["Ashby", "Brook"] and
    fund(lost(Bg, rate * np.exp(beta[NC * NB + 3]))) == ["Ashby", "Brook", "Garrow"],
    "read uniformed the fit funds Ashby and Brook only; read at hour one, Ashby, Brook and Garrow")
win = (h >= 1.0) & (h < 2.0)
pa, pb = (u == 0) & (k == 0) & win, (u == 1) & (k == 0) & win
shr = lambda m: y[m].sum() / n[m].sum()
pn = S["pins"]
say(round(100 * shr(pa), 2) == pn["plain_pct"] and round(100 * shr(pb), 2) == pn["uniformed_pct"] and
    [int(pa.sum()), int(pb.sum())] == pn["checks"] and [round(n[pa].mean(), 1), round(n[pb].mean(), 1)] == pn["riders"],
    "at the boarding stop one to two hours in: plain clothes %.2f (%d checks), uniformed %.2f (%d)" % (
        100 * shr(pa), pa.sum(), 100 * shr(pb), pb.sum()))
say([round(shr(pa & (ci == i)) / shr(pb & (ci == i)), 2) for i in range(NC)] == pn["by_corridor"] and
    [round(shr((u == 0) & (k == j) & win) / shr((u == 1) & (k == j) & win), 2) for j in range(5)] == pn["by_stop"],
    "plain over uniformed by corridor and by stop order re-derived")
say(round(h[u == 0].min(), 2) == pn["first_plain_h"] and int(((u == 1) & (k == 0) & (h < 0.25)).sum()) == pn["early_uniformed"],
    "the earliest plain-clothes check at %.2f hours; %d uniformed first-stop checks in a sweep's first quarter hour" % (
        h[u == 0].min(), ((u == 1) & (k == 0) & (h < 0.25)).sum()))
# annex A's single-file tolerance laid flat on the recorded passages
vend = lost(Braw * 1.01, rate)
say(round(Braw[holt].sum() * 1.01) == S["holt_vendor"] and all(round(vend[i], 1) == S["vendor_lost"][cn] for i, cn in enumerate(CORR)),
    "annex A's 1 per cent laid flat: Holt %.0f thousand" % (Braw[holt].sum() * 1.01))
# the condition profile: recorded against fitted no-fare riders over dress x stop order x hours, per 100 recorded
pkey = (u.astype(int) * 4 + np.minimum(k, 3).astype(int)) * 4 + np.digitize(h, [1.0, 2.0, 4.0])


def profile(fit_):
    o_, f_ = np.bincount(pkey, y, 32), np.bincount(pkey, fit_, 32)
    return 100 * np.abs(o_ - f_).sum() / o_.sum()


pc = S["condition_check"]
for nm, v in (("golden", profile(fitted)), ("recorded", profile(strat[ci, cb] * n)),
              ("corridor_rate", profile((np.bincount(ci, y, NC) / np.bincount(ci, n, NC))[ci] * n)),
              ("network_factor", profile(strat[ci, cb] * nfac * n))):
    say(round(v, 2) == pc[nm], "condition profile, %s: %.2f against %s" % (nm, v, pc[nm]))
# the counters' closing gap and type disagreement
trips = ct.set_index(cell)["trips"]
cs2 = cs.set_index(cell)
cs2["n"] = trips.reindex(cs2.index).to_numpy(float)


def counter_stat(o_, f_, board):
    gap = 100 * np.abs(o_ - f_).sum() / (o_ + f_).sum()
    d = pd.DataFrame({"s": board / cs2["n"].to_numpy()}, index=cs2.index).reset_index()
    wide = d.pivot_table(index=["rt", "direction_id", "service_month", "b"], columns="typ", values="s", aggfunc="sum")
    tab = np.zeros((3, NB))
    for j, t in enumerate("ABC"):
        for b in range(NB):
            m = wide.index.get_level_values("b") == b
            sub = wide[m][[t, "D"]].dropna()
            tab[j, b] = sub[t].sum() / sub["D"].sum()
    return gap, 100 * np.abs(tab - 1).max(), tab


cc = S["counter_check"]
for nm, o_, f_, board in (("golden", cs2["o"], cs2["f"], (cs2["o"] + cs2["f"]) / 2),
                          ("raw", cs2["on"], cs2["off"], cs2["on"]),
                          ("to_mean", cs2["on"], cs2["off"], (cs2["on"] + cs2["off"]) / 2),
                          ("to_max", cs2["on"], cs2["off"], np.maximum(cs2["on"], cs2["off"]))):
    g_, dv, tab = counter_stat(o_.to_numpy(), f_.to_numpy(), board.to_numpy())
    say(round(g_, 2) == cc[nm]["closing_gap"] and round(dv, 1) == cc[nm]["type_disagreement"] and
        [round(x, 3) for x in tab[0]] == cc[nm]["a_over_d"],
        "counter checks, %s: closing gap %.2f, type disagreement %.1f, A over D %s" % (
            nm, g_, dv, np.round(tab[0], 3).tolist()))
# the fitted miss, per cent of true passages, at the stated loads
cv = S["curve"]
for t in "ABCD":
    for side, key in ((0, "miss_in_pct"), (1, "miss_out_pct")):
        v = coef[t][side] @ basis(np.array(cv["loads"])).T
        say([round(100 * (1 - 1 / (1 + x)), 1) for x in v] == cv[key][t], "fitted miss, type %s, %s" % (t, key[5:-4]))
cr = S["counter_record"]
below_cells = (cs["off"] < cs["on"]).mean()
say(round(100 * below_cells, 1) == cr["out_below_in_pct"] and len(cs) == cr["trip_groups"] and
    st.groupby(grp).ngroups == cr["load_groups"], "passages out below in on %.1f per cent of %d trip groups; %d load groups" % (
        100 * below_cells, len(cs), st.groupby(grp).ngroups))
# ------------------------------------------------------------------------------------------------ the deliverables
rows = {r_["corridor"]: r_ for r_ in csv.DictReader(open(os.path.join(GD, "corridor_lost_fares_2027.csv"),
                                                         encoding="utf-8"))}
for i, cn in enumerate(CORR):
    r_ = rows[cn]
    say(int(r_["boardings_2026_thousand"]) == round(Bg[i].sum()) and
        r_["no_fare_share_no_inspector_pct"] == "%.2f" % (100 * share(Bg, rate)[i]) and
        r_["lost_fare_revenue_2027_cad_thousand"] == "%.1f" % golden[i] and r_["line_cad_thousand"] == "%.1f" % line[i]
        and r_["clears_line"] == ("yes" if golden[i] >= line[i] else "no"), "golden CSV %s re-derived" % cn)
ws = openpyxl.load_workbook(os.path.join(GD, "inspection_program_2027.xlsx"), data_only=True)["Call"]
got = {row[0]: row for row in ws.iter_rows(values_only=True) if row and row[0] in CORR}
for i, cn in enumerate(CORR):
    say(got[cn][4] == round(golden[i], 1) and got[cn][2] == round(Bg[i].sum()) and abs(got[cn][9] - line[i]) < 0.05,
        "workbook first sheet %s re-derived" % cn)
say("**%s thousand boardings**" % "{:,}".format(int(round(Bg[holt].sum()))) in SUB, "submission component 1 re-derived")
say("**%.2f per cent**" % (100 * share(Bg, rate)[garrow]) in SUB, "submission component 2 re-derived")
fr = re.search(r"## Final Recommendation\n\n(.+?)\n", SUB).group(1)
say(fr.startswith("Fund the fare inspection program in 2027 on %s and %s" % (", ".join(fund(golden)[:-1]),
                                                                          fund(golden)[-1])), "the recommendation names "
    "the set re-derived")
# ------------------------------------------------------------------------------------------------ the third ruling
PJ = json.load(open(os.path.join(TASK, "pipeline.json"), encoding="utf-8"))["core"]["bands"]
say(F["holt_boardings_2026_band"] == PJ["C1 Holt boardings 2026 (thousand)"] and
    F["garrow_no_fare_pct_band"] == PJ["C2 Garrow no-fare rate (per cent)"] and
    all(F["lost_2027_bands"][cn] == PJ[cn] for cn in CORR), "the ten bands are pipeline.json's core bands")
say(S["variants"] == 1007, "the battery is 1,007 pairs beside the golden")
eb_, cb_ = S["condition_rebuilds"], S["counter_rebuilds"]
say((eb_["admitted"], eb_["banded"], eb_["refused"]) == (7, 21, 42) and (cb_["admitted"], cb_["refused"]) == (36, 34),
    "share rebuilds 7 admitted, 21 banded, 42 refused; counter rebuilds 36 admitted, 34 refused")
shipped = SUB + " " + open(os.path.join(GD, "corridor_lost_fares_2027.csv"), encoding="utf-8").read() + " " + " ".join(
    str(v) for ws_ in openpyxl.load_workbook(os.path.join(GD, "inspection_program_2027.xlsx"), data_only=True)
    for row in ws_.iter_rows(values_only=True) for v in row if v is not None)
say(not re.search(r"(?<![\d.])2 ?(per ?cent|%)|two per cent", shipped, re.I), "no 2 per cent in submission.md or the goldens")
prm = open(os.path.join(TASK, "prompt.txt"), encoding="utf-8").read()
say("when they see no inspector about" in prm and SUB.count("when they see no inspector about") >= 3,
    "the prompt's phrase, mirrored where the blocks name the rate")
if BAD:
    print("verify: %d disagreement(s)" % len(BAD))
    sys.exit(1)
print("verify: every figure re-derived from target/ alone")
