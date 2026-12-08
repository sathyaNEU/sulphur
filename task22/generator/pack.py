"""The cooperative's system exports in target/, written from core.py's world and world.py's systems:

  outage_tickets_2019-10_2026-09.csv            the outage management system's ticket history
  member_outage_calls_2019-10_2026-09.csv       the outage line's call log
  scada_breaker_events.csv                      the substations' breaker status events from the SCADA historian
  dispatch_switching_log_2019-2026.xlsx         the dispatcher's switching log, a sheet a year
  connectivity_model_2026-09-30.csv             the mapping system's service-to-circuit connectivity
  service_locations_2026-09-30.csv              the billing system's service locations
  device_register.xlsx                          engineering's device register
  med_declarations_2019-2026.csv                the board's declared major event days
  outage_system_code_lists.csv                  the outage system's code lists
  vegetation_trim_cycle_2019-2026.csv           right-of-way's trim record by line section
  airfield_weather_hourly_2023-10_2026-09.csv   hourly observations at the two nearest airfields
  pole_inspections_2024-2026.csv                the pole inspection contractor's results

Every value an index or a fit reads comes from core.py's arrays through world.py; the texture (re-opened tickets,
old device names, redials, callbacks and status calls, prefixed locations, retired and pending locations, a log
written up after the event) is drawn on world.py's own streams and changes none of them.
"""
import csv
import datetime as dt
import io
import os
import sys

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import world as W  # noqa: E402

F = W.FILES


def rng(k):
    return np.random.default_rng([C.SEED, 600 + k])


def _csv(path, header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n")
    w.writerow(header)
    for r in rows:
        w.writerow(r)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(buf.getvalue())


def _dt(m):
    return W.to_dt(m)


# --------------------------------------------------------------------------------------------- the outage ledger
def ledger_rows():
    rows = []
    for k in W.ORDER:
        tk = W.TICKETS[k]
        head = [tk["ticket_no"], None, tk["tclass"], tk["dtype"], W.device_name(tk), W.CODE[tk["c"]],
                W.stamp(tk["opened"]), W.stamp(tk["conf"])]
        tail = [tk["cust"], tk["cause"], tk["crew"]]
        if tk["early_close"] is not None:
            rows.append([head[0], 1] + head[2:] + [W.stamp(tk["early_close"])] + tail)
            rows.append([head[0], 2] + head[2:] + [W.stamp(tk["restored"])] + tail)
        else:
            rows.append([head[0], 1] + head[2:] + [W.stamp(tk["restored"])] + tail)
    return rows


LEDGER_HEADER = ["ticket_no", "rev", "ticket_class", "device_type", "device_id", "circuit", "opened_mst",
                 "confirmed_mst", "restored_mst", "customers_affected", "cause_code", "crew"]


def ledger(out):
    _csv(os.path.join(out, F["ledger"]), LEDGER_HEADER, ledger_rows())


# --------------------------------------------------------------------------------------------- the call log
CALLS_HEADER = ["call_id", "received_mst", "service_location", "call_type", "ticket_no", "channel"]


def calls(out):
    rows = [[c["call_id"], W.stamp(c["t"]), c["loc"], c["type"], c["ticket"], c["channel"]] for c in W.CALLS_OUT]
    _csv(os.path.join(out, F["calls"]), CALLS_HEADER, rows)


# --------------------------------------------------------------------------------------------- SCADA
SCADA_HEADER = ["event_time_mst", "substation", "point", "status", "initiated_by"]


def scada(out):
    rows = [[W.stamp(m), point.split("-")[0][:3], point, status, by] for m, point, status, by in W.SCADA]
    _csv(os.path.join(out, F["scada"]), SCADA_HEADER, rows)


# --------------------------------------------------------------------------------------------- the switching log
HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
FILL = PatternFill("solid", fgColor="1F4E79")
TITLE = Font(name="Calibri", bold=True, size=12)
NOTE = Font(name="Calibri", italic=True, size=9, color="595959")
REASONS = ["breaker maintenance", "relay replacement", "bus work", "regulator replacement", "breaker maintenance",
           "CT and relay testing"]


def _sheet(ws, title, sub, header, rows, widths, start=4, formats=None):
    ws["A1"] = title
    ws["A1"].font = TITLE
    if sub:
        ws["A2"] = sub
        ws["A2"].font = NOTE
    for j, h in enumerate(header, 1):
        c = ws.cell(row=start, column=j, value=h)
        c.font, c.fill = HEAD, FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, r in enumerate(rows, start + 1):
        for j, v in enumerate(r, 1):
            c = ws.cell(row=i, column=j, value=v)
            if formats and j in formats and v is not None:
                c.number_format = formats[j]
    for j, w in enumerate(widths):
        ws.column_dimensions[chr(65 + j)].width = w
    ws.freeze_panes = ws.cell(row=start + 1, column=1)


def _remark(row, reason):
    c, what, dev = row["circuit"], row["what"], row["device"]
    code = W.CODE[c]
    if row["kind"] == "station":
        if what == "transfer":
            return ("Close feeder tie, %s to ride %s breaker (%s)" % (code, W.CODE[C.SISTER[c]], reason)
                    if dev in W.FT_ID else "Open %s breaker, %s on %s breaker" % (code, code, W.CODE[C.SISTER[c]]))
        return ("Close %s breaker, %s back on own breaker" % (code, code) if dev in W.BRK_ID
                else "Open feeder tie, normal")
    tk = W.TICKETS[row["ticket"]]
    fc = W.CODE[tk["fault_c"]]
    if what == "lockout":
        return "Locked out on fault"
    if what == "isolate":
        return "Open, isolate %s" % fc
    if what == "restore":
        return "Close, %s back" % W.CODE[[x for x in tk["on"] if x != tk["fault_c"]][0]]
    if what == "sectionalize":
        return "Open air break, isolate %s-01" % fc
    if what == "pickup":
        return "Close tie, %s-02 on beyond from %s" % (fc, W.CODE[W.TIE_TO[tk["fault_c"]]])
    if what == "repair":
        return "Line patrolled and repaired, close"
    return "Return to normal" if dev in W.AB_ID else "Open tie, normal"


def switching(out):
    r = rng(1)
    reason = {}
    wb = Workbook()
    wb.remove(wb.active)
    years = {}
    first = {}
    for row in W.LOG:
        first.setdefault(row["order"], row["performed"])
        first[row["order"]] = min(first[row["order"]], row["performed"])
    for row in W.LOG:
        if row["kind"] == "station" and row["order"] not in reason:
            reason[row["order"]] = REASONS[int(r.integers(0, len(REASONS)))]
        years.setdefault(_dt(first[row["order"]]).year, []).append(row)
    for y in sorted(years):
        rows = []
        for row in years[y]:
            tk = W.TICKETS[row["ticket"]]["ticket_no"] if row["ticket"] is not None else None
            p = _dt(row["performed"])
            e = _dt(row["entered"])
            rows.append([row["order"], row["step"], p, e, row["device"], row["op"],
                         ", ".join(row["sections"]) if row["sections"] else None, row["by"], tk,
                         _remark(row, reason.get(row["order"]))])
        ws = wb.create_sheet(str(y))
        _sheet(ws, "System dispatch switching log %d" % y, "All times Mountain Standard Time",
               ["Order", "Step", "Performed (MST)", "Entered (MST)", "Device", "Operation", "Sections restored",
                "By", "Ticket", "Remarks"], rows, [13, 6, 20, 20, 11, 10, 34, 6, 11, 46],
               formats={3: "yyyy-mm-dd hh:mm:ss", 4: "yyyy-mm-dd hh:mm:ss"})
    wb.save(os.path.join(out, F["switching"]))


# --------------------------------------------------------------------------------------------- connectivity, customers
def connectivity(out):
    rows = []
    for h in range(C.NHH):
        l = int(C.H_LAT[h])
        c = int(C.LAT_C[l])
        rows.append([W.SVC_ID[h], W.TX_ID[int(C.H_TX[h])], W.LAT_ID[l], W.SEC_ID[(c, int(C.LAT_Z[l]))], W.CODE[c]])
    for j in range(W.N_RETIRED):
        t = int(W.RETIRED_TX[j])
        l = int(C.TX_L[t])
        c = int(C.LAT_C[l])
        rows.append([W.RETIRED_ID[j], W.TX_ID[t], W.LAT_ID[l], W.SEC_ID[(c, int(C.LAT_Z[l]))], W.CODE[c]])
    rows.sort(key=lambda x: x[0])
    _csv(os.path.join(out, F["connectivity"]), ["service_location", "transformer", "tap_fuse", "line_section",
                                                "circuit"], rows)


def customers(out):
    rows = [[W.SVC_ID[h], W.ACCOUNT[h], W.RATE[h], "ACTIVE", W.CONNECTED[h].isoformat()] for h in range(C.NHH)]
    rows += [[W.RETIRED_ID[j], W.RETIRED_ACCT[j], W.RETIRED_RATE[j], "RETIRED", W.RETIRED_ON[j].isoformat()]
             for j in range(W.N_RETIRED)]
    rows += [[W.PENDING_ID[j], W.PENDING_ACCT[j], W.PENDING_RATE[j], "PENDING", W.PENDING_ON[j].isoformat()]
             for j in range(W.N_PENDING)]
    rows.sort(key=lambda x: x[0])
    _csv(os.path.join(out, F["customers"]), ["service_location", "account_no", "rate_class", "status",
                                             "status_date"], rows)


# --------------------------------------------------------------------------------------------- the device register
MILES = None


def register(out):
    r = rng(2)
    wb = Workbook()
    ws = wb.active
    ws.title = "Circuits"
    rows = []
    for c in range(W.NC):
        rows.append([W.CODE[c], C.NAMES[c], W.SUB_NAME[c], 12.47, W.BRK_ID[c], W.GA_ID[c], W.FT_ID[c // 2],
                     W.NZ[c], round(float(r.uniform(38, 96)), 1)])
    _sheet(ws, "Distribution circuits", None, ["Circuit", "Name", "Substation", "kV", "Breaker", "Getaway",
                                               "Feeder tie", "Line sections", "Overhead miles"], rows,
           [9, 17, 15, 7, 11, 10, 11, 9, 10])
    ws = wb.create_sheet("Breakers")
    rows = [[W.BRK_ID[c], W.CODE[c], W.SUB_NAME[c], "15 kV vacuum", "Feeder relay, three trips to lockout",
             "SCADA status and control", int(r.integers(1998, 2021))] for c in range(W.NC)]
    _sheet(ws, "Substation circuit breakers", None, ["Breaker", "Circuit", "Substation", "Type", "Protection",
                                                     "Telemetry", "Installed"], rows, [11, 9, 15, 13, 34, 24, 10])
    ws = wb.create_sheet("Recloser banks")
    rows = [[W.BANK_ID[(c, b)], W.CODE[c], W.SEC_ID[(c, b)], "Three single-phase hydraulic units",
             "Each unit senses and locks out on its own phase", "None", int(r.integers(1994, 2019))]
            for c, b in W.BANKS]
    _sheet(ws, "Line recloser banks", None, ["Bank", "Circuit", "Heads section", "Construction", "Operation",
                                             "Telemetry", "Installed"], rows, [11, 9, 13, 33, 44, 10, 10])
    ws = wb.create_sheet("Line sections")
    rows = []
    for c in range(W.NC):
        for z in range(W.NZ[c]):
            head = W.BRK_ID[c] if z == 0 else W.BANK_ID[(c, z)]
            up = W.SEC_ID[(c, z - 1)] if z else None
            rows.append([W.SEC_ID[(c, z)], W.CODE[c], head, up, round(float(r.uniform(6, 34)), 1)])
    _sheet(ws, "Line sections", None, ["Section", "Circuit", "Head device", "Upstream section", "Overhead miles"],
           rows, [11, 9, 13, 16, 14])
    ws = wb.create_sheet("Tap fuses")
    order = sorted(range(C.NL), key=lambda l: W.LAT_ID[l])
    rows = [[W.LAT_ID[l], W.CODE[int(C.LAT_C[l])], W.SEC_ID[(int(C.LAT_C[l]), int(C.LAT_Z[l]))], W.FUSE_SIZE[l]]
            for l in order]
    _sheet(ws, "Tap fuses (laterals)", None, ["Tap fuse", "Circuit", "Line section", "Fuse link"], rows,
           [11, 9, 12, 10])
    ws = wb.create_sheet("Transformers")
    order = sorted(range(C.NT), key=lambda t: W.TX_ID[t])
    rows = [[W.TX_ID[t], W.LAT_ID[int(C.TX_L[t])], W.KVA[t]] for t in order]
    _sheet(ws, "Distribution transformers", None, ["Transformer", "Tap fuse", "kVA"], rows, [13, 11, 8])
    ws = wb.create_sheet("Switches")
    rows = []
    for c in range(W.NC):
        rows.append([W.GA_ID[c], "Getaway disconnect", W.CODE[c], "Substation, between breaker and line",
                     "Closed", "Manual"])
    for s in range(len(W.SUBS)):
        rows.append([W.FT_ID[s], "Feeder tie", "%s1 / %s2" % (W.SUBS[s][1], W.SUBS[s][1]),
                     "Substation, between the two getaways", "Open", "SCADA control"])
    for c in range(W.NC):
        rows.append([W.AB_ID[c], "Sectionalizing air break", W.CODE[c],
                     "Between %s and %s" % (W.SEC_ID[(c, 0)], W.SEC_ID[(c, 1)]), "Closed", "Manual"])
        rows.append([W.TIE_ID[c], "Tie switch", W.CODE[c], "%s to %s" % (W.SEC_ID[(c, 1)], W.CODE[W.TIE_TO[c]]),
                     "Open", "Manual"])
    rows.sort(key=lambda x: x[0])
    _sheet(ws, "Switches", None, ["Switch", "Type", "Circuit", "Location", "Normal", "Operated"], rows,
           [10, 24, 13, 38, 8, 14])
    ws = wb.create_sheet("Device types")
    rows = [["BKR", "Substation circuit breaker", "SCADA"], ["REC", "Line recloser bank", "None"],
            ["FUSE", "Tap fuse (lateral)", "None"], ["XFMR", "Distribution transformer", "None"],
            ["SVC", "Service location (member side)", "None"]]
    _sheet(ws, "Device type codes", None, ["Code", "Device", "Telemetry"], rows, [8, 32, 10])
    ws = wb.create_sheet("Names before 2021")
    rows = [[W.OLD_LAT[l], W.LAT_ID[l], "FUSE"] for l in range(C.NL)] + \
           [[W.OLD_TX[t], W.TX_ID[t], "XFMR"] for t in range(C.NT)]
    rows.sort(key=lambda x: x[0])
    _sheet(ws, "Device names before the mapping system cutover of 2021-07-12", None,
           ["Name before cutover", "Current name", "Type"], rows, [20, 14, 8])
    wb.save(os.path.join(out, F["register"]))


# --------------------------------------------------------------------------------------------- major event days, codes
def _meetings():
    """The Board's regular meetings: the last Tuesday of the month, the third Tuesday in December."""
    out = []
    for y in range(2019, 2028):
        for m in range(1, 13):
            if m == 12:
                first = dt.date(y, 12, 1)
                out.append(first + dt.timedelta(days=(1 - first.weekday()) % 7 + 14))
            else:
                last = dt.date(y, m + 1, 1) - dt.timedelta(days=1)
                out.append(last - dt.timedelta(days=(last.weekday() - 1) % 7))
    return sorted(out)


MEETINGS = _meetings()


def med(out):
    """Each declared day, adopted at the first regular meeting three days or more after the storm, numbered in the
    year of the meeting."""
    rows = []
    seq = {}
    for d in W.STORM_DAYS:
        day = C.D0 + dt.timedelta(days=d)
        mtg = next(m for m in MEETINGS if (m - day).days >= 3)
        seq[mtg.year] = seq.get(mtg.year, 0) + 1
        if day.month in (7, 8, 9):
            what = "Monsoon thunderstorms, lightning and downburst winds"
        elif day.month in (11, 12, 1, 2, 3):
            what = "Winter storm, high winds"
        elif day.month in (4, 5, 6):
            what = "High winds and blowing dust"
        else:
            what = "Thunderstorms and high winds"
        rows.append([day.isoformat(), "MED-%d-%02d" % (mtg.year, seq[mtg.year]), mtg.isoformat(), what])
    _csv(os.path.join(out, F["med"]), ["med_date", "declaration_no", "adopted_on", "event"], rows)


CODES = [
    ("ticket_class", "UNPL", "Unplanned outage"), ("ticket_class", "PLAN", "Planned work, members notified"),
    ("ticket_class", "MBR", "Member-side trouble"),
    ("call_type", "OUT", "Outage report"), ("call_type", "ST", "Status inquiry"), ("call_type", "CB", "Callback"),
    ("channel", "IVR", "Automated outage line"), ("channel", "CSR", "Member services representative"),
    ("cause_code", "TREE", "Tree or limb contact"), ("cause_code", "ANML", "Animal contact"),
    ("cause_code", "BIRD", "Bird contact"), ("cause_code", "LTNG", "Lightning"),
    ("cause_code", "WIND", "Wind"), ("cause_code", "EQUIP", "Equipment failure"),
    ("cause_code", "VEH", "Vehicle or public contact"), ("cause_code", "OTHR", "Other"),
    ("cause_code", "UNK", "Unknown"), ("cause_code", "MAINT", "Scheduled maintenance"),
    ("cause_code", "MBRW", "Member wiring"), ("cause_code", "MBRB", "Member main breaker"),
    ("cause_code", "MTR", "Meter or meter base"),
    ("rate_class", "RES", "Residential"), ("rate_class", "GS1", "General service, single-phase"),
    ("rate_class", "GS3", "General service, three-phase"), ("rate_class", "IRR", "Irrigation pumping"),
    ("rate_class", "LP", "Large power"),
]


def codes(out):
    _csv(os.path.join(out, F["codes"]), ["list", "code", "description"], [list(c) for c in CODES])


# --------------------------------------------------------------------------------------------- the files nothing uses
def trim(out):
    r = rng(3)
    rows = []
    for c in range(W.NC):
        for z in range(W.NZ[c]):
            sec = W.SEC_ID[(c, z)]
            start = dt.date(2019, 10, 1) + dt.timedelta(days=int(r.integers(0, 4 * 365)))
            while start < dt.date(2026, 9, 1):
                end = start + dt.timedelta(days=int(r.integers(9, 60)))
                rows.append([sec, W.CODE[c], "CYCLE", start.isoformat(), min(end, dt.date(2026, 9, 29)).isoformat(),
                             round(float(r.uniform(4, 30)), 1), "RW-%d" % int(r.integers(1, 3))])
                for _ in range(int(r.poisson(0.6))):
                    hs = start + dt.timedelta(days=int(r.integers(90, 900)))
                    if hs < dt.date(2026, 9, 20):
                        rows.append([sec, W.CODE[c], "HOTSPOT", hs.isoformat(),
                                     (hs + dt.timedelta(days=int(r.integers(0, 4)))).isoformat(),
                                     round(float(r.uniform(0.2, 2.5)), 1), "RW-%d" % int(r.integers(1, 3))])
                start = start + dt.timedelta(days=int(r.integers(3 * 365, 4 * 365 + 120)))
    rows.sort(key=lambda x: (x[3], x[0]))
    _csv(os.path.join(out, F["trim"]), ["line_section", "circuit", "work_type", "start_date", "end_date",
                                        "miles_cleared", "contract"], rows)


def weather(out):
    """Hourly observations at Cabezas Valley Field and Red Tank Field from 2023-10-01 to 2026-09-30, on the day's
    weather core.py drew (its stormy days are stormy here)."""
    r = rng(4)
    d0 = (dt.date(2023, 10, 1) - C.D0).days
    rows = []
    for st, elev, toff, woff in (("CVF", 4180, 0.0, 0.0), ("RTF", 4620, -2.6, 1.5)):
        for d in range(d0, C.NDAY):
            day = C.D0 + dt.timedelta(days=d)
            doy = day.timetuple().tm_yday
            mon = (day.month in (7, 8, 9)) and not (day.month == 9 and day.day > 22)
            tmean = 57.0 + 19.5 * np.sin(2 * np.pi * (doy - 106) / 365.25) + toff + float(r.normal(0, 3.0))
            amp = 10.0 if mon else 15.0
            dew = (56.0 if mon else (24.0 if day.month in (4, 5, 6) else 28.0)) + float(r.normal(0, 5.0))
            x = float(C.DAYX[d])
            rain_p = (0.10 if mon else 0.012) * min(x, 6.0)
            for hr in range(24):
                if r.uniform() < 0.006:
                    continue                                         # a missed observation
                t = tmean + amp * np.cos(2 * np.pi * (hr - 15) / 24.0) + float(r.normal(0, 1.2))
                wind = max(0.0, 5.0 + woff + 5.0 * np.exp(-((hr - 15) / 4.0) ** 2) + 2.2 * min(x, 5.0) *
                           float(r.uniform(0.4, 1.2)) + float(r.normal(0, 2.0)))
                gust = wind + float(r.uniform(6, 18)) * min(x, 4.0) / 2.0 if wind > 12 else None
                wx, pcp = "", 0.0
                if r.uniform() < rain_p * (2.5 if mon and 13 <= hr <= 21 else 0.6):
                    pcp = float(r.exponential(0.08 if mon else 0.04))
                    wx = ("+TSRA" if pcp > 0.15 else "TSRA") if mon else ("RA" if pcp > 0.05 else "-RA")
                    if t < 34:
                        wx = "SN"
                elif mon and x > 2 and 12 <= hr <= 21 and r.uniform() < 0.15:
                    wx = "TS"
                elif not mon and wind > 22 and r.uniform() < 0.3:
                    wx = "BLDU"
                vis = 10.0 if not wx else (round(float(r.uniform(1.5, 7)), 1) if wx != "TS" else 10.0)
                rows.append([st, "%s %02d:00" % (day.isoformat(), hr), round(t), round(min(dew, t - 1)),
                             int(r.integers(0, 36)) * 10, int(round(wind)), int(round(gust)) if gust else None,
                             "%.2f" % pcp if pcp >= 0.005 else ("T" if pcp > 0 else "0.00"), wx, vis])
    _csv(os.path.join(out, F["weather"]), ["station", "obs_time_mst", "temp_f", "dewpoint_f", "wind_dir_deg",
                                           "wind_kt", "gust_kt", "precip_in", "weather", "visibility_mi"], rows)


def poles(out):
    r = rng(5)
    who = ["".join(p[0] for p in n.split()) for n in W.PEOPLE["inspectors"]]
    rows = []
    seen = set()
    secs = [(c, z) for c in range(W.NC) for z in range(W.NZ[c])]
    for year, (lo, hi) in ((2024, (dt.date(2024, 1, 8), dt.date(2024, 11, 22))),
                           (2025, (dt.date(2025, 1, 13), dt.date(2025, 11, 21))),
                           (2026, (dt.date(2026, 1, 12), dt.date(2026, 9, 25)))):
        picked = [secs[i] for i in r.choice(len(secs), 15, replace=False)]
        for c, z in picked:
            n = int(r.integers(90, 260))
            day = lo + dt.timedelta(days=int(r.integers(0, (hi - lo).days - 30)))
            for _ in range(n):
                while True:
                    pid = "P%06d" % int(r.integers(100000, 999999))
                    if pid not in seen:
                        seen.add(pid)
                        break
                if r.uniform() < 0.08:
                    day = day + dt.timedelta(days=1 if day.weekday() < 4 else 3)
                setyr = int(r.integers(1958, 2022))
                age = year - setyr
                strength = float(np.clip(100 - age * r.uniform(0.2, 0.9) - r.exponential(6), 35, 100))
                res = "REJECT" if strength < 67 else ("RESTORE" if strength < 80 and r.uniform() < 0.5 else "GOOD")
                if res == "REJECT" and r.uniform() < 0.15:
                    res = "PRIORITY REJECT"
                note = ""
                if res != "GOOD":
                    note = str(r.choice(["groundline decay", "woodpecker damage", "split top", "shell rot",
                                         "checking", "decay at groundline, excavated"]))
                rows.append([pid, W.SEC_ID[(c, z)], W.CODE[c], day.isoformat(), who[int(r.integers(0, 2))],
                             str(r.choice(["40-4", "40-5", "45-3", "45-4", "35-5", "50-3"])), setyr,
                             "%.0f" % strength, res, note])
    _csv(os.path.join(out, F["poles"]), ["pole_id", "line_section", "circuit", "inspected_on", "inspector",
                                         "class", "set_year", "remaining_strength_pct", "result", "notes"], rows)


def write_all(out):
    ledger(out)
    calls(out)
    scada(out)
    switching(out)
    connectivity(out)
    customers(out)
    register(out)
    med(out)
    codes(out)
    trim(out)
    weather(out)
    poles(out)
