#!/usr/bin/env python3
"""Independent verification of dld-043. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-043")
    lv = levels(prob)
    ck = Checker("dld-043")

    def jn(s):
        q3, q2, q1, q0 = bits(s, 4)
        return q2 * 8 + q1 * 4 + q0 * 2 + (1 - q3)
    cyc = []; s = 0
    for _ in range(8):
        cyc.append(format(s, "04b")); s = jn(s)
    check_int(ck, "l1 modulus", len(set(cyc)), lv["l1"]["answer"])
    check_seq(ck, "l2 first four states", cyc[:4], lv["l2"]["answer"])
    main = {int(c, 2) for c in cyc}
    unused = [s for s in range(16) if s not in main]
    check_int(ck, "l3 unused count", len(unused), lv["l3"]["answer"])
    # find the cycle among unused states
    s = unused[0]; path = []
    while s not in path:
        path.append(s); s = jn(s)
    cycle_len = len(path) - path.index(s)
    check_int(ck, "l4 unused cycle length", cycle_len, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
