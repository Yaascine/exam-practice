#!/usr/bin/env python3
"""Independent verification of dld-026. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-026")
    lv = levels(prob)
    ck = Checker("dld-026")

    check_choice(ck, "l1 model", "Mealy", lv["l1"]["answer"])
    def mealy(s, x):
        if s == 0: return (1, 0) if x else (0, 0)
        return (0, 1) if not x else (1, 0)
    s = 0; outs = []
    for x in [1, 0, 1, 1, 0, 0]:
        s, o = mealy(s, x); outs.append(str(o))
    check_seq(ck, "l2 outputs", outs, lv["l2"]["answer"])
    check_int(ck, "l3 num 1s", outs.count("1"), lv["l3"]["answer"])
    check_int(ck, "l4 states", 2, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
