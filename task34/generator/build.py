"""Build target/: Larkspur Prairie Credit Union's system exports written around core.py's world (pack.py), the
policy and the minute exported by a word processor and the three workbooks (docs.py), every workbook through
postprocess, and each file stamped with its own export or save time.

    python3 task34/generator/build.py                 -> writes task34/target/
    python3 task34/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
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
# the exports' own times (a CSV carries no stamp of its own): the consumer and commercial lending extracts ran once the
# December month end was closed; the default record after risk management's year-end update; the published series
# were downloaded after their fourth-quarter releases; Treasury's rate sheet after its last change of 2026
EXPORTED = {
    F["panel"]: dt.datetime(2027, 1, 6, 15, 12, 41, tzinfo=UTC),
    F["tape"]: dt.datetime(2027, 1, 6, 16, 3, 27, tzinfo=UTC),
    F["record"]: dt.datetime(2027, 1, 8, 19, 44, 2, tzinfo=UTC),
    F["regional"]: dt.datetime(2027, 1, 11, 14, 21, 55, tzinfo=UTC),
    F["national"]: dt.datetime(2027, 1, 14, 15, 37, 18, tzinfo=UTC),
    F["deposits"]: dt.datetime(2026, 12, 15, 17, 9, 33, tzinfo=UTC),
}


def build(target):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    tot, nrows = pack.write_all(target)
    _, margin = WD.golden_inputs()
    docs.write_all(target, tot, margin)
    for name, creator, last, created, modified in docs.OFFICE:
        postprocess.normalize_ooxml(os.path.join(target, name), creator, last, created, modified, excel=True,
                                    company=WD.ORG)
    postprocess.own_mtimes(target, EXPORTED)
    return nrows


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    n = build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
    print(n)
