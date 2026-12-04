"""Preflop game tree for the 9-max table with a live UTG straddle (stage 1).

usage: python3 src/preflop_tree.py [config.json] [out.json]

Seats come from config.json ("seats", in preflop seat order starting with the straddler):
STR, UTG1, UTG2, LJ, HJ, CO, BTN, SB, BB. Posts: SB 0.5, BB 1, STR 2 (config "posts_bb").
Preflop action starts left of the straddler (UTG1) and ends with STR (its option).
Postflop order: SB, BB, STR, UTG1 ... BTN (config "postflop_order").
Amounts are the total a player has put in this hand ("raise to"), in bb.

Rules (choices where the task is silent are marked DEFAULT and listed in REPORT.md):
- Unopened pot (no raise yet): fold, limp (call the 2bb straddle) or open to 6bb (SB 7bb), i.e.
  3x / 3.5x the straddle. STR, when limped to or folded to with limpers, may check its option
  or raise. Folded to STR with no limper: STR wins the blinds (no decision).
- Raise over one or more limpers (iso-raise): 4x the straddle (8bb) if the raiser is in position
  against every limper, else 5x (10bb) (DEFAULT reading of "5x out of position"). It counts as
  the open (raise level 1); the limpers then face it like an open.
- Facing an open: fold, call, 3-bet to open x 3 in position against the opener, x 5 out of
  position (blinds and STR against later seats count as out of position); with at least one
  caller of the open the raise is a squeeze: x 4 / x 6.
- Facing a 3-bet: fold, call, 4-bet to 3-bet x 2.5 in position against the 3-bettor, x 2.8 out
  of position; all-in if that reaches fourbet_allin_frac (40%) of the stack (counted).
- Facing a 4-bet: fold, call, all-in (5-bet). Facing an all-in: fold, call.
- Any raise reaching the stack is all-in.
- DEFAULT pruning: at most max_flop_players (3) players see a flop; pots of 3 only up to raise
  level multiway_level (1: limped and single-raised pots); at most max_limpers (2) limpers.
  A call or limp that would break these is not offered.
- Terminals: all folded to one player (no rake), a flop with 2 or 3 players, or an all-in
  showdown (all chips in before the flop; raked, since a flop is dealt).
"""
import json
import sys


class Game:
    def __init__(self, cfg):
        self.cfg = cfg
        self.seats = cfg["seats"]
        self.n = len(self.seats)
        self.idx = {s: i for i, s in enumerate(self.seats)}
        self.post = [0.0] * self.n
        for s, v in cfg["posts_bb"].items():
            self.post[self.idx[s]] = float(v)
        self.first = self.idx[cfg["preflop_first"]]
        self.po = {self.idx[s]: k for k, s in enumerate(cfg["postflop_order"])}
        self.stack = float(cfg["stack_bb"])
        self.sb, self.bb = self.idx["SB"], self.idx["BB"]
        self.str_ = self.idx.get("STR")

    def in_position(self, a, b):
        """True if seat a acts after seat b postflop."""
        return self.po[a] > self.po[b]


class Builder:
    def __init__(self, cfg):
        self.g = Game(cfg)
        self.cfg = cfg
        self.stack = self.g.stack
        self.nodes = []
        self.fourbet_allin = {"count": 0, "spots": {}}

    def new(self, **kw):
        self.nodes.append(kw)
        return len(self.nodes) - 1

    def build(self):
        g = self.g
        st = dict(inv=list(g.post), folded=[False] * g.n, level=0, to=max(g.post), aggressor=None,
                  opener=None, callers=[], limpers=[], acted=[False] * g.n, path=[], vol=[])
        return self.node(st, g.first)

    def next_to_act(self, st, start):
        g = self.g
        for k in range(g.n):
            p = (start + k) % g.n
            if st["folded"][p] or st["inv"][p] >= self.stack - 1e-9:
                continue
            if not st["acted"][p] or st["inv"][p] < st["to"] - 1e-9:
                return p
        return None

    def terminal(self, st):
        g = self.g
        live = [p for p in range(g.n) if not st["folded"][p]]
        pot = sum(st["inv"])
        if len(live) == 1:
            return self.new(kind="fold", winner=live[0], inv=list(st["inv"]), pot=pot, path=st["path"])
        allin = any(st["inv"][p] >= self.stack - 1e-9 for p in live)
        ptype = {0: "limp", 1: "srp", 2: "3bp", 3: "4bp"}.get(st["level"], "5bp")
        return self.new(kind="allin" if allin else "flop", players=live, inv=list(st["inv"]), pot=pot,
                        pot_type=ptype, aggressor=st["aggressor"], path=st["path"])

    def matched(self, st, p):
        """Players other than p still in and level with the current bet (posted blinds count)."""
        return [q for q in range(self.g.n) if q != p and not st["folded"][q] and st["inv"][q] >= st["to"] - 1e-9]

    def node(self, st, start):
        g, cfg = self.g, self.cfg
        p = self.next_to_act(st, start)
        live = [q for q in range(g.n) if not st["folded"][q]]
        if p is None or len(live) == 1:
            return self.terminal(st)
        to, level = st["to"], st["level"]
        acts = []
        if st["inv"][p] < to - 1e-9:
            acts.append(("f", None))
            cap = cfg["max_flop_players"] if level <= cfg.get("multiway_level", 1) else 2
            room = len(self.matched(st, p)) + 1 <= cap
            if level == 0:
                if room and len(st["limpers"]) < cfg.get("max_limpers", 2):
                    acts.append(("c", to))          # limp / complete
            elif room:
                acts.append(("c", to))
        else:
            acts.append(("k", to))                  # STR's option (or BB/SB already level)
        r = self.raise_size(st, p)
        if r is not None:
            acts.append(("a" if r >= self.stack - 1e-9 else "r", r))
        if len(acts) == 1 and acts[0][0] == "k":
            # nothing to decide (cannot happen with the sizes above, kept as a guard)
            st2 = json.loads(json.dumps(st))
            st2["acted"][p] = True
            return self.node(st2, (p + 1) % g.n)
        nid = self.new(kind="dec", player=p, actions=[a for a, _ in acts], amounts=[x for _, x in acts],
                       children=None, path=st["path"], level=level, inv=list(st["inv"]))
        kids = []
        for a, amt in acts:
            s2 = json.loads(json.dumps(st))
            s2["acted"][p] = True
            tag = f"{g.seats[p]}:{a}"
            if a == "f":
                s2["folded"][p] = True
            elif a in ("c", "k"):
                s2["inv"][p] = min(amt, self.stack)
                if a == "c":
                    s2["vol"] = st["vol"] + [p]
                    if level == 0:
                        s2["limpers"] = st["limpers"] + [p]
                    else:
                        s2["callers"] = st["callers"] + [p]
            else:
                s2["inv"][p] = min(amt, self.stack)
                s2["to"] = s2["inv"][p]
                s2["level"] = level + 1
                s2["aggressor"] = p
                s2["vol"] = st["vol"] + [p]
                if level == 0:
                    s2["opener"] = p
                s2["callers"] = []
                tag = f"{g.seats[p]}:{a}{amt:g}"
            s2["path"] = st["path"] + [tag]
            kids.append(self.node(s2, (p + 1) % g.n))
        self.nodes[nid]["children"] = kids
        return nid

    def raise_size(self, st, p):
        g, cfg, level, to = self.g, self.cfg, st["level"], st["to"]
        S, x = self.stack, float(cfg["straddle_bb"])
        if level == 0:
            if st["limpers"]:
                ip = all(g.in_position(p, q) for q in st["limpers"])
                size = x * (cfg["iso_ip_x"] if ip else cfg["iso_oop_x"])
            else:
                if p == g.str_:
                    return None                     # unreachable: folded to STR ends the hand
                size = x * (cfg["sb_open_x"] if p == g.sb else cfg["open_x"])
            return min(size, S)
        if level == 1:
            ip = g.in_position(p, st["opener"])
            mult = cfg["threebet_ip_x"] if ip else cfg["threebet_oop_x"]
            if st["callers"]:
                mult += cfg["squeeze_extra_x"]
            return min(to * mult, S)
        if level == 2:
            ip = g.in_position(p, st["aggressor"])
            size = to * (cfg["fourbet_ip_x"] if ip else cfg["fourbet_oop_x"])
            if size >= cfg["fourbet_allin_frac"] * S - 1e-9:
                key = f"{g.seats[st['aggressor']]}->{g.seats[p]}"
                self.fourbet_allin["count"] += 1
                self.fourbet_allin["spots"][key] = self.fourbet_allin["spots"].get(key, 0) + 1
                return S
            return min(size, S)
        if level == 3:
            return S if to < S - 1e-9 else None
        return None


PTYPES = {"limp": 0, "srp": 1, "3bp": 2, "4bp": 3, "5bp": 4}


def write_text(nodes, path, seats):
    """Flat text tree for the C solver: a header (node count, seat count, seat names), then one
    node per line (see src/preflop.c)."""
    with open(path, "w") as f:
        f.write(f"{len(nodes)} {len(seats)} {' '.join(seats)}\n")
        for i, nd in enumerate(nodes):
            inv = " ".join(f"{x:g}" for x in nd["inv"])
            if nd["kind"] == "dec":
                acts = " ".join(f"{a} {c}" for a, c in zip(nd["actions"], nd["children"]))
                f.write(f"{i} D {nd['player']} {len(nd['actions'])} {acts} {inv}\n")
            elif nd["kind"] == "fold":
                f.write(f"{i} F {nd['winner']} {inv}\n")
            else:
                k = "P" if nd["kind"] == "flop" else "A"
                pl = " ".join(str(x) for x in nd["players"])
                ag = -1 if nd["aggressor"] is None else nd["aggressor"]
                f.write(f"{i} {k} {PTYPES[nd['pot_type']]} {ag} {len(nd['players'])} {pl} {inv}\n")


def main():
    cfgp = sys.argv[1] if len(sys.argv) > 1 else "config.json"
    outp = sys.argv[2] if len(sys.argv) > 2 else "work/tree.json"
    cfg = json.load(open(cfgp))
    sys.setrecursionlimit(10000)
    b = Builder(cfg)
    b.build()
    nodes = b.nodes
    kinds, term = {}, {}
    for nd in nodes:
        kinds[nd["kind"]] = kinds.get(nd["kind"], 0) + 1
        if nd["kind"] in ("flop", "allin"):
            k = (nd["kind"], nd["pot_type"], len(nd["players"]))
            term[k] = term.get(k, 0) + 1
    print(f"{len(nodes)} nodes: {kinds}")
    for k in sorted(term):
        print("  ", k, term[k])
    print(f"4-bet sizes turned all-in by the {cfg['fourbet_allin_frac']:.0%} rule: {b.fourbet_allin['count']} nodes "
          f"{b.fourbet_allin['spots']}")
    json.dump({"seats": b.g.seats, "stack": b.stack, "nodes": nodes, "fourbet_allin": b.fourbet_allin},
              open(outp, "w"))
    write_text(nodes, outp.rsplit(".", 1)[0] + ".txt", b.g.seats)


if __name__ == "__main__":
    main()
