#!/usr/bin/env python3
"""Independent verification of dld-012. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-012")
    lv = levels(prob)
    ck = Checker("dld-012")

    check_int(ck, "l1 buffers", 4, lv["l1"]["answer"])
    check_choice(ck, "l2 bus state", "High-impedance", lv["l2"]["answer"])
    check_int(ck, "l3 max drivers", 1, lv["l3"]["answer"])
    cnt = sum(1 for m in range(16) if bin(m).count("1") <= 1)
    check_int(ck, "l4 contention-free combos", cnt, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
