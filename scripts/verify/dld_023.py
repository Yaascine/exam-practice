#!/usr/bin/env python3
"""Independent verification of dld-023. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-023")
    lv = levels(prob)
    ck = Checker("dld-023")

    check_int(ck, "l1 clocks to B", 2, lv["l1"]["answer"])
    fA = lambda s, x: x
    fB = lambda s, x: s[0]
    tr = sim(2, [fA, fB], [1, 0, 1, 1, 0], start=0)
    states = [fmt(t[2], 2) for t in tr]
    check_seq(ck, "l2 states", states, lv["l2"]["answer"])
    reach = set(); frontier = [0]
    while frontier:
        s = frontier.pop()
        if s in reach: continue
        reach.add(s)
        for x in (0, 1):
            sb = bits(s, 2); frontier.append(x * 2 + sb[0])
    check_int(ck, "l3 reachable states", len(reach), lv["l3"]["answer"])
    check_int(ck, "l4 final B", int(states[-1][1]), lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
