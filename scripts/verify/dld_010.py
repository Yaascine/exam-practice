#!/usr/bin/env python3
"""Independent verification of dld-010. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-010")
    lv = levels(prob)
    ck = Checker("dld-010")

    vn = ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"]
    Y2 = lambda *d: int(any(d[i] for i in (4, 5, 6, 7)))
    Y0 = lambda *d: int(any(d[i] for i in (1, 3, 5, 7)))
    check_boolean(ck, "l1 Y2", lv["l1"]["answer"], Y2, vn)
    check_boolean(ck, "l2 Y0", lv["l2"]["answer"], Y0, vn)
    d = [0] * 8; d[5] = 1; d[2] = 1
    Y1 = int(any(d[i] for i in (2, 3, 6, 7)))
    val = Y2(*d) * 4 + Y1 * 2 + Y0(*d)
    check_int(ck, "l3 ambiguous output", val, lv["l3"]["answer"])
    check_int(ck, "l4 valid single-active patterns", 8, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
