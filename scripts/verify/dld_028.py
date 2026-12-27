#!/usr/bin/env python3
"""Independent verification of dld-028. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-028")
    lv = levels(prob)
    ck = Checker("dld-028")

    def m2moore(s, x):
        if s == 0: return 1 if x else 0
        if s == 1: return 2 if not x else 1
        return 1 if x else 0
    out = [0, 0, 1]; s = 0; sts = []; outs = []
    for x in [1, 0, 1, 1, 0, 0]:
        s = m2moore(s, x); sts.append("S%d" % s); outs.append(str(out[s]))
    check_int(ck, "l1 Moore states", 3, lv["l1"]["answer"])
    check_seq(ck, "l2 outputs", outs, lv["l2"]["answer"])
    check_int(ck, "l3 Moore delay", 1, lv["l3"]["answer"])
    check_seq(ck, "l4 state trace", sts, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
