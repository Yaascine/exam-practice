#!/usr/bin/env python3
"""Independent verification of dld-021. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-021")
    lv = levels(prob)
    ck = Checker("dld-021")

    check_boolean(ck, "l1 K=D'", lv["l1"]["answer"], lambda d: 1 - d, ["D"])
    check_boolean(ck, "l2 D=JQ'+K'Q", lv["l2"]["answer"], lambda j, k, q: jk(q, j, k), ["J", "K", "Q"])
    q = 0; trace = []
    for d in [1, 1, 0, 1]:
        q = jk(q, d, 1 - d); trace.append(str(q))
    check_seq(ck, "l3 JK-as-D trace", trace, lv["l3"]["answer"])
    cnt = sum(1 for j in (0, 1) for k in (0, 1) if j == 1 and k == 1)
    check_int(ck, "l4 toggle combos", cnt, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
