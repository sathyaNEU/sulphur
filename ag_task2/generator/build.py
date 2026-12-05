"""Build ag_task2/target/: materialize CSV/XLSX tables, export PDFs via officepdf.py, normalize XLSX
containers via postprocess.normalize_ooxml, and stamp distinct issuer mtimes <= 2027-01-18.
"""
import datetime as dt
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import postprocess  # noqa: E402
import docs  # noqa: E402
import pack as PK  # noqa: E402

UTC = dt.timezone.utc
F = PK.FILES

EXPORTED = {
    F["court"]:     dt.datetime(2027, 1,  8,  7, 18, 22, tzinfo=UTC),
    F["canvass"]:   dt.datetime(2027, 1,  9, 10, 42, 15, tzinfo=UTC),
    F["cand"]:      dt.datetime(2027, 1, 11,  8, 29, 47, tzinfo=UTC),
    F["ver_fb"]:    dt.datetime(2027, 1, 11,  9, 14,  6, tzinfo=UTC),
    F["unlk"]:      dt.datetime(2027, 1, 11,  9, 55, 31, tzinfo=UTC),
    F["tr_hist"]:   dt.datetime(2027, 1,  7, 14, 11, 40, tzinfo=UTC),
    F["dorm26"]:    dt.datetime(2027, 1, 10, 12,  6, 19, tzinfo=UTC),
    F["xwalk"]:     dt.datetime(2025,  6, 12,  9, 30, 52, tzinfo=UTC),
    F["lic_sum"]:   dt.datetime(2027, 1, 12, 15, 22,  8, tzinfo=UTC),
    F["dist_tour"]: dt.datetime(2027, 1, 13, 11, 48, 33, tzinfo=UTC),
}

OFFICE = [
    (F["macro_xlsx"], PK.PEOPLE["method"], PK.PEOPLE["director"],
     "2026-12-12T08:40:00Z", "2027-01-14T13:19:27Z", PK.ORG),
    (F["dist_tax"], PK.PEOPLE["grants"], PK.PEOPLE["grants"],
     "2026-11-28T09:10:00Z", "2027-01-12T16:05:11Z", PK.ORG),
]


def build(target, world=None):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    counts = PK.build(target, world=world)
    docs.write_all(target)
    for name, creator, last, created, modified, company in OFFICE:
        postprocess.normalize_ooxml(
            os.path.join(target, name),
            creator, last, created, modified,
            excel=True, company=company,
        )
    postprocess.own_mtimes(target, EXPORTED)
    return counts


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    counts = build(out)
    print(counts)
    for name in sorted(os.listdir(out)):
        print("%10d  %s" % (os.path.getsize(os.path.join(out, name)), name))
