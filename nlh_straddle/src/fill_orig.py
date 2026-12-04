"""Fill ranges for the spots the delivered preflop never reaches, from the ORIGINAL build's preflop.json.

usage (from a build folder, after the delivery pass of src/phaseD3.sh):
    python3 ../nlh_improve/src/fill_orig.py <original preflop.json> <out_ranges_dir>

The original build ran on an older tree; its exact strategy is gone with that container and only its
packed preflop.json (5%-quantised per hand class, in git before the improved delivery) is left.

For every spot with an empty range in work2/deliver/ranges:
  * if the committed postflop/<spot>.bin.gz is already a fill of the improved delivery (v2) -- solved on
    the original build's exact ranges with the same engine, pot and stack -- the spot is left out of
    <out_ranges_dir>/spots.json so that pack.py keeps that file as it is (re-solving would reproduce it);
  * otherwise (single-raised pots only) the ranges are rebuilt from preflop.json the way src/spots.py
    builds them (opener's open frequency x caller's flat frequency, hand classes under 1% dropped).
Prints two lines: "kept: <spots>" and "solve: <spots>" (comma separated).
"""
import gzip
import json
import os
import shutil
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hands import LABELS, CLASS_COMBOS  # noqa: E402

MIN_REACH = 0.01
NOTE = ("not reached in the delivered preflop (one player's range is empty there); solved on the "
        "original build's preflop ranges (rebuilt from its preflop.json, 5% steps) with the improved "
        "postflop engine - the ranges do not match preflop.json (see REPORT.md section 0)")


def freq(rec, act):
    f = np.zeros(169)
    lab = {l: i for i, l in enumerate(LABELS)}
    for item in rec["hands"].split():
        h, acts = item.split("=")
        for a in acts.split(","):
            if a[0] == act:
                f[lab[h]] += int(a[1:] or 100) / 100.0
    return f


def to_combos(r):
    w = np.zeros(1326, np.float32)
    rc = np.where(r >= MIN_REACH, r, 0)
    for k in range(169):
        w[CLASS_COMBOS[k]] = rc[k]
    return w


def v2_fill(name):
    p = f"postflop/{name}.bin.gz"
    if not os.path.exists(p):
        return False
    raw = gzip.decompress(open(p, "rb").read())
    n = struct.unpack("<I", raw[8:12])[0]
    h = json.loads(raw[12:12 + n])
    return bool(h["flops"]) and h.get("note", "").startswith("not reached in the improved preflop")


def main():
    orig, out = sys.argv[1], sys.argv[2]
    rec = {r["id"]: r for r in json.load(open(orig))["records"]}
    src = "work2/deliver/ranges"
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        shutil.copy(os.path.join(src, f), os.path.join(out, f))
    spots = json.load(open(os.path.join(src, "spots.json")))
    kept, solve = [], []
    for name, sp in list(spots.items()):
        if min(sp.get("live", [1, 1])) > 0:
            continue
        if v2_fill(name):
            del spots[name]
            kept.append(name)
            continue
        ptype, opener, _, caller = name.split("_")
        if ptype != "srp":
            raise SystemExit(f"{name}: no rebuild rule for {ptype} spots")
        r_open = freq(rec[f"{opener}:open"], "r")
        r_call = freq(rec[f"{caller}:vs_{opener}r3"], "c")
        side = {sp["oop"]: r_open if sp["oop"] == opener else r_call,
                sp["ip"]: r_open if sp["ip"] == opener else r_call}
        ro, ri = to_combos(side[sp["oop"]]), to_combos(side[sp["ip"]])
        if ro.sum() == 0 or ri.sum() == 0:
            continue                       # empty in the original build too: stays unreached
        ro.tofile(os.path.join(out, f"{name}_oop.f32"))
        ri.tofile(os.path.join(out, f"{name}_ip.f32"))
        sp.update(oop_combos=float(ro.sum()), ip_combos=float(ri.sum()), trimmed_mass=[0.0, 0.0],
                  live=[int((ro > 0).sum()), int((ri > 0).sum())], range_source="original build (preflop.json)",
                  note=NOTE)
        solve.append(name)
        print(f"# {name}: OOP {sp['oop']} {ro.sum():.1f} combos, IP {sp['ip']} {ri.sum():.1f} combos", file=sys.stderr)
    json.dump(spots, open(os.path.join(out, "spots.json"), "w"), indent=1)
    print("kept: " + ",".join(kept))
    print("solve: " + ",".join(solve))


if __name__ == "__main__":
    main()
