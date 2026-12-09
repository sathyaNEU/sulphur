"""Build target/: Brynmor's system exports written around core.py's world (pack.py), the documents (docs.py), every
workbook and document through postprocess, and each file stamped with its own export or save time.

    python3 task6/generator/build.py                 -> writes task6/target/
    python3 task6/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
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
# the exports' own times (a CSV carries no stamp of its own): pulled in the first week of January 2027
EXPORTED = WD.EXPORTED


def build(target):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    pack.write_all(target)
    docs.write_all(target)
    for name, creator, last, created, modified in docs.OFFICE:
        postprocess.normalize_ooxml(os.path.join(target, name), creator, last, created, modified, excel=True,
                                    company=WD.LESSOR if name == F["schedule"] else WD.CONTRACTOR)
    name, creator, last, created, modified = docs.DOCX
    postprocess.normalize_docx(os.path.join(target, name), creator, last, created, modified, revision=4,
                               total_time=38, seed=60801, title="Closure of the heat pump grant round",
                               company=WD.ORG)
    postprocess.own_mtimes(target, EXPORTED)


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
