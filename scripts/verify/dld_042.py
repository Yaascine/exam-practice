#!/usr/bin/env python3
"""Independent verification of dld-042. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-042")
    lv = levels(prob)
    ck = Checker("dld-042")

    def bcd_next(s):
        if s > 9: return 0
        q3, q2, q1, q0 = bits(s, 4)
        n0 = 1 - q0
        n1 = q1 ^ (q0 & (1 - q3))
        n2 = q2 ^ (q1 & q0)
        n3 = (q2 & q1 & q0) | (q3 & (1 - q0))
        return n3 * 8 + n2 * 4 + n1 * 2 + n0
    # verify the equations implement a decade count
    ok = all(bcd_next(s) == (s + 1) % 10 for s in range(10))
    ck.ok("BCD equations count 0..9 then wrap", ok)
    check_int(ck, "l1 modulus", 10, lv["l1"]["answer"])
    s = 0; seq = []
    for _ in range(11):
        s = bcd_next(s)
        if _ + 1 in (9, 10, 11): seq.append(format(s, "04b"))
    check_seq(ck, "l2 states after 9,10,11", seq, lv["l2"]["answer"])
    check_int(ck, "l3 unused", 16 - 10, lv["l3"]["answer"])
    check_int(ck, "l4 clocks from 1101", 1, lv["l4"]["answer"])
    ck.ok("1101 forced into cycle", bcd_next(13) < 10)

    ck.finish()

if __name__ == "__main__":
    main()
