"""Summary numbers of a preflop solution (widths, hand sanity table).

usage: python3 src/preflop_report.py <preflop_prefix> [--json out.json]

Widths are in % of all 1,326 combos (hand classes weighted by their combo counts).
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from hands import LABELS, NCOMBOS  # noqa: E402
from spots import SEATS, follow, load_preflop  # noqa: E402

PRIOR = np.array(NCOMBOS, dtype=float) / 1326.0
SANITY = ["AA", "KK", "AKs", "AKo", "22", "87s", "A5s", "K9o", "72o"]


def node_after(tree, strat, line):
    """Decision node reached when the named players take their actions and the others fold."""
    n = 0
    todo = list(line)
    while tree[n]["kind"] == "dec":
        node = tree[n]
        p = SEATS[node["player"]]
        if not todo:
            return n
        if p == todo[0][0]:
            want = todo.pop(0)[1]
            idx = next(i for i, a in enumerate(node["actions"]) if a == want or (want == "r" and a == "a"))
        else:
            idx = node["actions"].index("f") if "f" in node["actions"] else node["actions"].index("k")
        n = node["children"][idx]
    return n


def width(strat_node, actions, which, reach=None):
    """% of all combos taking the actions; with reach, % of the combos that reach the node."""
    idx = [i for i, a in enumerate(actions) if a in which]
    f = strat_node[idx].sum(axis=0)
    if reach is None:
        return float((PRIOR * f).sum() * 100), f
    z = (PRIOR * reach).sum()
    return float((PRIOR * reach * f).sum() / z * 100) if z > 0 else 0.0, f


def actor_reach(tree, strat, n):
    """Reach of the acting player at node n along its path (own strategy only)."""
    path = []
    m = n
    parent = {c: (i, k) for i, t in enumerate(tree) if t["kind"] == "dec" for k, c in enumerate(t["children"])}
    while m in parent:
        i, k = parent[m]
        path.append((i, k))
        m = i
    p = tree[n]["player"]
    r = np.ones(169)
    for i, k in path:
        if tree[i]["player"] == p:
            r *= strat[i][k]
    return r


def first_node(tree, strat, line, who):
    """Decision node of `who` after `line`, everybody else folding (the straddler checks)."""
    n = node_after(tree, strat, line)
    while tree[n]["kind"] == "dec" and SEATS[tree[n]["player"]] != who:
        acts = tree[n]["actions"]
        n = tree[n]["children"][acts.index("f") if "f" in acts else acts.index("k")]
    return n if tree[n]["kind"] == "dec" else None


def summary(prefix):
    work = os.path.dirname(prefix) or "."
    if not os.path.exists(prefix + ".strat") and os.path.exists(os.path.join(work, "summary.json")):
        return json.load(open(os.path.join(work, "summary.json")))
    tree, strat = load_preflop(prefix, os.path.join(work, "tree.json"))
    out = {"rfi": {}, "limp": {}, "sanity": {}}
    # unopened decisions of the 8 non-straddling seats (folded to them; the BB's raise is an open
    # against the straddler), then the straddler's option after a BB limp
    for s in [x for x in SEATS if x != "STR"]:
        n = first_node(tree, strat, [], s)
        acts = tree[n]["actions"]
        out["rfi"][s] = width(strat[n], acts, ("r", "a"))[0]
        out["limp"][s] = width(strat[n], acts, ("c",))[0]
        out["sanity"][f"{s} RFI"] = {h: {a: round(float(strat[n][i][LABELS.index(h)]) * 100, 1)
                                          for i, a in enumerate(acts)} for h in SANITY}
    n = first_node(tree, strat, [("BB", "c")], "STR")
    acts = tree[n]["actions"]
    r = actor_reach(tree, strat, n)
    out["STR option vs BB limp"] = {"raise": width(strat[n], acts, ("r", "a"))[0], "check": width(strat[n], acts, ("k",))[0],
                                    "node": n}
    out["sanity"]["STR option vs BB limp"] = {h: {a: round(float(strat[n][i][LABELS.index(h)]) * 100, 1)
                                                  for i, a in enumerate(acts)} for h in SANITY}
    # responses to an open (the responder's whole range: it has not acted before)
    for opener, who in [("BTN", "BB"), ("SB", "BB"), ("CO", "BB"), ("UTG1", "BB"), ("BTN", "SB"), ("BTN", "STR"),
                        ("CO", "STR"), ("UTG1", "STR"), ("CO", "BTN"), ("UTG1", "BTN"), ("HJ", "CO"), ("UTG1", "HJ")]:
        n = first_node(tree, strat, [(opener, "r")], who)
        acts = tree[n]["actions"]
        out[f"{who} vs {opener} open"] = {"call": width(strat[n], acts, ("c",))[0],
                                          "3-bet": width(strat[n], acts, ("r", "a"))[0], "node": n}
        if (opener, who) == ("BTN", "BB"):
            out["sanity"]["BB vs BTN open"] = {h: {a: round(float(strat[n][i][LABELS.index(h)]) * 100, 1)
                                                   for i, a in enumerate(acts)} for h in SANITY}
    # opener facing a 3-bet (% of the opener's opening range)
    for opener, tb in [("BTN", "BB"), ("BTN", "STR"), ("CO", "BTN")]:
        n = first_node(tree, strat, [(opener, "r"), (tb, "r")], opener)
        acts = tree[n]["actions"]
        r = actor_reach(tree, strat, n)
        out[f"{opener} vs {tb} 3-bet"] = {"call": width(strat[n], acts, ("c",), r)[0],
                                          "4-bet": width(strat[n], acts, ("r", "a"), r)[0], "node": n}
    # absolute widths (% of all combos) along BTN open - BB 3-bet - BTN 4-bet - BB 5-bet
    def abs_width(node, which):
        idx = [i for i, a in enumerate(tree[node]["actions"]) if a in which]
        return float((PRIOR * actor_reach(tree, strat, node) * strat[node][idx].sum(0)).sum() * 100)
    n3 = first_node(tree, strat, [("BTN", "r")], "BB")
    n4 = first_node(tree, strat, [("BTN", "r"), ("BB", "r")], "BTN")
    n5 = first_node(tree, strat, [("BTN", "r"), ("BB", "r"), ("BTN", "r")], "BB")
    out["absolute"] = {"BB 3-bet vs BTN": abs_width(n3, ("r", "a")), "BTN 4-bet vs BB": abs_width(n4, ("r", "a")),
                       "BB 5-bet vs BTN": abs_width(n5, ("a",)) if n5 is not None else 0.0}
    return out


def main():
    prefix = sys.argv[1]
    s = summary(prefix)
    print("RFI widths (% of combos):", " ".join(f"{k} {v:.1f}" for k, v in s["rfi"].items()))
    print("limp widths:", " ".join(f"{k} {v:.1f}" for k, v in s["limp"].items()))
    for k in s:
        if k in ("rfi", "limp", "sanity", "absolute"):
            continue
        print(f"{k}: " + ", ".join(f"{a} {b:.1f}" for a, b in s[k].items() if a != "node"))
    if "--json" in sys.argv:
        json.dump(s, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)


if __name__ == "__main__":
    main()
