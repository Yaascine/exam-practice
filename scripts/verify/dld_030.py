#!/usr/bin/env python3
"""Independent verification of dld-030. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-030")
    lv = levels(prob)
    ck = Checker("dld-030")

    trans = {0: {0: (1, 0), 1: (2, 1)}, 1: {0: (0, 1), 1: (2, 0)}, 2: {0: (2, 0), 1: (0, 1)}}
    trans[3] = dict(trans[0]); trans[4] = dict(trans[2]); trans[5] = dict(trans[1])
    def refine(trans, n):
        groups = {}
        for s in range(n):
            sig = tuple(trans[s][x][1] for x in (0, 1))
            groups.setdefault(sig, []).append(s)
        groups = list(groups.values()); changed = True
        while changed:
            changed = False; new = []
            for g in groups:
                sub = {}
                for s in g:
                    sig = tuple(next(i for i, gg in enumerate(groups) if trans[s][x][0] in gg) for x in (0, 1))
                    sub.setdefault(sig, []).append(s)
                if len(sub) > 1: changed = True
                new.extend(sub.values())
            groups = new
        return groups
    groups = refine(trans, 6)
    pairs = []
    for g in groups:
        for a, b in itertools.combinations(sorted(g), 2):
            pairs.append("S%d-S%d" % (a, b))
    check_seq(ck, "l1 equivalent pairs", pairs, lv["l1"]["answer"])
    check_int(ck, "l2 reduced states", len(groups), lv["l2"]["answer"])
    import math
    check_int(ck, "l3 implication pairs", math.comb(6, 2), lv["l3"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
