#!/usr/bin/env python3
"""Independent verification of dld-006. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-006")
    lv = levels(prob)
    ck = Checker("dld-006")

    check_int(ck, "l1 selected index", int("10", 2), lv["l1"]["answer"])
    Y2 = lambda E, A, B: 0 if (E == 0 and A == 1 and B == 0) else 1
    check_boolean(ck, "l2 Y2 active-low", lv["l2"]["answer"], Y2, ["E", "A", "B"])
    Y2d = lambda D, A, B: int(not (D and A and not B))
    check_boolean(ck, "l3 demux Y2", lv["l3"]["answer"], Y2d, ["D", "A", "B"])
    import math
    check_int(ck, "l4 select lines for 16", int(math.log2(16)), lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
