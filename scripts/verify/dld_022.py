#!/usr/bin/env python3
"""Independent verification of dld-022. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-022")
    lv = levels(prob)
    ck = Checker("dld-022")

    check_boolean(ck, "l1 DB=B^A", lv["l1"]["answer"], lambda a, b: b ^ a, ["A", "B"])
    fA = lambda s, x: 1 - s[0]
    fB = lambda s, x: s[1] ^ s[0]
    tr = sim(2, [fA, fB], [0] * 4, start=0)
    cyc = [fmt(t[0], 2) for t in tr]
    check_seq(ck, "l2 state cycle", cyc, lv["l2"]["answer"])
    check_int(ck, "l3 modulus", len(set(cyc)), lv["l3"]["answer"])
    check_int(ck, "l4 unused states", 4 - len(set(cyc)), lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
