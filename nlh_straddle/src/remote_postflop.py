"""run_postflop.py split across cloud sessions (same arguments, same result, resumable).

usage: python3 src/remote_postflop.py <ranges_dir> <out_dir> <flops> [spots] [jobs=4]

With REMOTE_HELPERS=<n> (n >= 1) the flops are split into n+1 shares by flop index (index % (n+1)): this
machine solves share 0, helper sessions running src/remote_worker.py <slot> solve shares 1..n. The job
(ranges, config, settings; ~100 KB) and the helpers' finished solves travel as assets of a draft GitHub
release (src/remote.py). Helpers upload their finished solves in parts every ~10 minutes; a share whose
helper has sent nothing for REMOTE_STALE_MIN minutes (default 45) is solved here after this machine's own
share. At the end the plain run_postflop.py runs over everything (it skips finished solves, so it only
fills gaps) and the job's assets are deleted. Without REMOTE_HELPERS this is run_postflop.py.
A solve is the same deterministic program on the same inputs wherever it runs.
"""
import hashlib
import json
import os
import subprocess
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ENV_KEYS = ("RAKE_PCT", "RAKE_CAP", "RIVER", "RIVER_REDUCED", "MAXIT", "MEM_MB", "THREADS", "MAXRAISES", "CKPT_S")


def run_local(args, share=None):
    env = dict(os.environ)
    env.pop("POSTFLOP_SHARE", None)
    if share:
        env["POSTFLOP_SHARE"] = share
    return subprocess.Popen([sys.executable, os.path.join(HERE, "run_postflop.py")] + args, env=env)


def main():
    args = sys.argv[1:]
    n = int(os.environ.get("REMOTE_HELPERS", "0") or 0)
    if n < 1:
        sys.exit(run_local(args).wait())
    import remote
    rdir, out, flops = args[0], args[1], args[2]
    spots = args[3] if len(args) > 3 else "all"
    slots = n + 1
    stale = 60 * float(os.environ.get("REMOTE_STALE_MIN", "45"))
    meta = {"build": os.path.basename(os.getcwd()), "out": out, "flops": flops, "spots": spots, "slots": slots,
            "jobs": int(args[4]) if len(args) > 4 else 4,
            "env": {k: os.environ[k] for k in ENV_KEYS if os.environ.get(k)}}
    jid = hashlib.sha1(json.dumps(meta, sort_keys=True).encode()).hexdigest()[:12]
    st_dir = os.path.join(out, ".remote")
    os.makedirs(st_dir, exist_ok=True)
    st_p = os.path.join(st_dir, f"{jid}.json")
    st = json.load(open(st_p)) if os.path.exists(st_p) else {"done": [], "seen": {}, "taken": []}

    def save():
        json.dump(st, open(st_p, "w"))

    job_name = f"job_{jid}.tgz"
    if job_name not in remote.assets() and len(st["done"]) < n:
        tgz = os.path.join(st_dir, job_name)
        with tarfile.open(tgz, "w:gz") as t:
            t.add(rdir, "ranges")
            t.add(os.environ.get("NLH_CONFIG", "config.json"), "config.json")
            t.add("flops.json", "flops.json")
            mp = os.path.join(st_dir, "meta.json")
            json.dump(meta, open(mp, "w"))
            t.add(mp, "meta.json")
        remote.upload(tgz, job_name)
        os.remove(tgz)
    now = time.time()
    for j in range(1, slots):
        st["seen"].setdefault(str(j), now)
    save()
    print(f"remote job {jid}: {slots} shares (this machine: share 0), helpers 1..{n}", flush=True)

    queue = [f"0/{slots}"]                     # shares to solve here, in order
    proc, cur = None, None
    while True:
        if proc is None and queue:
            cur = queue.pop(0)
            proc = run_local(args, cur)
        if proc is not None and proc.poll() is not None:
            if proc.returncode != 0:
                sys.exit(f"local share {cur} failed ({proc.returncode})")
            print(f"share {cur} solved here", flush=True)
            proc = None
            continue
        # collect the helpers' parts
        try:
            have = remote.assets()
        except RuntimeError as e:
            print(f"asset list failed: {e}", flush=True)
            have = {}
        for name in sorted(have):
            if not name.startswith(f"res_{jid}_s"):
                continue
            j = name.split("_s")[1].split("_")[0]
            p = os.path.join(st_dir, name)
            remote.download(have[name], p)
            with tarfile.open(p) as t:
                members = [m for m in t.getmembers() if m.isfile() and not m.name.startswith(("/", ".."))
                           and ".." not in m.name]
                t.extractall(out, members=[m for m in members if m.name != "DONE"])
                if any(m.name == "DONE" for m in members) and j not in st["done"]:
                    st["done"].append(j)
                    print(f"share {j}/{slots} done by its helper", flush=True)
            os.remove(p)
            remote.delete(name, have)
            st["seen"][j] = time.time()
            save()
        # shares whose helper went quiet are solved here (finished solves are skipped)
        for j in range(1, slots):
            s = str(j)
            if s not in st["done"] and s not in st["taken"] and time.time() - st["seen"][s] > stale:
                st["taken"].append(s)
                queue.append(f"{j}/{slots}")
                save()
                print(f"share {j}/{slots}: nothing from its helper for {stale / 60:.0f} min, solving it here",
                      flush=True)
        finished = all(str(j) in st["done"] or str(j) in st["taken"] for j in range(1, slots))
        if proc is None and not queue and finished:
            break
        time.sleep(60)
    # fill any gap (a no-op when every share arrived complete)
    r = run_local(args).wait()
    if r != 0:
        sys.exit(f"gap fill failed ({r})")
    have = remote.assets()
    for name in list(have):
        if name == job_name or name.startswith(f"res_{jid}_"):
            remote.delete(name, have)
    print(f"remote job {jid} complete", flush=True)


if __name__ == "__main__":
    main()
