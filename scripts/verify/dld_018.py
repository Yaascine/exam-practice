#!/usr/bin/env python3
"""Independent verification of dld-018. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-018")
    lv = levels(prob)
    ck = Checker("dld-018")

    check_boolean(ck, "l1 characteristic eq", lv["l1"]["answer"], lambda j, k, q: jk(q, j, k), ["J", "K", "Q"])
    pairs = [(1, 0), (1, 1), (0, 1), (0, 0), (1, 1), (1, 0)]
    q = 0; trace = []; toggles = 0
    for j, k in pairs:
        if j == 1 and k == 1: toggles += 1
        q = jk(q, j, k); trace.append(str(q))
    check_seq(ck, "l2 Q trace", trace, lv["l2"]["answer"])
    check_int(ck, "l3 toggles", toggles, lv["l3"]["answer"])
    check_int(ck, "l4 Q after edge5", int(trace[4]), lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
