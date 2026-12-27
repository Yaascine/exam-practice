#!/usr/bin/env python3
"""Independent verification of dld-036. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-036")
    lv = levels(prob)
    ck = Checker("dld-036")

    q = 0; contents = []
    for d in [1, 0, 1, 1]:
        q = ((q >> 1) | (d << 3)) & 0xF
        contents.append(format(q, "04b"))
    check_seq(ck, "l1 contents", contents, lv["l1"]["answer"])
    check_int(ck, "l2 clocks", 4, lv["l2"]["answer"])
    check_int(ck, "l3 decimal value", q, lv["l3"]["answer"])
    check_int(ck, "l4 flip-flops", 4, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
