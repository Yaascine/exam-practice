#!/usr/bin/env python3
"""Independent verification of dld-019. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-019")
    lv = levels(prob)
    ck = Checker("dld-019")

    check_boolean(ck, "l1 D=T^Q", lv["l1"]["answer"], lambda t, q: t ^ q, ["T", "Q"])
    q = 0; trace = []
    for _ in range(5):
        q = 1 ^ q; trace.append(str(q))
    check_seq(ck, "l2 T=1 trace", trace, lv["l2"]["answer"])
    check_int(ck, "l3 toggles", 5, lv["l3"]["answer"])
    q = 1; trace2 = []
    for _ in range(4):
        t = q; q = t ^ q; trace2.append(str(q))
    check_seq(ck, "l4 T=Q trace", trace2, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
