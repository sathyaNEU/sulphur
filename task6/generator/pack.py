"""The council's system exports in target/, laid out from world.py's rows:

  gas_safety_checks_2022_2026.csv      the gas safety check visits, contractor and in-house, as the tablets sync them
  boiler_register_2016_2026.csv        the housing asset register's boilers since its go-live
  heat_lease_handback_schedule.xlsx    the lessor's schedule of the boilers passing to the council
  home_gas_use_2026.csv                each gas home's annual consumption from the supplier's meter data
  heat_pump_register_2019_2026.csv     the heat-pump units commissioned under the grant round
  heat_pump_callouts_2019_2026.csv     the heat-pump fault tickets
  lettings_areas_2026.csv              the lettings areas and their stock
  corsfryn_performance_pack_2026.xlsx  the contractor's 2026 monthly performance figures
  tenant_repairs_satisfaction_2026.csv the tenants' satisfaction survey after a repair

Each file is written the way its system writes it; nothing in one describes another.
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as WD  # noqa: E402
from world import C  # noqa: E402

F = WD.FILES
FLEET_KWH = 11500.0
EMPLOYER = ("Brynmor CBC", "Corsfryn")


def _csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(header)
        w.writerows(rows)


def _d(d, emp):
    """The contractor's system writes day/month/year; the council's own tablets write ISO dates."""
    if d is None:
        return ""
    return d.strftime("%d/%m/%Y") if emp == 1 else d.isoformat()


def checks(target):
    visits, dup = WD.check_rows()
    r = WD.rng(20)
    # the export lists rows as the server received them: each day's batch on the evening of the day, a re-synced
    # batch again when the tablet next connected (one to three working days later)
    keyed = [((v["date"], 0, v["eng"], v["slot"]), v) for v in visits]
    later = {}
    for v in dup:
        k = (v["eng"], v["date"])
        if k not in later:
            later[k] = v["date"] + dt.timedelta(int(r.integers(1, 4)))
        keyed.append(((later[k], 1, v["eng"], v["slot"]), v))
    keyed.sort(key=lambda kv: kv[0])
    rows = []
    for _, v in keyed:
        rows.append([v["vid"], v["ref"], C.AREAS[v["area"]], _d(v["date"], v["emp"]), v["eng"], EMPLOYER[v["emp"]],
                     v["type"], v["outcome"], "" if v["defects"] is None else v["defects"]])
    _csv(os.path.join(target, F["checks"]),
         ["visit_id", "property_ref", "area", "visit_date", "engineer", "employer", "visit_type", "outcome",
          "defects_recorded"], rows)
    return len(rows)


def register(target):
    rows = WD.register_rows()
    migrated = sorted([x for x in rows if x["migrated"]], key=lambda x: (x["ref"], x["fitted_year"]))
    since = sorted([x for x in rows if not x["migrated"]], key=lambda x: (x["created"], x["ref"]))
    out = []
    for x in migrated + since:
        out.append([x["serial"], x["ref"], C.AREAS[x["area"]], x["fitted_year"], x["created"].isoformat(),
                    x["removed"].isoformat() if x["removed"] else "", x["reason"]])
    _csv(os.path.join(target, F["register"]),
         ["serial_no", "property_ref", "area", "fitted_year", "record_created", "removed_date", "removal_reason"], out)
    return len(out)


def gas_use(target):
    gas, _ = WD.homes()
    r = WD.rng(21)
    out = []
    mprn = r.choice(np.arange(1200000, 98000000), size=len(gas), replace=False)
    for h, m in sorted(zip(gas, mprn), key=lambda hm: hm[0]["ref"]):
        est = r.random() < 0.087
        part = r.random() < 0.031
        out.append([h["ref"], int(m), C.AREAS[h["area"]], int(round(h["use"] * FLEET_KWH)),
                    "E" if est else "A", "Y" if part else ""])
    _csv(os.path.join(target, F["gasuse"]),
         ["property_ref", "mprn", "area", "annual_kwh", "read_type", "part_year"], out)
    return len(out)


def heat_pumps(target):
    units, calls = WD.heat_pump_rows()
    _csv(os.path.join(target, F["hpreg"]), ["unit_id", "property_ref", "area_code", "commissioned"],
         [[u["unit"], u["ref"], WD.CODES[u["area"]], u["date"].strftime("%d/%m/%Y")] for u in units])
    r = WD.rng(22)
    faults = ("NH", "NHW", "LKO", "CTL", "PRS", "NOI", "LEK", "ELC")
    pf = np.array([31, 14, 19, 13, 9, 6, 5, 3], float)
    pf /= pf.sum()
    pulled = WD.EXPORTED[F["callouts"]].date()       # a ticket closed on or after the pull shows open
    g, t = WD.rng(25), 300417                         # the desk's own sequence; now and then a number voided
    rows = []
    for c in calls:
        t += 1 + (int(g.geometric(0.5)) if g.random() < 0.06 else 0)
        days = int(r.choice([0, 0, 1, 1, 1, 2, 2, 3, 4, 5, 7, 9, 12, 16, 23]))
        closed = c["date"] + dt.timedelta(days)
        for _ in range(c["reopen"]):
            closed += dt.timedelta(int(r.integers(2, 15)))
        rows.append(["HPF-%06d" % t, c["unit"], c["date"].strftime("%d/%m/%Y"),
                     closed.strftime("%d/%m/%Y") if closed < pulled else "", faults[int(r.choice(len(faults), p=pf))],
                     c["reopen"]])
    _csv(os.path.join(target, F["callouts"]), ["ticket", "unit_id", "raised", "closed", "fault_code", "times_reopened"],
         rows)
    return len(units), len(rows)


def areas(target):
    offices = ("Bryn Heulog", "Ystrad", "Porth Glan", "Maes Derw", "Ystrad", "Coedfa")
    rows = []
    for a in range(C.NA):
        rows.append([WD.CODES[a], C.AREAS[a], len(WD.ESTATES[C.AREAS[a]]), int(C.HOMES[a]), int(C.INST[a].sum()),
                     offices[a]])
    _csv(os.path.join(target, F["areas"]),
         ["area_code", "lettings_area", "estates", "homes_gas_boiler", "homes_heat_pump", "area_office"], rows)


def schedule(target):
    rows = WD.schedule_rows()
    wb = Workbook()
    ws = wb.active
    ws.title = "Schedule A"
    ws["A1"] = "%s: Schedule A to the notice of expiry" % WD.LESSOR
    ws["A1"].font = Font(bold=True, size=12)
    ws["A2"] = "Boilers passing to %s on expiry of the heat lease, 31 December 2026" % WD.ORG
    hdr = ["Asset No", "Serial No", "Property Ref", "Area", "Year Installed", "Last Service"]
    for j, h in enumerate(hdr, 1):
        c = ws.cell(row=4, column=j, value=h)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="2F5597")
        c.alignment = Alignment(horizontal="center")
    for i, x in enumerate(rows, 5):
        ws.cell(row=i, column=1, value=x["asset"])
        ws.cell(row=i, column=2, value=x["serial"])
        ws.cell(row=i, column=3, value=x["ref"])
        ws.cell(row=i, column=4, value=C.AREAS[x["area"]])
        ws.cell(row=i, column=5, value=x["fitted"].year)
        c = ws.cell(row=i, column=6, value=x["serviced"])
        c.number_format = "dd/mm/yyyy"
    for col, w in zip("ABCDEF", (12, 16, 13, 14, 14, 13)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A5"
    wb.save(os.path.join(target, F["schedule"]))
    return len(rows)


def kpi(target):
    """The contractor's monthly pack: jobs attended, appointments kept, first-time fixes, complaints and days to
    complete, by area and month (its own figures, as reported to the council's contract meetings)."""
    r = WD.rng(23)
    wb = Workbook()
    ws = wb.active
    ws.title = "Monthly KPIs"
    ws["A1"] = "%s: Brynmor gas servicing and repairs contract, performance 2026" % WD.CONTRACTOR
    ws["A1"].font = Font(bold=True, size=12)
    hdr = ["Month", "Area", "Jobs attended", "Appointments kept %", "First time fix %", "Complaints",
           "Avg days to complete"]
    for j, h in enumerate(hdr, 1):
        c = ws.cell(row=3, column=j, value=h)
        c.font = Font(bold=True)
    row = 4
    for m in range(1, 13):
        for a in range(C.NA):
            if C.INHOUSE[a] >= 0.5:
                continue
            base = C.HOMES[a] * (1 - C.INHOUSE[a]) / 12.0
            jobs = int(r.poisson(base * (0.52 + 0.18 * (m in (1, 2, 11, 12)))))
            ws.cell(row=row, column=1, value=dt.date(2026, m, 1)).number_format = "mmm-yy"
            ws.cell(row=row, column=2, value=C.AREAS[a])
            ws.cell(row=row, column=3, value=jobs)
            ws.cell(row=row, column=4, value=round(float(np.clip(r.normal(93.4, 2.6), 80, 99.6)), 1))
            ws.cell(row=row, column=5, value=round(float(np.clip(r.normal(81.0, 4.2), 62, 97)), 1))
            ws.cell(row=row, column=6, value=int(r.poisson(2.1 + jobs / 900.0)))
            ws.cell(row=row, column=7, value=round(float(np.clip(r.gamma(9.0, 0.45), 1.2, 11.0)), 1))
            row += 1
    for col, w in zip("ABCDEFG", (10, 14, 14, 20, 16, 12, 20)):
        ws.column_dimensions[col].width = w
    wb.save(os.path.join(target, F["kpi"]))


def satisfaction(target):
    r = WD.rng(24)
    trades = ("Gas repair", "Heating", "Heat pump", "Plumbing", "Electrical", "Carpentry", "Roofing", "Damp and mould")
    pt = np.array([19, 14, 7, 21, 11, 12, 6, 10], float)
    pt /= pt.sum()
    rows = []
    d = dt.date(2026, 1, 5)
    n = 0
    while d <= dt.date(2026, 12, 23):
        if d.weekday() < 5 and d not in WD.BANK_HOLIDAYS:
            for _ in range(int(r.poisson(11.5))):
                a = int(r.choice(C.NA, p=C.HOMES / C.HOMES.sum()))
                tr = trades[int(r.choice(len(trades), p=pt))]
                score = int(np.clip(round(r.normal(3.9 if tr != "Damp and mould" else 3.2, 1.05)), 1, 5))
                rows.append(["TS%07d" % (2604100 + n * 7 + int(r.integers(0, 7))), d.isoformat(), C.AREAS[a], tr,
                             score, "Y" if score >= 4 or (score == 3 and r.random() < 0.4) else "N",
                             r.choice(["Phone", "Phone", "Text", "Text", "Text", "Email"])])
                n += 1
        d += dt.timedelta(1)
    _csv(os.path.join(target, F["satisfaction"]),
         ["response_id", "survey_date", "area", "trade", "satisfaction_1_5", "would_recommend", "channel"], rows)
    return len(rows)


def write_all(target):
    return {"checks": checks(target), "register": register(target), "gasuse": gas_use(target),
            "heat_pumps": heat_pumps(target), "areas": areas(target), "schedule": schedule(target),
            "kpi": kpi(target), "satisfaction": satisfaction(target)}
