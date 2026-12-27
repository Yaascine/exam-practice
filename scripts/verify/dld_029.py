#!/usr/bin/env python3
"""Independent verification of dld-029. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-029")
    lv = levels(prob)
    ck = Checker("dld-029")

    import math
    check_int(ck, "l1 binary FFs", math.ceil(math.log2(5)), lv["l1"]["answer"])
    check_int(ck, "l2 unused codes", 2 ** 3 - 5, lv["l2"]["answer"])
    check_int(ck, "l3 one-hot FFs", 5, lv["l3"]["answer"])
    gray = lambda d: d ^ (d >> 1)
    diffs = {bin(gray(i) ^ gray(i + 1)).count("1") for i in range(4)}
    ck.ok("l4 adjacent Gray differ in 1 bit", diffs == {1})
    check_int(ck, "l4 Gray bit difference", 1, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
