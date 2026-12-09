"""Build target/: the Judicial Branch of the State of Halvern's system exports written around core.py's world
(pack.py), the documents exported by a word processor and the two workbooks (docs.py), every workbook through
postprocess, and each file stamped with its own export or save time.

    python3 task37/generator/build.py                 -> writes task37/target/
    python3 task37/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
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
# the exports' own times (a CSV carries no stamp of its own): the clerk's and the jail's extracts ran on the morning
# of 9 January 2026; the rest were pulled for the plan in the following days
EXPORTED = {
    F["arr"]: dt.datetime(2026, 1, 9, 11, 42, 18, tzinfo=UTC),
    F["jail"]: dt.datetime(2026, 1, 9, 11, 57, 3, tzinfo=UTC),
    F["cal"]: dt.datetime(2026, 1, 12, 14, 21, 40, tzinfo=UTC),
    F["judges"]: dt.datetime(2026, 1, 12, 14, 23, 9, tzinfo=UTC),
    F["case"]: dt.datetime(2026, 1, 13, 16, 8, 51, tzinfo=UTC),
    F["xwalk"]: dt.datetime(2025, 3, 4, 19, 36, 27, tzinfo=UTC),
    F["fta"]: dt.datetime(2026, 1, 15, 18, 2, 33, tzinfo=UTC),
}


def build(target):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    n = pack.write_all(target)
    docs.write_all(target)
    for name, creator, last, created, modified in docs.OFFICE:
        postprocess.normalize_ooxml(os.path.join(target, name), creator, last, created, modified, excel=True,
                                    company=WD.ORG)
    postprocess.own_mtimes(target, EXPORTED)
    return n


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    n = build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
    print(n)
