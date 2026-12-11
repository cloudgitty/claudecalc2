"""Run the rake variants (rake0, cap3, pct5) of a straddle build on helper sessions in parallel.

The variants are independent of each other: each starts from the main converging loop's last round
(src/pipeline3.py, tag p3) and borrows the main loop's R fits. Each helper is a fresh container with only
the git repository, so the small inputs travel through git (handoff/) and the small results come back
the same way (handback/<tag>/). Large files are rebuilt or left behind:
  * the preflop tree is rebuilt from config2.json (deterministic; checked against the main tree's md5);
  * the main loop's final preflop strategy travels as float16 (gzipped) and is widened back to float32
    and renormalised (src/restore_ckpt.py); the solver state (1.25 GB at 400bb) does not travel, so a
    helper's first round starts the preflop solve cold and runs more chunks (pipeline3 stops at the
    usual 0.2-point chunk move, or at PF_MAX);
  * results: the variant's final summary.json (all that validate.py and rake_report.py read when the
    strategy file is absent) and the c-bet solves rake_report.py reads (5 spots, flops 0 and 24).

usage (from the build folder, e.g. nlh9max_str_400bb/):
  python3 ../nlh_straddle/src/handoff.py export            main session, after work2/p3_last.txt
  python3 ../nlh_straddle/src/handoff.py import            helper: rebuild work2/ from handoff/
  python3 ../nlh_straddle/src/handoff.py handback <tag>    helper: results into handback/<tag>/
  python3 ../nlh_straddle/src/handoff.py collect <tag>...  main: results back into work2/
"""
import glob
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from restore_ckpt import restore  # noqa: E402

H, B = "handoff", "handback"
CBET_SPOTS = ("srp_BTN_vs_BB", "3bp_BTN_vs_BB", "srp_BTN_vs_STR", "3bp_BTN_vs_STR", "srp_CO_vs_BB")
CBET_FLOPS = (0, 24)    # rake_report.py DRY, WET


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def gz(src, dst):
    with open(src, "rb") as a, gzip.open(dst, "wb", compresslevel=9) as b:
        shutil.copyfileobj(a, b)


def export():
    import numpy as np
    last = open("work2/p3_last.txt").read().split()[0]          # work2/p3_r<N>/pre
    rdir = os.path.dirname(last)
    name = os.path.basename(rdir)
    os.makedirs(f"{H}/steps", exist_ok=True)
    shutil.copy("work2/config2.json", f"{H}/config2.json")
    for f in ("eq169.bin", "eq1326.bin"):
        gz(f"work2/{f}", f"{H}/{f}.gz")
    if os.path.exists("work2/river/corr.json"):
        shutil.copy("work2/river/corr.json", f"{H}/river_corr.json")
    j = 1
    while os.path.exists(f"work2/p3_r{j}/fit.json"):
        d = f"{H}/steps/p3_r{j}"
        os.makedirs(d, exist_ok=True)
        gz(f"work2/p3_r{j}/fit.json", f"{d}/fit.json.gz")
        shutil.copy(f"work2/p3_r{j}/spots_used.json", d)
        j += 1
    d = f"{H}/steps/{name}"
    shutil.copy(f"{rdir}/summary.json", d)
    shutil.copy(f"{rdir}/pre.log", d)
    a = np.fromfile(f"{rdir}/pre.strat", dtype=np.float32).astype(np.float16)
    with gzip.open(f"{d}/pre.strat.f16.gz", "wb", compresslevel=9) as g:
        g.write(a.tobytes())
    json.dump({"last": last, "rounds": j - 1, "tree_md5": md5("work2/tree.json")},
              open(f"{H}/manifest.json", "w"), indent=1)
    print(f"handoff: {j - 1} main rounds, start {last}")


def import_():
    m = json.load(open(f"{H}/manifest.json"))
    os.makedirs("work2", exist_ok=True)
    shutil.copy(f"{H}/config2.json", "work2/config2.json")
    for f in ("eq169.bin", "eq1326.bin"):
        if not os.path.exists(f"work2/{f}"):
            with gzip.open(f"{H}/{f}.gz") as g, open(f"work2/{f}", "wb") as o:
                shutil.copyfileobj(g, o)
    if not os.path.exists("work2/tree.json"):
        subprocess.check_call([sys.executable, f"{HERE}/preflop_tree.py", "work2/config2.json", "work2/tree.json"])
    got = md5("work2/tree.json")
    if got != m["tree_md5"]:
        sys.exit(f"tree mismatch: rebuilt {got}, main loop {m['tree_md5']}")
    if os.path.exists(f"{H}/river_corr.json"):
        os.makedirs("work2/river", exist_ok=True)
        shutil.copy(f"{H}/river_corr.json", "work2/river/corr.json")
    os.environ.setdefault("NLH_TREE", "work2/tree.json")
    for s in sorted(os.listdir(f"{H}/steps")):
        restore(s, f"{H}/steps", "work2")
    print(f"import done; start the variant from {os.path.dirname(m['last'])}")


def handback(tag):
    last = open(f"work2/{tag}_last.txt").read().split()[0]
    rdir = os.path.dirname(last)
    d = f"{B}/{tag}"
    os.makedirs(d, exist_ok=True)
    shutil.copy(f"work2/{tag}_last.txt", d)
    shutil.copy(f"{rdir}/summary.json", d)
    shutil.copy(f"{rdir}/pre.log", d)
    if os.path.exists(f"work2/{tag}.out"):
        shutil.copy(f"work2/{tag}.out", d)
    if os.path.exists("work2/pipeline2.log"):       # validate2.py reads the round moves from it
        with open("work2/pipeline2.log") as f, open(f"{d}/pipeline2.log", "w") as o:
            o.writelines(x for x in f if f"{tag}_r" in x or f"{tag} round" in x or f"P3_DONE {tag}" in x)
    for sp in CBET_SPOTS:
        for i in CBET_FLOPS:
            for p in glob.glob(f"{rdir}/solves/{sp}/{i:03d}_*"):
                if p.endswith((".bin", ".json")):
                    os.makedirs(f"{d}/solves/{sp}", exist_ok=True)
                    shutil.copy(p, f"{d}/solves/{sp}/")
    open(f"{d}/DONE", "w").write(f"{last}\n")
    print(f"handback {tag}: {rdir}")


def collect(tags):
    for tag in tags:
        d = f"{B}/{tag}"
        last = open(f"{d}/DONE").read().split()[0]
        rdir = os.path.dirname(last)
        os.makedirs(rdir, exist_ok=True)
        for f in ("summary.json", "pre.log"):
            shutil.copy(f"{d}/{f}", rdir)
        if os.path.isdir(f"{d}/solves"):
            shutil.copytree(f"{d}/solves", f"{rdir}/solves", dirs_exist_ok=True)
        shutil.copy(f"{d}/{tag}_last.txt", "work2/")
        if os.path.exists(f"{d}/pipeline2.log"):
            with open(f"{d}/pipeline2.log") as f, open("work2/pipeline2.log", "a") as o:
                o.write(f.read())
        print(f"collected {tag}: {rdir}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "export":
        export()
    elif cmd == "import":
        import_()
    elif cmd == "handback":
        handback(sys.argv[2])
    elif cmd == "collect":
        collect(sys.argv[2:])
    else:
        sys.exit(__doc__)
