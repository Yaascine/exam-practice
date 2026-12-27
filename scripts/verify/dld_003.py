#!/usr/bin/env python3
"""Independent verification of dld-003. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-003")
    lv = levels(prob)
    ck = Checker("dld-003")

    vn = ["A1", "A0", "B1", "B0"]
    P1 = lambda a1, a0, b1, b0: (a1 & b0) ^ (a0 & b1)
    C1 = lambda a1, a0, b1, b0: (a1 & b0) & (a0 & b1)
    P2 = lambda a1, a0, b1, b0: (a1 & b1) ^ C1(a1, a0, b1, b0)
    check_boolean(ck, "l1 P1", lv["l1"]["answer"], P1, vn)
    check_boolean(ck, "l2 C1", lv["l2"]["answer"], C1, vn)
    check_boolean(ck, "l3 P2", lv["l3"]["answer"], P2, vn)
    # full product correctness across all operand pairs
    ok = True
    for a in range(4):
        for b in range(4):
            a1, a0 = (a >> 1) & 1, a & 1
            b1, b0 = (b >> 1) & 1, b & 1
            p = a * b
            bitsp = [(p >> 3) & 1, (p >> 2) & 1, (p >> 1) & 1, p & 1]
            got = [(a1 & b1) & C1(a1, a0, b1, b0), P2(a1, a0, b1, b0), P1(a1, a0, b1, b0), a0 & b0]
            if got != bitsp: ok = False
    ck.ok("multiplier product bits correct for all 16 operand pairs", ok)
    check_int(ck, "l4 product 3x2", 3 * 2, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
