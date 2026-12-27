#!/usr/bin/env python3
"""Independent verification of dld-020. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-020")
    lv = levels(prob)
    ck = Checker("dld-020")

    def exc(q, qn):
        return {(0, 0): (0, "X"), (0, 1): (1, "X"), (1, 0): ("X", 1), (1, 1): ("X", 0)}[(q, qn)]
    trans = [(0, 0), (0, 1), (1, 0), (1, 1)]
    J = [str(exc(q, qn)[0]) for q, qn in trans]
    K = [str(exc(q, qn)[1]) for q, qn in trans]
    check_seq(ck, "l1 J column", J, lv["l1"]["answer"])
    check_seq(ck, "l2 K column", K, lv["l2"]["answer"])
    dc = sum(1 for q, qn in trans for v in exc(q, qn) if v == "X")
    check_int(ck, "l3 dont-care entries", dc, lv["l3"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
