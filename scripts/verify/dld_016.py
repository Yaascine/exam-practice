#!/usr/bin/env python3
"""Independent verification of dld-016. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-016")
    lv = levels(prob)
    ck = Checker("dld-016")

    def nand_sr(q, sb, rb):
        if sb == 0 and rb == 1: return 1
        if sb == 1 and rb == 0: return 0
        if sb == 1 and rb == 1: return q
        return 1
    seq = [(1, 1), (0, 1), (1, 1), (1, 0), (1, 1), (0, 1), (1, 0), (1, 1)]
    q = 0; trace = []; prev = 0; trans = 0
    for sb, rb in seq:
        q = nand_sr(q, sb, rb); trace.append(str(q))
        if q != prev: trans += 1
        prev = q
    check_int(ck, "l1 Q step2", int(trace[1]), lv["l1"]["answer"])
    check_seq(ck, "l2 Q trace", trace, lv["l2"]["answer"])
    check_int(ck, "l3 transitions", trans, lv["l3"]["answer"])
    check_int(ck, "l4 final Q", q, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
