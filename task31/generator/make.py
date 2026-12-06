"""The whole build, in order:
1. target/ from core.py's world (build.py)
2. core.py's main run on target/ read back, its printed output byte for byte the stage 2 one (results.py), then every
   owed figure, the stated bands and every route priced on them -> figures.json, effort.json
3. golden/ (deliver.py): the workbook and the CSV
4. submission.md (writeup.py) and metadata.json (metadata.py)
5. a second build of target/ and golden/ into a scratch folder, compared byte for byte
6. target.zip and the golden ZIP (postprocess.zip_folder, Europe/Madrid clock)

    python3 task31/generator/make.py          (full build, rebuild check, zips)
    python3 task31/generator/make.py --keep   (reuse target/: figures, goldens, write-up and zips only)
"""
import datetime as dt
import hashlib
import json
import os
import shutil
import sys
import tempfile

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import postprocess  # noqa: E402
import build as BD  # noqa: E402
import deliver as DL  # noqa: E402
import metadata as MD  # noqa: E402
import results as RS  # noqa: E402
import writeup as WU  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
ZONE = "Europe/Madrid"
GOLDEN_ZIP = "task31_golden.zip"


def digest(folder):
    h = hashlib.sha256()
    for name in sorted(os.listdir(folder)):
        h.update(name.encode())
        h.update(open(os.path.join(folder, name), "rb").read())
    return h.hexdigest()[:16]


def goldens(F, folder=GOLDEN):
    if os.path.isdir(folder):
        shutil.rmtree(folder)
    DL.build(folder, F)
    csv_t = dt.datetime.strptime(DL.CSV_SAVED, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    postprocess.own_mtimes(folder, {DL.FILES["csv"]: csv_t})


def main(argv):
    if "--keep" not in argv:
        BD.build(TARGET)
    X, F, E, rows, stated, prices = RS.owed(TARGET)
    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as f:
        json.dump(F, f, indent=1, sort_keys=True, ensure_ascii=False, default=float)
        f.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as f:
        json.dump(E, f, indent=1, sort_keys=True, ensure_ascii=False, default=float)
        f.write("\n")
    F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    goldens(F)
    WU.write(os.path.join(TASK, "submission.md"), F)
    MD.write(os.path.join(TASK, "metadata.json"))
    t1, g1 = digest(TARGET), digest(GOLDEN)
    print("target=%s golden=%s  core output md5 %s  call %s" % (t1, g1, X["md5"], "; ".join(F["call"])))
    if "--keep" not in argv and "--once" not in argv:
        tmp = tempfile.mkdtemp(prefix="task31-rebuild-")
        try:
            BD.build(os.path.join(tmp, "target"))
            goldens(F, os.path.join(tmp, "golden"))
            t2, g2 = digest(os.path.join(tmp, "target")), digest(os.path.join(tmp, "golden"))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        assert t1 == t2, "target rebuild differs: %s against %s" % (t1, t2)
        assert g1 == g2, "golden rebuild differs: %s against %s" % (g1, g2)
        print("rebuild byte-identical: target=%s golden=%s" % (t2, g2))
    postprocess.zip_folder(TARGET, os.path.join(TASK, "target.zip"), zone=ZONE)
    postprocess.zip_folder(GOLDEN, os.path.join(TASK, GOLDEN_ZIP), zone=ZONE)
    print("zips cut:", os.path.getsize(os.path.join(TASK, "target.zip")),
          os.path.getsize(os.path.join(TASK, GOLDEN_ZIP)))


if __name__ == "__main__":
    main(sys.argv[1:])
