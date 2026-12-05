"""Build ag_task1/target/: materialize all CSV/XLSX tables from core.py, export PDFs via officepdf.py,
normalize XLSX containers via postprocess.normalize_ooxml, and stamp distinct issuer mtimes <= 2027-01-12.

    python3 ag_task1/generator/build.py                 -> writes ag_task1/target/
    python3 ag_task1/generator/build.py --out <folder>  -> writes into <folder> (used by gates.py rebuild check)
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
    F["calls"]:      dt.datetime(2027, 1,  4,  6, 14, 22, tzinfo=UTC),
    F["eod"]:        dt.datetime(2027, 1,  4,  6, 48, 11, tzinfo=UTC),
    F["snaps"]:      dt.datetime(2027, 1,  5,  7, 32, 45, tzinfo=UTC),
    F["vol"]:        dt.datetime(2027, 1,  4,  8, 19,  3, tzinfo=UTC),
    F["xwalk"]:      dt.datetime(2026, 10, 14, 11, 25, 38, tzinfo=UTC),
    F["pledge"]:     dt.datetime(2027, 1,  6,  9, 41, 17, tzinfo=UTC),
    F["hier"]:       dt.datetime(2027, 1,  6, 10, 12, 54, tzinfo=UTC),
    F["gfin"]:       dt.datetime(2027, 1,  7, 13,  5, 29, tzinfo=UTC),
    F["gbeta"]:      dt.datetime(2027, 1,  7, 14, 33,  8, tzinfo=UTC),
    F["hc_hist"]:    dt.datetime(2027, 1,  5, 16, 22, 41, tzinfo=UTC),
    F["lots"]:       dt.datetime(2027, 1,  5, 17,  9, 13, tzinfo=UTC),
    F["offset"]:     dt.datetime(2027, 1,  5, 17, 44, 52, tzinfo=UTC),
    F["deliv"]:      dt.datetime(2026, 12, 18, 15,  8, 27, tzinfo=UTC),
    F["dist_swift"]: dt.datetime(2027, 1,  8,  8, 51, 19, tzinfo=UTC),
}

OFFICE = [
    (F["sched_xlsx"], PK.PEOPLE["quant"], PK.PEOPLE["head"],
     "2026-12-10T09:15:00Z", "2027-01-09T11:28:14Z", PK.ORG),
    (F["dist_rwa"], PK.PEOPLE["cro"], PK.PEOPLE["cro"],
     "2026-11-02T10:05:00Z", "2027-01-07T16:42:31Z", PK.ORG),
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
