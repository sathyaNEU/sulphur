"""Build target/: the contractor's and the radar service's exports written around core.py's world (pack.py), the three
PDFs exported by a word processor, the policy and the sector register (docs.py), every Office file through
postprocess, and each file stamped with its own export or save time.

    python3 task33/generator/build.py                 -> writes task33/target/
    python3 task33/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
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
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True
import postprocess  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402
import world as WD  # noqa: E402

UTC = dt.timezone.utc
F = WD.FILES
# the exports' own times (a CSV carries no stamp of its own): pulled after the 2026 records closed
EXPORTED = {
    F["alerts"]: dt.datetime(2027, 1, 6, 9, 12, 44, tzinfo=UTC),
    F["scenes"]: dt.datetime(2027, 1, 6, 9, 31, 5, tzinfo=UTC),
    F["runs"]: dt.datetime(2027, 1, 7, 14, 3, 52, tzinfo=UTC),
    F["transits"]: dt.datetime(2027, 1, 5, 11, 40, 18, tzinfo=UTC),
    F["sorties"]: dt.datetime(2027, 1, 4, 15, 22, 9, tzinfo=UTC),
    F["track"]: dt.datetime(2027, 1, 7, 14, 18, 31, tzinfo=UTC),
    F["verif"]: dt.datetime(2027, 1, 4, 15, 26, 47, tzinfo=UTC),
    F["maint"]: dt.datetime(2027, 1, 8, 10, 2, 13, tzinfo=UTC),
    F["buoy"]: dt.datetime(2027, 1, 3, 7, 0, 41, tzinfo=UTC),
    F["fuel"]: dt.datetime(2027, 1, 5, 16, 45, 2, tzinfo=UTC),
}


def build(target):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    pack.write_all(target)
    docs.write_all(target)
    for name, creator, last, created, modified in docs.OFFICE:
        postprocess.normalize_ooxml(os.path.join(target, name), creator, last, created, modified, excel=True,
                                    company=WD.ORG)
    postprocess.own_mtimes(target, EXPORTED)


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
