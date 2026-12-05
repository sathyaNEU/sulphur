"""The generator's assertions on the cut pack (dataset-generation section 11): the input gates, the bar block (R1 to
R7), every fork row of the design note that the data settle (SF), the pack's golden against the world's, and the
realism sweep. Reads target/, figures.json, effort.json and metadata.json; rebuilds the world from core.py only to
compare. Exit 1 on any FAIL.

    python3 task29/generator/checks.py
"""
import datetime as dt
import json
import os
import re
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402
import docs  # noqa: E402
import reader  # noqa: E402
import render  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
E = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
META = json.load(open(os.path.join(TASK, "metadata.json"), encoding="utf-8"))
CH = core.CH
FN = render.FILES
FAILS = []
COUNT = [0]


def check(label, cond, detail=""):
    COUNT[0] += 1
    print("%s %s%s" % ("PASS" if cond else "FAIL", label, (" (%s)" % (detail,)) if detail != "" else ""))
    if not cond:
        FAILS.append(label)


def cls(x, m):
    return sum(1 for l in sorted(core.LINES[m]) if x >= l)


def inband(x, m):
    lo, hi = F["band"][m]
    return lo <= x <= hi


NEAR_MISS = 1.5     # corelib's earning rule: a figure is lost only outside its band stretched by this about the golden


def earned(x, m):
    g, (lo, hi) = F["rate"][m], F["band"][m]
    return g - NEAR_MISS * (g - lo) <= x <= g + NEAR_MISS * (hi - g)


def calls(fig):
    return tuple(cls(fig[m], m) for m in CH)


def gold_call():
    return calls(F["rate"])


def path(name):
    return os.path.join(TARGET, name)


def csv(name):
    return pd.read_csv(path(name), dtype=str, keep_default_na=False)


def to_day(s):
    """A date column in either of the systems' layouts: ISO, day-first with a time, or the migration week's
    eight digits."""
    s = pd.Series(s, dtype=str).str.slice(0, 10)
    iso = s.str.match(r"^\d{4}-\d{2}-\d{2}$")
    dmy = s.str.match(r"^\d{2}/\d{2}/\d{4}$")
    raw = s.str.match(r"^\d{8}$")
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    out[iso] = pd.to_datetime(s[iso], format="%Y-%m-%d")
    out[dmy] = pd.to_datetime(s[dmy], format="%d/%m/%Y")
    out[raw] = pd.to_datetime(s[raw], format="%Y%m%d")
    return out


def pdf_texts():
    from pypdf import PdfReader
    out = {}
    for f in sorted(os.listdir(TARGET)):
        if f.endswith(".pdf"):
            r = PdfReader(path(f))
            txt = " ".join(p.extract_text() or "" for p in r.pages)
            mod = r.metadata.get("/CreationDate")
            out[f] = (re.sub(r"\s+", " ", txt), str(mod))
    return out


def main():
    files = sorted(f for f in os.listdir(TARGET) if not f.startswith("."))

    # ------------------------------------------------------------------------------------------- input gates
    check("G1 ten or more usable files", len(files) >= 10, len(files))
    cat = {"csv": "spreadsheet", "xlsx": "spreadsheet", "pdf": "text"}
    check("G2 two or more file categories", len({cat.get(f.rsplit(".", 1)[-1]) for f in files} - {None}) >= 2)
    nrows = {f: sum(1 for _ in open(path(f), encoding="utf-8")) - 1 for f in files if f.endswith(".csv")}
    big = sorted(nrows.values())
    check("G3 a CSV of 20,000 rows or more", big[-1] >= 20000, big[-1])
    check("G4 a second large CSV, ten printed pages or more", big[-2] >= 500, big[-2])
    dist = META["distractor_files"]
    code = "".join(open(os.path.join(HERE, m), encoding="utf-8").read() for m in ("core.py", "reader.py", "results.py"))
    check("G5 two or more distractors ship and the golden reads none of them",
          len(dist) >= 2 and all(d in files for d in dist) and not any(d in code for d in dist))
    describes = re.compile(r"readme|dictionar|field.?guide|manifest|notes|schema|codebook|glossary|about", re.I)
    import openpyxl
    sheets_ = []
    for f in files:
        if f.endswith(".xlsx"):
            wb = openpyxl.load_workbook(path(f))
            sheets_ += [(f, ws.title, ws.sheet_state) for ws in wb.worksheets]
    check("G6 no file or sheet describes the data",
          not any(describes.search(f) for f in files) and not any(describes.search(s) for _, s, _ in sheets_))
    check("G7 metadata.json records source, pull date and license for every shipped file",
          set(META["files"]) == set(files) and all({"covers", "pulled", "license", "source"} <= set(v)
                                                    for v in META["files"].values()))
    stumpy = re.compile(r"reject|inferen|haircut|verified|unconfirmed|convention|(?<![a-z])ratio|strict|lenient|"
                        r"hidden|genuine|clean|adjust", re.I)
    check("G8 no file or sheet name names a correction",
          not any(stumpy.search(f) for f in files) and not any(stumpy.search(s) for _, s, _ in sheets_))

    # -------------------------------------------------------------------------- the world and the pack, side by side
    W = core.build_world()
    CW = core.Core(W)
    gw = {m: float(v) for m, v in CW.figures().items()}
    tr = core.truth(W)
    P = render.Pack(W)
    R = reader.read(TARGET)
    CR = core.Core(R)
    fa = R["frame"]
    no = fa["no"].to_numpy()
    widx = pd.Series(np.arange(W["n"]), index=P.app_no)[no].to_numpy()

    # ------------------------------------------------------------------------------------------------------- R1
    app = csv(FN["apps"])
    loans_raw = csv(FN["loans"])
    hub = csv(FN["hub"])
    st = csv(FN["starter"])
    fi = csv(FN["fraud"])
    reg = csv(FN["intro"])
    rota = csv(FN["rota"])
    need = ["application_score", "net_monthly_income_cad", "income_evidenced_by", "monthly_debt_service_cad",
            "linked_applications", "decision_route", "final_status", "repeat_of", "introducer_id", "channel"]
    check("R1a the applications carry the raw fields every estimate reads", all(c in app.columns for c in need))
    result_col = re.compile(r"fraud|verif|reason|check|strict|convention|haircut|genuine|true|score_band|ratio",
                            re.I)
    record_cols = [(f, c) for f in (FN["apps"], FN["loans"], FN["starter"], FN["hub"], FN["fraud"], FN["intro"],
                                    FN["rota"]) for c in csv(f).columns[:0].tolist() + list(pd.read_csv(path(f),
                                                                                                  nrows=0).columns)]
    check("R1b no record column holds a result (a fraud marker, a verified income, a reason, a check, a strictness)",
          not any(result_col.search(c) for _, c in record_cols))
    check("R1c the starter book carries exactly two outcome fields",
          list(st.columns) == ["starter_account", "application_ref", "booking_date", "amount_cad",
                               "weekly_instalment_cad", "term_weeks", "arrears_2plus_ever", "default_12m"])
    check("R1d the hub log carries no reason, check result or note",
          list(hub.columns) == ["application_ref", "credit_hub", "underwriter_id", "allocated_utc", "decided_utc",
                                "decision", "starter_offer"])
    score, ch, dti = R["score"], R["ch"], R["dti_rec"]
    exp = np.where(score < 560, "DECLINE SCORE",
                   np.where((score < 620) & ~core.REFER[ch], "DECLINE SCORE",
                            np.where(dti > core.CAP, "DECLINE AFFORDABILITY",
                                     np.where(score >= 620, "AUTO APPROVE", "REFER CREDIT HUB"))))
    check("R1e the recorded route recomputes from the score and the two money columns on every first application",
          (fa["decision_route"].to_numpy() == exp).all())
    same = []
    for k in ("ch", "band", "sband", "kg", "booked", "isref", "bad", "cb", "cb_bad", "cb_arr", "confirmed",
              "investigated", "rec_pass"):
        same.append(k if (np.asarray(R[k]) == np.asarray(W[k])[widx]).all() else "!" + k)
    bb = R["booked"] & R["bad"]
    same.append("t" if (R["t"][bb] == np.minimum(W["t"][widx][bb], 6)).all() else "!t")
    q = R["isref"] & R["rec_pass"]
    same.append("approved" if (R["approved"][q] == W["approved"][widx][q]).all() else "!approved")
    pairs_uw = set(zip(R["uw"][q].tolist(), W["uw"][widx][q].tolist()))
    same.append("uw" if len(pairs_uw) == len({a for a, _ in pairs_uw}) == len({b for _, b in pairs_uw}) == 64
                else "!uw")
    qi = R["intro"]
    pairs_src = set(zip(R["src"][qi].tolist(), W["src"][widx][qi].tolist()))
    same.append("src" if len(pairs_src) == len({a for a, _ in pairs_src}) == len({b for _, b in pairs_src})
                else "!src")
    check("R1f every array the estimators read is the world's, row for row", not any(s.startswith("!") for s in same),
          ", ".join(s for s in same if s.startswith("!")))
    for m in CH:
        check("R1g %s: the golden from the cut pack equals core.py's world golden" % m,
              abs(F["rate"][m] - gw[m]) < 0.0006, "%.4f against %.4f" % (F["rate"][m], gw[m]))
    check("R1h the golden sits within 0.1 of the world's truth on every channel (the seed's criterion)",
          all(abs(gw[m] - tr[m]) < 0.1 for m in CH), {m: round(gw[m] - tr[m], 3) for m in CH})

    # ------------------------------------------------------------------------- R2, each mess item real and neutral
    recv = app["received"]
    after = to_day(recv) >= pd.Timestamp(render.RELEASE)
    pref = app["application_id"].str.match(r"^[A-Z]{2}-")
    check("R2a ids carry the channel prefix exactly from the origination system's release", (pref == after).all())
    nums = reader._num(app["application_id"])
    lnum = loans_raw["application_ref"].astype(np.int64)
    raw_join = loans_raw["application_ref"].isin(set(app["application_id"]))
    check("R2a' every loan resolves once ids are read as numbers, and a string join misses the post-release book",
          pd.Series(nums).is_unique and lnum.isin(set(nums)).all() and 0.3 < raw_join.mean() < 0.7,
          "string join matches %.3f" % raw_join.mean())
    iso = recv.str.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")
    dmy = recv.str.match(r"^\d{2}/\d{2}/\d{4} \d{2}:\d{2}$")
    days = to_day(recv)
    check("R2b received dates change layout at the release and all fall in the window",
          ((iso & ~after) | (dmy & after)).all() and days.min() >= pd.Timestamp(render.WIN0)
          and days.max() <= pd.Timestamp(render.WIN1))
    dup = loans_raw.duplicated(keep=False)
    bdays = to_day(loans_raw["booking_date"])
    june = (bdays.dt.year == render.RESENT_MONTH[0]) & (bdays.dt.month == render.RESENT_MONTH[1])
    check("R2c the only repeated loan rows are the re-sent June 2025 month, each delivered twice",
          (dup == june).all() and dup.sum() == 2 * (len(loans_raw) - len(loans_raw.drop_duplicates())))
    dpd = loans_raw[[c for c in loans_raw.columns if c.startswith("dpd_m")]].replace("", "0").astype(int)
    per_app = pd.Series((dpd.to_numpy() >= 90).any(axis=1)).groupby(lnum.to_numpy()).max()
    pos = pd.Series(np.arange(len(no)), index=no)
    flag = np.zeros(len(no), bool)
    flag[pos[per_app.index].to_numpy()] = per_app.to_numpy()
    check("R2c' the default flag per account is the same with the re-sent month kept or dropped",
          (flag == R["bad"]).all())
    names = dict(zip(reg["introducer_id"], reg["legal_name"]))
    ia = app[app["introducer_id"] != ""]
    differ = (ia["introducer_name"] != ia["introducer_id"].map(names)).mean()
    check("R2d introducer names are keyed two ways, and every introducer id resolves to one register row",
          reg["introducer_id"].is_unique and ia["introducer_id"].isin(set(reg["introducer_id"])).all()
          and 0.02 < differ < 0.6, "%.3f spelled differently" % differ)
    people = R["people"]
    reiss = people[people["underwriter_id"].duplicated(keep=False)]
    check("R2e two underwriter ids were reissued, one in each hub",
          len(reiss) == 4 and reiss.groupby("underwriter_id")["credit_hub"].nunique().eq(1).all()
          and reiss["credit_hub"].nunique() == 2)
    uw = R["uw"].copy()
    later = []
    for iid in sorted(set(reiss["underwriter_id"])):
        ks = people.index[people["underwriter_id"] == iid].tolist()
        uw[uw == ks[1]] = ks[0]
        later.append(ks[1])
    keepk = np.array([k for k in range(len(people)) if k not in later])
    remap = np.full(len(people), -1)
    remap[keepk] = np.arange(len(keepk))
    Rm = dict(R)
    Rm["uw"] = np.where(uw >= 0, remap[np.maximum(uw, 0)], -1)
    Rm["uwhub"] = R["uwhub"][keepk]
    Rm["tau"] = np.zeros(len(keepk))
    gm = {m: float(v) for m, v in core.Core(Rm).figures().items()}
    check("R2e' a reissued id read as one underwriter leaves every rate in its band and the call unchanged",
          all(inband(gm[m], m) for m in CH) and calls(gm) == gold_call(), {m: round(gm[m], 3) for m in CH})
    alloc = pd.to_datetime(hub["allocated_utc"])
    gaps = []
    for iid in sorted(set(reiss["underwriter_id"])):
        rows = reiss[reiss["underwriter_id"] == iid].sort_values("in_role_since")
        succ = pd.Timestamp(rows["in_role_since"].iloc[1])
        a = alloc[hub["underwriter_id"] == iid]
        gaps.append(int((succ - a[a < succ].max()).days))
    check("R2f no referral of a reissued id falls near the successor's start, so the hub log's UTC clock assigns "
          "the same holder as the local date would", min(gaps) >= 20, gaps)
    raw8 = loans_raw["booking_date"].str.match(r"^\d{8}$")
    mig = bdays[raw8]
    check("R2g the migration week's booking dates are written as eight digits and only that week's",
          raw8.any() and mig.min() >= pd.Timestamp(render.MIGRATION[0]) and mig.max() <= pd.Timestamp(render.MIGRATION[1]))

    # --------------------------------------------------------------------------- R3, each result's hurried figure
    lat, sg = F["lattice"], F["singles"]
    check("R3a branch (component 1) leaves its band whenever the refer band is priced a hurried way",
          not inband(lat["S1"]["branch"], "branch")
          and all(not inband(v["branch"], "branch") for k, v in sg.items() if k.startswith("S1")))
    check("R3b online (component 2) leaves its band whenever fraud is read a hurried way",
          not inband(lat["S2"]["online"], "online")
          and all(not inband(v["online"], "online") for k, v in sg.items() if k.startswith("S2")))
    check("R3c broker (component 3) leaves its band whenever income is read a hurried way",
          not inband(lat["S3"]["broker"], "broker")
          and all(not inband(v["broker"], "broker") for k, v in sg.items() if k.startswith("S3")))
    ck = F["check"]
    check("R3d the checks pass the golden and fail every rejected reading",
          ck["golden"] < ck["critical_95"] < min(ck["rivals"].values()),
          "%.2f against %.1f" % (ck["golden"], min(ck["rivals"].values())))
    s1 = lat["S1"]
    check("R3e with the refer band lost, comparison and retail leave their bands and motor crosses its limit",
          not inband(s1["comparison"], "comparison") and not inband(s1["retail"], "retail")
          and cls(s1["motor"], "motor") != cls(F["rate"]["motor"], "motor"))
    for k in ("S2", "S3"):
        f = lat[k]
        check("R3f with %s lost, comparison and retail cross a line and motor leaves its band" % k,
              cls(f["comparison"], "comparison") != cls(F["rate"]["comparison"], "comparison")
              and cls(f["retail"], "retail") != cls(F["rate"]["retail"], "retail") and not inband(f["motor"], "motor"))
    diff = sum(a != b for a, b in zip(calls(F["routes"]["reflex"]), gold_call()))
    check("R3g the reflex route files a different class on four or more channels", diff >= 4, diff)
    diff = sum(a != b for a, b in zip(calls(F["recorded_rate"]), gold_call()))
    check("R3h the recorded book rate files a different class on four or more channels", diff >= 4, diff)

    # ------------------------------------------------------------------------------------------- R4, no plant
    dups = {f: int(csv(f).duplicated().sum()) for f in files if f.endswith(".csv") and f != FN["loans"]}
    check("R4a no record set other than the re-sent month carries a repeated row", not any(dups.values()), dups)
    check("R4b no hidden sheet in any workbook", all(state == "visible" for _, _, state in sheets_))

    # --------------------------------------------------------------------------------------- R5, no one thing
    E0, A0 = core.refer_tables(R, np.ones(R["n"]))[:2]
    share = A0.sum(axis=1) / E0.sum(axis=1)
    spread = [float(np.ptp(share[R["uwhub"] == h])) for h in (0, 1)]
    check("R5a underwriter strictness spreads across both hubs", min(spread) > 0.3, [round(s, 3) for s in spread])
    refer_ch = [m for m, r in zip(CH, core.REFER) if r]
    check("R5b the approved referrals default below the band with everyone approved in all four refer channels",
          all(F["approved_rate"][m] < F["refer_rate"][m] - 3 for m in refer_ch))
    check("R5c unconfirmed fraud sits in all four remote channels, not only online",
          all(F["fraud_est"][m] > 1.5 * F["fraud_conf"][m] + 0.5 for m in ("online", "comparison", "motor",
                                                                            "retail")))
    cv = F["conventions"]
    check("R5d introducers far above the verification basis are found in brokers, dealers and retailers",
          all(cv[t]["high"] >= 20 for t in ("broker", "motor dealer", "retail partner")))
    js = [j for j in E["factorial"]["judgments"] if j["kind"] == "stump"]
    check("R5e each stump fixed alone rescues a third of the results or fewer",
          len(js) == 3 and all(len(j["alone"]["results_rescued"]) <= 7 // 3 for j in js))

    # ------------------------------------------------------------------------------ R6, the one-fact test computed
    for fixed, lost_key, comp in (("S1", "S2+S3", "branch"), ("S2", "S1+S3", "online"), ("S3", "S1+S2", "broker")):
        f = lat[lost_key]
        others = [m for m in CH if m != comp]
        check("R6 %s fixed alone on the reflex route earns its own component and no other figure, the call wrong"
              % fixed, earned(f[comp], comp) and not any(earned(f[m], m) for m in others) and calls(f) != gold_call(),
              {m: round(f[m], 3) for m in CH})

    # ------------------------------------------------------------------------------------------- R7, the rivals
    fam = F["family"]
    check("R7a every one of the battery's variants files the golden call",
          all(cls(fam[m][0], m) == cls(fam[m][1], m) == cls(F["rate"][m], m) for m in CH)
          and F["n_variants"] == len(core.battery_settings()) == 738, F["n_variants"])
    check("R7b the fitted ratio moved two standard errors either way files the same call",
          all(calls(F["perturb"][k]) == gold_call() for k in ("-2", "+2")))
    forks = {
        "SF12 one ratio per channel, arrears marker": dict(s1=("gold", {"r_by": "channel"})),
        "SF12 one ratio per channel, default flag": dict(s1=("gold", {"r_by": "channel", "outcome": "default"})),
        "SF13 take-up by channel and hub": dict(s1=("gold", {"phi_by": "hub"})),
        "SF17 one to three linked applications as one class": dict(s2=("gold", {"kpool": True})),
    }
    for lab, kw in forks.items():
        f = {m: float(v) for m, v in CR.figures(**kw).items()}
        check("R7c %s lands inside every band" % lab, all(inband(f[m], m) for m in CH),
              {m: round(f[m], 3) for m in CH})

    # the estimator conventions the fork table settles by the battery, each run on its own and asserted
    conv_forks = {
        "SF11 the starter default flag in place of the arrears marker": [dict(s1=("gold", {"outcome": "default"}))],
        "SF16 the mixture's anchors, bins, score bands, fraud profile and screen": [
            dict(s2=("gold", kw)) for kw in ({"anchor": (0,)}, {"anchor": (2,)}, {"merged": True}, {"pooled": True},
                                            {"f_conf": True}, {"upper": True}, {"screen": 6.63})],
        "SF18 the convention fit unshrunk, hard, chained, trimmed, scaled or given the outcome": [
            dict(s3=("gold", kw)) for kw in ({"shrink": False}, {"hard": True}, {"chain": True}, {"pass_only": True},
                                            {"sig_scale": 1.4}, {"trim": True}, {"post": True})],
    }
    for lab, kws in conv_forks.items():
        figs = [{m: float(v) for m, v in CR.figures(**kw).items()} for kw in kws]
        check("%s: every reading lands inside every band on the golden call" % lab,
              all(all(inband(f[m], m) for m in CH) and calls(f) == gold_call() for f in figs), len(figs))

    # ------------------------------------------------------------------------------------------------ SF rows
    check("SF1 the reference population is the 880,000 first applications, none of them a repeat",
          len(fa) == W["n"] and (fa["repeat_of"] == "").all())
    la = loans_raw.drop_duplicates()
    dpd1 = la[[c for c in la.columns if c.startswith("dpd_m")]].replace("", "0").astype(int).to_numpy()
    bad_dpd = (dpd1 >= 90).any(axis=1)
    bad_status = la["status_at_extract"].isin(["COLLECTIONS", "CHARGED OFF"]).to_numpy()
    check("SF2 the 90-day flag and the status at extract agree on every account", (bad_dpd == bad_status).all())
    fb = W["fraud"] & W["booked"]
    check("SF3/SF4 every booked application fraud reaches default inside the year", W["bad"][fb].all())
    check("SF5/SF6 income evidenced by the Credit Hub or a branch is on the verification basis",
          W["delta"][core.SRC_HUB] == 0 and W["delta"][core.SRC_BRANCH] == 0)
    rep = app[app["decision_route"] == "REPEAT INSIDE 120 DAYS"]
    first = app.set_index(pd.Series(nums, index=app.index))
    rof = rep["repeat_of"].astype(np.int64)
    gapd = (to_day(rep["received"]).to_numpy() - to_day(first.loc[rof, "received"]).to_numpy()) / np.timedelta64(1, "D")
    check("SF7 every repeat names an earlier first application of the same customer inside 120 days, through "
          "another source",
          (first.loc[rof, "customer_id"].to_numpy() == rep["customer_id"].to_numpy()).all()
          and gapd.min() >= 0 and gapd.max() <= 120 and len(rep) == len(R["pa"]),
          "%d repeats, %d through another source" % (len(rep), len(R["pa"])))
    hub_refs = set(hub["application_ref"].astype(np.int64))
    ref_rows = set(no[fa["decision_route"].to_numpy() == "REFER CREDIT HUB"])
    check("SF8 the hub log holds every referral and nothing else", hub_refs == ref_rows, len(hub_refs))
    check("SF9 no figure of the golden family sits within 0.14 of a line", F["margin_to_line"] >= 0.14,
          F["margin_to_line"])
    extract = pd.Timestamp(render.EXTRACT)
    last_std = to_day(la["booking_date"]).max()
    last_st = to_day(st["booking_date"]).max()
    blank = (la[[c for c in la.columns if c.startswith("dpd_m")]] == "").any(axis=1).to_numpy()
    check("SF10 only accounts closed paid carry a blank month of days past due",
          (la["status_at_extract"].to_numpy()[blank] == "CLOSED PAID").all(), int(blank.sum()))
    check("SF10 every reference loan's twelve loan months closed before the extract",
          last_std + pd.DateOffset(months=12) <= extract and last_st + pd.DateOffset(months=12) <= extract,
          "%s, %s" % (last_std.date(), last_st.date()))
    dec = R["declined"]
    tk = R["cb"]
    terc = np.digitize(R["score"], [580, 600])
    lenient = np.zeros(R["n"], bool)
    order = np.argsort(share)
    lenient_people = set(order[len(order) // 2:].tolist())
    lenient[R["uw"] >= 0] = [u in lenient_people for u in R["uw"][R["uw"] >= 0]]
    worst = 0.0
    for c in np.flatnonzero(core.REFER):
        d = dec & (R["ch"] == c)
        by_t = [tk[d & (terc == k)].mean() for k in range(3)]
        by_l = [tk[d & lenient].mean(), tk[d & ~lenient].mean()]
        worst = max(worst, float(np.ptp(by_t)), float(np.ptp(by_l)))
    check("SF14 starter take-up is flat across score inside the refer band and across lenient and strict "
          "underwriters", worst < 0.03, "largest gap %.4f" % worst)
    conf = R["confirmed"] & R["booked"]
    anchors = [float(conf[R["booked"] & (R["ch"] == c)].mean()) for c in (0, 2)]
    check("SF15 the register confirms almost no fraud in branch or broker", max(anchors) <= 0.0003, anchors)
    w = CR.g("gold") * CR.a("gold")
    br = R["isref"] & R["rec_pass"] & (R["ch"] == 0)
    check("SF19 branch referrals carry weights of one", float(w[br].mean()) >= 0.999, round(float(w[br].mean()), 5))

    # ------------------------------------------------------- the rebuilds the battery leaves out, and their rulings
    cz = F["closures"]

    def six(f):
        return {m: round(float(f[m]), 3) for m in CH}

    def holds(f, bands=True):
        return calls(f) == gold_call() and (not bands or all(inband(float(f[m]), m) for m in CH))
    part = ("comparison", "motor", "retail")
    pop = cz["population"]
    check("SF19 confirmed frauds pass on the verification basis more often than the other defaults in every partner "
          "channel", all(pop[m]["conf"] > pop[m]["other"] and pop[m]["z"] > 10 for m in part),
          {m: (round(pop[m]["conf"], 3), round(pop[m]["other"], 3), round(pop[m]["z"], 1)) for m in part})
    check("SF19 the mixture's share runs higher among the defaults the 2027 book keeps than among those it drops",
          all(pop[m]["kept"] > 2 * pop[m]["dropped"] for m in part),
          {m: (round(pop[m]["kept"], 3), round(pop[m]["dropped"], 3)) for m in part})
    check("SF19 one fraud share for kept and dropped, refused on those figures, files the golden call",
          holds(cz["one share for kept and dropped"], bands=False), six(cz["one share for kept and dropped"]))
    check("SF19 a share for each of two bands of the pass chance, every default at full weight, lands inside every "
          "band", holds(cz["a share for each of two bands of the chance of passing"]),
          six(cz["a share for each of two bands of the chance of passing"]))
    rr = cz["ratio"]
    check("SF19 the ratio on the 2027-book referrals differs from the recorded fit by more than three jackknife "
          "errors, the dropped referrals far behind on their Starter loans",
          rr["z"] > 3 and rr["arrears_dropped"] > rr["arrears_kept"] + 0.2,
          (round(rr["kept"], 4), round(rr["recorded"], 4), round(rr["z"], 2)))
    check("SF19/SF12 the ratio fitted on the referrals as recorded holds every call inside every band",
          holds(cz["ratio fitted on the referrals as recorded"]), six(cz["ratio fitted on the referrals as recorded"]))
    check("SF19 the refused rebuilds taken together hold every call, with three payment bins as well",
          holds(cz["refused together"], bands=False) and holds(cz["refused together, coarse bins"], bands=False),
          six(cz["refused together"]))
    neg = cz["negative"]
    check("SF3 frauds out of the defaults and the accounts at full weight leave over a third of the partner "
          "channels' defaults with a weight under zero", neg["n"] > 0.3 * neg["of"], "%d of %d" % (neg["n"], neg["of"]))
    f_ = {m: float(v) for m, v in CR.figures(s2=("gold", {"denom": "full"})).items()}
    check("SF3 frauds out of the accounts at full weight lands inside every band on the golden call", holds(f_),
          six(f_))
    mk = cz["marker"]
    check("SF11 beside the arrears marker the Starter default flag carries no weight, and its ratio is the noisier",
          abs(mk["default"]) < 2 * mk["default_se"] and abs(mk["arrears"]) > 5 * mk["arrears_se"]
          and mk["default_rel"] > mk["arrears_rel"],
          {k: round(v, 3) for k, v in mk.items()})
    check("SF11 the default flag's central fit lands inside every band on the golden call",
          holds(cz["the default flag as the marker"]), six(cz["the default flag as the marker"]))
    for lab, kw in (("SF12 the approval share from a random half", {"split": "iv"}),
                    ("SF12 the ratio two jackknife errors up", {"r_se": 2.0}),
                    ("SF12 the ratio two jackknife errors down", {"r_se": -2.0})):
        f_ = {m: float(v) for m, v in CR.figures(s1=("gold", kw)).items()}
        check("%s lands inside every band on the golden call" % lab, holds(f_), six(f_))
    tu = cz["take-up"]
    check("SF13 take-up differs by channel and is flat across underwriters inside a channel",
          tu["chi_channels"] > 100 and tu["chi_underwriters"] < 1.5 * tu["df_underwriters"],
          (round(tu["chi_channels"]), round(tu["chi_underwriters"]), tu["df_underwriters"]))
    f_ = {m: float(v) for m, v in CR.figures(s1=("gold", {"phi_by": "uwch"})).items()}
    check("SF13 each underwriter's own take-up inside its channel lands inside every band on the golden call",
          holds(f_), six(f_))
    check("SF13 one take-up for every channel and one per underwriter, both refused, hold every call",
          holds(cz["one take-up for every channel"], bands=False) and holds(cz["a take-up for each underwriter"],
                                                                            bands=False))
    lr = cz["linked classes"]
    check("SF16 one fraud share for a whole channel is refused by the likelihood ratio across linked classes and "
          "score bands, and holds every call", min(lr["lr"].values()) > 100
          and holds(cz["one fraud share for a whole channel"], bands=False),
          {m: round(v) for m, v in lr["lr"].items()})
    rfx = F["ratio_fits"]
    check("SF12 the ratio by least squares across underwriters lands inside every band on the golden call",
          holds(rfx["pool"]), rfx["pool"])
    check("SF12 the least-squares ratio falls as the cells get finer, with the Starter arrears rate's reliability",
          rfx["r_cell"] < rfx["r_pool"] < rfx["r_iv"] and rfx["reliability"]["cell"] < rfx["reliability"]["pool"],
          (rfx["r_iv"], rfx["r_pool"], rfx["r_cell"], rfx["reliability"]))
    check("SF12 the least-squares ratio across cells fails the balance check on every random half, the "
          "instrument's on none", rfx["z_halves"]["cell"]["min_abs"] > 2.5 and rfx["z_halves"]["iv"]["max_abs"] < 1.96,
          rfx["z_halves"])
    check("SF12 the least-squares ratio across cells is the rebuild that would move branch's call",
          cls(rfx["cell"]["branch"], "branch") == 0, rfx["cell"]["branch"])
    check("SF16 the fitted fraud profile puts almost half of ring frauds at two or more instalments",
          0.40 <= F["fraud_late_share"] < 0.50, F["fraud_late_share"])
    hp = F["hub_pairs"]
    check("SF18 the Credit Hub saw a broker's customer second a median of once, few brokers ten times or more",
          hp["median_hub"] <= 1 and hp["ge10_hub"] <= 5 and hp["ge10_all"] >= 90, hp)
    stk = F["stacks"]
    check("SF12/SF13/SF16 the 48 stacked rebuilds of the ratio, the take-up, the payment bins and the mixture's "
          "specification move no call", stk["n"] == 48 and stk["calls_moved"] == 0, stk)
    check("SF16 the six corner stacks, every switch pushed one way, move no call",
          len(F["corners"]) == 6 and all(c_["same_call"] for c_ in F["corners"]),
          [c_["label"][:30] for c_ in F["corners"] if not c_["same_call"]])

    # --------------------------------------------------------------------------------------- the realism sweep
    def steady(v):
        d = np.diff(np.sort(np.unique(v)))
        return len(d) > 2 and (len(set(d.tolist())) == 1 or np.gcd.reduce(d.astype(np.int64)) > 1)
    idcols = {
        "application numbers": nums,
        "customer ids": app["customer_id"].str.slice(1).astype(np.int64).to_numpy(),
        "loan accounts": la["account_id"].str.slice(2).astype(np.int64).to_numpy(),
        "starter accounts": st["starter_account"].str.slice(2).astype(np.int64).to_numpy(),
        "case numbers": fi["case_id"].str.slice(5).astype(np.int64).to_numpy(),
        "contact ids": csv(FN["collections"])["contact_id"].astype(np.int64).to_numpy(),
    }
    steps = [k for k, v in idcols.items() if steady(v)]
    check("M1 no id column runs on one step or a common divisor", not steps, steps)
    order_ids = reg.sort_values("introducer_id")["legal_name"].tolist()
    check("M2 the register's id order is not the names' alphabetical order", order_ids != sorted(order_ids))
    shapes = reg["legal_name"].str.split().str[-1].str.strip(".").value_counts()
    check("M3 introducer names take many shapes", len(shapes) >= 8, len(shapes))
    per = []
    for h in ("WINNIPEG", "MONCTON"):
        seq = hub[hub["credit_hub"] == h].sort_values("allocated_utc")["underwriter_id"].to_numpy()
        per.append(max(float((seq[k:] == seq[:-k]).mean()) for k in range(1, 60)))
    check("M4 allocation follows no fixed period", max(per) < 0.2, [round(p, 3) for p in per])
    texts = pdf_texts()
    months = "January|February|March|April|May|June|July|August|September|October|November|December"
    late = {}
    for f, (txt, mod) in texts.items():
        m = re.search(r"D:(\d{8})", mod)
        fdate = dt.datetime.strptime(m.group(1), "%Y%m%d").date()
        for mm in re.finditer(r"\b(\d{1,2} (?:%s) \d{4})\b" % months, txt):
            d_ = mm.group(1)
            before = txt[max(0, mm.start() - 40):mm.start()].lower()
            if dt.datetime.strptime(d_, "%d %B %Y").date() > fdate and not re.search(r"effective|from", before):
                late.setdefault(f, []).append(d_)
    check("M5 no document states a date later than its own export, other than a date a rule takes effect from",
          not late, late)
    pin = {
        "whether or not an investigation was opened": docs.FILES["ras"],
        "an application passes only if both pass": docs.FILES["standard"],
        "each re-decided as this Standard would decide it": docs.FILES["standard"],
        "fewer than two instalments paid": docs.FILES["fraud"],
        "at or above its limit is over limit": docs.FILES["ras"],
        "evidence income through their own process": docs.FILES["ivs"],
    }
    where = {k: [f for f, (txt, _) in texts.items() if k.lower() in txt.lower()] for k in pin}
    check("M6 each filed sentence sits in exactly one document, its own", all(where[k] == [pin[k]] for k in pin),
          {k: v for k, v in where.items() if v != [pin[k]]})
    apr = render.apr_of(score[pos[la["application_ref"].astype(np.int64)].to_numpy()],
                        ch[pos[la["application_ref"].astype(np.int64)].to_numpy()],
                        to_day(fa["received"]).to_numpy().astype("datetime64[D]")[
                            pos[la["application_ref"].astype(np.int64)].to_numpy()])
    check("M7 every loan's rate is the pricing grid's for its score, channel and date",
          np.allclose(la["annual_rate_pct"].astype(float).to_numpy(), apr, atol=0.005))
    wb = openpyxl.load_workbook(path("scorecard_monitoring_2024_2025.xlsx"), data_only=True)
    ws = wb["Rank ordering"]
    accts = sum(ws.cell(row=r, column=4).value for r in range(5, 15))
    bads = sum(ws.cell(row=r, column=5).value for r in range(5, 15))
    check("M8 the monitoring workbook's accounts and bads are the loan book's",
          accts == F["counts"]["standard_loans"] and bads == F["counts"]["standard_defaults"], (accts, bads))
    req = fa.set_index(pd.Series(no))["requested_amount_cad"].astype(float)
    amt = np.clip(np.floor(req.loc[st["application_ref"].astype(np.int64)].to_numpy() / 5 / 50) * 50, 500, 5000)
    check("M9 every starter loan is a fifth of the amount asked, rounded down to CAD 50, from 500 to 5,000",
          np.array_equal(amt, st["amount_cad"].astype(float).to_numpy()))
    check("M10 every declined referral was offered the starter loan and no approved one was",
          ((hub["decision"] == "DECLINE") == (hub["starter_offer"] == "Y")).all())
    lav = la.set_index(la["account_id"])
    paid = lav["instalments_paid_before_default"].replace("", "99").astype(int)
    amount = lav["loan_amount_cad"].astype(float)
    acct_app = pos[lav["application_ref"].astype(np.int64)].to_numpy()
    early = pd.Series((paid.to_numpy() < 2) & (amount.to_numpy() >= 10000) & R["bad"][acct_app], index=lav.index)
    linked = pd.Series((R["linked"][acct_app] >= 4) & R["bad"][acct_app], index=lav.index)
    trig = early | linked
    opened = set(fi["account_id"])
    exp_t = np.where(early[fi["account_id"]].to_numpy() & linked[fi["account_id"]].to_numpy(),
                     "EARLY DEFAULT; LINKED APPLICATIONS",
                     np.where(early[fi["account_id"]].to_numpy(), "EARLY DEFAULT", "LINKED APPLICATIONS"))
    check("M11 the register holds a case for every default its two triggers reach, and only those",
          opened == set(trig[trig].index) and (fi["trigger"].to_numpy() == exp_t).all(),
          "%d cases, %d triggered" % (len(opened), int(trig.sum())))
    hh = pd.to_datetime(app["received"].str.slice(11, 16), format="%H:%M").dt.hour
    check("M12 applications arrive round the clock with a daytime peak, never stacked at midnight",
          (hh == 0).mean() < 0.02 and hh.value_counts().idxmax() in range(9, 21))
    chans = fa["channel"].value_counts()
    check("M13 the sizes on file are the frozen ones",
          len(fa) == 880000 and len(la) == F["counts"]["standard_loans"] and len(hub) == F["counts"]["referrals"]
          and len(st) == F["counts"]["starter_loans"] and len(fi) == F["counts"]["investigations"], dict(chans))
    rh = rota["contracted_hours"].astype(float)
    over = rota["hours_rostered"].astype(float) - rh
    full = (pd.to_datetime(rota["period_end"]) - pd.to_datetime(rota["period_start"])).dt.days == 27
    check("M14 contracts are 150, 120 or 90 hours a full period and overtime stays within two shifts",
          set(rh[full].round(1)) <= {150.0, 120.0, 90.0} and over.max() <= 15.0,
          "largest overtime %.1f" % over.max())

    print("\n%d assertions, %d failed" % (COUNT[0], len(FAILS)))
    if FAILS:
        print("FAIL: " + "; ".join(FAILS))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
