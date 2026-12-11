"""Unit tests of the straddle preflop tree (posts, order, sizes). usage: NLH_CONFIG=<cfg> python3 tests/test_tree.py <tree.json>"""
import json
import os
import sys

cfg = json.load(open(os.environ["NLH_CONFIG"]))
T = json.load(open(sys.argv[1]))["nodes"]
S = T and cfg["seats"]
fails = 0


def check(name, got, want):
    global fails
    ok = got == want
    fails += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {got} (want {want})")


def walk(line):
    n = 0
    for seat, a in line:
        while S[T[n]["player"]] != seat:
            acts = T[n]["actions"]
            n = T[n]["children"][acts.index("f") if "f" in acts else acts.index("k")]
        n = T[n]["children"][T[n]["actions"].index(a)]
    return n


def amt(line, seat, a):
    n = walk(line)
    while S[T[n]["player"]] != seat:
        acts = T[n]["actions"]
        n = T[n]["children"][acts.index("f") if "f" in acts else acts.index("k")]
    return T[n]["amounts"][T[n]["actions"].index(a)]


check("posts (mandatory straddle)", [T[0]["inv"][S.index(s)] for s in ("SB", "BB", "STR")], [0.5, 1.0, 2.0])
check("first to act", S[T[0]["player"]], "UTG1")
check("open 3x the straddle", amt([], "UTG1", "r"), 6.0)
check("SB open 3.5x", amt([], "SB", "r"), 7.0)
check("BB open (folded to BB)", amt([], "BB", "r"), 6.0)
check("iso over a UTG1 limp, in position (BTN)", amt([("UTG1", "c")], "BTN", "r"), 8.0)
check("iso over a UTG1 limp, out of position (SB)", amt([("UTG1", "c")], "SB", "r"), 10.0)
check("STR option after a BB limp", T[walk([("BB", "c")])]["actions"] if S[T[walk([("BB", "c")])]["player"]] == "STR" else None, ["k", "r"])
check("STR iso over BB limp (in position)", amt([("BB", "c")], "STR", "r"), 8.0)
check("3-bet in position (BTN vs CO)", amt([("CO", "r")], "BTN", "r"), 18.0)
check("3-bet out of position (BB vs BTN)", amt([("BTN", "r")], "BB", "r"), 30.0)
check("3-bet STR vs BTN (out of position)", amt([("BTN", "r")], "STR", "r"), 30.0)
check("squeeze out of position (BB over CO open + BTN call)",
      amt([("CO", "r"), ("BTN", "c")], "BB", "r"), 36.0)
check("4-bet BTN in position vs BB 3-bet", amt([("BTN", "r"), ("BB", "r")], "BTN", "r"), 75.0)
check("4-bet CO out of position vs BTN 3-bet", round(amt([("CO", "r"), ("BTN", "r")], "CO", "r"), 2), 50.4)
fa = cfg["fourbet_allin_frac"] * cfg["stack_bb"]
# CO is in position against BB postflop: 2.5x the 36bb squeeze = 90bb; all-in only when that reaches 40%
# of the stack (200bb: 80bb), otherwise a plain 4-bet (400bb, 600bb: 160bb, 240bb)
if cfg["fourbet_ip_x"] * 36.0 >= fa:
    check("4-bet over a 36bb squeeze turns all-in (>= 40% of stack)",
          amt([("CO", "r"), ("BTN", "c"), ("BB", "r")], "CO", "a"), float(cfg["stack_bb"]))
else:
    check("4-bet over a 36bb squeeze stays a raise (< 40% of stack)",
          amt([("CO", "r"), ("BTN", "c"), ("BB", "r")], "CO", "r"), cfg["fourbet_ip_x"] * 36.0)
print("test_tree.py:", "PASS" if not fails else f"{fails} FAILED")
sys.exit(1 if fails else 0)
