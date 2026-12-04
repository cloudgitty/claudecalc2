"""Seats, posts and postflop order of the table, read from the build's config (env NLH_CONFIG,
default config.json). Every module takes its seat list from here, never from a literal."""
import json
import os

_CFG = json.load(open(os.environ.get("NLH_CONFIG", "config.json")))
SEATS = list(_CFG["seats"])
NSEATS = len(SEATS)
IDX = {s: i for i, s in enumerate(SEATS)}
SB, BB = IDX["SB"], IDX["BB"]
STR = IDX.get("STR")
_PO = {IDX[s]: k for k, s in enumerate(_CFG["postflop_order"])}
# seats that make an unopened raise (RFI): everybody but the straddler and the BB; the straddler's
# own first decision is its option (checked or limped to)
RFI_SEATS = [s for s in SEATS if s not in ("STR", "BB")]


def postflop_order(p):
    """Postflop acting position of seat index p (0 acts first)."""
    return _PO[p]


def in_position(a, b):
    return _PO[a] > _PO[b]
