"""The whole build, in order:
1. target/ from core.py's world wrapped in the bank's systems (build.py)
2. every owed figure recomputed from target/ alone with core.py's estimators (results.py) -> figures.json, effort.json
3. golden/ (deliver.py): the allowance review workbook and the schedule-lines CSV
4. submission.md (writeup.py) and metadata.json (metadata.py)
5. a second build of target/ and golden/ into a scratch folder, compared byte for byte
6. target.zip and the golden ZIP (postprocess.zip_folder, Australia/Melbourne clock)

    python3 task34/generator/make.py          (full build, rebuild check, zips)
    python3 task34/generator/make.py --keep   (reuse target/: figures, goldens, write-up and zips only)
    python3 task34/generator/make.py --blocks (reuse figures.json: goldens, write-up, metadata and zips only)
"""
import hashlib
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import postprocess  # noqa: E402
import build as BD  # noqa: E402
import deliver as DL  # noqa: E402
import metadata as MD  # noqa: E402
import writeup as WU  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
ZONE = "Australia/Melbourne"
GOLDEN_ZIP = "task34_golden.zip"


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


def main(argv):
    blocks_only = "--blocks" in argv
    if not blocks_only:
        import results as RS
        if "--keep" not in argv:
            BD.build(TARGET)
        X = RS.run(TARGET, log=lambda s: print(s, flush=True))
        F = RS.figures(X)
        E = RS.effort(X, F)
        with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as f:
            json.dump(F, f, indent=1, sort_keys=True)
        with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as f:
            json.dump(E, f, indent=1, sort_keys=True)
        print(RS.summary(X))
    F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    goldens(F)
    WU.write(os.path.join(TASK, "submission.md"), F)
    MD.write(os.path.join(TASK, "metadata.json"))
    t1, g1 = digest(TARGET), digest(GOLDEN)
    print("target=%s golden=%s  call %s" % (t1, g1, F["call_letters"]))
    if not blocks_only and "--keep" not in argv and "--once" not in argv:
        tmp = tempfile.mkdtemp(prefix="task34-rebuild-")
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
