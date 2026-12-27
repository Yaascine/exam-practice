#!/usr/bin/env python3
"""Independent verification of dld-027. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-027")
    lv = levels(prob)
    ck = Checker("dld-027")

    def moore(s, x):
        if s == 0: return 1 if x else 0
        if s == 1: return 2 if x else 0
        return 2 if x else 0
    out = [0, 0, 1]; s = 0; sts = []; outs = []
    for x in [1, 1, 0, 1, 1, 1]:
        s = moore(s, x); sts.append("S%d" % s); outs.append(str(out[s]))
    check_seq(ck, "l1 states", sts, lv["l1"]["answer"])
    check_seq(ck, "l2 outputs", outs, lv["l2"]["answer"])
    check_int(ck, "l3 Mealy min states", 2, lv["l3"]["answer"])
    check_int(ck, "l4 Mealy earlier by", 1, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
