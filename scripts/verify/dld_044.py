#!/usr/bin/env python3
"""Independent verification of dld-044. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-044")
    lv = levels(prob)
    ck = Checker("dld-044")

    check_int(ck, "l1 3-input LUT bits", 2 ** 3, lv["l1"]["answer"])
    check_int(ck, "l2 4-input LUT bits", 2 ** 4, lv["l2"]["answer"])
    check_choice(ck, "l3 SRAM config", "Volatile", lv["l3"]["answer"])
    check_int(ck, "l4 3-var functions", 2 ** (2 ** 3), lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
