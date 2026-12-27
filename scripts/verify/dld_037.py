#!/usr/bin/env python3
"""Independent verification of dld-037. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-037")
    lv = levels(prob)
    ck = Checker("dld-037")

    check_boolean(ck, "l1 sum", lv["l1"]["answer"], lambda x, y, c: x ^ y ^ c, ["X", "Y", "C"])
    check_boolean(ck, "l2 carry", lv["l2"]["answer"], lambda x, y, c: (x & y) | (x & c) | (y & c), ["X", "Y", "C"])
    A = 0b1011; B = 0b0110; c = 0; sums = []
    for i in range(4):
        a = (A >> i) & 1; b = (B >> i) & 1
        s = a ^ b ^ c; c = (a & b) | (a & c) | (b & c)
        sums.append(str(s))
    sums.append(str(c))
    check_seq(ck, "l3 sum bits + carry", sums, lv["l3"]["answer"])
    check_int(ck, "l4 decimal sum", A + B, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
