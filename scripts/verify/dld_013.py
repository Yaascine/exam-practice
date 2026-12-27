#!/usr/bin/env python3
"""Independent verification of dld-013. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-013")
    lv = levels(prob)
    ck = Checker("dld-013")

    import math
    on = {0, 2, 5, 7, 8, 10, 13, 15}
    check_int(ck, "l1 select lines", int(math.log2(8)), lv["l1"]["answer"])
    data = []
    for g in range(8):
        vals = [int(g * 2 in on), int(g * 2 + 1 in on)]
        data.append({(1, 0): "D'", (0, 1): "D", (0, 0): "0", (1, 1): "1"}[tuple(vals)])
    check_seq(ck, "l2 data inputs", data, lv["l2"]["answer"])
    F = lambda a, b, c, d: int((a * 8 + b * 4 + c * 2 + d) in on)
    check_boolean(ck, "l3 F", lv["l3"]["answer"], F, ["A", "B", "C", "D"])
    ck.check("l3 minimal literals", min_sop_literals(sorted(on), [], 4), lv["l3"]["answer"]["literals"])
    check_int(ck, "l4 F(1011)", F(1, 0, 1, 1), lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
