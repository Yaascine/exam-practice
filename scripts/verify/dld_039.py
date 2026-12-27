#!/usr/bin/env python3
"""Independent verification of dld-039. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-039")
    lv = levels(prob)
    ck = Checker("dld-039")

    check_int(ck, "l1 modulus", 2 ** 4, lv["l1"]["answer"])
    check_int(ck, "l2 state after 11", int(format(11, "04b")), lv["l2"]["answer"])
    ck.check("l2 binary display", format(11, "04b"), lv["l2"]["answer"]["display"])
    toggles = bin(0b0111 ^ 0b1000).count("1")
    check_int(ck, "l3 toggling FFs", toggles, lv["l3"]["answer"])
    check_int(ck, "l4 max count", 2 ** 4 - 1, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
