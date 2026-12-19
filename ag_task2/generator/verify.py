"""Recomputes the settlement from the cut files alone and checks it against the two deliverables.

    python3 verify.py [TARGET_DIR] [GOLDEN_DIR]

Reads nothing the generator writes outside target/ and golden/ except figures.json for the comparison, and imports
none of the generator's modules.
"""
import collections
import datetime as dt
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
REF = pd.Timestamp("2026-01-01")
READ = pd.Timestamp("2026-01-12")
CUT = pd.Timestamp("2026-11-30")
REGIONS = ("Zahodna Slovenija", "Vzhodna Slovenija")


def find(folder, pattern):
    hits = [f for f in sorted(os.listdir(folder)) if re.search(pattern, f)]
    assert len(hits) == 1, (pattern, hits)
    return os.path.join(folder, hits[0])


def day_first(s):
    return pd.to_datetime(s, format="%d.%m.%Y", errors="coerce")


def iso(s):
    return pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")


def dn(v):
    return -1 if pd.isna(v) or v == "" else int(v)


def load(T):
    D = {}
    D["parts"] = pd.read_csv(find(T, r"^KN_deli_stavb"), sep=";", dtype=str)
    D["hh"] = pd.read_csv(find(T, r"^household_placement"), dtype=str)
    D["post"] = pd.read_csv(find(T, r"^CRP_postings"), dtype=str)
    D["civil"] = pd.read_csv(find(T, r"^civil_status"), dtype=str)
    D["ref"] = pd.read_csv(find(T, r"referrals_items"), dtype=str)
    D["proc"] = pd.read_csv(find(T, r"verification_procedures"), dtype=str)
    D["visits"] = pd.read_csv(find(T, r"visit_log"), dtype=str)
    D["log"] = pd.read_csv(find(T, r"^KN_change_log"), sep=";", dtype=str)
    D["dec"] = pd.read_csv(find(T, r"^municipal_decisions"), dtype=str)
    D["acc"] = pd.read_csv(find(T, r"^accommodation_establishments"), dtype=str)
    D["nopart"] = pd.read_csv(find(T, r"no_dwelling_part"), dtype=str)
    # the foreigners' office's batches
    root = ET.parse(find(T, r"^foreigners_.*\.xml$")).getroot()
    ns = {"t": root.tag[1:root.tag.index("}")]}
    rows = []
    for b in root.findall("t:Paket", ns):
        for z in b.findall("t:Zapis", ns):
            g = z.find("t:Gospodinjstvo", ns)
            rows.append({"batch": b.get("datumPrenosa"), "person": z.find("t:KljucOsebe", ns).text,
                         "hid": g.text, "role": g.get("vloga"), "addr": z.find("t:EidHisnaStevilka", ns).text,
                         "consent": z.find("t:KljucSoglasje", ns).text,
                         "from": z.find("t:DatumPrebivanjaOd", ns).text})
    D["foreign"] = pd.DataFrame(rows)
    D["returns"] = read_xlsx_table(find(T, r"^completions_returns_2025"), "Returns")
    D["annex"] = read_xlsx_table(find(T, r"^settlement_2025_annex"), "Outstanding items")
    D["codes"] = read_xlsx_table(find(T, r"^code_lists"), "Municipalities")
    D["ko"] = read_xlsx_table(find(T, r"^code_lists"), "Cadastral municipalities")
    return D


def read_xlsx_table(path, sheet):
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet]
    rows = list(ws.iter_rows(values_only=True))
    # the header is the first row whose first cell is a column name and whose row is fully filled
    for k, r in enumerate(rows):
        if r and all(c is not None for c in r) and all(isinstance(c, str) for c in r):
            head = list(r)
            body = [list(x) for x in rows[k + 1:] if x and any(c is not None for c in x)]
            return pd.DataFrame(body, columns=head)
    raise ValueError(sheet)


def region_of_mun(D):
    c = D["codes"]
    return {str(m).zfill(3): (0 if str(cr).startswith("Zahodna") else 1)
            for m, cr in zip(c["Municipality code"], c["Cohesion region"])}


def compute(D, O=None):
    O = O or {}
    reg = region_of_mun(D)
    parts = D["parts"]
    parts["pid"] = parts["KO_ID"] + "-" + parts["ST_STAVBE"] + "-" + parts["ST_DELA_STAVBE"]
    parts["dnv"] = parts["ST_STANOVANJA"].map(dn)
    hh = D["hh"]
    hh["pid"] = hh["ko_id"] + "-" + hh["building_no"] + "-" + hh["part_no"]
    hh["members"] = hh["members"].astype(int)
    kom = D["ko"]
    kr = {str(k).zfill(4): reg[str(m).zfill(3)] for k, m in zip(kom["KO code"], kom["Municipality code"])}
    parts["region"] = parts["KO_ID"].map(kr)
    occ_parts = set(hh["pid"])
    prov = [int(parts[(parts["region"] == r) & parts["pid"].isin(occ_parts)].shape[0]) for r in (0, 1)]
    vis = D["visits"]
    part_region = dict(zip(parts["pid"], parts["region"]))
    addr_parts = collections.defaultdict(list)
    for p, a, d, o in zip(parts["pid"], parts["EID_HISNA_STEVILKA"], parts["dnv"], parts["LASTNIK1_KLJUC"]):
        addr_parts[a].append((p, d, o))
    addr_dn = {(a, d): p for a, lst in addr_parts.items() for p, d, o in lst if d > 0}
    hh_of_part = collections.defaultdict(list)
    for h, p, m in zip(hh["household_id"], hh["pid"], hh["members"]):
        hh_of_part[p].append((h, m))
    part_of_hh = dict(zip(hh["household_id"], hh["pid"]))
    members = dict(zip(hh["household_id"], hh["members"]))

    # ======================= verification =======================
    v = vis.copy()
    v["pid"] = v["ko_id"] + "-" + v["building_no"] + "-" + v["part_no"]
    v["date"] = day_first(v["called_at"].str.slice(0, 10))
    v["moved"] = day_first(v["occupants_moved_in"])
    last = v[v["result"].isin(["NONE_REGISTERED", "REGISTERED_FOUND"])]
    found = sorted(set(last.loc[last["result"] == "NONE_REGISTERED", "pid"]))
    moved_in = v.dropna(subset=["moved"]).groupby("pid")["moved"].min().to_dict()
    st = v[v["result"] == "STATEMENT"].copy()
    st["m"] = pd.to_datetime(st["statement_month"], format="%m/%Y")
    stmt = collections.defaultdict(list)
    for p, m in zip(st["statement_about_person"], st["m"]):
        stmt[p].append(m)
    proc = D["proc"].copy()
    proc["nlf"] = iso(proc["not_resident_from"])
    proc["dec"] = iso(proc["decided"])
    by_hh = collections.defaultdict(list)
    for row in proc.itertuples():
        if isinstance(row.household_id, str):
            by_hh[row.household_id].append(row)
    rf = D["ref"].copy()
    rf["idate"] = day_first(rf["item_date"])
    rf["left"] = day_first(rf["tenant_left_date"])
    facts = collections.defaultdict(list)
    # a record that finds a person gone shows the state on the day it was made, and the day of leaving only where
    # it names it (the circular, verification)
    for row in rf.itertuples():
        if row.item == "RETURNED_MAIL" and row.post_reason_code in (("MOVED",) if O.get("no_unknown") else ("MOVED", "UNKNOWN")):
            if row.idate < REF:
                facts[row.person_key].append(row.idate)
        elif row.item == "OWNER_NOTICE":
            if not pd.isna(row.left):
                facts[row.person_key].append(row.left)
            elif row.idate < REF:
                facts[row.person_key].append(row.idate)
    # the short reading the circular rules out: an item made on or after the reference date that names no day
    late_item = set()
    for row in rf.itertuples():
        if row.idate >= REF and ((row.item == "RETURNED_MAIL" and row.post_reason_code in ("MOVED", "UNKNOWN")) or
                                 (row.item == "OWNER_NOTICE" and pd.isna(row.left))):
            late_item.add(row.person_key)
            if O.get("late_as_after"):      # the short reading: a late item dates the person on or after the date
                facts[row.person_key].append(row.idate)
    later_by_item = {0: set(), 1: set()}
    off, after = {0: set(), 1: set()}, {0: set(), 1: set()}
    tally = {r: collections.Counter() for r in (0, 1)}
    orders = v.groupby("order_ref").agg(pid=("pid", "first")).reset_index()
    for p in orders["pid"]:
        tally[part_region[p]]["visited"] += 1
    nf = last[last["result"] == "NONE_REGISTERED"]
    for p, cnt in nf.groupby("pid").size().items():
        tally[part_region[p]]["found"] += cnt
        tally[part_region[p]]["second_order"] += cnt - 1
    for p in found:
        hs = hh_of_part.get(p, [])
        r = part_region[p]
        if not hs:
            tally[r]["struck_before"] += 1
            continue                       # nobody registered there at the reading
        persons = []
        for h, m in hs:
            persons += by_hh.get(h, [])
        if not persons:
            continue
        if any(x.outcome == "DISCONTINUED" or x.appeal_result == "UPHELD" for x in persons):
            tally[r]["appeared_appeal"] += 1
            continue                       # the register stands
        if any(x.outcome != "STRUCK" or pd.isna(x.dec) or x.dec > CUT for x in persons):
            continue
        sides = []
        conflict = False
        for x in persons:
            ds = []
            if not pd.isna(x.nlf):
                ds.append(x.nlf)
            if not O.get("stated_only"):
                ds += facts.get(x.person_key, [])
                if not O.get("no_statements"):
                    ds += stmt.get(x.person_key, [])
            if len({y.person_key for y in persons}) == 1 and p in moved_in and not O.get("no_movedin") and not O.get("stated_only"):
                ds.append(moved_in[p])
            if not ds:
                sides.append(None)
                continue
            b = {d < REF for d in ds}
            if len(b) > 1:
                conflict = True
            sides.append(b.pop() if len(b) == 1 else "x")
        if conflict and not (O.get("after_first") and any(s_ is False for s_ in sides)):
            tally[r]["disagree"] += 1
            continue
        if conflict:
            after[r].add(p)
            continue
        if all(s is True for s in sides):
            off[r].add(p)
        elif any(s is False for s in sides):
            after[r].add(p)
        else:
            tally[r]["visit_only"] += 1
            if any(x.person_key in late_item for x in persons):
                later_by_item[r].add(p)

    # ======================= late postings =======================
    post = D["post"].copy()
    post["ed"] = iso(post["event_date"])
    post["pt"] = pd.to_datetime(post["posted_at"])
    reversed_ids = set(post["reverses_posting_id"].dropna())
    post = post[~post["posting_id"].isin(reversed_ids) & (post["event_type"] != "REVERSAL")]
    late = post[(post["pt"] >= READ + pd.Timedelta(days=1)) & (post["ed"] < REF) &
                (post["pt"] < CUT + pd.Timedelta(days=1))]
    arrivals = []
    for row in late[late["event_type"] == "REG_PERM"].itertuples():
        arrivals.append((row.household_id, row.person_key, row.new_address_id,
                         -1 if pd.isna(row.dwelling_no) else int(row.dwelling_no), row.consent_key))
    fo = D["foreign"]
    fo = fo[(pd.to_datetime(fo["from"]) < REF) & (pd.to_datetime(fo["batch"]) > READ)]
    for row in fo.itertuples():
        arrivals.append((row.hid, row.person, row.addr, -1, row.consent))
    suppl = {}
    for row in post[post["event_type"] == "DN_SUPPL"].itertuples():
        suppl[row.person_key] = (row.new_address_id, int(row.dwelling_no))
    owner_parts = collections.defaultdict(list)
    for a, lst in addr_parts.items():
        for p, d, o in lst:
            owner_parts[(a, o)].append(p)
    placed_hh = {}
    unplaced_new = []
    pending = []
    edate = {}
    for h_, e_ in zip(late.loc[late["event_type"] == "REG_PERM", "household_id"], late.loc[late["event_type"] == "REG_PERM", "ed"]):
        edate.setdefault(h_, e_)
    for h_, f_ in zip(fo["hid"], fo["from"]):
        edate.setdefault(h_, pd.Timestamp(f_))
    for h, k, a, d, c in arrivals:
        lst = addr_parts.get(a, [])
        p = None
        if not lst:
            unplaced_new.append((h, a, d))
            continue
        if d > 0 and (a, d) in addr_dn:
            p = addr_dn[(a, d)]
        elif d > 0 and not (len(lst) == 1 and lst[0][1] < 0):
            unplaced_new.append((h, a, d))       # a dwelling number the frame does not hold at the address
            continue
        elif len(lst) == 1:
            p = lst[0][0]
        elif not O.get("alone") and k in suppl and suppl[k][0] == a and (a, suppl[k][1]) in addr_dn:
            p = addr_dn[(a, suppl[k][1])]
        elif not O.get("alone") and isinstance(c, str) and len(owner_parts.get((a, c), [])) == 1:
            p = owner_parts[(a, c)][0]
        elif O.get("elim") and isinstance(c, str) and len([q for q in owner_parts.get((a, c), []) if q not in hh_of_part]) == 1:
            p = [q for q in owner_parts[(a, c)] if q not in hh_of_part][0]
        if p is None and d <= 0 and len(lst) > 1:
            pending.append((h, a, edate.get(h)))
        if p is not None:
            placed_hh.setdefault(h, p)
    arrived_parts = set(placed_hh.values())
    newly = {0: set(), 1: set()}
    for p in arrived_parts:
        if p not in hh_of_part:
            newly[part_region[p]].add(p)
    gone = collections.Counter()
    for row in late[late["event_type"] == "DEREG_ABROAD"].itertuples():
        gone[(row.household_id, row.person_key)] += 1
    gone_hh = collections.Counter(h for h, k in gone)
    cv = D["civil"].copy()
    cv["ed"] = day_first(cv["event_date"])
    cv["bp"] = day_first(cv["batch_posted"])
    deaths = cv[(cv["event"] == "DEATH") & (cv["ed"] < REF) & (cv["bp"] > READ)]
    for h in deaths["household_id"]:
        gone_hh[h] += 1
    vacated = {0: set(), 1: set()}
    for p, hs in hh_of_part.items():
        if all(gone_hh.get(h, 0) >= m for h, m in hs) and p not in arrived_parts:
            vacated[part_region[p]].add(p)
    if O.get("window"):
        dep = {}
        for h_, e_ in zip(late.loc[late["event_type"] == "DEREG_ABROAD", "household_id"], late.loc[late["event_type"] == "DEREG_ABROAD", "ed"]):
            dep[h_] = max(dep.get(h_, e_), e_)
        for h_, e_ in zip(deaths["household_id"], deaths["ed"]):
            dep[h_] = max(dep.get(h_, e_), e_)
        part_addr = dict(zip(parts["pid"], parts["EID_HISNA_STEVILKA"]))
        vac_at = collections.defaultdict(list)
        for r_ in (0, 1):
            for p in vacated[r_]:
                d_ = max(dep.get(h, pd.Timestamp("1900-01-01")) for h, m in hh_of_part[p])
                vac_at[part_addr[p]].append((p, d_))
        taken = set()
        for h, a, t in pending:
            if h in placed_hh or t is None:
                continue
            c_ = [p for p, d_ in vac_at.get(a, []) if 0 <= (t - d_).days <= O["window"] and p not in taken]
            if len(c_) == 1:
                taken.add(c_[0])
        for r_ in (0, 1):
            vacated[r_] -= taken

    # ======================= the stock =======================
    log = D["log"].copy()
    log["ed"] = day_first(log["DATUM_DOGODKA"])
    log["pd"] = day_first(log["DATUM_VPISA"])
    log["pid"] = log["KO_ID"] + "-" + log["ST_STAVBE"] + "-" + log["ST_DELA_STAVBE"]
    log["dnv"] = log["ST_STANOVANJA"].map(dn)
    before = log[log["ed"] < REF]
    plus_types = ("NEW_PART", "USE_CHANGE_IN", "DIVISION")
    minus_types = ("DELETION", "USE_CHANGE_OUT", "MERGER")
    plus_ad, plus_a = set(), set()
    for t, a, d in zip(before["VRSTA_SPREMEMBE"], before["EID_HISNA_STEVILKA"], before["dnv"]):
        if t in plus_types:
            plus_ad.add((a, d))
    minus_pid = set(before.loc[before["VRSTA_SPREMEMBE"].isin(minus_types), "pid"])
    rt = D["returns"]
    rt = rt[pd.to_datetime(rt["Completed"]) < REF]
    if O.get("log_only"):
        rt = rt.iloc[0:0]
    plus_a |= {str(int(x)) for x in rt["Address ID"] if x is not None and not pd.isna(x)}
    dc = D["dec"].copy()
    dc["eff"] = iso(dc["effective_from"])
    dcb = dc[dc["eff"] < REF]
    if O.get("log_only"):
        dcb = dcb.iloc[0:0]
    plus_a |= set(dcb.loc[dcb["decision_type"] == "USE_CHANGE_TO_DWELLING", "address_id"].dropna())
    for t, k, b, p in zip(dcb["decision_type"], dcb["ko_id"], dcb["building_no"], dcb["part_no"]):
        if t == "USE_CHANGE_FROM_DWELLING" and isinstance(p, str):
            minus_pid.add("%s-%s-%s" % (k, b, p))
    demolished_b = {(k, b) for t, k, b in zip(dcb["decision_type"], dcb["ko_id"], dcb["building_no"])
                    if t == "DEMOLITION_NOTICE"}
    ac = D["acc"].copy()
    ac["reg"] = day_first(ac["registered"])
    ac["dereg"] = day_first(ac["deregistered"])
    wd = ac[ac["unit_type"] == "WHOLE_DWELLING"]
    if O.get("log_only"):
        wd = wd.iloc[0:0]
    acc_out = {(a, dn(d)) for a, d, rg, de in zip(wd["address_id"], wd["dwelling_no"], wd["reg"], wd["dereg"])
               if rg < REF and (pd.isna(de) or de >= REF)}
    for a, d, rg, de in zip(wd["address_id"], wd["dwelling_no"], wd["reg"], wd["dereg"]):
        if not pd.isna(de) and de < REF:
            plus_ad.add((a, dn(d)))
    an = D["annex"]
    if O.get("log_only") or O.get("no_annex"):
        an = an.iloc[0:0]
    for s, a, d, p in zip(an["Change"], an["Address ID"], an["Dwelling no."], an["Part ID"]):
        if int(s) > 0:
            plus_ad.add((str(a), -1 if d is None or pd.isna(d) else int(d)))
        elif isinstance(p, str) and p:
            minus_pid.add(p)
    # occupied dwellings standing on the reference date that the frame lacks
    npa = D["nopart"]
    cand = {(a, dn(d)) for a, d in zip(npa["address_id"], npa["dwelling_no"])}
    if not O.get("no_unplaced"):
        for h, a, d in unplaced_new:
            if (a, d) not in addr_dn:
                cand.add((a, d))
    # the municipality of an address, from any register that names one
    addr_mun = {}
    for a_, m in zip(npa["address_id"], npa["municipality_code"]):
        addr_mun[a_] = str(m).zfill(3)
    for a_, k in zip(log["EID_HISNA_STEVILKA"], log["KO_ID"]):
        addr_mun.setdefault(a_, k)
    ko_mun = {str(k).zfill(4): str(m).zfill(3) for k, m in zip(kom["KO code"], kom["Municipality code"])}
    for a_, m in zip(rt["Address ID"], rt["Municipality code"]):
        if a_ is not None and not pd.isna(a_):
            addr_mun.setdefault(str(int(a_)), str(m).zfill(3))
    for a_, m in zip(an["Address ID"], an["Municipality code"]):
        addr_mun.setdefault(str(a_), str(m).zfill(3))
    for a_, m in zip(dc["address_id"], dc["municipality_code"]):
        addr_mun.setdefault(a_, str(m).zfill(3))
    for a_, m in zip(ac["address_id"], ac["municipality_code"]):
        addr_mun.setdefault(a_, str(m).zfill(3))
    lacked = {0: set(), 1: set()}
    for (a_, d) in cand:
        if (a_, d) in plus_ad or a_ in plus_a:
            m = addr_mun[a_]
            m = ko_mun[m] if len(m) == 4 else m
            lacked[reg[m]].add((a_, d))
    # occupied dwellings the frame still holds that had left the stock
    part_ad = {p: (a_, d) for p, a_, d in zip(parts["pid"], parts["EID_HISNA_STEVILKA"], parts["dnv"])}
    left = {0: set(), 1: set()}
    for p in hh_of_part:
        k, b_, n_ = p.split("-")
        if p in minus_pid or (k, b_) in demolished_b or part_ad[p] in acc_out:
            left[part_region[p]].add(p)
    res = {}
    for r in (0, 1):
        both = off[r] & left[r]
        settled = prov[r] - len(off[r]) + len(newly[r]) - len(vacated[r]) + len(lacked[r]) - len(left[r]) + len(both)
        due = 450 * (settled - 0.94 * prov[r])
        res[REGIONS[r]] = {"provisional": prov[r], "off": len(off[r]), "after": len(after[r]), "newly": len(newly[r]),
                           "vacated": len(vacated[r]), "lacked": len(lacked[r]), "left": len(left[r]),
                           "both": len(both), "settled": settled, "due": round(due, 2),
                           "class": int(due // 250000)}
        res[REGIONS[r]].update({k: tally[r][k] for k in ("visited", "found", "second_order", "struck_before",
                                                          "appeared_appeal", "disagree", "visit_only")})
    sets = {"off": off, "newly": newly, "vacated": vacated, "lacked": lacked, "left": left,
            "after_late_item": {r: after[r] | later_by_item[r] for r in (0, 1)}}
    return res, sets


def evidence_checks(D):
    """The data checks the write-up quotes: the consent key against the owners, and the dated records of each kind
    against the person's other dated records."""
    R = {}
    parts = D["parts"].copy(); parts["pid"]=parts["KO_ID"]+"-"+parts["ST_STAVBE"]+"-"+parts["ST_DELA_STAVBE"]
    parts["dnv"]=parts["ST_STANOVANJA"].map(dn)
    hh = D["hh"].copy(); hh["pid"]=hh["ko_id"]+"-"+hh["building_no"]+"-"+hh["part_no"]
    reg = region_of_mun(D); kom=D["ko"]
    kr = {str(k).zfill(4): reg[str(m).zfill(3)] for k, m in zip(kom["KO code"], kom["Municipality code"])}
    parts["region"]=parts["KO_ID"].map(kr)
    # ---- consent key check
    addr_parts = collections.defaultdict(list)
    for p,a,d,o in zip(parts.pid, parts.EID_HISNA_STEVILKA, parts.dnv, parts.LASTNIK1_KLJUC): addr_parts[a].append((p,d,o))
    post = D["post"].copy(); post["ed"]=iso(post.event_date); post["pt"]=pd.to_datetime(post.posted_at)
    rev=set(post.reverses_posting_id.dropna()); post=post[~post.posting_id.isin(rev)&(post.event_type!="REVERSAL")]
    late = post[(post.pt>=READ+pd.Timedelta(days=1))&(post.ed<REF)&(post.pt<CUT+pd.Timedelta(days=1))]
    reg_ = late[late.event_type=="REG_PERM"]
    n_chk=n_same=n_other=0
    owner_keys=set(parts.LASTNIK1_KLJUC)
    for a,d,c in zip(reg_.new_address_id, reg_.dwelling_no, reg_.consent_key):
        lst=addr_parts.get(a,[])
        if len(lst)<2 or pd.isna(d) or not isinstance(c,str): continue
        m=[o for p,dd,o in lst if dd==int(d)]
        if len(m)!=1: continue
        n_chk+=1
        if m[0]==c: n_same+=1
        elif c in {o for p,dd,o in lst}: n_other+=1
    R[28] = ("consent key = owner of the dwelling-number part:", n_same, "of", n_chk, "; another part's owner:", n_other,
             "; an owner key at the address:", n_same + n_other, "; no owner key there:", n_chk - n_same - n_other)
    fo=D["foreign"]; fo=fo[(pd.to_datetime(fo["from"])<REF)&(pd.to_datetime(fo["batch"])>READ)]
    allc = list(reg_.consent_key.dropna())+list(fo.consent)
    R[31] = ("late registrations with a consent key", len(allc), "matching a first-listed owner key", sum(c in owner_keys for c in allc))
    # ---- step-1 evidence checks
    vis=D["visits"].copy(); vis["pid"]=vis.ko_id+"-"+vis.building_no+"-"+vis.part_no
    vis["moved"]=day_first(vis.occupants_moved_in)
    st=vis[vis.result=="STATEMENT"].copy(); st["m"]=pd.to_datetime(st.statement_month,format="%m/%Y")
    stmt=collections.defaultdict(list)
    for p,m in zip(st.statement_about_person, st.m): stmt[p].append(m)
    proc=D["proc"].copy(); proc["nlf"]=iso(proc.not_resident_from)
    rf=D["ref"].copy(); rf["idate"]=day_first(rf.item_date); rf["left"]=day_first(rf.tenant_left_date)
    pers_of_hh=collections.defaultdict(set)
    for h,k in zip(proc.household_id, proc.person_key):
        if isinstance(h,str): pers_of_hh[h].add(k)
    nlf=collections.defaultdict(list)
    for k,d in zip(proc.person_key, proc.nlf):
        if not pd.isna(d): nlf[k].append(d)
    own=collections.defaultdict(list)
    for row in rf.itertuples():
        if row.item=="OWNER_NOTICE":
            if not pd.isna(row.left): own[row.person_key].append(row.left)
            elif row.idate<REF: own[row.person_key].append(row.idate)
    def others(k, exclude_mail=None):
        return nlf.get(k,[])+own.get(k,[])+stmt.get(k,[])
    mail=collections.defaultdict(list)
    for row in rf.itertuples():
        if row.item=="RETURNED_MAIL" and row.post_reason_code in ("MOVED","UNKNOWN") and row.idate<REF:
            mail[row.post_reason_code].append(row.person_key)
    found=set(vis.loc[vis.result=="NONE_REGISTERED","pid"])
    hh_of_part=collections.defaultdict(list)
    for h,p in zip(hh.household_id, hh.pid): hh_of_part[p].append(h)
    fp=set(); 
    for p in found:
        for h in hh_of_part.get(p,[]): fp |= pers_of_hh.get(h,set())
    for code in ("MOVED","UNKNOWN"):
        agree=tot=0
        for k in mail[code]:
            if k not in fp: continue
            o=others(k)
            if not o: continue
            tot+=1; agree += all(d<REF for d in o)
        R["mail_%s" % code] = ("returned mail", code, "dated before the reference date, agrees with the person's other dated records", agree, "of", tot)
    # moved-in vs other records of the (single) person
    mi=vis.dropna(subset=["moved"]).groupby("pid").moved.min()
    agree=tot=0
    for p,d in mi.items():
        ks=set()
        for h in hh_of_part.get(p,[]): ks|=pers_of_hh.get(h,set())
        if len(ks)!=1: continue
        k=ks.pop()
        o=others(k)+[x for c in mail for kk in [k] if kk in mail[c] for x in []]
        if not o: continue
        tot+=1; agree += all((x<REF)==(d<REF) for x in o)
    R[82] = ("moving-in date agrees with the person's other dated records", agree, "of", tot)
    md={}
    for row in rf.itertuples():
        if row.item=="RETURNED_MAIL" and row.post_reason_code in ("MOVED","UNKNOWN") and row.idate<REF:
            md.setdefault(row.person_key,[]).append(row.idate)
    agree=tot=0; n_mi=0
    for p,d in mi.items():
        ks=set()
        for h in hh_of_part.get(p,[]): ks|=pers_of_hh.get(h,set())
        if len(ks)!=1: continue
        n_mi+=1
        k=ks.pop()
        o=others(k)+md.get(k,[])
        if not o: continue
        tot+=1; agree += all((x<REF)==(d<REF) for x in o)
    R[97] = ("moving-in dates (single-person dwellings)", n_mi, "; with another dated record", tot, "; agree", agree)
    return R


ROUTES = [("golden", {}), ("posting read alone", {"alone": True}), ("elimination", {"elim": True}),
          ("30 day match", {"window": 30}), ("60 day match", {"window": 60}), ("90 day match", {"window": 90}),
          ("elimination and the 90 day match", {"elim": True, "window": 90}),
          ("change log alone", {"log_only": True}), ("last year's outstanding items left out", {"no_annex": True}),
          ("late arrivals with no part not used", {"no_unplaced": True}),
          ("later departure ranked before disagreement", {"after_first": True}),
          ("returned mail UNKNOWN dropped", {"no_unknown": True}), ("moving-in dates dropped", {"no_movedin": True}),
          ("UNKNOWN and moving-in dates dropped", {"no_unknown": True, "no_movedin": True}),
          ("decisions that state a date only", {"stated_only": True}),
          ("late items read as later departures throughout", {"late_as_after": True}),
          ("statements dropped", {"no_statements": True})]


def pack_routes(T):
    """Every route the write-up names, recomputed from the cut files, with the data checks it quotes."""
    import copy
    D0 = load(T)
    out = {}
    for name, O in ROUTES:
        res, sets = compute(copy.deepcopy(D0), O)
        out[name] = res
        if name == "golden":
            out["late items read as later departures"] = {REGIONS[r]: len(sets["after_late_item"][r]) for r in (0, 1)}
    out["evidence checks"] = {str(k): [x if isinstance(x, (int, str)) else int(x) for x in v]
                              for k, v in evidence_checks(copy.deepcopy(D0)).items()}
    for name in [n for n, _ in ROUTES]:
        for r in REGIONS:
            g = out["golden"][r]
            out[name][r]["settled_change"] = out[name][r]["settled"] - g["settled"]
    for r_, name in enumerate(REGIONS):
        g = out["golden"][name]
        base = g["provisional"] - g["off"]
        a = out["posting read alone"][name]
        both = base + a["newly"] - a["vacated"]
        due = 450 * both - 423 * g["provisional"]
        out.setdefault("both short routes", {})[name] = {"settled": both, "class": int(due // 250000)}
        s3 = g["settled"] - g["lacked"] + g["left"] - g["both"]
        out.setdefault("frame as the stock", {})[name] = {"settled": s3,
                                                          "class": int((450 * s3 - 423 * g["provisional"]) // 250000)}
        q = g["settled"] + g["off"] - g["found"]
        out.setdefault("every finding struck", {})[name] = {"settled": q,
                                                            "class": int((450 * q - 423 * g["provisional"]) // 250000)}
        u = g["found"] - g["second_order"]
        q = g["settled"] + g["off"] - (u - g["struck_before"])
        out.setdefault("every found dwelling struck", {})[name] = {
            "dwellings": u, "registered_at_reading": u - g["struck_before"], "settled": q,
            "class": int((450 * q - 423 * g["provisional"]) // 250000)}
        a_ = out["late arrivals with no part not used"][name]
        out.setdefault("limits", {})[name] = {
            "golden_room": round((450 * g["settled"] - 423 * g["provisional"] - 250000 * g["class"]) / 450, 1),
            "golden_room_up": round((250000 * (g["class"] + 1) - 450 * g["settled"] + 423 * g["provisional"]) / 450, 1),
            "addresses_file_only_room": round((450 * a_["settled"] - 423 * g["provisional"] - 250000 * a_["class"]) / 450, 1)}
    return out


def check_golden(G, res, sets):
    items = pd.read_csv(find(G, r"items_dwellings"), dtype=str)
    out = []
    code = {"VERIFIED_NOT_OCCUPIED": "off", "NEWLY_OCCUPIED_LATE_POSTING": "newly", "VACATED_LATE_POSTING": "vacated",
            "IN_STOCK_NOT_IN_REGISTER": "lacked", "LEFT_STOCK_STILL_IN_REGISTER": "left"}
    for r, name in enumerate(REGIONS):
        sub = items[items["cohesion_region"] == name]
        for it, key in code.items():
            s = sub[sub["item"] == it]
            if key == "lacked":
                got = {(a, dn(d)) for a, d in zip(s["address_id"], s["dwelling_no"])}
                want = sets[key][r]
            else:
                got = set(s["ko_id"] + "-" + s["building_no"] + "-" + s["part_no"])
                want = sets[key][r]
                if key == "off":
                    want = want - sets["left"][r]
            out.append((name, it, len(got), len(want), got == want))
    # the statement's figures
    with zipfile.ZipFile(find(G, r"statement.*\.docx$")) as z:
        text = re.sub(r"<[^>]+>", "", z.read("word/document.xml").decode())
    return out, text


def main():
    T = sys.argv[1] if len(sys.argv) > 1 else os.path.join(TASK, "target")
    G = sys.argv[2] if len(sys.argv) > 2 else os.path.join(TASK, "golden")
    D = load(T)
    res, sets = compute(D)
    ok = True
    figs = json.load(open(os.path.join(HERE, "figures.json")))["golden"]
    for name in REGIONS:
        for k, v in res[name].items():
            want = figs[name][k]
            good = abs(float(v) - float(want)) < 0.006
            ok &= good
            print("%-18s %-12s recomputed %14s   golden %14s   %s" % (name, k, v, want, "ok" if good else "DIFFERS"))
    if os.path.isdir(G) and os.listdir(G):
        rows, text = check_golden(G, res, sets)
        for name, it, n_got, n_want, same in rows:
            ok &= same
            print("%-18s %-30s listed %6d recomputed %6d %s" % (name, it, n_got, n_want, "same dwellings" if same
                                                                  else "DIFFERENT DWELLINGS"))
        for name in REGIONS:
            for k in ("provisional", "settled", "class"):
                s = format(res[name][k], ",") if k != "class" else str(res[name][k])
                present = s in text
                ok &= present
                print("%-18s statement shows %-11s %s" % (name, k, "yes" if present else "NO"))
    print("VERIFY", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
