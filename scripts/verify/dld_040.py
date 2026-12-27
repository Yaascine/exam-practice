#!/usr/bin/env python3
"""Independent verification of dld-040. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-040")
    lv = levels(prob)
    ck = Checker("dld-040")

    q = 0b1000; cyc = []
    for _ in range(4):
        cyc.append(format(q, "04b")); q = ((q >> 1) | ((q & 1) << 3)) & 0xF
    check_seq(ck, "l1 cycle", cyc, lv["l1"]["answer"])
    check_int(ck, "l2 modulus", len(cyc), lv["l2"]["answer"])
    check_int(ck, "l3 unused", 16 - len(cyc), lv["l3"]["answer"])
    check_int(ck, "l4 ones per state", 1, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
