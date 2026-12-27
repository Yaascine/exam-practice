#!/usr/bin/env python3
"""Independent verification of dld-009. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-009")
    lv = levels(prob)
    ck = Checker("dld-009")

    vn = ["D3", "D2", "D1", "D0"]
    Y1 = lambda d3, d2, d1, d0: int(d3 or d2)
    Y0 = lambda d3, d2, d1, d0: int(d3 or (d1 and not d2))
    V = lambda d3, d2, d1, d0: int(d3 or d2 or d1 or d0)
    check_boolean(ck, "l1 Y1", lv["l1"]["answer"], Y1, vn)
    check_boolean(ck, "l2 Y0", lv["l2"]["answer"], Y0, vn)
    def enc(d3, d2, d1, d0):
        if d3: return 3
        if d2: return 2
        if d1: return 1
        if d0: return 0
        return 0
    check_int(ck, "l3 encoded value 0101", enc(0, 1, 0, 1), lv["l3"]["answer"])
    check_boolean(ck, "l4 V", lv["l4"]["answer"], V, vn)

    ck.finish()

if __name__ == "__main__":
    main()
