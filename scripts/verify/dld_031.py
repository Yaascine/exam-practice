#!/usr/bin/env python3
"""Independent verification of dld-031. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-031")
    lv = levels(prob)
    ck = Checker("dld-031")

    trans = {0: {0: (1, 0), 1: (2, 0)}, 1: {0: (0, 0), 1: (3, 0)},
             2: {0: (0, 1), 1: (1, 1)}, 3: {0: (1, 1), 1: (0, 1)}}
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
    # implied pair for (S0,S1): next-state pairs on each input
    implied = set()
    for x in (0, 1):
        a, b = sorted((trans[0][x][0], trans[1][x][0]))
        if a != b and (a, b) != (0, 1): implied.add("S%d-S%d" % (a, b))
    check_seq(ck, "l1 implied pair", sorted(implied), lv["l1"]["answer"])
    groups = refine(trans, 4)
    pairs = []
    for g in groups:
        for a, b in itertools.combinations(sorted(g), 2):
            pairs.append("S%d-S%d" % (a, b))
    check_seq(ck, "l2 equivalent pairs", pairs, lv["l2"]["answer"])
    check_int(ck, "l3 reduced states", len(groups), lv["l3"]["answer"])
    import math
    check_int(ck, "l4 cells for 5 states", math.comb(5, 2), lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
