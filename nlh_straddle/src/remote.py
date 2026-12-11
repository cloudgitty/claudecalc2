"""File hand-off between cloud sessions through assets of one GitHub release (no commits, no branches).

Used by src/remote_postflop.py (the build that owns the loop) and src/remote_worker.py (helper sessions):
the owner uploads a postflop job (ranges + settings, ~100 KB), each helper solves its share of the flops
and uploads its finished solves; the owner downloads them and deletes the job's assets when it is done.

Environment: REMOTE_REPO (default cloudgitty/claudecalc2), REMOTE_RELEASE (release tag, default
nlh-remote-work). Needs `gh` logged in (the token is read with `gh auth token`) and curl.
"""
import json
import os
import subprocess
import time

REPO = os.environ.get("REMOTE_REPO", "cloudgitty/claudecalc2")
TAG = os.environ.get("REMOTE_RELEASE", "nlh-remote-work")
_rel = None


def _token():
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()


def _curl(args, retries=5):
    for i in range(retries):
        r = subprocess.run(["curl", "-sS", "--fail-with-body", "-H", f"Authorization: Bearer {_token()}",
                            "-H", "X-GitHub-Api-Version: 2022-11-28"] + args, capture_output=True)
        if r.returncode == 0:
            return r.stdout
        err = (r.stderr + r.stdout)[-400:].decode(errors="replace")
        if i == retries - 1:
            raise RuntimeError(f"curl failed: {' '.join(args[:3])}: {err}")
        time.sleep(5 * 2 ** i)


def api(method, path, data=None):
    args = ["-X", method, f"https://api.github.com/repos/{REPO}/{path}", "-H", "Accept: application/vnd.github+json"]
    if data is not None:
        args += ["-H", "Content-Type: application/json", "--data-binary", json.dumps(data)]
    out = _curl(args)
    return json.loads(out) if out.strip() else None


def release_id():
    global _rel
    if _rel is None:
        try:
            _rel = api("GET", f"releases/tags/{TAG}")["id"]
        except RuntimeError:
            # a draft release has no public page and creates no tag until it is published
            for r in api("GET", "releases?per_page=100"):
                if r.get("name") == TAG:
                    _rel = r["id"]
                    break
            else:
                _rel = api("POST", "releases", {"tag_name": TAG, "name": TAG, "draft": True,
                                                "body": "Scratch space for postflop work shared between "
                                                        "cloud sessions; assets are deleted after use."})["id"]
    return _rel


def assets():
    """{name: asset dict} of the release (id, size, updated_at)."""
    out, page = {}, 1
    while True:
        lst = api("GET", f"releases/{release_id()}/assets?per_page=100&page={page}")
        for a in lst:
            out[a["name"]] = a
        if len(lst) < 100:
            return out
        page += 1


def delete(name, have=None):
    a = (have or assets()).get(name)
    if a:
        try:
            api("DELETE", f"releases/assets/{a['id']}")
        except RuntimeError:
            pass


def upload(path, name):
    """Upload (replacing an asset of the same name)."""
    delete(name)
    _curl(["-X", "POST", "-H", "Content-Type: application/octet-stream", "--data-binary", f"@{path}",
           f"https://uploads.github.com/repos/{REPO}/releases/{release_id()}/assets?name={name}"])


def download(asset, path):
    tmp = path + ".part"
    _curl(["-L", "-H", "Accept: application/octet-stream", "-o", tmp,
           f"https://api.github.com/repos/{REPO}/releases/assets/{asset['id']}"])
    os.replace(tmp, path)
