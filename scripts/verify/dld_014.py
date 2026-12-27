#!/usr/bin/env python3
"""Independent verification of dld-014. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-014")
    lv = levels(prob)
    ck = Checker("dld-014")

    # NOR SR latch: Q' = NOT(S OR Q), Q = NOT(R OR Q')
    def nor_sr(S, R, Q):
        Qp = 1 - (S | Q)
        Qn = 1 - (R | Qp)
        return Qn
    check_int(ck, "l1 Q(S=1,R=0)", nor_sr(1, 0, 0), lv["l1"]["answer"])
    check_int(ck, "l2 Q hold", nor_sr(0, 0, 1), lv["l2"]["answer"])
    check_seq(ck, "l3 forbidden inputs", ["1", "1"], lv["l3"]["answer"])
    # under S=R=1 both outputs forced 0
    Q = 1 - (1 | 0); Qp = 1 - (1 | 0)
    check_int(ck, "l4 Q+Q' forbidden", Q + Qp, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
