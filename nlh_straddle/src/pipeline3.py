"""Converging loop for one depth, all 100 flops every round (resumable).

usage (from a build folder such as nlh9max_200bb/):
    python3 ../nlh_improve/src/pipeline3.py <start_dir> <prior_rfile> [max_rounds]

Why a second loop (the pipeline2 main loop did not converge at 200bb):
  * the preflop solve of every round ran 600 iterations; with R held fixed the RFI widths still move
    by several points between 600 and 5,000 iterations (BTN 76.1 -> 69.6), so the solver's own
    lag fed into the next round's R;
  * R was fitted on 30 calibration flops (50 for the slow spots) and then on all 100 for the polish,
    which alone moved the widths by up to 8 points;
  * the R update (running average with weights 1, 2, 3, ...) still put ~20% weight on the newest fit
    at round 10, so the BTN/SB oscillation (69.7 -> 61.5 -> 68.6) was not damped.

Each round k here:
  1. ranges from the previous round's preflop (src/spots.py);
  2. turn-end postflop solves of every reached spot on all 100 flops (src/run_postflop.py);
  3. R fit (src/fit_r.py) and R model (src/rmodel.py: hand-type regression + river correction) ->
     rfile_raw.bin;
  4. R = equal-weight average of the prior R and the raw R of rounds 1..k (step 1/(k+1));
  5. preflop solve warm-started from the previous round's state, in chunks of `chunk` iterations
     until no RFI width moves more than `pf_tol` points between chunks (min `pf_min`, max `pf_max`);
  6. widths; stop when every RFI width (UTG..BTN, SB) moves <= 0.5 points for two rounds in a row.

Round folders: work2/p3_r<k>/; finished steps are skipped on a re-run. Durable checkpoint after every
round: checkpoints/p3_r<k>/ (summary, logs, gzipped fit and R file, float16 strategy).
"""
import json
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pipeline2 as p2  # noqa: E402
from pipeline2 import BIN, done, keep, log, py, sh, widths, commit  # noqa: E402
from rmodel import read_rfile_full, write_rfile  # noqa: E402

CHUNK, PF_MIN = 1000, 2000
PF_TOL = float(os.environ.get("PF_TOL", "0.2"))   # chunk move that ends a preflop solve
# rake variants (control and sensitivity, lesson 5) run through this same loop: P3_TAG names the run
# (folders work2/<tag>_r<k>/), RAKE_PCT / RAKE_CAP its rake (postflop solves read them from the
# environment; the R model from the variant's config copy; the preflop solver from its arguments)
TAG = os.environ.get("P3_TAG", "p3")
RAKE = (os.environ["RAKE_PCT"], os.environ["RAKE_CAP"]) if os.environ.get("RAKE_PCT") else None
RK_ARGS = f" {RAKE[0]} {RAKE[1]}" if RAKE else ""
# round 6 hit 7,000 with BTN still drifting 0.4-0.6 a chunk (63.0 -> 65.4); 10,000 from round 7 on
PF_MAX = int(os.environ.get("PF_MAX", "10000"))


def last_iter(prefix):
    it = 0
    if os.path.exists(prefix + ".log"):
        for line in open(prefix + ".log"):
            w = line.split()
            if w and w[0].isdigit():
                it = int(w[0])
    return it


def report(prefix, out):
    py("preflop_report.py", f"{prefix} --json {out}", out=out + ".txt")
    s = json.load(open(out))
    return [s["rfi"][k] for k in p2.SEATS7]


def preflop_converged(d, rfile, warm_state):
    """Warm-started preflop solve in chunks until the widths settle; returns the iteration log."""
    pre = f"{d}/pre"
    hist_p = f"{d}/pf_chunks.json"
    hist = json.load(open(hist_p)) if os.path.exists(hist_p) else []
    while True:
        n_done = len(hist) * CHUNK
        if hist and n_done >= PF_MIN and (n_done >= PF_MAX or hist[-1]["move"] <= PF_TOL):
            return hist
        if not os.path.exists(pre + ".state"):
            # first chunk: warm start (PF_WARM adds CHUNK iterations after the loaded state's count)
            env = {"PF_WARM": warm_state} if warm_state else {}
            sh(f"{BIN}/preflop work2 {CHUNK} {pre} {rfile} 4{RK_ARGS}", env)
            if not hist:
                json.dump({"start": last_iter(pre) - CHUNK}, open(f"{d}/pf_start.json", "w"))
        else:
            # later chunks (or a resume after a crash): continue from <pre>.state to an absolute count
            if not os.path.exists(f"{d}/pf_start.json"):
                # a restart during the first chunk: <pre>.state holds a mid-chunk checkpoint and the
                # start was never recorded; warm starts begin on a CHUNK boundary, so round down
                json.dump({"start": last_iter(pre) // CHUNK * CHUNK}, open(f"{d}/pf_start.json", "w"))
            base = json.load(open(f"{d}/pf_start.json"))["start"]
            sh(f"{BIN}/preflop work2 {base + n_done + CHUNK} {pre} {rfile} 4{RK_ARGS}")
        w = report(pre, f"{d}/chunk{len(hist) + 1}.json")
        prev = hist[-1]["w"] if hist else None
        move = max(abs(a - b) for a, b in zip(w, prev)) if prev else 99.0
        hist.append({"iters": CHUNK, "w": w, "move": move, "at": last_iter(pre)})
        json.dump(hist, open(hist_p, "w"), indent=1)
        log(f"{d}: preflop {last_iter(pre)} it, RFI {'/'.join(f'{x:.1f}' for x in w)}, chunk move {move:.2f}")


def average_r(files, weights, out):
    runs = [read_rfile_full(f, "work2") for f in files]
    wts = np.asarray(weights, float)
    res = []
    for es in zip(*runs):
        rho = float(sum(w * e[1] for w, e in zip(wts, es)) / wts.sum())
        Rs = [sum(w * np.asarray(e[2][k]) for w, e in zip(wts, es)) / wts.sum() for k in range(len(es[0][2]))]
        res.append((es[0][0], rho, Rs))
    write_rfile(out, res)


def merge_fits(k, out_dir):
    """Fit of every spot solved in rounds 1..k, the newest round's fit winning (from round MERGE_FROM on).

    Each round reaches only ~6 spots and the marginal ones (a few combos) come and go; the hand-type
    regression that sets R for the ~6,500 unsolved terminals was refit on that changing set, which moved
    the widths by 1.5-2.7 points a round (rounds 3-4). Pooling keeps the regression sample stable."""
    os.makedirs(out_dir, exist_ok=True)
    fit, used = {}, {}
    if TAG != "p3":
        # a rake variant reaches ~9 spots a round; a regression refit on that small sample alone moved
        # BB's defence by ~11 points in rake0 round 1 (aggressor beta 0.26 vs 0.64 on the main loop's 17).
        # Seed it with the main loop's fits, marked borrowed: their R joins the regression, but rmodel takes
        # rake only from the variant's own solves (borrowed spots get the formula rake of this config).
        for j in range(1, 100):
            fj = f"work2/p3_r{j}/fit.json"
            if not os.path.exists(fj):
                break
            for nm, f in json.load(open(fj)).items():
                fit[nm] = dict(f, borrowed=True)
            used.update(json.load(open(f"work2/p3_r{j}/spots_used.json")))
    for j in range(1, k + 1):
        fj, uj = f"work2/{TAG}_r{j}/fit.json", f"work2/{TAG}_r{j}/spots_used.json"
        if os.path.exists(fj) and os.path.exists(uj):
            fit.update(json.load(open(fj)))
            used.update(json.load(open(uj)))
    json.dump(fit, open(f"{out_dir}/fit.json", "w"))
    json.dump(used, open(f"{out_dir}/spots_used.json", "w"))
    return sorted(fit)


MERGE_FROM = 1   # pooled spot fits from the first round (lesson of the 8-handed 200bb loop)


def river_step(d):
    """River correction (lesson 3), once, on round RIVER_ROUND's ranges: river solves (flop to river,
    reduced river tree) on `river_flops` of the 100 flops for the reached spots (config `river_spots`,
    default all); the turn-end side is the round's own solves of the same spots, flops and ranges.
    Writes work2/river/corr.json (src/river_corr.py), which src/rmodel.py applies from then on."""
    cfg = json.load(open(os.environ["NLH_CONFIG"]))
    nfl = int(cfg.get("river_flops", 0))
    rd = "work2/river"
    if not nfl or done(f"{rd}/corr.json"):
        return
    os.makedirs(f"{rd}/turn", exist_ok=True)
    fl = sorted({int(i * 100 / nfl) for i in range(nfl)})
    sp = json.load(open(f"{d}/ranges/spots.json"))
    reached = [k for k, v in sp.items() if v.get("oop_combos", 0) >= 1 and v.get("ip_combos", 0) >= 1]
    names = [k for k in (cfg.get("river_spots") or reached) if k in reached]
    for nm in names:
        os.makedirs(f"{rd}/turn/{nm}", exist_ok=True)
        for f in os.listdir(f"{d}/solves/{nm}"):
            if int(f.split("_")[0]) in fl:
                shutil.copy(f"{d}/solves/{nm}/{f}", f"{rd}/turn/{nm}/{f}")
    renv = {"RIVER": "1", "MEM_MB": str(cfg.get("river_mem_mb", 3500)),
            "MAXIT": str(cfg.get("river_maxit", 400)), "THREADS": str(cfg.get("river_threads", 1))}
    if cfg.get("river_reduced"):
        renv["RIVER_REDUCED"] = str(cfg["river_reduced"])
    flist = ",".join(str(i) for i in fl)
    py("remote_postflop.py", f"{d}/ranges {rd}/river {flist} {','.join(names)} {cfg.get('river_jobs', 2)}", renv,
       out=f"{rd}/solves.log")
    py("fit_r.py", f"{d}/ranges {rd}/turn {rd}/fit_turn.json", out=f"{rd}/fit.txt")
    py("fit_r.py", f"{d}/ranges {rd}/river {rd}/fit_river.json", out=f"{rd}/fit.txt")
    py("river_corr.py", f"{rd}/fit_turn.json {rd}/fit_river.json {rd}/corr.json", out=f"{rd}/corr.txt")
    keep(rd, "river")
    commit(f"{os.path.basename(os.getcwd())}: river correction ({len(names)} spots x {len(fl)} flops)")
    log(f"river correction done: {len(names)} spots x {len(fl)} flops")


RIVER_ROUND = int(os.environ.get("RIVER_ROUND", "2"))


def r_change(a_path, b_path):
    """Median and 95th percentile of |R_a - R_b| over all terminal entries (diagnostic)."""
    a, b = read_rfile_full(a_path, "work2"), read_rfile_full(b_path, "work2")
    d = np.concatenate([np.abs(np.asarray(x[2][k]) - np.asarray(y[2][k])).ravel()
                        for x, y in zip(a, b) for k in range(len(x[2]))])
    return float(np.median(d)), float(np.percentile(d, 95))


def main():
    start_dir, prior = sys.argv[1], sys.argv[2]
    max_rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    os.environ.setdefault("NLH_CONFIG", "work2/config2.json")
    if RAKE:
        cfg = json.load(open(os.environ["NLH_CONFIG"]))
        cfg["rake_pct"], cfg["rake_cap_bb"] = float(RAKE[0]), float(RAKE[1])
        json.dump(cfg, open(f"work2/config_{TAG}.json", "w"), indent=1)
        os.environ["NLH_CONFIG"] = f"work2/config_{TAG}.json"
    os.environ.setdefault("NLH_TREE", "work2/tree.json")
    if os.path.exists("work2/river/corr.json"):
        os.environ["RIVER_CORR"] = "work2/river/corr.json"
    name = os.path.basename(os.getcwd())
    prev_pre = f"{start_dir}/pre"
    prev_w = report(prev_pre, f"{start_dir}/summary.json") if not done(f"{start_dir}/summary.json") \
        else widths(f"{start_dir}/summary.json")
    raws, stable = [], 0
    for k in range(1, max_rounds + 1):
        d = f"work2/{TAG}_r{k}"
        os.makedirs(d, exist_ok=True)
        if not done(f"{d}/summary.json"):
            if not done(f"{d}/rfile.bin"):
                if not done(f"{d}/pass_done"):
                    py("spots.py", f"{prev_pre} {d}/ranges", out=f"{d}/spots.txt")
                    # the cheap spots first on all 100 flops, then the slow ones (config loop_slow_spots,
                    # e.g. the deep limped pot) on loop_slow_flops evenly spaced flops (default all 100)
                    cfg = json.load(open(os.environ["NLH_CONFIG"]))
                    allsp = list(json.load(open(f"{d}/ranges/spots.json")))
                    slow = [x for x in cfg.get("loop_slow_spots", []) if x in allsp]
                    fast = [x for x in allsp if x not in slow]
                    py("remote_postflop.py", f"{d}/ranges {d}/solves all {','.join(fast)} 4", out=f"{d}/solves.log")
                    if slow:
                        cfg = json.load(open(os.environ["NLH_CONFIG"]))   # re-read: may change mid-pass
                        nfl = int(cfg.get("loop_slow_flops", 100))
                        fl = ",".join(str(i) for i in sorted({int(i * 100 / nfl) for i in range(nfl)}))
                        py("remote_postflop.py", f"{d}/ranges {d}/solves {fl} {','.join(slow)} 4", out=f"{d}/solves.log")
                    open(f"{d}/pass_done", "w").write("ok\n")
                    log(f"{d}: 100-flop pass done")
                if k == RIVER_ROUND and TAG == "p3":
                    river_step(d)
                if os.path.exists("work2/river/corr.json"):
                    os.environ["RIVER_CORR"] = "work2/river/corr.json"
                shutil.copy(f"{d}/ranges/spots.json", f"{d}/spots_used.json")
                py("fit_r.py", f"{d}/ranges {d}/solves {d}/fit.json", out=f"{d}/fit.txt")
                fitf = f"{d}/fit.json"
                if k >= MERGE_FROM:
                    names = merge_fits(k, f"{d}/merged")
                    log(f"{d}: R regression on the pooled fits of rounds 1..{k}: {len(names)} spots")
                    fitf = f"{d}/merged/fit.json"
                py("rmodel.py", f"fitted work2 {fitf} {prev_pre} {d}/rfile_raw.bin", out=f"{d}/rmodel.txt")
                # prior "none": R is the average of the rounds' own fits only (a fixed-prior R would
                # keep pulling the average toward the guessed 0.85 / 1.0)
                files = ([] if prior == "none" else [prior]) + raws + [f"{d}/rfile_raw.bin"]
                average_r(files, [1.0] * len(files), f"{d}/rfile.bin")
            warm = prev_pre + ".state" if os.path.exists(prev_pre + ".state") else None
            hist = preflop_converged(d, f"{d}/rfile.bin", warm)
            shutil.copy(f"{d}/chunk{len(hist)}.json", f"{d}/summary.json")
            w = widths(f"{d}/summary.json")
            move = max(abs(a - b) for a, b in zip(w, prev_w))
            raw_med, raw_p95 = r_change(f"{d}/rfile_raw.bin", f"{d}/rfile.bin")
            keep(d, f"{TAG}_r{k}", milestone=True)
            for f in ("pf_chunks.json", "rmodel.txt", "fit.txt"):
                if os.path.exists(f"{d}/{f}"):
                    shutil.copy(f"{d}/{f}", f"checkpoints/{TAG}_r{k}/")
            if os.path.exists(f"{d}/pf_start.json"):
                shutil.copy(f"{d}/pf_start.json", f"checkpoints/{TAG}_r{k}/")
            # variants may run on parallel helper sessions (src/handoff.py): one progress file each
            prog = "PROGRESS3.md" if TAG == "p3" else f"PROGRESS3_{TAG}.md"
            with open(prog, "a") as f:
                f.write(f"- {TAG} round {k}: RFI {'/'.join(f'{x:.1f}' for x in w)}; largest move {move:.2f}; "
                        f"preflop {sum(h['iters'] for h in hist)} it (last chunk move {hist[-1]['move']:.2f}); "
                        f"|R raw - R used| median {raw_med:.3f}, p95 {raw_p95:.3f}\n")
            sh(f"git add -A {prog} >/dev/null 2>&1 || true")
            commit(f"{name}: converging loop {TAG} round {k} (largest RFI move {move:.2f})")
            # keep only the last two rounds' solve files on disk
            old = f"work2/{TAG}_r{k - 2}/solves"
            if k > 2 and os.path.isdir(old):
                shutil.rmtree(old)
        raws.append(f"{d}/rfile_raw.bin")
        w = widths(f"{d}/summary.json")
        move = max(abs(a - b) for a, b in zip(w, prev_w))
        stable = stable + 1 if move <= 0.5 else 0
        log(f"{TAG} round {k}: largest RFI move {move:.2f} (stable rounds {stable})")
        prev_pre, prev_w = f"{d}/pre", w
        if stable >= 2:
            break
    open(f"work2/{TAG}_last.txt", "w").write(f"{prev_pre} {'converged' if stable >= 2 else 'cap'}\n")
    log(f"P3_DONE {TAG} {prev_pre} {'converged' if stable >= 2 else 'at the round cap'}")


if __name__ == "__main__":
    main()
