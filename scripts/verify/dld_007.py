#!/usr/bin/env python3
"""Independent verification of dld-007. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-007")
    lv = levels(prob)
    ck = Checker("dld-007")

    ms = [1, 2, 4, 7]
    check_int(ck, "l1 OR inputs", len(ms), lv["l1"]["answer"])
    F = lambda a, b, c: a ^ b ^ c
    ck.check("minterms are odd parity", on_set(F, 3), ms)
    check_boolean(ck, "l2 F XOR", lv["l2"]["answer"], F, ["A", "B", "C"])
    check_int(ck, "l3 F(1,0,1)", F(1, 0, 1), lv["l3"]["answer"])
    check_int(ck, "l4 F(1,1,1)", F(1, 1, 1), lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
