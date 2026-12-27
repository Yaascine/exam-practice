#!/usr/bin/env python3
"""Independent verification of dld-011. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-011")
    lv = levels(prob)
    ck = Checker("dld-011")

    check_int(ck, "l1 selected index", int("10", 2), lv["l1"]["answer"])
    F = lambda A, B, C, D, S, T: [A, B, C, D][S * 2 + T]
    check_boolean(ck, "l2 F", lv["l2"]["answer"], F, ["A", "B", "C", "D", "S", "T"])
    check_int(ck, "l3 F(1010,ST=01)", F(1, 0, 1, 0, 0, 1), lv["l3"]["answer"])
    import math
    check_int(ck, "l4 select lines for 16", int(math.log2(16)), lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
