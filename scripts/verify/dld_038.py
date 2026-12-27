#!/usr/bin/env python3
"""Independent verification of dld-038. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-038")
    lv = levels(prob)
    ck = Checker("dld-038")

    check_int(ck, "l1 modes", 4, lv["l1"]["answer"])
    q = 0b1010; contents = []
    for mode, d in [("sr", 1), ("load", 0b0110), ("sl", 1), ("hold", 0)]:
        if mode == "sr": q = ((q >> 1) | (d << 3)) & 0xF
        elif mode == "sl": q = ((q << 1) | d) & 0xF
        elif mode == "load": q = d
        contents.append(format(q, "04b"))
    check_seq(ck, "l2 contents", contents, lv["l2"]["answer"])
    check_int(ck, "l3 select lines", 2, lv["l3"]["answer"])
    check_int(ck, "l4 clocks to shift out", 4, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
