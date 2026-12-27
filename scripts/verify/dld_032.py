#!/usr/bin/env python3
"""Independent verification of dld-032. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-032")
    lv = levels(prob)
    ck = Checker("dld-032")

    def det(s, x):
        if s == 0: return (1, 0) if x else (0, 0)
        if s == 1: return (1, 0) if x else (2, 0)
        return (0, 1) if x else (0, 0)
    check_int(ck, "l1 states", 3, lv["l1"]["answer"])
    s = 0; outs = []; sts = []
    for x in [1, 0, 1, 0, 1, 1, 0, 1]:
        s, o = det(s, x); outs.append(str(o)); sts.append("ABC"[s])
    check_seq(ck, "l2 outputs", outs, lv["l2"]["answer"])
    check_int(ck, "l3 detections", outs.count("1"), lv["l3"]["answer"])
    check_seq(ck, "l4 state trace", sts, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
