"""Rebuild the original 300bb build's 3bp_UTG_vs_BB flop ranges from its committed preflop.json
(5%-quantised per hand class), the way src/spots.py builds them (reach product, 1% trim)."""
import json, sys, os
import numpy as np
sys.path.insert(0, "src")
from hands import LABELS, CLASS_COMBOS, NCOMBOS
d = json.load(open(sys.argv[1]))
rec = {r["id"]: r for r in d["records"]}
def freq(rid, act):
    f = np.zeros(169)
    lab = {l: i for i, l in enumerate(LABELS)}
    for item in rec[rid]["hands"].split():
        h, acts = item.split("=")
        for a in acts.split(","):
            if a[0] == act[0] and (act[0] != "r" or a[1:].isdigit() and True):
                f[lab[h]] += int(a[1:] if a[0] != "r" else a[1:]) / 100.0
    return f
# actions in records are coded as letter + percent; raises are 'r' (one raise size per node)
utg = freq("UTG:open", "r") * freq("UTG:vs_UTGr3_BBr15", "c")
bb = freq("BB:vs_UTGr3", "r")
NC = np.array(NCOMBOS, float)
out = {}
for side, r in (("oop", bb), ("ip", utg)):
    rc = np.where(r >= 0.01, r, 0)
    w = np.zeros(1326, np.float32)
    for k in range(169): w[CLASS_COMBOS[k]] = rc[k]
    out[side] = w
    print(side, float(w.sum()), int((w > 0).sum()))
if len(sys.argv) > 2:
    for side in out: out[side].tofile(os.path.join(sys.argv[2], f"3bp_UTG_vs_BB_{side}.f32"))
