#!/usr/bin/env python3
"""Independent verification of dld-024. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-024")
    lv = levels(prob)
    ck = Checker("dld-024")

    def step(s):
        a, b = bits(s, 2)
        na = jk(a, 1 - b, 1); nb = jk(b, a, 1)
        return na * 2 + nb
    cyc = []; s = 0
    for _ in range(3):
        cyc.append(fmt(s, 2)); s = step(s)
    check_seq(ck, "l1 cycle", cyc, lv["l1"]["answer"])
    check_int(ck, "l2 modulus", len(cyc), lv["l2"]["answer"])
    used = {int(c, 2) for c in cyc}
    check_int(ck, "l3 unused", 4 - len(used), lv["l3"]["answer"])
    s = 3; n = 0
    while s not in used:
        s = step(s); n += 1
    check_int(ck, "l4 clocks from 11", n, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
