"""File hand-off between cloud sessions through append-only git branches (one writer per branch).

Used by src/remote_postflop.py (the session that owns the loop) and src/remote_worker.py (helper
sessions). A channel is a branch <REMOTE_PREFIX><channel> of the code's own repository; every post is one
commit (parent = the branch tip) whose tree holds one file, the posted one. Nothing is rewritten or
deleted (cloud sessions may not delete branches); the branches are deleted by hand when the run is over.
Channels: "jobs" (written by the owner: job_<id>.tgz, end_<id>), "s<k>" (written by helper k: parts
res_<id>_s<k>_p<n>.tgz). Environment: REMOTE_PREFIX (default xfer600-).
"""
import os
import subprocess
import time

ROOT = subprocess.run(["git", "-C", os.path.dirname(os.path.abspath(__file__)), "rev-parse", "--show-toplevel"],
                      capture_output=True, text=True, check=True).stdout.strip()
PREFIX = os.environ.get("REMOTE_PREFIX", "xfer600-")


def git(*args, inp=None, retries=1):
    for i in range(retries):
        r = subprocess.run(["git", "-C", ROOT] + list(args), input=inp, capture_output=True)
        if r.returncode == 0:
            return r.stdout.decode().strip()
        if i < retries - 1:
            time.sleep(5 * 2 ** i)
    raise RuntimeError(f"git {' '.join(args[:3])}: {r.stderr.decode(errors='replace')[-300:]}")


def _tip(channel):
    out = git("ls-remote", "origin", f"refs/heads/{PREFIX}{channel}", retries=5)
    return out.split()[0] if out else None


def post(channel, path, name):
    """Append one file to a channel (single writer per channel)."""
    blob = git("hash-object", "-w", os.path.abspath(path))
    tree = git("mktree", inp=f"100644 blob {blob}\t{name}\n".encode())
    for i in range(6):
        tip = _tip(channel)
        if tip:
            git("fetch", "-q", "--no-tags", "origin", f"+refs/heads/{PREFIX}{channel}:refs/xfer/{channel}",
                retries=5)
        c = git("commit-tree", tree, *(["-p", tip] if tip else []), "-m", name)
        try:
            git("push", "-q", "origin", f"{c}:refs/heads/{PREFIX}{channel}")
            return
        except RuntimeError:
            time.sleep(5 * 2 ** i)
    raise RuntimeError(f"post {name} to {channel} failed")


def items(channel):
    """Posts of a channel, oldest first: [{"sha", "name"}]; [] if the channel does not exist yet."""
    if not _tip(channel):
        return []
    git("fetch", "-q", "--no-tags", "origin", f"+refs/heads/{PREFIX}{channel}:refs/xfer/{channel}", retries=5)
    # every post's commit message is its file name (post())
    log = git("log", "--reverse", "--format=%H %s", f"refs/xfer/{channel}")
    return [{"sha": ln.split()[0], "name": ln.split()[1]} for ln in log.splitlines() if ln.strip()]


def get(item, path):
    """Write a post's file to path."""
    path = os.path.abspath(path)
    with open(path + ".part", "wb") as f:
        r = subprocess.run(["git", "-C", ROOT, "cat-file", "blob", f"{item['sha']}:{item['name']}"], stdout=f)
    if r.returncode:
        raise RuntimeError(f"cat-file {item['sha']} failed")
    os.replace(path + ".part", path)
