"""Helper-session worker for src/remote_postflop.py (resumable: re-run the same command after a restart).

usage (from the repository root of a helper session, after `make -C nlh_straddle`):
    nohup python3 nlh_straddle/src/remote_worker.py <slot> [work_dir=~/remote_work] >> ~/remote_worker.log 2>&1 &

Reads postflop jobs from the "jobs" channel (src/remote.py), solves share <slot> of each (flop index %
slots == slot), and posts its finished solves to channel "s<slot>" in parts every ~10 minutes (an empty
part is the heartbeat); the last part carries a DONE marker. A job the owner has ended (end_<id>: it
finished or took the share over) is stopped and its folder deleted.
"""
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import remote  # noqa: E402

PART_S = int(os.environ.get("REMOTE_PART_S", "600"))


def log(msg):
    print(time.strftime("%F %T", time.gmtime()), msg, flush=True)


def pack(jdir, jid, slot, done):
    """Post the finished solves not sent yet (and DONE when the share is complete)."""
    st_p = os.path.join(jdir, "sent.json")
    st = json.load(open(st_p)) if os.path.exists(st_p) else {"files": [], "part": 0}
    sent = set(st["files"])
    sol = os.path.join(jdir, "solves")
    new = []
    for root, _, files in os.walk(sol):
        for f in files:
            if f.endswith(".json") and not f.startswith("."):
                rel = os.path.relpath(os.path.join(root, f), sol)
                if rel not in sent:
                    new.append(rel)
    st["part"] += 1
    name = f"res_{jid}_s{slot}_p{st['part']:04d}.tgz"
    p = os.path.join(jdir, name)
    with tarfile.open(p, "w:gz") as t:
        for rel in new:
            t.add(os.path.join(sol, rel), rel)
            b = os.path.join(sol, rel[:-5] + ".bin")
            if os.path.exists(b):
                t.add(b, rel[:-5] + ".bin")
        if done:
            d = os.path.join(jdir, "DONE")
            open(d, "w").write("ok\n")
            t.add(d, "DONE")
    remote.post(f"s{slot}", p, name)
    os.remove(p)
    st["files"] += new
    json.dump(st, open(st_p, "w"))
    log(f"job {jid}: part {st['part']} sent ({len(new)} solves{', DONE' if done else ''})")


def main():
    slot = int(sys.argv[1])
    wdir = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else "~/remote_work")
    os.makedirs(wdir, exist_ok=True)
    cores = os.cpu_count() or 4
    proc, jid, jdir, last = None, None, None, 0.0
    log(f"worker slot {slot}, {cores} cores, channels {remote.PREFIX}jobs / {remote.PREFIX}s{slot}")
    while True:
        try:
            posts = remote.items("jobs")
        except RuntimeError as e:
            log(f"reading the jobs channel failed: {e}")
            time.sleep(60)
            continue
        ended = {x["name"][4:] for x in posts if x["name"].startswith("end_")}
        if jid and jid in ended:
            log(f"job {jid} ended by its owner")
            if proc and proc.poll() is None:
                proc.kill()
                proc.wait()
            open(os.path.join(jdir, "FINISHED"), "w").write("ended\n")
            shutil.rmtree(os.path.join(jdir, "solves"), ignore_errors=True)
            proc, jid = None, None
        if jid is None:
            for x in posts:
                if not x["name"].startswith("job_"):
                    continue
                cand = x["name"][4:-4]
                if cand in ended or os.path.exists(os.path.join(wdir, cand, "FINISHED")):
                    continue
                jid, jdir = cand, os.path.join(wdir, cand)
                if not os.path.exists(os.path.join(jdir, "meta.json")):
                    os.makedirs(jdir, exist_ok=True)
                    p = os.path.join(jdir, x["name"])
                    remote.get(x, p)
                    with tarfile.open(p) as t:
                        t.extractall(jdir, members=[m for m in t.getmembers() if ".." not in m.name
                                                    and not m.name.startswith("/")])
                    os.remove(p)
                meta = json.load(open(os.path.join(jdir, "meta.json")))
                if slot >= meta["slots"]:
                    open(os.path.join(jdir, "FINISHED"), "w").write("not my slot\n")
                    jid = None
                    continue
                env = dict(os.environ, NLH_CONFIG="config.json", POSTFLOP_SHARE=f"{slot}/{meta['slots']}",
                           **meta["env"])
                log(f"job {jid}: {meta['build']} {meta['out']} flops={meta['flops']} spots={meta['spots']} "
                    f"share {slot}/{meta['slots']}")
                proc = subprocess.Popen([sys.executable, os.path.join(HERE, "run_postflop.py"), "ranges", "solves",
                                         meta["flops"], meta["spots"], str(meta.get("jobs", cores))], cwd=jdir,
                                        env=env, stdout=open(os.path.join(jdir, "solves.log"), "a"),
                                        stderr=subprocess.STDOUT)
                last = time.time()
                break
        if jid and proc:
            rc = proc.poll()
            if rc is not None:
                if rc == 0:
                    pack(jdir, jid, slot, True)
                    open(os.path.join(jdir, "FINISHED"), "w").write("ok\n")
                    shutil.rmtree(os.path.join(jdir, "solves"), ignore_errors=True)
                else:
                    log(f"job {jid}: run_postflop failed ({rc}); see {jdir}/solves.log; retrying")
                    time.sleep(60)
                proc, jid = None, None
                continue
            if time.time() - last > PART_S:
                pack(jdir, jid, slot, False)
                last = time.time()
        time.sleep(30)


if __name__ == "__main__":
    main()
