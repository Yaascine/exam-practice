#!/usr/bin/env python3
"""Independent verification of dld-045. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-045")
    lv = levels(prob)
    ck = Checker("dld-045")

    check_boolean(ck, "l1 XOR", lv["l1"]["answer"], lambda a, b: a ^ b, ["A", "B"])
    a = b = c = 1
    s = a ^ b ^ c; co = (a & b) | (a & c) | (b & c)
    parts = {p["key"]: p for p in lv["l2"]["answer"]["parts"]}
    check_int(ck, "l2 sum", s, parts["sum"])
    check_int(ck, "l2 carry", co, parts["carry"])
    import math
    check_int(ck, "l3 select lines", int(math.log2(4)), lv["l3"]["answer"])
    check_boolean(ck, "l4 carry-out", lv["l4"]["answer"], lambda a, b, c: (a & b) | (a & c) | (b & c), ["A", "B", "C"])

    ck.finish()

if __name__ == "__main__":
    main()
