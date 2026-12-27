#!/usr/bin/env python3
"""Independent verification of dld-025. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-025")
    lv = levels(prob)
    ck = Checker("dld-025")

    fA = lambda s, x: 1 - s[2]
    fB = lambda s, x: s[0]
    fC = lambda s, x: s[1]
    tr = sim(3, [fA, fB, fC], [0] * 6, start=0)
    cyc = [fmt(t[0], 3) for t in tr]
    check_seq(ck, "l1 main cycle", cyc, lv["l1"]["answer"])
    check_int(ck, "l2 modulus", len(set(cyc)), lv["l2"]["answer"])
    main = {int(c, 2) for c in cyc}
    unused = [s for s in range(8) if s not in main]
    check_int(ck, "l3 unused count", len(unused), lv["l3"]["answer"])
    def nxt(s):
        sb = bits(s, 3); return (1 - sb[2]) * 4 + sb[0] * 2 + sb[1]
    path = []; s = unused[0]
    while s not in path:
        path.append(s); s = nxt(s)
    check_seq(ck, "l4 unused cycle", [fmt(x, 3) for x in path], lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
